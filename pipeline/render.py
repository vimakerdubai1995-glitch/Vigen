"""Шаги 6–7: сценарий (JSON) → озвучка → анимация + субтитры → готовый MP4 в очереди на публикацию."""
from __future__ import annotations

import os
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from .common import DATA, FOOTAGE, OUTPUT, READY, ROOT, VIDEO_APP, config, die, info, read_json, write_json
from .voice import synthesize

SCENE_TYPES = {"title", "hero", "counter", "card", "checklist", "compare", "clip", "image", "cta"}
JOB = VIDEO_APP / "public" / "job"
BROWSER_CANDIDATES = [
    "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell",
]


def validate(script: dict) -> list[str]:
    errs = []
    scenes = script.get("scenes") or []
    if not scenes:
        errs.append("нет scenes")
    for i, s in enumerate(scenes, 1):
        t = s.get("type")
        if t not in SCENE_TYPES:
            errs.append(f"сцена {i}: неизвестный type={t!r}")
        if t in ("clip", "image"):
            src = s.get("src", "")
            if not (ROOT / src).exists() and not (FOOTAGE / src).exists():
                errs.append(f"сцена {i}: нет файла {src}")
        if t == "counter" and not isinstance(s.get("value"), (int, float)):
            errs.append(f"сцена {i}: counter без числа value")
        if t == "card" and not s.get("rows"):
            errs.append(f"сцена {i}: card без rows")
        if t == "cta" and not s.get("keyword"):
            errs.append(f"сцена {i}: cta без keyword")
    words = sum(len(s.get("voice", "").split()) for s in scenes)
    if words > 150:
        errs.append(f"слишком длинный текст ({words} слов) — для рилса держите 50–120")
    return errs


def _browser() -> str | None:
    cand = os.environ.get("REMOTION_BROWSER_EXECUTABLE") or config().get("render", {}).get("browser_executable")
    if cand:
        return cand
    return next((c for c in BROWSER_CANDIDATES if Path(c).exists()), None)


def _link(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def _srt(words: list[dict], path: Path) -> None:
    def ts(t: float) -> str:
        ms = int(round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    lines, chunk, n = [], [], 1
    for i, w in enumerate(words):
        chunk.append(w)
        if len(chunk) == 4 or w["text"][-1:] in ".!?," or i == len(words) - 1:
            lines += [str(n), f"{ts(chunk[0]['start'])} --> {ts(chunk[-1]['end'])}", " ".join(c["text"] for c in chunk), ""]
            chunk, n = [], n + 1
    path.write_text("\n".join(lines), encoding="utf-8")


def render(script_path: Path, preview_frames: list[int] | str | None = None) -> Path:
    script_path = Path(script_path)
    script = read_json(script_path)
    errs = validate(script)
    if errs:
        die("Сценарий не прошёл проверку:\n  - " + "\n  - ".join(errs))
    sid = script.get("id") or script_path.stem
    cfg = config()
    rcfg = cfg.get("render", {})

    if JOB.exists():
        shutil.rmtree(JOB)
    JOB.mkdir(parents=True)

    tl = synthesize(script, JOB)
    scenes = []
    for s in tl["scenes"]:
        if s["type"] in ("clip", "image"):
            src = ROOT / s["src"] if (ROOT / s["src"]).exists() else FOOTAGE / s["src"]
            _link(src, JOB / "media" / src.name)
            s = {**s, "src": f"job/media/{src.name}"}
        scenes.append(s)

    brand = {**cfg.get("brand", {}), **script.get("brand", {}),
             "lang": script.get("language") or cfg.get("niche", {}).get("language", "en")}
    props = {
        "fps": int(rcfg.get("fps", 30)),
        "duration": tl["duration"],
        "audio": "job/voice.wav",
        "showProgress": bool(rcfg.get("progress_bar", True)),
        "brand": {k: brand[k] for k in ("name", "handle", "accent", "accent2", "bg", "lang") if k in brand},
        "scenes": scenes,
        "words": tl["words"],
    }
    music = script.get("music", rcfg.get("music"))
    if music:
        mpath = ROOT / music
        if mpath.exists():
            _link(mpath, JOB / "music" / mpath.name)
            props["music"] = f"job/music/{mpath.name}"
            props["musicVolume"] = float(rcfg.get("music_volume", 0.12))
        else:
            info(f"Музыка не найдена: {music} — рендерю без неё")

    jobdir = DATA / "jobs" / sid
    write_json(jobdir / "props.json", props)
    write_json(jobdir / "timeline.json", tl | {"audio": str(tl["audio"].relative_to(ROOT))})

    base = ["npx", "remotion"]
    extra = []
    if (b := _browser()):
        extra += ["--browser-executable", b]
    extra += ["--props", str(jobdir / "props.json"), "--log", "error"]

    OUTPUT.mkdir(parents=True, exist_ok=True)
    if preview_frames:
        fps = props["fps"]
        if preview_frames == "auto":  # по кадру из каждой сцены, на 70 % её длины
            preview_frames = [int((s["start"] + (s["end"] - s["start"]) * 0.7) * fps) for s in scenes]
        for old in jobdir.glob("preview_*.png"):
            old.unlink()
        shots = []
        for f in preview_frames:
            out = jobdir / f"preview_{f:05d}.png"
            subprocess.run(base + ["still", "src/index.ts", "Reel", str(out), f"--frame={f}"] + extra,
                           cwd=VIDEO_APP, check=True)
            shots.append(out)
        sheet = jobdir / "preview.jpg"
        inputs = sum((["-i", str(p)] for p in shots), [])
        chain = "".join(f"[{i}]scale=360:-1[v{i}];" for i in range(len(shots)))
        chain += "".join(f"[v{i}]" for i in range(len(shots))) + f"hstack={len(shots)}" if len(shots) > 1 else "[v0]null"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", chain.rstrip(";"), str(sheet)], check=True)
        shutil.rmtree(JOB, ignore_errors=True)
        info(f"Превью: {sheet.relative_to(ROOT)}")
        return sheet

    out = OUTPUT / f"{sid}.mp4"
    info(f"Рендер {sid} ({tl['duration']:.1f} с)…")
    conc = str(rcfg.get("concurrency", max(1, (os.cpu_count() or 2) - 1)))
    subprocess.run(base + ["render", "src/index.ts", "Reel", str(out), "--concurrency", conc] + extra,
                   cwd=VIDEO_APP, check=True)
    shutil.rmtree(JOB, ignore_errors=True)

    _srt(tl["words"], OUTPUT / f"{sid}.srt")
    READY.mkdir(parents=True, exist_ok=True)
    _link(out, READY / out.name)
    write_json(READY / f"{sid}.json", {
        "id": sid,
        "caption": script.get("caption", ""),
        "script": str(script_path.resolve().relative_to(ROOT)) if script_path.resolve().is_relative_to(ROOT) else str(script_path),
        "topic": script.get("topic", ""),
        "format": script.get("format", ""),
        "based_on": script.get("based_on", []),
        "duration": tl["duration"],
        "voice": tl["provider"],
        "rendered_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    })
    info(f"Готово: {out.relative_to(ROOT)} → в очереди {READY.relative_to(ROOT)}")
    return out
