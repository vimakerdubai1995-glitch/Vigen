"""Шаг 6: озвучка сценария с таймингом каждого слова (для пословных субтитров).

Провайдеры (config.yaml → voice.provider):
  elevenlabs — клон вашего голоса, тайминги точные (ELEVENLABS_API_KEY + voice_id)
  kokoro     — бесплатный нейросетевой голос, звучит естественно (pip install kokoro-onnx soundfile
               + python3 -m pipeline get-voice-model)
  rhvoice    — бесплатный роботизированный голос (apt install rhvoice rhvoice-english)
  espeak     — запасной синтез

В тексте озвучки можно писать {как показать|как произнести}:
  «Up to {120 km/h|a hundred and twenty kilometers an hour}» — в субтитрах будет «120 km/h».
"""
from __future__ import annotations

import base64
import re
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

import requests

from .common import ROOT, config, die, eleven_key, info, media_duration, run, secret

TOKEN_RE = re.compile(r"\{([^{}|]+)\|([^{}]+)\}")
VOWELS = set("аеёиоуыэюяaeiouy")
RATE = 44100


def _alnum(w: str) -> bool:
    return any(ch.isalnum() for ch in w)


def norm(w: str) -> str:
    return re.sub(r"[^\w$%+]", "", w.lower())


def parse(text: str, accent: list[str] | None = None) -> tuple[str, list[str], list[dict]]:
    """→ (текст для синтеза, произносимые слова, слова для субтитров с числом произносимых слов)."""
    acc = {norm(w) for a in (accent or []) for w in a.split()}
    display: list[dict] = []

    def add_plain(chunk: str) -> None:
        for w in chunk.split():
            if _alnum(w):
                display.append({"text": w, "n": 1})
            elif display and w not in ("—", "–", "-"):
                display[-1]["text"] += w

    pos = 0
    for m in TOKEN_RE.finditer(text):
        add_plain(text[pos:m.start()])
        display.append({"text": m.group(1).strip(), "n": sum(1 for w in m.group(2).split() if _alnum(w))})
        pos = m.end()
    add_plain(text[pos:])
    for d in display:
        parts = [norm(p) for p in d["text"].split() if norm(p)]
        d["accent"] = bool(parts) and all(p in acc for p in parts)

    spoken_text = " ".join(TOKEN_RE.sub(lambda m: m.group(2), text).split())
    spoken = [w for w in spoken_text.split() if _alnum(w)]
    return spoken_text, spoken, display


def _weight(w: str) -> float:
    w = w.lower()
    return 0.5 + max(1, sum(ch in VOWELS for ch in w) + 2 * sum(ch.isdigit() for ch in w))


def _spread(words: list[str], start: float, end: float) -> list[dict]:
    weights = [_weight(w) for w in words]
    total = sum(weights) or 1
    out, t = [], start
    for w, k in zip(words, weights):
        d = (end - start) * k / total
        out.append({"text": w, "start": round(t, 3), "end": round(t + d, 3)})
        t += d
    return out


def _to_wav(src: Path, dst: Path, trim: bool = False) -> float:
    af = ["-af", "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,"
                 "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.04,areverse"] if trim else []
    run(["ffmpeg", "-v", "error", "-y", "-i", str(src), *af, "-ac", "1", "-ar", str(RATE), "-sample_fmt", "s16", str(dst)])
    return media_duration(dst)


# ---------- локальные голоса (черновики) ----------

def _clauses(spoken_text: str) -> list[tuple[str, float]]:
    """Режет текст на фразы по знакам препинания; возвращает (фраза, пауза после)."""
    out, cur = [], []
    for tok in spoken_text.split():
        cur.append(tok)
        pause = None
        if tok in ("—", "–"):
            pause = 0.12
        elif re.search(r"[.!?…]$", tok):
            pause = 0.24
        elif re.search(r"[,;:]$", tok):
            pause = 0.1
        if pause is not None:
            out.append((" ".join(cur), pause))
            cur = []
    if cur:
        out.append((" ".join(cur), 0.0))
    return [(c, p) for c, p in out if _alnum(c)]


