#!/usr/bin/env python3
"""Проверка LUT-ов и превью: тестовая сцена + цветовая шкала, снятые «в Apple Log», через каждый LUT."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import build_luts as B

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def read_cube(path):
    with open(path) as f:
        lines = [l.split() for l in f if l.strip() and l[0] in "0123456789.-"]
    a = np.array(lines, float)
    n = round(len(a) ** (1 / 3))
    return a.reshape(n, n, n, 3)  # [b][g][r]


def apply_cube(img, lut):
    n = lut.shape[0]
    x = np.clip(img, 0, 1) * (n - 1)
    i0 = np.minimum(np.floor(x).astype(int), n - 2)
    f = x - i0
    r0, g0, b0 = i0[..., 0], i0[..., 1], i0[..., 2]
    fr, fg, fb = f[..., :1], f[..., 1:2], f[..., 2:]
    out = 0
    for db in (0, 1):
        for dg in (0, 1):
            for dr in (0, 1):
                w = (fr if dr else 1 - fr) * (fg if dg else 1 - fg) * (fb if db else 1 - fb)
                out = out + w * lut[b0 + db, g0 + dg, r0 + dr]
    return out


def srgb_to_lin(v):
    v = np.asarray(v, float) / 255
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


CHECKER = [(115, 82, 68), (194, 150, 130), (98, 122, 157), (87, 108, 67), (133, 128, 177), (103, 189, 170),
           (214, 126, 44), (80, 91, 166), (193, 90, 99), (94, 60, 108), (157, 188, 64), (224, 163, 46),
           (56, 61, 150), (70, 148, 73), (175, 54, 60), (231, 199, 31), (187, 86, 149), (8, 133, 161),
           (243, 243, 242), (200, 200, 200), (160, 160, 160), (122, 122, 121), (85, 85, 85), (52, 52, 52)]


def scene(w=480, h=270):
    """Стилизованная сцена в линейном свете Rec.709: небо, солнце, море, песок, красный джет, кожа."""
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    u, v = xx / w, yy / h
    img = np.zeros((h, w, 3))
    hz = 0.52
    t = np.clip(v / hz, 0, 1)[..., None]
    sky = (1 - t) * np.array([0.22, 0.42, 1.05]) + t * np.array([1.05, 1.15, 1.35])
    sun_c = (0.78, 0.40)
    d = np.hypot((u - sun_c[0]) * w / h, v - sun_c[1])
    glow = np.exp(-d / 0.07)[..., None] * np.array([6.0, 4.6, 2.8]) + np.exp(-d / 0.25)[..., None] * np.array([0.9, 0.6, 0.3])
    sky = sky + glow
    sky[d < 0.045] = [40.0, 36.0, 28.0]
    sea_t = np.clip((v - hz) / (0.82 - hz), 0, 1)[..., None]
    sea = (1 - sea_t) * np.array([0.03, 0.14, 0.24]) + sea_t * np.array([0.05, 0.32, 0.34])
    streak = np.exp(-np.abs(u - sun_c[0]) * w / h / 0.03) * np.exp(-(v - hz) / 0.18)
    sea = sea + (streak * (0.6 + 0.4 * np.sin(yy * 1.7) ** 2))[..., None] * np.array([3.0, 2.4, 1.5])
    sand = np.array([0.52, 0.40, 0.26]) * (0.9 + 0.2 * v[..., None])
    img = np.where((v < hz)[..., None], sky, np.where((v < 0.82)[..., None], sea, sand))
    # джет (красный корпус + блик + стекло)
    body = (((u - 0.33) / 0.20) ** 2 + ((v - 0.66) / 0.06) ** 2) < 1
    img[body] = [0.50, 0.025, 0.025]
    shine = body & (np.abs(v - 0.635) < 0.008) & (np.abs(u - 0.33) < 0.15)
    img[shine] = [3.2, 2.9, 2.7]
    glass = (((u - 0.36) / 0.07) ** 2 + ((v - 0.605) / 0.03) ** 2) < 1
    img[glass] = [0.012, 0.015, 0.02]
    # человек: лицо (кожа с объёмом) и белая футболка
    face_d = np.hypot((u - 0.10) * w / h, v - 0.56)
    face = face_d < 0.07
    shade = np.clip(1.15 - 3.0 * ((u - 0.085) * w / h + (v - 0.54)), 0.45, 1.25)
    img[face] = (np.array([0.40, 0.23, 0.15]) * shade[..., None])[face]
    shirt = (np.abs((u - 0.10) * w / h) < 0.11) & (v > 0.64) & (v < 0.95)
    img[shirt] = [0.80, 0.80, 0.78]
    return img


def chart(w=480, h=150):
    img = np.zeros((h, w, 3))
    cw, ch = w // 6, (h - 30) // 4
    for i, c in enumerate(CHECKER):
        r, k = divmod(i, 6)
        img[r * ch:(r + 1) * ch, k * cw:(k + 1) * cw] = srgb_to_lin(c)
    # шкала стопов: −6 … +6 от серого 18%
    stops = np.linspace(-6, 6, w)
    img[h - 30:] = (0.18 * 2.0 ** stops)[None, :, None]
    return img


def to_applelog(lin709):
    return B.linear_to_applelog(B.mat(lin709, B.BT709_TO_2020))


def main():
    sc, chk = scene(), chart()
    tile_lin = np.concatenate([sc, chk], 0)
    log = to_applelog(tile_lin)
    tiles = [("Apple Log (как снято)", log)]
    names = {"01_Natural": "01 Natural", "02_Dubai_Teal_Orange": "02 Dubai Teal & Orange",
             "03_Golden_Hour": "03 Golden Hour", "04_Luxury_Film": "04 Luxury Film",
             "05_Supercar_Punch": "05 Supercar Punch", "06_Night_Neon": "06 Night Neon",
             "07_Bright_Airy": "07 Bright Airy"}
    nat = read_cube(os.path.join(HERE, "AppleLog", "AppleLog_01_Natural.cube"))
    nat_img = apply_cube(log, nat)
    worst = 0
    for name, _d, _lk in B.LOOKS:
        full = read_cube(os.path.join(HERE, "AppleLog", f"AppleLog_{name}.cube"))
        out = apply_cube(log, full)
        tiles.append((names[name], out))
        if name != "01_Natural":  # проверка: Natural + Rec709-лук ≈ полный LUT
            look = read_cube(os.path.join(HERE, "Rec709", f"Rec709_{name[3:]}.cube"))
            diff = np.abs(apply_cube(nat_img, look) - out)
            worst = max(worst, diff.max())
            print(f"{name:24s} стек vs полный: средн. {diff.mean() * 255:.2f}, макс. {diff.max() * 255:.1f} (из 255)")

    # серый 18% и белый после Natural
    for st in (-4, -2, 0, 2, 4, 6):
        p = to_applelog(np.full((1, 1, 3), 0.18 * 2.0**st))
        print(f"стоп {st:+d}: Log-код {p[0, 0, 0]:.3f} → Natural {apply_cube(p, nat)[0, 0, 0]:.3f}")

    th, tw = tiles[0][1].shape[:2]
    cols, rows, lab = 4, 2, 34
    W, H = cols * tw + (cols + 1) * 12, rows * (th + lab) + (rows + 1) * 12 + 50
    canvas = Image.new("RGB", (W, H), (14, 14, 16))
    dr = ImageDraw.Draw(canvas)
    dr.text((12, 12), "LUT-пак для Apple Log · iPhone 16 Pro Max", font=ImageFont.truetype(FONT, 26), fill=(233, 184, 114))
    f = ImageFont.truetype(FONT_R, 20)
    for i, (title, img) in enumerate(tiles):
        r, c = divmod(i, cols)
        x, y = 12 + c * (tw + 12), 62 + r * (th + lab + 12)
        dr.text((x, y), title, font=f, fill=(235, 235, 235))
        canvas.paste(Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)), (x, y + lab))
    canvas.save(os.path.join(HERE, "preview.png"))
    print("превью: preview.png", canvas.size)


if __name__ == "__main__":
    main()
