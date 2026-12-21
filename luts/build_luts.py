#!/usr/bin/env python3
"""
Генератор LUT-ов (.cube) для видео в Apple Log (iPhone 15 Pro / 16 Pro / 16 Pro Max).

Что делает:
  1. Переводит Apple Log (кривая Apple Log + основные цвета BT.2020) в обычный Rec.709 —
     с мягким «киношным» скруглением светов, без резкого выгорания.
  2. Поверх этого накладывает творческие «луки» (Teal & Orange, Golden Hour и т.д.).

На выходе две папки:
  AppleLog/  — для видео, снятого в Apple Log (один LUT = перевод + цвет).
  Rec709/    — те же луки для обычного видео (не Log) или вторым слоем поверх 01_Natural.
               AppleLog/XX = Rec709/XX ∘ AppleLog/01_Natural, поэтому силу лука можно
               регулировать прозрачностью второго слоя.

Запуск:  python3 build_luts.py   (нужен только numpy)
"""
import os
import numpy as np

SIZE = 33  # 33×33×33 — понимают все программы, включая мобильные
HERE = os.path.dirname(os.path.abspath(__file__))

# ----------------------------------------------------------------------------- Apple Log
# Формула из Apple Log Profile White Paper (2023)
R0, RT = -0.05641088, 0.01
C_, BETA, GAMMA, DELTA = 47.28711236, 0.00964052, 0.08550479, 0.69336945
PT = C_ * (RT - R0) ** 2  # код, где квадратичный участок переходит в логарифм


def applelog_to_linear(p):
    p = np.asarray(p, dtype=np.float64)
    lin_log = 2.0 ** ((p - DELTA) / GAMMA) - BETA
    lin_sq = np.sqrt(np.maximum(p, 0.0) / C_) + R0
    return np.where(p >= PT, lin_log, np.where(p >= 0.0, lin_sq, R0))


def linear_to_applelog(r):
    r = np.asarray(r, dtype=np.float64)
    p_log = GAMMA * np.log2(np.maximum(r, RT) + BETA) + DELTA
    p_sq = C_ * (np.maximum(r, R0) - R0) ** 2
    return np.where(r >= RT, p_log, np.where(r >= R0, p_sq, 0.0))


# ----------------------------------------------------------------------------- цвет. пространства
def rgb_to_xyz_matrix(prim, white):
    xy = np.array(prim, dtype=np.float64)
    xyz = np.stack([xy[:, 0] / xy[:, 1], np.ones(3), (1 - xy[:, 0] - xy[:, 1]) / xy[:, 1]])
    wx, wy = white
    w = np.array([wx / wy, 1.0, (1 - wx - wy) / wy])
    s = np.linalg.solve(xyz, w)
    return xyz * s


D65 = (0.3127, 0.3290)
M709 = rgb_to_xyz_matrix([(0.640, 0.330), (0.300, 0.600), (0.150, 0.060)], D65)
M2020 = rgb_to_xyz_matrix([(0.708, 0.292), (0.170, 0.797), (0.131, 0.046)], D65)
BT2020_TO_709 = np.linalg.inv(M709) @ M2020
BT709_TO_2020 = np.linalg.inv(BT2020_TO_709)
LUMA = M709[1]  # коэффициенты яркости Rec.709


def mat(rgb, m):
    return rgb @ m.T


def gamut_compress(rgb, thr=0.80, lim=(1.50, 1.20, 1.20), power=1.2):
    """Мягкое сжатие цветов, которые не влезают в Rec.709 (по мотивам ACES RGC)."""
    ach = np.max(rgb, axis=-1, keepdims=True)
    safe = np.where(np.abs(ach) < 1e-10, 1e-10, np.abs(ach))
    dist = (ach - rgb) / safe
    lim = np.array(lim)
    scale = (lim - thr) / (((1 - thr) / (lim - thr)) ** (-power) - 1) ** (1 / power)
    nd = (dist - thr) / scale
    comp = thr + scale * nd / (1 + np.maximum(nd, 0) ** power) ** (1 / power)
    dist_c = np.where(dist < thr, dist, comp)
    out = ach - dist_c * safe
    return np.where(ach > 0, out, rgb)


# ----------------------------------------------------------------------------- тон-кривая
def pchip(xk, yk):
    """Монотонная кубическая интерполяция (Fritsch–Carlson)."""
    xk, yk = np.asarray(xk, float), np.asarray(yk, float)
    h = np.diff(xk)
    d = np.diff(yk) / h
    m = np.zeros_like(yk)
    for i in range(1, len(yk) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0], m[-1] = d[0], 0.0

    def f(x):
        x = np.clip(x, xk[0], xk[-1])
        i = np.clip(np.searchsorted(xk, x) - 1, 0, len(h) - 1)
        t = (x - xk[i]) / h[i]
        h00, h10 = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t
        h01, h11 = -2 * t**3 + 3 * t**2, t**3 - t**2
        return h00 * yk[i] + h10 * h[i] * m[i] + h01 * yk[i + 1] + h11 * h[i] * m[i + 1]

    return f