def _local_tts(spoken_text: str, tmp: Path, idx: int, cfg: dict, provider: str) -> tuple[list, list[dict]]:
    parts, words, t = [], [], 0.0
    for j, (clause, pause) in enumerate(_clauses(spoken_text)):
        raw = tmp / f"s{idx}_{j}_raw.wav"
        if provider == "rhvoice":
            rc = cfg.get("rhvoice", {})
            subprocess.run(["RHVoice-test", "-p", rc.get("voice", "alan"), "-r", str(rc.get("rate", 108)),
                            "-o", str(raw)], input=clause, text=True, check=True, capture_output=True)
        else:
            ec = cfg.get("espeak", {})
            subprocess.run(["espeak-ng", "-v", ec.get("voice", "en-us"), "-s", str(ec.get("speed", 170)),
                            "-w", str(raw), clause], check=True, capture_output=True)
        wav = tmp / f"s{idx}_{j}.wav"
        d = _to_wav(raw, wav, trim=True)
        words += _spread([w for w in clause.split() if _alnum(w)], t, t + d)
        parts.append(wav)
        t += d
        if pause:
            parts.append(pause)
            t += pause
    return parts, words


# ---------- Kokoro (нейросетевой голос, бесплатно, локально) ----------

_KOKORO = None


def kokoro_ready(cfg: dict) -> bool:
    kc = cfg.get("kokoro", {})
    try:
        import kokoro_onnx  # noqa: F401
    except ImportError:
        return False
    from .common import ROOT
    return (ROOT / kc.get("model", "models/kokoro-v1.0.onnx")).exists() and \
        (ROOT / kc.get("voices", "models/voices-v1.0.bin")).exists()


def _silences(wav: Path, noise_db: float = -38, min_len: float = 0.08) -> list[tuple[float, float]]:
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af",
                        f"silencedetect=noise={noise_db}dB:d={min_len}", "-f", "null", "-"],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", p.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", p.stderr)]
    return list(zip(starts, ends))


def _sentences(spoken_text: str) -> list[tuple[list[str], float]]:
    """Режет текст на предложения (токены, пауза после): нейроголосу нужна фраза целиком."""
    out, cur = [], []
    for tok in spoken_text.split():
        cur.append(tok)
        if re.search(r"[.!?…]$", tok):
            out.append((cur, 0.22))
            cur = []
    if cur:
        out.append((cur, 0.0))
    return [(c, p) for c, p in out if any(_alnum(t) for t in c)]


def _kokoro_tts(spoken_text: str, tmp: Path, idx: int, cfg: dict) -> tuple[list, list[dict]]:
    global _KOKORO
    import soundfile as sf
    from kokoro_onnx import Kokoro

    from .common import ROOT
    kc = cfg.get("kokoro", {})
    if _KOKORO is None:
        _KOKORO = Kokoro(str(ROOT / kc.get("model", "models/kokoro-v1.0.onnx")),
                         str(ROOT / kc.get("voices", "models/voices-v1.0.bin")))
    parts, words, t = [], [], 0.0
    for j, (tokens, pause) in enumerate(_sentences(spoken_text)):
        raw = tmp / f"s{idx}_{j}_raw.wav"
        samples, sr = _KOKORO.create(" ".join(tokens), voice=kc.get("voice", "af_heart"),
                                     speed=float(kc.get("speed", 1.08)), lang=kc.get("lang", "en-us"))
        sf.write(str(raw), samples, sr)
        wav = tmp / f"s{idx}_{j}.wav"
        d = _to_wav(raw, wav, trim=True)

        # Группы слов между запятыми/тире; их границы ищем по паузам в звуке.
        groups, cur = [], []
        for tok in tokens:
            if _alnum(tok):
                cur.append(tok)
            if (tok in ("—", "–") or re.search(r"[,;:]$", tok)) and cur:
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
        pauses = [(a, b) for a, b in _silences(wav) if 0.05 < a < d - 0.05]
        if len(groups) > 1 and len(pauses) >= len(groups) - 1:
            pauses = sorted(sorted(pauses, key=lambda x: x[1] - x[0], reverse=True)[:len(groups) - 1])
            bounds = [0.0] + [x for pz in pauses for x in pz] + [d]
            for g, (a, b) in zip(groups, zip(bounds[::2], bounds[1::2])):
                words += _spread(g, t + a, t + b)
        else:
            words += _spread([w for g in groups for w in g], t, t + d)
        parts.append(wav)
        t += d
        if pause:
            parts.append(pause)
            t += pause
    return parts, words


