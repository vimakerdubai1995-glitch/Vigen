"""Расшифровка речи с таймингом по словам.

Провайдеры (config.yaml → transcribe.provider):
  elevenlabs      — Scribe API, ключ ELEVENLABS_API_KEY (тот же, что для голоса)
  openai          — Whisper API, ключ OPENAI_API_KEY
  faster-whisper  — локально, pip install faster-whisper (модель скачается с huggingface)
  none            — без расшифровки (Claude прочитает вшитые субтитры по кадрам)
"""
from __future__ import annotations

import tempfile
from pathlib import Path

import requests

from .common import config, eleven_key, info, run, secret


def _extract_audio(video: Path, dst: Path) -> Path:
    run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", "-b:a", "64k", str(dst)])
    return dst


def transcribe(video: Path) -> dict | None:
    cfg = config().get("transcribe", {})
    provider = cfg.get("provider", "elevenlabs")
    language = cfg.get("language")  # None = автоопределение

    if provider == "none":
        return None
    if provider in ("elevenlabs", "openai") and not (
        eleven_key() if provider == "elevenlabs" else secret("OPENAI_API_KEY")
    ):
        info(f"Нет ключа для {provider} — расшифровку пропускаю")
        return None

    with tempfile.TemporaryDirectory() as tmp:
        audio = _extract_audio(video, Path(tmp) / "a.mp3")
        if provider == "elevenlabs":
            data = {"model_id": cfg.get("model", "scribe_v1"), "timestamps_granularity": "word"}
            if language:
                data["language_code"] = language
            with open(audio, "rb") as f:
                r = requests.post("https://api.elevenlabs.io/v1/speech-to-text",
                                  headers={"xi-api-key": eleven_key(required=True)},
                                  data=data, files={"file": ("a.mp3", f, "audio/mpeg")}, timeout=300)
            r.raise_for_status()
            j = r.json()
            words = [{"text": w["text"], "start": w["start"], "end": w["end"]}
                     for w in j.get("words", []) if w.get("type", "word") == "word"]
            return {"provider": provider, "language": j.get("language_code"), "text": j.get("text", ""), "words": words}

        if provider == "openai":
            data = {"model": "whisper-1", "response_format": "verbose_json", "timestamp_granularities[]": "word"}
            if language:
                data["language"] = language
            with open(audio, "rb") as f:
                r = requests.post("https://api.openai.com/v1/audio/transcriptions",
                                  headers={"Authorization": f"Bearer {secret('OPENAI_API_KEY')}"},
                                  data=data, files={"file": ("a.mp3", f, "audio/mpeg")}, timeout=300)
            r.raise_for_status()
            j = r.json()
            words = [{"text": w["word"], "start": w["start"], "end": w["end"]} for w in j.get("words", [])]
            return {"provider": provider, "language": j.get("language"), "text": j.get("text", ""), "words": words}

        if provider == "faster-whisper":
            try:
                from faster_whisper import WhisperModel
            except ImportError:
                info("faster-whisper не установлен (pip install faster-whisper) — пропускаю")
                return None
            model = WhisperModel(cfg.get("model", "small"), device="auto", compute_type="int8")
            segments, meta = model.transcribe(str(audio), language=language, word_timestamps=True)
            words, text = [], []
            for seg in segments:
                text.append(seg.text)
                words += [{"text": w.word.strip(), "start": w.start, "end": w.end} for w in (seg.words or [])]
            return {"provider": provider, "language": meta.language, "text": "".join(text).strip(), "words": words}

    info(f"Неизвестный провайдер расшифровки: {provider}")
    return None
