"""Командная строка контент-системы: python3 -m pipeline <команда>"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from .common import HITS_DB, POSTS_DB, READY, REELS_DB, ROOT, SCRIPTS, config, eleven_key, info, read_jsonl, secret


def cmd_doctor(_):
    ok = lambda b: "✓" if b else "✗"  # noqa: E731
    cfg = config()
    print("Инструменты:")
    for tool, why in [("ffmpeg", "видео"), ("ffprobe", "видео"), ("node", "рендер"), ("npx", "рендер"),
                      ("RHVoice-test", "черновой голос"), ("espeak-ng", "запасной голос"), ("yt-dlp", "скачивание")]:
        print(f"  {ok(shutil.which(tool))} {tool:<14} {why}")
    print(f"  {ok((ROOT / 'video/node_modules/remotion').exists())} remotion       (cd video && npm install)")
    from .voice import kokoro_ready
    print(f"  {ok(kokoro_ready(cfg.get('voice', {})))} kokoro         бесплатный нейроголос (pip install kokoro-onnx soundfile;"
          " python3 -m pipeline get-voice-model)")
    print("Ключи (.env):")
    for key, why in [("APIFY_TOKEN", "сбор рилсов"), ("ELEVENLABS_API_KEY", "клон голоса + расшифровка"),
                     ("ELEVENLABS_VOICE_ID", "id вашего голоса"), ("IG_USER_ID", "публикация"),
                     ("IG_ACCESS_TOKEN", "публикация и статистика"), ("OPENAI_API_KEY", "расшифровка (необяз.)")]:
        have = eleven_key() if key == "ELEVENLABS_API_KEY" else secret(key)
        if key == "ELEVENLABS_VOICE_ID":
            have = have or cfg.get("voice", {}).get("elevenlabs", {}).get("voice_id")
        if have == "network-secret":
            print(f"  … {key:<20} {why}: берётся из Network secrets облачной среды (проверка ниже)")
            continue
        print(f"  {ok(have)} {key:<20} {why}")
    if eleven_key():
        print(f"  {_eleven_status()}")
    print("Настройки:")
    print(f"  ниша: {cfg.get('niche', {}).get('name', '—')}")
    print(f"  голос: {cfg.get('voice', {}).get('provider')}, расшифровка: {cfg.get('transcribe', {}).get('provider')}")
    print(f"  публикация: {cfg.get('instagram', {}).get('mode', 'approve')}")


def _eleven_status() -> str:
    """Проверяет ключ ElevenLabs и показывает остаток символов на тарифе."""
    import requests
    try:
        r = requests.get("https://api.elevenlabs.io/v1/user/subscription",
                         headers={"xi-api-key": eleven_key()}, timeout=15)
    except requests.RequestException as e:
        return f"? ElevenLabs недоступен ({e.__class__.__name__})"
    if r.status_code == 200:
        j = r.json()
        used, limit = j.get("character_count", 0), j.get("character_limit", 0)
        return f"✓ ElevenLabs: тариф {j.get('tier', '?')}, осталось {limit - used:,} из {limit:,} символов".replace(",", " ")
    if "missing_permissions" in r.text:
        return "✓ ElevenLabs: ключ принят (остаток не виден: у ключа нет права user_read)"
    return f"✗ ElevenLabs не принял ключ (HTTP {r.status_code})"


def cmd_get_voice_model(_):
    from .voice import get_kokoro_model
    get_kokoro_model()


def cmd_clone_voice(a):
    from .voice import clone_voice
    clone_voice([Path(f) for f in a.files], a.name, a.description or "")


def cmd_status(_):
    reels, hits, posts = read_jsonl(REELS_DB), read_jsonl(HITS_DB), read_jsonl(POSTS_DB)
    by = {}
    for h in hits:
        by[h.get("status")] = by.get(h.get("status"), 0) + 1
    ready = sorted(READY.glob("*.mp4")) if READY.exists() else []
    print(f"Собрано рилсов: {len(reels)}")
    print(f"Отобрано хитов: {len(hits)} {by if by else ''}")
    print(f"Разборов в базе: {len(list((ROOT / 'knowledge/breakdowns').glob('[!_]*.md')))}")
    print(f"Сценариев: {len(list(SCRIPTS.glob('[!_]*.json')))}")
    print(f"Готово к публикации: {len(ready)}" + "".join(f"\n   {p.name}" for p in ready))
    print(f"Опубликовано: {len(posts)}")


def cmd_collect(_):
    from .research import collect
    collect()


def cmd_select(a):
    from .research import select
    select(a.limit)


def cmd_download(a):
    from .research import download_one, download_selected
    from .common import VIDEOS
    if a.urls:
        for u in a.urls:
            name = u.rstrip("/").rsplit("/", 1)[-1] or "video"
            print(download_one(u, VIDEOS / f"{name}.mp4"))
    else:
        download_selected()


def cmd_breakdown(a):
    from .breakdown import prepare
    from .research import mark
    for v in a.videos:
        p = Path(v)
        if not p.exists():  # передан id хита
            p = ROOT / "data" / "videos" / f"{v}.mp4"
        out = prepare(p, a.id if len(a.videos) == 1 else None, a.threshold)
        mark(out.name, "prepared")


def cmd_research(a):
    """Механическая часть ночи: собрать → отобрать → скачать → подготовить к разбору."""
    from .breakdown import prepare
    from .research import collect, download_selected, mark, select
    collect()
    select(a.limit)
    for v in download_selected():
        out = prepare(v)
        mark(out.name, "prepared")


def cmd_render(a):
    from .render import render
    frames = None
    if a.preview:
        frames = "auto" if a.preview == "auto" else [int(x) for x in a.preview.split(",")]
    for s in a.scripts:
        render(Path(s), frames)


def cmd_publish(a):
    from .instagram import publish
    publish(Path(a.video) if a.video else None, dry_run=a.dry_run)


def cmd_insights(_):
    from .instagram import insights
    insights()


def cmd_learned(a):
    from .instagram import mark_learned
    mark_learned(a.ids)
    info(f"Отмечено как разобранное: {', '.join(a.ids)}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m pipeline", description="Контент-система: ночная смена для Instagram")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor", help="проверить инструменты и ключи").set_defaults(f=cmd_doctor)
    sub.add_parser("status", help="что в базе и в очереди").set_defaults(f=cmd_status)
    sub.add_parser("collect", help="собрать рилсы в нише").set_defaults(f=cmd_collect)
    p = sub.add_parser("select", help="отобрать залетевшие")
    p.add_argument("--limit", type=int)
    p.set_defaults(f=cmd_select)
    p = sub.add_parser("download", help="скачать отобранные или указанные ссылки")
    p.add_argument("urls", nargs="*")
    p.set_defaults(f=cmd_download)
    p = sub.add_parser("breakdown", help="подготовить ролик к разбору (кадры, склейки, расшифровка)")
    p.add_argument("videos", nargs="+", help="файл или id хита")
    p.add_argument("--id")
    p.add_argument("--threshold", type=float, default=0.3)
    p.set_defaults(f=cmd_breakdown)
    p = sub.add_parser("research", help="collect → select → download → breakdown")
    p.add_argument("--limit", type=int)
    p.set_defaults(f=cmd_research)
    p = sub.add_parser("render", help="сценарий JSON → MP4")
    p.add_argument("scripts", nargs="+")
    p.add_argument("--preview", help="только кадры-превью: auto (по кадру из каждой сцены) или номера кадров 30,200,600")
    p.set_defaults(f=cmd_render)
    p = sub.add_parser("publish", help="опубликовать следующий ролик из очереди (или указанный)")
    p.add_argument("video", nargs="?")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(f=cmd_publish)
    sub.add_parser("insights", help="статистика наших роликов + очередь залетевших").set_defaults(f=cmd_insights)
    sub.add_parser("get-voice-model", help="скачать бесплатный нейроголос Kokoro (~350 МБ)").set_defaults(f=cmd_get_voice_model)
    p = sub.add_parser("clone-voice", help="клон ВАШЕГО голоса в ElevenLabs из записи 1–3 минуты")
    p.add_argument("files", nargs="+", help="аудио или видео с вашей речью (m4a, wav, mp3, mov)")
    p.add_argument("--name", default="My voice")
    p.add_argument("--description")
    p.set_defaults(f=cmd_clone_voice)
    p = sub.add_parser("learned", help="отметить залетевшие как разобранные")
    p.add_argument("ids", nargs="+")
    p.set_defaults(f=cmd_learned)
    a = ap.parse_args(argv)
    a.f(a)


if __name__ == "__main__":
    sys.exit(main())
