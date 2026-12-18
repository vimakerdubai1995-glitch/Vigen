---
description: Разобрать один ролик (файл или ссылку) в базу разборов
argument-hint: "<путь к mp4 или ссылка на рилс> [просмотры] [медиана автора]"
---

Разбери ролик: $ARGUMENTS

1. Если это ссылка — `python3 -m pipeline download <ссылка>`; затем `python3 -m pipeline breakdown <файл>`.
2. Открой `data/breakdowns/<id>/`: `meta.json`, `transcript.txt` (если есть), `hook.jpg`, `sheet.jpg`, 3–5 кадров из `frames/`.
   Если расшифровки нет, восстанови текст по вшитым субтитрам. Если субтитров мало, сделай плитку нижней трети кадра:
   `ffmpeg -i <видео> -vf "fps=4,crop=iw:ih*0.12:0:ih*0.66,scale=300:-1,tile=4x40" -frames:v 2 data/breakdowns/<id>/captions_%d.jpg`
3. Заполни `knowledge/breakdowns/<id>.md` по `knowledge/breakdowns/_template.md`. Таблица битов — по реальным таймкодам.
4. В конце предложи пользователю 1–2 кандидата в `knowledge/rules.md`, но сам их не добавляй: правила растут только из `/learn`
   или по прямой просьбе.
