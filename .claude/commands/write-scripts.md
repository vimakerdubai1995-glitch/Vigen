---
description: Написать и смонтировать ролики на тему (или на темы из content/topics.md)
argument-hint: "[тема] [сколько роликов]"
---

Задача: $ARGUMENTS (если тема не указана — возьми из `content/topics.md` или предложи сам).

1. Прочитай `knowledge/rules.md`, `brand/voice.md`, `brand/facts.md`, `content/scripts/FORMAT.md` и лучшие разборы
   из `knowledge/breakdowns/`.
2. Посмотри, что есть в `footage/` (и `footage/catalog.md`, если есть): живые кадры лучше рисованных сцен.
3. Напиши сценарии в `content/scripts/<YYYY-MM-DD>-<nn>-<slug>.json`. Для каждого укажи `based_on` и `format`.
4. Для каждого: `python3 -m pipeline render <файл> --preview <кадры>` → посмотри → поправь → `python3 -m pipeline render <файл>`.
5. Ответь списком: тема, хук (первая фраза), длительность, путь к MP4. Ничего не публикуй.
