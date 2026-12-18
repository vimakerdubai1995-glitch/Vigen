"""Шаг 6: озвучка сценария с таймингом каждого слова (для пословных субтитров).

Провайдеры (config.yaml → voice.provider):
  elevenlabs — клон вашего голоса, тайминги точные (ELEVENLABS_API_KEY + voice_id)
  rhvoice    — бесплатный локальный русский голос для черновиков (apt install rhvoice rhvoice-russian)
  espeak     — запасной локальный синтез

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

from .common import config, die, info, media_duration, run, secret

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


# ---------- ElevenLabs (клон голоса) ----------

def _eleven_tts(spoken_text: str, prev_text: str, next_text: str, tmp: Path, idx: int, cfg: dict):
    ec = cfg.get("elevenlabs", {})
    voice_id = secret("ELEVENLABS_VOICE_ID") or ec.get("voice_id")
    if not voice_id:
        die("Не задан voice_id для ElevenLabs (ELEVENLABS_VOICE_ID в .env или voice.elevenlabs.voice_id).")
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
    r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps",
                      params={"output_format": "mp3_44100_128"},
                      headers={"xi-api-key": secret("ELEVENLABS_API_KEY", required=True)}, json=body, timeout=180)
    if r.status_code >= 400:
        die(f"ElevenLabs: HTTP {r.status_code} {r.text[:300]}")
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
    provider = script.get("voice_provider") or cfg.get("provider", "rhvoice")
    if provider == "rhvoice" and not shutil.which("RHVoice-test"):
        info("RHVoice не установлен — использую espeak-ng")
        provider = "espeak"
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