# ---------- ElevenLabs (клон голоса) ----------

class ElevenError(RuntimeError):
    """ElevenLabs не ответил или отказал: ролик озвучится запасным голосом."""


def _eleven_tts(spoken_text: str, prev_text: str, next_text: str, tmp: Path, idx: int, cfg: dict):
    ec = cfg.get("elevenlabs", {})
    voice_id = secret("ELEVENLABS_VOICE_ID") or ec.get("voice_id")
    if not voice_id:
        raise ElevenError("не задан voice_id (python3 -m pipeline clone-voice …)")
    body = {
        "text": spoken_text,
        "model_id": ec.get("model", "eleven_multilingual_v2"),
        "voice_settings": {
            "stability": ec.get("stability", 0.45),
            "similarity_boost": ec.get("similarity_boost", 0.8),
            "style": ec.get("style", 0.15),
            "use_speaker_boost": True,
            "speed": ec.get("speed", 1.05),
        },
    }
    if prev_text:
        body["previous_text"] = prev_text
    if next_text:
        body["next_text"] = next_text
    try:
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps",
                          params={"output_format": "mp3_44100_128"},
                          headers={"xi-api-key": eleven_key(required=True)}, json=body, timeout=180)
    except requests.RequestException as e:
        raise ElevenError(f"нет связи ({e.__class__.__name__})") from e
    if r.status_code >= 400:
        raise ElevenError(f"HTTP {r.status_code} {r.text[:300]}")
    j = r.json()
    mp3 = tmp / f"s{idx}.mp3"
    mp3.write_bytes(base64.b64decode(j["audio_base64"]))
    wav = tmp / f"s{idx}.wav"
    d = _to_wav(mp3, wav)

    al = j.get("alignment") or {}
    words, cur, cs, ce = [], "", 0.0, 0.0
    for c, s, e in zip(al.get("characters", []), al.get("character_start_times_seconds", []),
                       al.get("character_end_times_seconds", [])):
        if c.isspace():
            if cur:
                words.append({"text": cur, "start": cs, "end": ce})
            cur = ""
        else:
            if not cur:
                cs = s
            cur += c
            ce = e
    if cur:
        words.append({"text": cur, "start": cs, "end": ce})
    words = [w for w in words if _alnum(w["text"])]
    expected = [w for w in spoken_text.split() if _alnum(w)]
    if len(words) != len(expected):
        info(f"  сцена {idx + 1}: тайминг слов не совпал ({len(words)}≠{len(expected)}), распределяю равномерно")
        words = _spread(expected, 0.05, d - 0.05)
    return [wav], words


# ---------- сборка ----------

