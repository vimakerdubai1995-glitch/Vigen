"""Шаги 8–9: публикация Reels через официальный Instagram API и сбор статистики.

Нужно (см. README → «Подключение Instagram»):
  IG_USER_ID       — id профессионального (бизнес/автор) аккаунта Instagram
  IG_ACCESS_TOKEN  — долгоживущий токен с правами instagram_content_publish, instagram_manage_insights
"""
from __future__ import annotations

import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from .common import (DATA, PERF_DB, POSTS_DB, PUBLISHED, READY, ROOT, append_jsonl, config, die, info, median,
                     read_json, read_jsonl, secret, write_json)


def _api() -> tuple[str, str, str, str]:
    ig = config().get("instagram", {})
    host = ig.get("graph_host", "graph.facebook.com")
    ver = ig.get("api_version", "v23.0")
    return f"https://{host}/{ver}", ver, secret("IG_USER_ID", required=True), secret("IG_ACCESS_TOKEN", required=True)


def _check(r: requests.Response, what: str) -> dict:
    try:
        j = r.json()
    except ValueError:
        j = {}
    if r.status_code >= 400 or "error" in j:
        die(f"Instagram {what}: HTTP {r.status_code} {str(j.get('error', r.text))[:400]}")
    return j


def next_ready() -> Path | None:
    vids = sorted(READY.glob("*.mp4"), key=lambda p: p.stat().st_mtime)
    return vids[0] if vids else None


def publish(video: Path | None = None, dry_run: bool = False) -> dict | None:
    video = Path(video) if video else next_ready()
    if not video or not video.exists():
        info("Очередь пуста — публиковать нечего")
        return None
    side = video.with_suffix(".json")
    meta = read_json(side) if side.exists() else {"id": video.stem, "caption": ""}
    caption = meta.get("caption", "")
    size = video.stat().st_size
    ig = config().get("instagram", {})

    if dry_run:
        info(f"[пробный режим] опубликовал бы {video.relative_to(ROOT)} ({size / 1e6:.1f} МБ)")
        print("   подпись:", caption[:300].replace("\n", " / "))
        return None

    base, ver, user_id, token = _api()
    auth = {"Authorization": f"Bearer {token}"}

    # 1) контейнер для загрузки по частям (видео не нужно выкладывать на свой хостинг)
    params = {"media_type": "REELS", "upload_type": "resumable", "caption": caption,
              "share_to_feed": str(ig.get("share_to_feed", True)).lower()}
    if ig.get("thumb_offset_ms") is not None:
        params["thumb_offset"] = int(ig["thumb_offset_ms"])
    c = _check(requests.post(f"{base}/{user_id}/media", data=params, headers=auth, timeout=60), "создание контейнера")
    cid = c["id"]
    upload_uri = c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{ver}/{cid}"
    info(f"Контейнер {cid}, загружаю видео…")

    # 2) загрузка файла
    with open(video, "rb") as f:
        r = requests.post(upload_uri, data=f, timeout=600,
                          headers={"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(size)})
    _check(r, "загрузка видео")

    # 3) ждём обработку
    for _ in range(60):
        s = _check(requests.get(f"{base}/{cid}", params={"fields": "status_code,status"}, headers=auth, timeout=30),
                   "статус")
        if s.get("status_code") == "FINISHED":
            break
        if s.get("status_code") in ("ERROR", "EXPIRED"):
            die(f"Instagram не принял видео: {s}")
        time.sleep(5)
    else:
        die("Instagram слишком долго обрабатывает видео — попробуйте позже (контейнер живёт 24 ч)")

    # 4) публикация
    p = _check(requests.post(f"{base}/{user_id}/media_publish", data={"creation_id": cid}, headers=auth, timeout=60),
               "публикация")
    media_id = p["id"]
    m = _check(requests.get(f"{base}/{media_id}", params={"fields": "permalink,timestamp"}, headers=auth, timeout=30),
               "ссылка")
    post = {"id": meta.get("id", video.stem), "media_id": media_id, "permalink": m.get("permalink"),
            "published_at": m.get("timestamp") or datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "caption": caption, "topic": meta.get("topic", ""), "format": meta.get("format", ""),
            "based_on": meta.get("based_on", []), "script": meta.get("script", "")}
    append_jsonl(POSTS_DB, post)

    PUBLISHED.mkdir(parents=True, exist_ok=True)
    shutil.move(str(video), PUBLISHED / video.name)
    if side.exists():
        shutil.move(str(side), PUBLISHED / side.name)
    info(f"Опубликовано: {post['permalink']}")
    return post


METRICS_FULL = "views,reach,likes,comments,shares,saved,total_interactions,ig_reels_avg_watch_time"
METRICS_MIN = "views,reach,likes,comments,shares,saved"


def insights() -> list[dict]:
    posts = read_jsonl(POSTS_DB)
    if not posts:
        info("Ещё нет опубликованных роликов")
        return []
    base, _, _, token = _api()
    auth = {"Authorization": f"Bearer {token}"}
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    latest = []
    for p in posts:
        metrics = {}
        for mset in (METRICS_FULL, METRICS_MIN):
            r = requests.get(f"{base}/{p['media_id']}/insights", params={"metric": mset}, headers=auth, timeout=30)
            if r.status_code < 400:
                for item in r.json().get("data", []):
                    vals = item.get("values") or [{}]
                    metrics[item["name"]] = item.get("total_value", {}).get("value", vals[0].get("value"))
                break
        row = {"id": p["id"], "media_id": p["media_id"], "fetched_at": now, "metrics": metrics}
        append_jsonl(PERF_DB, row)
        latest.append({**p, **metrics})

    views = [x.get("views") or 0 for x in latest]
    med = median([v for v in views if v]) or 1
    hit_ratio = float(config().get("learn", {}).get("hit_ratio", 2.0))
    learned = set(read_json(DATA / "learned.json")) if (DATA / "learned.json").exists() else set()
    queue = []
    print(f"\n  медиана просмотров: {int(med):,}".replace(",", " "))
    for x in sorted(latest, key=lambda r: r.get("views") or 0, reverse=True):
        ratio = (x.get("views") or 0) / med
        flag = "★" if ratio >= hit_ratio else " "
        print(f" {flag} ×{ratio:<5.1f} {x.get('views') or 0:>9,}  {x['id']:<28} {x.get('permalink', '')}".replace(",", " "))
        if ratio >= hit_ratio and x["id"] not in learned:
            queue.append({**x, "ratio": round(ratio, 2), "median_views": int(med)})
    write_json(DATA / "learn_queue.json", queue)
    info(f"Залетевших для разбора: {len(queue)} → data/learn_queue.json (команда /learn)")
    return latest


def mark_learned(ids: list[str]) -> None:
    path = DATA / "learned.json"
    learned = set(read_json(path)) if path.exists() else set()
    write_json(path, sorted(learned | set(ids)))
