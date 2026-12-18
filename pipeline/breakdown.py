"""Шаг 4: подготовить ролик к разбору.

Создаёт data/breakdowns/<id>/:
  meta.json        длительность, склейки, средняя длина кадра, громкость, темп речи
  transcript.txt   текст (если есть расшифровка) + transcript.json с таймингом слов
  hook.jpg         первые 3 секунды, 4 кадра в секунду — для разбора хука
  sheet.jpg        весь ролик плиткой, кадр каждые N секунд, с таймкодами
  frames/          кадр после каждой склейки

Дальше Claude смотрит эти файлы и пишет разбор в knowledge/breakdowns/<id>.md
по шаблону knowledge/breakdowns/_template.md.
"""
from __future__ import annotations

import math
import re
import shutil
import subprocess
from pathlib import Path

from .common import RAW, ROOT, VIDEO_APP, info, media_duration, run, write_json
from .transcribe import transcribe

FONT = next((str(p) for p in [Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
                                VIDEO_APP / "public/fonts/Inter-Bold.otf"] if p.exists()), None)


def _cuts_at(video: Path, threshold: float) -> list[float]:
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-filter:v",
                        f"select='gt(scene,{threshold})',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    cuts: list[float] = []
    for m in re.findall(r"pts_time:([0-9.]+)", p.stderr):
        t = round(float(m), 2)
        if not cuts or t - cuts[-1] > 0.5:  # склейки ближе 0.5 с — одна и та же
            cuts.append(t)
    return cuts


def _cuts(video: Path, threshold: float, duration: float) -> list[float]:
    """Склейки. В анимированных роликах резких склеек мало — тогда снижаем порог."""
    cuts = []
    for th in (threshold, threshold / 2, threshold / 4):
        cuts = _cuts_at(video, th)
        if len(cuts) >= duration / 10:
            break
    return cuts


def _loudness(video: Path) -> float | None:
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-vn", "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"mean_volume: (-?[0-9.]+) dB", p.stderr)
    return float(m.group(1)) if m else None


def _stamp(fmt: str = "%{pts\\:hms}") -> str:
    if not FONT:
        return ""
    return (f",drawtext=fontfile='{FONT}':text='{fmt}':x=8:y=8:fontsize=22:fontcolor=white"
            f":box=1:boxcolor=black@0.6:boxborderw=6")


def prepare(video: Path, out_id: str | None = None, threshold: float = 0.3) -> Path:
    video = Path(video).resolve()
    vid = out_id or video.stem
    out = RAW / vid
    if out.exists():
        shutil.rmtree(out)
    (out / "frames").mkdir(parents=True)

    dur = media_duration(video)
    info(f"{vid}: {dur:.1f} с — ищу склейки…")
    cuts = _cuts(video, threshold, dur)
    shots = [0.0] + cuts + [dur]
    lens = [b - a for a, b in zip(shots, shots[1:]) if b > a]

    # кадр после каждой склейки (не больше 40)
    for i, t in enumerate(([0.0] + cuts)[:40]):
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{min(t + 0.15, max(0, dur - 0.1)):.2f}", "-i", str(video),
             "-frames:v", "1", "-vf", "scale=540:-2", str(out / "frames" / f"{i:02d}_{t:06.2f}s.jpg")])

    # хук: первые 3 секунды, 4 кадра/с
    run(["ffmpeg", "-v", "error", "-y", "-t", "3", "-i", str(video), "-vf",
         f"fps=4,scale=270:-2{_stamp()},tile=6x2", "-frames:v", "1", str(out / "hook.jpg")])

    # весь ролик: до 30 плиток
    step = max(1, math.ceil(dur / 30))
    rows = math.ceil(min(30, math.ceil(dur / step)) / 6)
    run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf",
         f"fps=1/{step},scale=240:-2{_stamp()},tile=6x{max(1, rows)}", "-frames:v", "1", str(out / "sheet.jpg")])

    tr = transcribe(video)
    wps = None
    if tr:
        write_json(out / "transcript.json", tr)
        (out / "transcript.txt").write_text(tr["text"], encoding="utf-8")
        if tr["words"]:
            span = tr["words"][-1]["end"] - tr["words"][0]["start"]
            wps = round(len(tr["words"]) / span, 2) if span > 0 else None

    meta = {
        "id": vid,
        "source": str(video.relative_to(ROOT)) if video.is_relative_to(ROOT) else str(video),
        "duration": round(dur, 2),
        "cuts": cuts,
        "shots": len(lens),
        "avg_shot_seconds": round(sum(lens) / len(lens), 2) if lens else None,
        "first_cut_at": cuts[0] if cuts else None,
        "mean_volume_db": _loudness(video),
        "words_per_second": wps,
        "transcript": bool(tr),
        "sheet_step_seconds": step,
    }
    write_json(out / "meta.json", meta)
    info(f"Готово: {out.relative_to(ROOT)} — {len(lens)} планов, средний {meta['avg_shot_seconds']} с"
         + ("" if tr else " (без расшифровки: текст читать с кадров)"))
    return out