def _write_concat(parts: list, dst: Path) -> None:
    with wave.open(str(dst), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        for p in parts:
            if isinstance(p, (int, float)):
                out.writeframes(b"\x00\x00" * int(round(p * RATE)))
            else:
                with wave.open(str(p), "rb") as w:
                    out.writeframes(w.readframes(w.getnframes()))


def synthesize(script: dict, out_dir: Path) -> dict:
    cfg = config().get("voice", {})
    provider = script.get("voice_provider") or cfg.get("provider", "kokoro")
    if provider == "elevenlabs" and not (eleven_key() and
                                         (secret("ELEVENLABS_VOICE_ID") or cfg.get("elevenlabs", {}).get("voice_id"))):
        info("Нет ключа или voice_id ElevenLabs — беру бесплатный голос")
        provider = "kokoro"
    if provider == "kokoro" and not kokoro_ready(cfg):
        info("Kokoro не установлен (pip install kokoro-onnx soundfile; python3 -m pipeline get-voice-model) — беру RHVoice")
        provider = "rhvoice"
    if provider == "rhvoice" and not shutil.which("RHVoice-test"):
        info("RHVoice не установлен — использую espeak-ng")
        provider = "espeak"
    try:
        return _build(script, out_dir, cfg, provider)
    except ElevenError as e:
        backup = "kokoro" if kokoro_ready(cfg) else "rhvoice"
        info(f"⚠ ElevenLabs: {e}. Озвучиваю запасным голосом ({backup}); отметьте это в отчёте")
        return _build(script, out_dir, cfg, backup)


def _build(script: dict, out_dir: Path, cfg: dict, provider: str) -> dict:
    gap = float(cfg.get("scene_gap", 0.12))
    lead = float(cfg.get("lead_in", 0.15))
    tail = float(cfg.get("tail", 1.2))
    info(f"Озвучка: {provider}")

    out_dir.mkdir(parents=True, exist_ok=True)
    scenes_in = script["scenes"]
    texts = [s.get("voice", "") for s in scenes_in]
    spoken_texts = [parse(t)[0] if t else "" for t in texts]

    timeline_parts: list = [lead]
    scenes, words = [], []
    cursor = lead
    with tempfile.TemporaryDirectory() as tmpd:
        tmp = Path(tmpd)
        for i, sc in enumerate(scenes_in):
            visual = {k: v for k, v in sc.items() if k not in ("voice", "hold", "seconds")}
            start = 0.0 if i == 0 else scenes[-1]["end"]
            text = texts[i]
            if text:
                spoken_text, spoken, display = parse(text, sc.get("accent"))
                if provider == "elevenlabs":
                    parts, sw = _eleven_tts(spoken_text, " ".join(spoken_texts[:i])[-400:],
                                            " ".join(spoken_texts[i + 1:])[:200], tmp, i, cfg)
                elif provider == "kokoro":
                    parts, sw = _kokoro_tts(spoken_text, tmp, i, cfg)
                else:
                    parts, sw = _local_tts(spoken_text, tmp, i, cfg, provider)
                seg = sum(p if isinstance(p, (int, float)) else media_duration(p) for p in parts)
                # произносимые слова → слова субтитров
                k = 0
                for d in display:
                    chunk = sw[k:k + max(1, d["n"])]
                    k += max(1, d["n"])
                    if not chunk:
                        break
                    word = {"text": d["text"], "start": round(cursor + chunk[0]["start"], 3),
                            "end": round(cursor + chunk[-1]["end"], 3), "accent": d["accent"]}
                    own = {norm(k): v for k, v in (sc.get("colors") or {}).items()}.get(norm(d["text"]))
                    if own:
                        word["color"] = own
                    words.append(word)
                timeline_parts += parts
                cursor += seg
            else:
                seg = float(sc.get("seconds", 1.5))
                timeline_parts.append(seg)
                cursor += seg
            hold = float(sc.get("hold", 0))
            last = i == len(scenes_in) - 1
            pad = tail if last else gap + hold
            timeline_parts.append(pad)
            cursor += pad
            end = cursor if last else cursor - gap / 2
            scenes.append({**visual, "start": round(start, 3), "end": round(end, 3)})

        raw = tmp / "voice_raw.wav"
        _write_concat(timeline_parts, raw)
        final = out_dir / "voice.wav"
        run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
             "-ar", str(RATE), "-ac", "1", str(final)])
    duration = round(cursor, 3)
    info(f"Голос: {duration:.1f} с, {len(words)} слов, {len(scenes)} сцен")
    return {"duration": duration, "audio": final, "scenes": scenes, "words": words, "provider": provider}


