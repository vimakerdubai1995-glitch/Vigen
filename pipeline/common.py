"""Общие пути, конфиг, ключи и мелкие помощники."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Iterable

import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
VIDEOS = DATA / "videos"          # скачанные чужие ролики
RAW = DATA / "breakdowns"         # кадры, транскрипты, метаданные разборов
OUTPUT = ROOT / "output"          # готовые ролики
READY = OUTPUT / "ready"          # очередь на публикацию
PUBLISHED = OUTPUT / "published"
KNOWLEDGE = ROOT / "knowledge"    # разборы (md), правила
SCRIPTS = ROOT / "content" / "scripts"
FOOTAGE = ROOT / "footage"        # ваши исходники (видео/фото)
VIDEO_APP = ROOT / "video"        # Remotion-шаблон

REELS_DB = DATA / "reels.jsonl"        # всё собранное в нише
HITS_DB = DATA / "hits.jsonl"          # отобранные «залетевшие»
POSTS_DB = DATA / "posts.jsonl"        # наши опубликованные ролики
PERF_DB = DATA / "performance.jsonl"   # снимки статистики наших роликов


def load_env() -> None:
    """Читает .env (KEY=VALUE) в os.environ, не перезаписывая заданное."""
    env = ROOT / ".env"
    if not env.exists():
        return
    for line in env.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def set_env(name: str, value: str) -> None:
    """Записывает KEY=VALUE в .env (заменяет старое значение)."""
    env = ROOT / ".env"
    lines = env.read_text(encoding="utf-8").splitlines() if env.exists() else []
    lines = [l for l in lines if not l.strip().startswith(f"{name}=")] + [f"{name}={value}"]
    env.write_text("\n".join(lines) + "\n", encoding="utf-8")
    os.environ[name] = value


def secret(name: str, required: bool = False) -> str | None:
    load_env()
    val = os.environ.get(name) or None
    if required and not val:
        die(f"Нет ключа {name}. Добавьте его в .env (см. .env.example).")
    return val


def config() -> dict[str, Any]:
    with open(ROOT / "config.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def eleven_key(required: bool = False) -> str | None:
    """Ключ ElevenLabs: из .env, а в облачной среде — из её Network secrets (прокси подставит ключ сам)."""
    key = secret("ELEVENLABS_API_KEY")
    if not key and config().get("voice", {}).get("elevenlabs", {}).get("key_in_network_secrets"):
        key = "network-secret"
    if required and not key:
        die("Нет ключа ElevenLabs: ELEVENLABS_API_KEY в .env или Network secrets облачной среды "
            "(хост api.elevenlabs.io, заголовок xi-api-key).")
    return key


def die(msg: str, code: int = 1) -> None:
    print(f"✗ {msg}", file=sys.stderr)
    sys.exit(code)


def info(msg: str) -> None:
    print(f"• {msg}", flush=True)


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def write_jsonl(path: Path, rows: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    tmp.replace(path)


def append_jsonl(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def read_json(path: Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, check=True, text=True, capture_output=True, **kw)


def need(tool: str, hint: str = "") -> str:
    path = shutil.which(tool)
    if not path:
        die(f"Не найден {tool}. {hint}".strip())
    return path


def media_duration(path: Path) -> float:
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]).stdout
    return float(out.strip())


def median(values: list[float]) -> float:
    s = sorted(values)
    n = len(s)
    if not n:
        return 0.0
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2