# Сцена (стопы от 18% серого) → код Rec.709 (гамма 2.4). Серый 18% → 0.44,
# белый Apple Log (+6 стопов) → почти 1.0, мягкий «плёночный» носок в тенях.
TONE = pchip(
    [-9.0, -8.0, -6.0, -5.0, -4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.1, 6.6],
    [0.0, 0.004, 0.022, 0.040, 0.070, 0.117, 0.192, 0.302, 0.440, 0.600, 0.750, 0.862, 0.932, 0.972, 0.995, 1.0],
)

INSET, OUTSET = 0.15, 0.12  # смешивание каналов до/после кривой: меньше сдвигов оттенка в светах


def desat_matrix(a):
    return (1 - a) * np.eye(3) + a * np.outer(np.ones(3), LUMA)


M_IN = desat_matrix(INSET)
M_OUT = np.linalg.inv(desat_matrix(OUTSET))


def applelog_to_rec709(p):
    """Код Apple Log → код Rec.709 (база «01 Natural»)."""
    lin = applelog_to_linear(p)
    lin = gamut_compress(mat(lin, BT2020_TO_709))
    lin = mat(lin, M_IN)
    s = np.log2(np.maximum(lin, 1e-12) / 0.18)
    y = np.where(lin > 0, TONE(s), 0.0)
    disp = mat(y**2.4, M_OUT)  # в линейный свет дисплея и обратно насыщенность
    return np.clip(disp, 0, 1) ** (1 / 2.4)


# ----------------------------------------------------------------------------- Oklab
def lin_to_oklab(rgb):
    m1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                   [0.2119034982, 0.6806995451, 0.1073969566],
                   [0.0883024619, 0.2817188376, 0.6299787005]])
    m2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468],
                   [1.9779984951, -2.4285922050, 0.4505937099],
                   [0.0259040371, 0.7827717662, -0.8086757660]])
    return mat(np.cbrt(mat(rgb, m1)), m2)


def oklab_to_lin(lab):
    m1 = np.array([[1.0, 0.3963377774, 0.2158037573],
                   [1.0, -0.1055613458, -0.0638541728],
                   [1.0, -0.0894841775, -1.2914855480]])
    m2 = np.array([[4.0767416621, -3.3077115913, 0.2309699292],
                   [-1.2684380046, 2.6097574011, -0.3413193965],
                   [-0.0041960863, -0.7034186147, 1.7076147010]])
    return mat(mat(lab, m1) ** 3, m2)


def oklab_soft_gamut(lab, knee=0.82):
    """Насыщенность плавно «прижимается» к границе Rec.709, а не обрезается.
    Яркость и оттенок сохраняются; нет ступенек (бандинга) на насыщенных градиентах воды и неба."""
    L = np.clip(lab[..., :1], 0, 1)
    ab = lab[..., 1:]
    C = np.linalg.norm(ab, axis=-1, keepdims=True)
    u = ab / np.maximum(C, 1e-9)

    def ok(c):
        rgb = oklab_to_lin(np.concatenate([L, u * c], -1))
        return np.all((rgb >= -1e-6) & (rgb <= 1 + 1e-6), axis=-1, keepdims=True)

    lo, hi = np.zeros_like(L), np.full_like(L, 0.45)
    for _ in range(22):  # максимальная насыщенность для этой яркости и оттенка
        mid = (lo + hi) / 2
        good = ok(mid)
        lo, hi = np.where(good, mid, lo), np.where(good, hi, mid)
    cmax = np.maximum(lo, 1e-9)
    r = C / cmax
    r_soft = np.where(r <= knee, r, knee + (1 - knee) * np.tanh((r - knee) / (1 - knee)))
    return np.concatenate([L, u * r_soft * cmax], -1)


def hue_window(h, center, width):
    """Плавное окно по оттенку (градусы), 1 в центре, 0 на расстоянии width."""
    d = np.abs((h - center + 180) % 360 - 180)
    return np.where(d < width, 0.5 + 0.5 * np.cos(np.pi * d / width), 0.0)