# ---------- подготовка голосов ----------

KOKORO_FILES = {
    "kokoro-v1.0.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx",
    "voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
}


def get_kokoro_model() -> None:
    """Скачивает модель Kokoro (~350 МБ) в models/."""
    from .common import ROOT
    dst = ROOT / "models"
    dst.mkdir(exist_ok=True)
    for name, url in KOKORO_FILES.items():
        path = dst / name
        if path.exists():
            info(f"Уже есть: models/{name}")
            continue
        info(f"Скачиваю {name}…")
        with requests.get(url, stream=True, timeout=600) as r:
            r.raise_for_status()
            tmp = path.with_suffix(".part")
            with open(tmp, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
            tmp.replace(path)
    info("Модель готова. В config.yaml: voice.provider: kokoro")


def clone_voice(files: list[Path], name: str, description: str = "") -> str:
    """Клон голоса в ElevenLabs (Instant Voice Clone) из 1–3 минут записи. Только свой голос!"""
    key = eleven_key(required=True)
    clean = []
    with tempfile.TemporaryDirectory() as tmpd:
        for i, f in enumerate(files):
            f = Path(f)
            if not f.exists():
                die(f"Нет файла {f}")
            out = Path(tmpd) / f"sample_{i}.mp3"  # любой формат (m4a, wav, mov с телефона) → mp3
            run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vn", "-ac", "1", "-ar", "44100", "-b:a", "192k", str(out)])
            clean.append(out)
        total = sum(media_duration(c) for c in clean)
        info(f"Образцы: {len(clean)} файл(а), {total:.0f} с")
        if total < 45:
            info("Мало записи: для похожего клона нужно 1–3 минуты чистой речи")
        handles = [open(c, "rb") for c in clean]
        try:
            r = requests.post("https://api.elevenlabs.io/v1/voices/add", headers={"xi-api-key": key},
                              data={"name": name, "description": description, "remove_background_noise": "true"},
                              files=[("files", (c.name, h, "audio/mpeg")) for c, h in zip(clean, handles)],
                              timeout=300)
        except requests.RequestException as e:
            die(f"Нет связи с ElevenLabs: {e.__class__.__name__}. Проверьте интернет и запустите ещё раз.")
        finally:
            for h in handles:
                h.close()
    if r.status_code == 401:
        die("ElevenLabs не принял ключ: проверьте его в .env или в Network secrets среды")
    if r.status_code >= 400:
        die(f"ElevenLabs: HTTP {r.status_code} {r.text[:400]}")
    voice_id = r.json()["voice_id"]
    _save_voice_id(voice_id)
    info(f"Голос создан: {voice_id}. Записал в config.yaml и включил voice.provider: elevenlabs")
    return voice_id


def _save_voice_id(voice_id: str) -> None:
    """voice_id не секрет (без ключа бесполезен), поэтому хранится в config.yaml и переживает облачные сессии."""
    path = ROOT / "config.yaml"
    text = path.read_text(encoding="utf-8")
    start = text.index("\nvoice:\n") + 1
    m = re.search(r"\n\S", text[start + 1:])
    end = start + 1 + m.start() + 1 if m else len(text)
    block = text[start:end]
    block = re.sub(r"(?m)^(  provider: )\S+", r"\g<1>elevenlabs", block, count=1)
    line = f'    voice_id: "{voice_id}"      # клон вашего голоса (python3 -m pipeline clone-voice)'
    if re.search(r"(?m)^    #? ?voice_id:.*$", block):
        block = re.sub(r"(?m)^    #? ?voice_id:.*$", line, block, count=1)
    else:
        block = block.replace("  elevenlabs:\n", "  elevenlabs:\n" + line + "\n", 1)
    path.write_text(text[:start] + block + text[end:], encoding="utf-8")
