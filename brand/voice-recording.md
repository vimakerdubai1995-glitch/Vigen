# Как записать голос для клона

Цель: 2–3 минуты чистой речи. По ним ElevenLabs сделает копию вашего голоса, и дальше все ролики
будут озвучиваться им автоматически, каждую ночь.

## Запись
- **Телефон и диктофон** («Диктофон» на iPhone, «Запись голоса» на Android). Профессиональный микрофон не нужен.
- **Тихая комната. Кондиционер выключить**: его гул попадёт в клон. Хорошо подходит машина с заглушённым
  мотором или гардеробная с одеждой, потому что там нет эха.
- Телефон держите в 15–20 см ото рта, чуть сбоку, чтобы не было «п-п» от дыхания.
- **Читайте с той энергией, с какой хотите звучать в роликах**: бодро, с улыбкой, как другу. Клон копирует
  и тембр, и манеру. Если читать вяло, ролики тоже будут вялыми.
- Если сбились, сделайте паузу и перечитайте фразу. Обрезать запись не нужно.
- Без музыки, без шумоподавления и без «улучшайзеров» в приложении.
- **Читайте по-английски**: ролики английские, и так клон будет говорить по-английски вашим голосом и с вашим
  произношением. Акцент — это нормально, это ваш голос.

Готовый файл (m4a, mp3, wav или видео с телефона) пришлите в чат или положите в `footage/voice/`.
Дальше команда:
```bash
python3 -m pipeline clone-voice footage/voice/запись.m4a --name "My voice"
```
Она сама впишет ID голоса в `.env`. После этого в `config.yaml` нужно поставить `voice.provider: elevenlabs`.

Клонировать можно только свой голос или голос человека, который письменно согласился.

## Текст для чтения (~2,5 минуты)

> Hey, it's me. Welcome to Dubai — and welcome to the water.
>
> So, what is a jet car? Picture a supercar. Low, wide, loud. Now put it on the sea. No wheels, no road,
> no traffic. Just you, the steering wheel, and open water all the way to the horizon.
>
> People ask me the same three questions every single day. How fast does it go? How much does it cost?
> And — can I actually drive it myself? Let's go one by one.
>
> First, speed. Out here on a calm morning it feels like flying. The wind hits your face, the spray goes up
> behind you, and every boat on the way turns around to look. Every. Single. One.
>
> Second, price. Honestly? Less than most people think. Less than a lot of cars on Sheikh Zayed Road.
> I'll tell you the exact numbers in the comments, because it depends on the configuration.
>
> Third — yes, you can drive it. It's two seats, a real steering wheel, pedals, a dashboard. If you can
> drive a car, you'll figure this out in about five minutes.
>
> Now, where do you take it? Jumeirah. Palm Jumeirah. The Marina at sunset. Bluewaters at night, with
> the lights on the water. Wait for that golden hour — trust me, the footage is unreal.
>
> Who buys these? Villa owners with their own dock. Rental companies — tourists line up for this.
> Yacht clubs. And people who are just… bored of jet skis. I get it. I was one of them.
>
> Here's the thing nobody tells you. It's not about speed. It's about the moment you pull up to the
> beach and everybody stops talking. That moment? That's what you're paying for.
>
> Okay, quick recap. Fast. Easy to drive. Turns every head in the city. Red, yellow, black, white —
> you pick the color, you pick the details.
>
> Want the full price list? Comment the word PRICE, and I'll send you every configuration. See you on the water.

## Сколько это стоит
5 роликов в день — это примерно 2 000–2 500 символов озвучки в день, 60–75 тысяч в месяц.
Посмотрите, сколько символов в месяц даёт ваш тариф ElevenLabs (elevenlabs.io/pricing), и сравните.
Если тарифа не хватает, часть роликов можно озвучивать бесплатным голосом Kokoro: для этого в сценарии
укажите `"voice_provider": "kokoro"`.