# ----------------------------------------------------------------------------- грейд (код Rec.709 → код Rec.709)
def grade(y, lk):
    """Творческий лук. Работает с кодом Rec.709 (0..1), поэтому годится и для обычного видео."""
    y = np.clip(y, 0, 1)

    # 1) баланс белого в линейном свете
    lin = y**2.4
    wb = np.array(lk.get("wb", (1, 1, 1)), float)
    lin = lin * (wb / np.dot(LUMA, wb))
    y = np.clip(lin, 0, None) ** (1 / 2.4)

    # 2) яркость средних тонов (гамма), 3) контраст вокруг серого
    g = lk.get("mid", 1.0)
    y = np.clip(y, 0, 1) ** (1 / g)
    c, pv = lk.get("contrast", 1.0), lk.get("pivot", 0.44)
    if c >= 1:  # S-кривая: концы 0 и 1 на месте
        lo = pv * (np.maximum(y, 0) / pv) ** c
        hi = 1 - (1 - pv) * (np.maximum(1 - y, 0) / (1 - pv)) ** c
        y = np.where(y < pv, lo, hi)
    else:  # меньше контраста — просто «сжимаем» к серому
        y = pv + c * (y - pv)

    # 4) работа с цветом в Oklab
    lab = lin_to_oklab(np.clip(y, 0, 1) ** 2.4)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.hypot(a, b)
    H = np.degrees(np.arctan2(b, a)) % 360

    # сдвиги оттенков: [(центр, ширина, куда тянуть, сила)]
    dh = np.zeros_like(H)
    for center, width, target, k in lk.get("hue_pull", []):
        w = hue_window(H, center, width)
        dh += k * w * (((target - H) + 180) % 360 - 180)
    H = H + dh

    # насыщенность: общая, «вибранс», по оттенкам
    sat = np.full_like(C, lk.get("sat", 1.0))
    vib = lk.get("vibrance", 0.0)
    sat *= 1 + vib * np.clip(1 - C / 0.2, 0, 1)
    for center, width, k in lk.get("hue_sat", []):
        sat *= 1 + (k - 1) * hue_window(H, center, width)
    # насыщенность по яркости: тени/света
    sat *= 1 + (lk.get("sat_shadows", 1.0) - 1) * np.clip(1 - L / 0.5, 0, 1) ** 1.5
    sat *= 1 + (lk.get("sat_highlights", 1.0) - 1) * np.clip((L - 0.6) / 0.4, 0, 1) ** 1.5
    # кожу не перенасыщаем
    skin = hue_window(H, 55, 30) * np.clip(C / 0.06, 0, 1)
    sat = sat + (np.minimum(sat, lk.get("skin_max_sat", 1.12)) - sat) * skin
    C = C * sat

    a, b = C * np.cos(np.radians(H)), C * np.sin(np.radians(H))

    # сплит-тонинг: оттенок теней и светов (a, b в Oklab)
    sh, hl = lk.get("split_shadows", (0, 0)), lk.get("split_highlights", (0, 0))
    ws = np.clip(1 - L / 0.55, 0, 1) ** 2
    wh = np.clip((L - 0.45) / 0.55, 0, 1) ** 2
    a = a + sh[0] * ws + hl[0] * wh
    b = b + sh[1] * ws + hl[1] * wh

    lab = oklab_soft_gamut(np.stack([L, a, b], -1))
    y = np.clip(oklab_to_lin(lab), 0, 1) ** (1 / 2.4)

    # 5) уровни: поднятый чёрный (матовость) и потолок белого, с цветом
    blk = np.array(lk.get("black", (0, 0, 0)), float)
    wht = np.array(lk.get("white", (1, 1, 1)), float)
    y = blk + (wht - blk) * y
    return np.clip(y, 0, 1)


