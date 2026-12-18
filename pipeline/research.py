"""Шаги 1–3: собрать рилсы в нише, отобрать залетевшие, скачать.

Источники:
  • Apify (сторонний парсер Instagram) — нужен APIFY_TOKEN. Внимание: парсинг
    Instagram нарушает правила Meta; используйте на свой риск и умеренно.
  • research/manual.csv — ручной список (url, author, views, likes, comments, caption).
"""
from __future__ import annotations

import csv
import shutil
import subprocess
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

from .common import (DATA, HITS_DB, REELS_DB, ROOT, VIDEOS, config, die, info, median, read_jsonl,
                     secret, write_jsonl)

APIFY = "https://api.apify.com/v2/acts/{actor}/run-sync-get-dataset-items"


def _num(*vals) -> int:
    for v in vals:
        if isinstance(v, (int, float)) and v >= 0:
            return int(v)
        if isinstance(v, str) and v.strip().isdigit():
            return int(v)
    return 0


def normalize(item: dict, source: str) -> dict | None:
    code = item.get("shortCode") or item.get("code") or item.get("shortcode")
    url = item.get("url") or (f"https://www.instagram.com/reel/{code}/" if code else None)
    if not url:
        return None
    owner = item.get("owner") if isinstance(item.get("owner"), dict) else {}
    return {
        "id": code or url.rstrip("/").rsplit("/", 1)[-1],
        "url": url,
        "author": item.get("ownerUsername") or owner.get("username") or item.get("author") or "",
        "views": _num(item.get("videoPlayCount"), item.get("videoViewCount"), item.get("playCount"),
                      item.get("viewsCount"), item.get("views")),
        "likes": _num(item.get("likesCount"), item.get("likes")),
        "comments": _num(item.get("commentsCount"), item.get("comments")),
        "caption": (item.get("caption") or "")[:2000],
        "timestamp": item.get("timestamp") or item.get("takenAt") or "",
        "duration": item.get("videoDuration") or item.get("duration") or None,
        "video_url": item.get("videoUrl") or item.get("video_url") or "",
        "source": source,
        "collected_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def _apify(actor: str, payload: dict, token: str) -> list[dict]:
    r = requests.post(APIFY.format(actor=actor.replace("/", "~")), json=payload,
                      headers={"Authorization": f"Bearer {token}"}, timeout=600)
    if r.status_code >= 400:
        die(f"Apify {actor}: HTTP {r.status_code} {r.text[:300]}")
    return r.json()


def collect() -> int:
    cfg = config().get("research", {})
    found: list[dict] = []

    apify_cfg = cfg.get("apify", {})
    token = secret("APIFY_TOKEN")
    if token and (cfg.get("accounts") or cfg.get("hashtags")):
        if cfg.get("accounts"):
            info(f"Apify: аккаунты ({len(cfg['accounts'])})…")
            items = _apify(apify_cfg.get("reel_actor", "apify/instagram-reel-scraper"),
                           {"username": cfg["accounts"], "resultsLimit": cfg.get("per_account", 30)}, token)
            found += [n for n in (normalize(i, "apify:accounts") for i in items) if n]
        if cfg.get("hashtags"):
            info(f"Apify: хэштеги ({len(cfg['hashtags'])})…")
            items = _apify(apify_cfg.get("hashtag_actor", "apify/instagram-hashtag-scraper"),
                           {"hashtags": cfg["hashtags"], "resultsLimit": cfg.get("per_hashtag", 60),
                            "resultsType": "reels"}, token)
            found += [n for n in (normalize(i, "apify:hashtags") for i in items) if n]
    elif not token:
        info("APIFY_TOKEN не задан — пропускаю автосбор, беру только research/manual.csv")

    manual = ROOT / "research" / "manual.csv"
    if manual.exists():
        with open(manual, encoding="utf-8") as f:
            rows = [n for n in (normalize(r, "manual") for r in csv.DictReader(f)) if n]
        info(f"Ручной список: {len(rows)}")
        found += rows

    db = {r["id"]: r for r in read_jsonl(REELS_DB)}
    new = 0
    for r in found:
        if r["id"] not in db:
            new += 1
            db[r["id"]] = r
        else:  # обновляем цифры, сохраняем статус обработки
            db[r["id"]].update({k: v for k, v in r.items() if v not in ("", 0, None)})
    write_jsonl(REELS_DB, db.values())
    info(f"В базе {len(db)} роликов (+{new} новых) → {REELS_DB.relative_to(ROOT)}")
    return new


def _too_old(ts: str, days: int) -> bool:
    if not ts or not days:
        return False
    try:
        t = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
    except ValueError:
        return False
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return t < datetime.now(timezone.utc) - timedelta(days=days)


def select(limit: int | None = None) -> list[dict]:
    """Оставляет ролики, набравшие в N раз больше медианы своего автора."""
    cfg = config().get("research", {})
    ratio_min = float(cfg.get("outlier_ratio", 3))
    min_views = int(cfg.get("min_views", 10000))
    min_posts = int(cfg.get("min_author_posts", 5))
    max_age = int(cfg.get("max_age_days", 180))
    limit = limit or int(cfg.get("per_night", 5))

    reels = read_jsonl(REELS_DB)
    done = {h["id"] for h in read_jsonl(HITS_DB)}
    by_author: dict[str, list[int]] = {}
    for r in reels:
        if r.get("views"):
            by_author.setdefault(r.get("author", ""), []).append(r["views"])

    picked = []
    for r in reels:
        views = r.get("views") or 0
        hist = by_author.get(r.get("author", ""), [])
        if r["id"] in done or views < min_views or len(hist) < min_posts or _too_old(r.get("timestamp", ""), max_age):
            continue
        base = median(hist)
        ratio = views / base if base else 0
        if ratio >= ratio_min:
            picked.append({**r, "author_median": int(base), "ratio": round(ratio, 1)})
    picked.sort(key=lambda x: x["ratio"], reverse=True)
    picked = picked[:limit]

    if picked:
        rows = read_jsonl(HITS_DB) + [{**p, "status": "selected"} for p in picked]
        write_jsonl(HITS_DB, rows)
    info(f"Отобрано {len(picked)} (порог ×{ratio_min:g}, от {min_views} просмотров):")
    for p in picked:
        print(f"   ×{p['ratio']:<6} {p['views']:>10,}  @{p['author']:<22} {p['url']}".replace(",", " "))
    return picked


def download_one(url: str, dest: Path, video_url: str = "") -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        return dest
    if video_url:
        with requests.get(video_url, stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(dest, "wb") as f:
                for chunk in r.iter_content(1 << 16):
                    f.write(chunk)
        return dest
    ytdlp = shutil.which("yt-dlp")
    if not ytdlp:
        die("Нужен yt-dlp (pip install yt-dlp) или прямая ссылка на видео (video_url).")
    cmd = [ytdlp, "-q", "-f", "mp4/best", "-o", str(dest), url]
    cookies = config().get("research", {}).get("cookies_file")
    if cookies:
        cmd[1:1] = ["--cookies", str(ROOT / cookies)]
    subprocess.run(cmd, check=True)
    return dest


def download_selected() -> list[Path]:
    rows = read_jsonl(HITS_DB)
    paths = []
    for r in rows:
        if r.get("status") != "selected":
            continue
        dest = VIDEOS / f"{r['id']}.mp4"
        try:
            download_one(r["url"], dest, r.get("video_url", ""))
            r["status"] = "downloaded"
            r["file"] = str(dest.relative_to(ROOT))
            paths.append(dest)
            info(f"Скачан {r['id']}")
        except Exception as e:  # ссылки Instagram протухают — пропускаем, не роняем ночь
            r["status"] = "download_failed"
            r["error"] = str(e)[:300]
            info(f"Не скачался {r['id']}: {e}")
        time.sleep(1)
    write_jsonl(HITS_DB, rows)
    return paths


def mark(hit_id: str, status: str) -> None:
    rows = read_jsonl(HITS_DB)
    for r in rows:
        if r["id"] == hit_id:
            r["status"] = status
    write_jsonl(HITS_DB, rows)


DATA.mkdir(exist_ok=True)
