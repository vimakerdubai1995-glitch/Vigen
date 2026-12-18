# Ночная смена: контент-система для Instagram

Та же схема, что в ролике «Мой Claude просыпается каждую ночь и работает в моём Instagram»,
только для ниши **джет-каров в Дубае** и для **англоязычной аудитории** (ролики на английском). Claude каждую ночь:

| # | Шаг | Чем сделано |
|---|---|---|
| 1 | Смотрит рилсы в нише | `pipeline/research.py`: Apify или ручной список `research/manual.csv` |
| 2 | Оставляет залетевшие: в N раз больше медианы автора | `python3 -m pipeline select` (порог в `config.yaml`) |
| 3 | Скачивает, расшифровывает, режет на кадры | `pipeline/breakdown.py`: склейки, хук, плитка кадров, текст с таймингом |
| 4 | Разбирает хук, структуру, каждый кадр | Claude по шаблону `knowledge/breakdowns/_template.md` |
| 5 | Пишет новый сценарий «моими словами» | Claude по `knowledge/rules.md`, `brand/voice.md`, `brand/facts.md` |
| 6 | Озвучивает копией голоса | `pipeline/voice.py`: клон вашего голоса в ElevenLabs или бесплатный нейроголос Kokoro |
| 7 | Анимирует сцены и ставит субтитры по словам | `video/`: шаблон на Remotion, 9 видов сцен |
| 8 | Сам публикует в Instagram | `pipeline/instagram.py`: официальный Instagram API |
| 9 | Разбирает свои залетевшие и пишет себе правила | `python3 -m pipeline insights` → `/learn` → `knowledge/rules.md` |

Первый ролик, сделанный системой: `examples/demo-jetcar.mp4` (бесплатный голос Kokoro; с клоном вашего голоса будет ещё живее).
Язык роликов меняется в `config.yaml → niche.language` (`en` / `ru`).

## Быстрый старт (на своём компьютере)

```bash
git clone <этот репозиторий> && cd Vigen
pip install -r requirements.txt yt-dlp
cd video && npm install && cd ..
python3 -m pipeline get-voice-model   # бесплатный голос Kokoro, ~350 МБ
cp .env.example .env            # впишите ключи (ниже — где их взять)
python3 -m pipeline doctor      # что готово, чего не хватает
```

Нужны: Python 3.10+, Node 18+, ffmpeg.

## Голос
| Вариант | Как звучит | Что нужно |
|---|---|---|
| **Клон вашего голоса** (ElevenLabs) | ваш голос, живая интонация | платный тариф ElevenLabs, 1–3 минуты записи: `brand/voice-recording.md` → `python3 -m pipeline clone-voice запись.m4a` → `voice.provider: elevenlabs` |
| **Kokoro** (по умолчанию) | естественный нейроголос, бесплатно, без интернета | `get-voice-model`; голос меняется в `config.yaml → voice.kokoro.voice` |
| RHVoice / espeak | роботизированный, только для черновиков | `sudo apt install rhvoice rhvoice-english` |

Если ключа ElevenLabs нет, система сама переключится на Kokoro. Клонировать можно только свой голос (или голос человека, который дал на это согласие).

Дальше всё делается через Claude Code в этой папке:

- `/night-shift` — вся ночь целиком;
- `/write-scripts как собирают джет-кар` — ролики на тему прямо сейчас;
- `/breakdown <ссылка на рилс>` — разобрать понравившийся ролик в базу;
- `/publish` — выложить следующий из очереди (`output/ready/`);
- `/learn` — разобрать свои хиты и обновить правила.

Без Claude, вручную: `python3 -m pipeline --help`.

## Что нужно подключить

| Ключ в `.env` | Где взять | Зачем |
|---|---|---|
| `APIFY_TOKEN` | apify.com → Settings → API | автосбор рилсов. **Парсинг Instagram нарушает правила Meta**, держите объёмы умеренными. Без ключа впишите ссылки и цифры в `research/manual.csv` |
| `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID` | elevenlabs.io → API Keys. ID голоса команда `clone-voice` впишет сама (или: Voices → Instant Voice Clone → ID) | ваш голос в роликах и расшифровка чужих |
| `IG_USER_ID`, `IG_ACCESS_TOKEN` | developers.facebook.com → приложение → Instagram API; профессиональный аккаунт Instagram с правами `instagram_content_publish` и `instagram_manage_insights` | публикация и статистика. Токен живёт ~60 дней, его нужно продлевать |

## Каждую ночь автоматически

**Вариант 1: свой компьютер** (проще всего: ролики остаются у вас, «выкладывай» — вручную).
Добавьте в расписание (`crontab -e` на Mac/Linux), например в 3:30:

```
30 3 * * * cd ~/Vigen && claude -p "/night-shift" --allowedTools "Bash(python3 -m pipeline:*)" "Bash(ffmpeg:*)" "Read" "Write" "Edit" >> reports/cron.log 2>&1
```

**Вариант 2: облако Claude Code.** Ночная сессия по расписанию. Нужны: окружение с доступом к
`api.apify.com`, `api.elevenlabs.io`, `graph.facebook.com`, `rupload.facebook.com` и CDN Instagram, ключи в секретах окружения
и `instagram.mode: auto` (ролики из облачной сессии никто не увидит до публикации). Попросите Claude настроить, когда ключи будут готовы.

## Режимы публикации

`config.yaml → instagram.mode`:
- `approve` (по умолчанию): ролики ждут в `output/ready/`, вы смотрите и говорите «выкладывай»;
- `auto`: система публикует сама, по одному в каждое время из `post_times`.

## Свои кадры

Живые кадры джет-кара продают лучше рисованных. Кладите видео и фото в `footage/` с понятными именами,
и Claude будет ставить их сценами `clip`/`image`. Снимайте пачкой: один съёмочный день → материал на неделю роликов.

## Важно

- Цифры о продукте берутся только из `brand/facts.md`. Заполните его фактами от завода: сейчас там много «уточнить».
- Марки Ferrari и Rolls-Royce не называются и не показываются (юридический риск).
- Чужие ролики только разбираются: структура и приёмы. Их текст, кадры и музыка не копируются.
- Remotion бесплатен для частных лиц и компаний до 3 человек; для компаний больше нужна лицензия (remotion.dev/license).
- Музыку добавляйте только ту, на которую есть права (`render.music`). Трендовые звуки Instagram через API добавить нельзя.

## Устройство

```
config.yaml            настройки ниши, порогов, голоса, бренда, публикации
brand/                 facts.md (факты), voice.md (как звучим)
knowledge/             rules.md (правила), breakdowns/ (база разборов)
content/               topics.md (темы), scripts/ (сценарии JSON, FORMAT.md — формат)
pipeline/              шаги на Python: research, breakdown, transcribe, voice, render, instagram
video/                 шаблон роликов на Remotion (src/scenes — виды сцен)
data/                  база: reels/hits/posts/performance (*.jsonl в git, тяжёлое — нет)
output/ready|published готовые ролики
reports/               отчёты ночных смен
```