# ----------------------------------------------------------------------------- луки
LOOKS = [
    ("01_Natural", "Чистый перевод Apple Log в Rec.709. Как «правильно снятое» видео, без стилизации.",
     dict(sat=1.04)),

    ("02_Dubai_Teal_Orange", "Блокбастер: бирюзовая вода и небо, тёплая кожа и песок. Джеты, яхты, Марина.",
     dict(wb=(1.02, 1.0, 0.98), contrast=1.12, sat=1.06,
          hue_pull=[(205, 70, 200, 0.45), (60, 45, 55, 0.35), (135, 40, 160, 0.35)],
          hue_sat=[(200, 55, 1.22), (55, 40, 1.10), (140, 35, 0.72), (300, 50, 0.85)],
          split_shadows=(-0.020, -0.012), split_highlights=(0.008, 0.018),
          sat_highlights=0.9)),

    ("03_Golden_Hour", "Тёплый закатный свет, золото в светах, мягкий контраст. Пустыня, закат, портреты.",
     dict(wb=(1.07, 1.0, 0.86), contrast=1.04, sat=1.06,
          hue_pull=[(105, 40, 80, 0.35), (140, 40, 110, 0.30), (240, 60, 220, 0.25)],
          hue_sat=[(70, 45, 1.15), (240, 60, 0.85), (140, 35, 0.85)],
          split_shadows=(0.006, 0.004), split_highlights=(0.010, 0.030),
          black=(0.022, 0.016, 0.010), white=(1.0, 0.985, 0.95), skin_max_sat=1.1)),

    ("04_Luxury_Film", "Дорогой «плёночный» вид: матовые чёрные, приглушённые цвета, кремовые света. Недвижимость, лайфстайл.",
     dict(wb=(1.02, 1.0, 0.97), contrast=1.06, sat=0.82,
          hue_pull=[(140, 45, 175, 0.40), (240, 50, 215, 0.25), (30, 25, 45, 0.25)],
          hue_sat=[(150, 45, 0.75), (230, 55, 0.85), (55, 35, 1.08)],
          split_shadows=(-0.012, -0.006), split_highlights=(0.006, 0.016),
          black=(0.040, 0.046, 0.048), white=(0.97, 0.96, 0.93), skin_max_sat=1.0,
          sat_shadows=0.85)),

    ("05_Supercar_Punch", "Жёсткий контраст, глубокий чёрный, сочные красные и жёлтые. Машины, джеты, продукт.",
     dict(contrast=1.24, sat=1.10, vibrance=0.25,
          hue_sat=[(30, 30, 1.18), (95, 35, 1.15), (250, 50, 1.08), (140, 35, 0.9)],
          hue_pull=[(200, 50, 230, 0.20), (18, 22, 32, 0.45)],
          split_shadows=(-0.006, -0.014), split_highlights=(0.0, 0.004),
          skin_max_sat=1.08, sat_highlights=0.92)),

    ("06_Night_Neon", "Ночной город: холодные тени, неон (бирюза, розовый, фиолетовый), контролируемые фонари.",
     dict(wb=(0.95, 1.0, 1.06), contrast=1.14, sat=1.08,
          hue_pull=[(60, 35, 50, 0.20), (215, 55, 205, 0.25), (320, 45, 330, 0.25)],
          hue_sat=[(205, 50, 1.25), (320, 50, 1.30), (285, 40, 1.15), (70, 40, 0.88), (140, 35, 0.8)],
          split_shadows=(-0.016, -0.026), split_highlights=(0.004, 0.0),
          black=(0.008, 0.012, 0.022))),

    ("07_Bright_Airy", "Светлый, воздушный, пастельный. Лайфстайл, кафе, утро, бьюти.",
     dict(wb=(1.02, 1.0, 1.0), mid=1.16, contrast=0.92, sat=0.9,
          hue_pull=[(140, 45, 165, 0.35), (240, 50, 215, 0.25), (40, 30, 35, 0.15)],
          hue_sat=[(150, 45, 0.75), (230, 55, 0.88), (20, 30, 1.05)],
          split_shadows=(0.0, -0.006), split_highlights=(0.004, 0.006),
          black=(0.050, 0.048, 0.052), white=(1.0, 0.995, 0.985), skin_max_sat=1.02,
          sat_shadows=0.85)),
]


# ----------------------------------------------------------------------------- запись .cube
def lattice(n=SIZE):
    v = np.linspace(0, 1, n)
    b, g, r = np.meshgrid(v, v, v, indexing="ij")  # красный меняется быстрее всех
    return np.stack([r, g, b], -1).reshape(-1, 3)


def write_cube(path, title, rgb):
    assert np.all(np.isfinite(rgb))
    with open(path, "w", newline="\n") as f:
        f.write(f'TITLE "{title}"\n')
        f.write(f"LUT_3D_SIZE {SIZE}\n")
        for r, g, b in np.clip(rgb, 0, 1):
            f.write(f"{r:.6f} {g:.6f} {b:.6f}\n")


def build():
    grid = lattice()
    out_log, out_709 = os.path.join(HERE, "AppleLog"), os.path.join(HERE, "Rec709")
    os.makedirs(out_log, exist_ok=True)
    os.makedirs(out_709, exist_ok=True)
    base = applelog_to_rec709(grid)
    for name, _desc, lk in LOOKS:
        write_cube(os.path.join(out_log, f"AppleLog_{name}.cube"), f"AppleLog {name}", grade(base, lk))
        if name != "01_Natural":
            write_cube(os.path.join(out_709, f"Rec709_{name[3:]}.cube"), f"Rec709 {name[3:]}", grade(grid, lk))
    print(f"Готово: {len(LOOKS)} LUT для Apple Log и {len(LOOKS) - 1} для Rec.709 → {HERE}")


if __name__ == "__main__":
    build()
