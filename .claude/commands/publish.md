---
description: Опубликовать следующий ролик из очереди (или указанный)
argument-hint: "[путь к mp4 в output/ready]"
---

1. `python3 -m pipeline status` — покажи, что в очереди.
2. `python3 -m pipeline publish $ARGUMENTS --dry-run` — покажи файл и подпись.
3. Публикуй (`python3 -m pipeline publish $ARGUMENTS`), только если пользователь в этом разговоре сказал «выкладывай»
   (или похожее) либо в `config.yaml` стоит `instagram.mode: auto`. Иначе спроси одной строкой.
4. Ответь ссылкой на опубликованный ролик.
