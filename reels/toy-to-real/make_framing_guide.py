"""Шаблон кадра для съёмки игрушки (вариант А): кадр исходника сразу после
брызг (13,16 с) + разметка, где должна стоять модель, чтобы стык был незаметным.
Использование: python3 make_framing_guide.py КАДР_720x1280.png ВЫХОД.png"""
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

src, out = sys.argv[1], sys.argv[2]
W, H = 1080, 1920
img = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
img = ImageEnhance.Brightness(img).enhance(0.55)
d = ImageDraw.Draw(img, "RGBA")
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
f_t, f_m, f_s = ImageFont.truetype(B, 50), ImageFont.truetype(B, 36), ImageFont.truetype(R, 32)

def dashed(xy0, xy1, color, w=5, dash=26, gap=16):
    (x0, y0), (x1, y1) = xy0, xy1
    L = max(abs(x1 - x0), abs(y1 - y0))
    t = 0
    while t < L:
        a, b = t / L, min(t + dash, L) / L
        d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=color, width=w)
        t += dash + gap

YEL, CYAN, WHITE = (255, 214, 0, 255), (0, 220, 255, 255), (255, 255, 255, 255)
# горизонт (линия воды за машиной)
dashed((0, 893), (W, 893), CYAN, w=4)
d.text((24, 840), "ГОРИЗОНТ ≈ 46% высоты", font=f_m, fill=CYAN)
# рамка машины
x0, y0, x1, y1 = 225, 878, 848, 1068
for a, b in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
    dashed(a, b, YEL)
d.text((x0, y1 + 14), "МАШИНКА: ~58% ширины кадра", font=f_m, fill=YEL)
# стрелка «нос влево»
ay = y0 - 120
d.line([(x0 + 240, ay), (x0 + 20, ay)], fill=YEL, width=8)
d.polygon([(x0 - 10, ay), (x0 + 30, ay - 22), (x0 + 30, ay + 22)], fill=YEL)
d.text((x0 + 260, ay - 22), "НОС ВЛЕВО, едет влево", font=f_m, fill=YEL)
# крест центра
cx, cy = W // 2, H // 2
d.line([(cx - 30, cy), (cx + 30, cy)], fill=WHITE, width=3)
d.line([(cx, cy - 30), (cx, cy + 30)], fill=WHITE, width=3)

# шапка
d.rectangle([0, 0, W, 470], fill=(0, 0, 0, 170))
d.text((40, 36), "ШАБЛОН: ИГРУШКА → JET CAR", font=f_t, fill=WHITE)
lines = [
    "Вертикаль 9:16, 25 или 50 к/с, золотой час",
    "Камера на уровне машинки, чуть выше крыши",
    "Солнце сзади-слева, как в нашем кадре",
    "За машинкой — вода и скайлайн, в размытии",
    "Конец дубля: брызги воды справа в объектив",
    "→ склейка на пике брызг (12,6 с исходника)",
]
for i, t in enumerate(lines):
    d.text((40, 120 + i * 56), t, font=f_s, fill=WHITE)
# подвал
d.rectangle([0, H - 170, W, H], fill=(0, 0, 0, 170))
d.text((40, H - 140), "Совместите игрушку с жёлтой рамкой", font=f_m, fill=YEL)
d.text((40, H - 86), "Под ней — кадр настоящего jet car после брызг", font=f_s, fill=WHITE)
img.save(out)
print("Готово:", out)
