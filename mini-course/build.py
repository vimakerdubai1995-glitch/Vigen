# -*- coding: utf-8 -*-
"""Сборка мини-курса «Кино на iPhone» в HTML (потом render.js делает из него PDF).

Запуск:  python3 build.py   ->  output/kino-na-iphone.html
Имя автора и ник задаются ниже, в AUTHOR / HANDLE.
"""
import os

# ---------- Данные автора (поменяйте на свои) ----------
AUTHOR = "видеограф из Дубая"   # как подписать автора
HANDLE = ""                      # ник в Instagram, например "@vigen.film" (пусто — не показывать)
TITLE = "КИНО НА iPHONE"

HERE = os.path.dirname(os.path.abspath(__file__))

GOLD = "#E9B872"
ORANGE = "#FF8A3D"
RED = "#FF5A4E"
TEAL = "#5CC8C2"
TEXT = "#F4EFE7"
MUTED = "#9E978C"
CARD = "#17171A"

# ---------------------------------------------------------------- CSS
CYR = "U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116"
LAT = ("U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,"
       "U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD")


def font_faces():
    out = []
    for fam, file, weights in (("Unbounded", "unbounded", (400, 600, 700, 800)),
                               ("Manrope", "manrope", (400, 500, 600, 700, 800))):
        for w in weights:
            for sub, rng in (("cyrillic", CYR), ("latin", LAT)):
                out.append(
                    "@font-face{font-family:'%s';font-weight:%d;font-style:normal;"
                    "src:url('../fonts/%s-%s-%d-normal.woff2') format('woff2');unicode-range:%s}"
                    % (fam, w, file, sub, w, rng))
    return "\n".join(out)


CSS = font_faces() + """
@page { size: 450px 800px; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: #0D0D0F; }
body { font-family: 'Manrope', sans-serif; color: #F4EFE7; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 450px; height: 800px; position: relative; overflow: hidden; page-break-after: always; break-after: page;
  padding: 58px 30px 44px; background: radial-gradient(120% 60% at 100% 0%, rgba(233,184,114,.10), transparent 60%), #0D0D0F; }
.page:last-child { page-break-after: auto; break-after: auto; }
.ph { position: absolute; top: 22px; left: 30px; right: 30px; display: flex; justify-content: space-between;
  font: 700 9px/1 'Manrope'; letter-spacing: .16em; text-transform: uppercase; color: #8C857B; }
.ph b { color: #E9B872; font-weight: 800; }
.pf { position: absolute; bottom: 18px; left: 30px; right: 30px; display: flex; justify-content: space-between;
  font: 600 8.5px/1 'Manrope'; letter-spacing: .12em; color: #5E5850; text-transform: uppercase; }
h1, h2, h3 { margin: 0; }
h1 { font: 800 30px/1.08 'Unbounded'; letter-spacing: -.01em; }
h2 { font: 700 21px/1.18 'Unbounded'; letter-spacing: -.005em; margin-bottom: 12px; }
h3 { font: 800 15.5px/1.3 'Manrope'; margin-bottom: 4px; }
p { font: 500 15px/1.5 'Manrope'; color: #E6E0D6; margin: 0 0 10px; }
.lead { font: 500 16px/1.5 'Manrope'; color: #F4EFE7; }
.muted { color: #9E978C; }
.gold { color: #E9B872; }
.orange { color: #FF8A3D; }
.kicker { font: 800 10px/1 'Manrope'; letter-spacing: .2em; text-transform: uppercase; color: #E9B872; margin-bottom: 10px; }
.grad { background: linear-gradient(90deg, #F4CD8A, #FF8A3D); -webkit-background-clip: text; background-clip: text; color: transparent; }
.card { background: #17171A; border: 1px solid rgba(255,255,255,.08); border-radius: 18px; padding: 14px 16px; margin-bottom: 10px; }
.card p { margin: 0; font-size: 14px; }
.tip, .warn, .rule { border-radius: 14px; padding: 12px 14px 12px 16px; margin: 10px 0; position: relative; }
.tip { background: linear-gradient(90deg, rgba(233,184,114,.16), rgba(233,184,114,.05)); border-left: 3px solid #E9B872; }
.warn { background: linear-gradient(90deg, rgba(255,90,78,.15), rgba(255,90,78,.04)); border-left: 3px solid #FF5A4E; }
.rule { background: #17171A; border: 1px solid rgba(233,184,114,.35); }
.tip .t, .warn .t, .rule .t { font: 800 9.5px/1 'Manrope'; letter-spacing: .18em; text-transform: uppercase; margin-bottom: 6px; }
.tip .t { color: #E9B872; } .warn .t { color: #FF7A70; } .rule .t { color: #E9B872; }
.tip p, .warn p, .rule p { margin: 0; font-size: 14px; line-height: 1.45; }
ul.l { list-style: none; padding: 0; margin: 0 0 8px; }
ul.l li { position: relative; padding-left: 20px; font: 500 14.5px/1.45 'Manrope'; color: #E6E0D6; margin-bottom: 7px; }
ul.l li::before { content: ''; position: absolute; left: 3px; top: 8px; width: 7px; height: 7px; border-radius: 50%; background: #E9B872; }
ol.n { list-style: none; padding: 0; margin: 0; counter-reset: n; }
ol.n li { counter-increment: n; position: relative; padding-left: 34px; font: 500 14px/1.42 'Manrope'; color: #E6E0D6; margin-bottom: 9px; }
ol.n li::before { content: counter(n); position: absolute; left: 0; top: -1px; width: 23px; height: 23px; border-radius: 50%;
  background: rgba(233,184,114,.15); border: 1px solid rgba(233,184,114,.5); color: #E9B872; font: 800 11px/21px 'Manrope'; text-align: center; }
ol.n li b, ul.l li b { color: #F4EFE7; font-weight: 800; }
.en { color: #8C857B; font-weight: 600; font-size: .86em; }
.fig { margin: 4px 0 12px; border-radius: 18px; overflow: hidden; background: #131316; border: 1px solid rgba(255,255,255,.07); }
.fig svg { display: block; width: 100%; height: auto; }
.cap { font: 600 11px/1.35 'Manrope'; color: #8C857B; text-align: center; margin-top: -4px; margin-bottom: 10px; }
.row { display: flex; gap: 10px; }
.row > * { flex: 1; }
.chip { display: inline-block; font: 700 10.5px/1 'Manrope'; padding: 7px 10px; border-radius: 99px; background: rgba(255,255,255,.07);
  border: 1px solid rgba(255,255,255,.1); color: #F4EFE7; margin: 0 4px 6px 0; letter-spacing: .02em; }
.chip.g { background: rgba(233,184,114,.14); border-color: rgba(233,184,114,.45); color: #F4CD8A; }
.big-num { font: 800 13px/1 'Unbounded'; color: #E9B872; }
/* модульная обложка */
.opener { padding: 0; }
.opener .bgnum { position: absolute; right: -14px; top: 40px; font: 800 250px/1 'Unbounded'; color: transparent;
  -webkit-text-stroke: 1.5px rgba(233,184,114,.55); letter-spacing: -.04em; }
.opener .inner { position: absolute; left: 30px; right: 30px; bottom: 70px; }
.opener h1 { font-size: 36px; margin-bottom: 14px; }
.opener .sub { font: 500 16px/1.45 'Manrope'; color: #D9D2C6; margin-bottom: 22px; }
.opener .les { border-top: 1px solid rgba(255,255,255,.12); padding-top: 14px; }
.opener .les div { font: 600 13.5px/1.3 'Manrope'; color: #CFC8BC; margin-bottom: 9px; display: flex; gap: 10px; }
.opener .les div span { color: #E9B872; font-weight: 800; min-width: 18px; }
/* телефон-мокап */
.phone { width: 300px; margin: 6px auto 14px; border-radius: 40px; background: #000; border: 7px solid #2A2A2F;
  box-shadow: 0 0 0 1px rgba(255,255,255,.08), 0 20px 60px rgba(233,184,114,.10); padding: 16px 12px 14px; position: relative; }
.phone .island { width: 84px; height: 22px; border-radius: 99px; background: #111; margin: -4px auto 10px; }
.phone .nav { font: 600 12px/1 'Manrope'; color: #E9B872; margin: 0 4px 6px; }
.phone .ttl { font: 800 19px/1.1 'Manrope'; color: #fff; margin: 0 4px 10px; }
.phone .grp { background: #1C1C1E; border-radius: 12px; overflow: hidden; margin-bottom: 9px; }
.phone .it { display: flex; align-items: center; justify-content: space-between; padding: 8px 11px; border-bottom: 1px solid #2C2C2E;
  font: 600 11.5px/1.2 'Manrope'; color: #fff; gap: 8px; }
.phone .it:last-child { border-bottom: 0; }
.phone .it .v { color: #8E8E93; font-weight: 600; white-space: nowrap; }
.phone .it .num { display: inline-block; width: 16px; height: 16px; border-radius: 50%; background: #E9B872; color: #111;
  font: 800 9.5px/16px 'Manrope'; text-align: center; margin-right: 7px; flex: none; }
.phone .it .lab { display: flex; align-items: center; }
.tg { width: 34px; height: 20px; border-radius: 99px; background: #39393D; position: relative; flex: none; }
.tg::after { content: ''; position: absolute; top: 2px; left: 2px; width: 16px; height: 16px; border-radius: 50%; background: #fff; }
.tg.on { background: #E9B872; } .tg.on::after { left: 16px; }
/* слайдеры CapCut */
.sl { display: flex; align-items: center; gap: 10px; margin: 4px 0; font: 600 12.5px/1 'Manrope'; color: #D9D2C6; }
.sl .nm { width: 112px; } .sl .bar { flex: 1; height: 4px; background: #2E2E33; border-radius: 9px; position: relative; }
.sl .bar i { position: absolute; top: -4px; width: 12px; height: 12px; border-radius: 50%; background: #fff; margin-left: -6px; box-shadow: 0 0 0 3px rgba(233,184,114,.35); }
.sl .bar s { position: absolute; top: 0; height: 4px; background: #E9B872; border-radius: 9px; }
.sl .vl { width: 34px; text-align: right; color: #F4CD8A; font-weight: 800; }
.recipe { background: #17171A; border: 1px solid rgba(255,255,255,.08); border-radius: 18px; padding: 11px 16px 9px; margin-bottom: 9px; }
.recipe .hd { display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }
.recipe .sw { width: 38px; height: 38px; border-radius: 10px; flex: none; }
.recipe .hd b { font: 800 14.5px/1.2 'Manrope'; } .recipe .hd small { display: block; font: 600 11.5px/1.3 'Manrope'; color: #9E978C; }
/* чек-лист */
.ck { display: flex; gap: 12px; align-items: flex-start; padding: 8px 0; border-bottom: 1px dashed rgba(255,255,255,.1); font: 600 14px/1.35 'Manrope'; color: #E6E0D6; }
.ck:last-child { border-bottom: 0; }
.ck .bx { width: 18px; height: 18px; border-radius: 5px; border: 1.6px solid #E9B872; flex: none; margin-top: 1px; }
.hook { display: flex; gap: 10px; padding: 7px 0; border-bottom: 1px solid rgba(255,255,255,.07); font: 600 14px/1.35 'Manrope'; color: #EDE7DD; }
.hook span { color: #E9B872; font: 800 11px/1.9 'Unbounded'; min-width: 24px; }
.scene { display: flex; gap: 10px; margin-bottom: 6px; font: 500 13.5px/1.4 'Manrope'; color: #E0DACF; }
.scene b { flex: none; width: 22px; height: 22px; border-radius: 6px; background: #232327; color: #E9B872; font: 800 10.5px/22px 'Manrope'; text-align: center; }
.day { display: flex; gap: 12px; margin-bottom: 9px; background: #17171A; border-radius: 14px; padding: 10px 12px; border: 1px solid rgba(255,255,255,.07); }
.day .d { font: 800 10px/1.1 'Unbounded'; color: #111; background: linear-gradient(135deg, #F4CD8A, #FF8A3D); border-radius: 10px; width: 44px; height: 44px;
  display: flex; flex-direction: column; align-items: center; justify-content: center; flex: none; text-align: center; }
.day .d em { font: 800 17px/1 'Unbounded'; font-style: normal; }
.day p { margin: 0; font-size: 13px; line-height: 1.4; } .day b { font: 800 14px/1.3 'Manrope'; display: block; margin-bottom: 2px; }
.mv-meta { display: grid; grid-template-columns: 74px 1fr; gap: 8px 10px; margin-top: 4px; }
.mv-meta .k { font: 800 10px/1.5 'Manrope'; letter-spacing: .16em; text-transform: uppercase; color: #E9B872; padding-top: 2px; }
.mv-meta .v { font: 500 14.5px/1.45 'Manrope'; color: #E6E0D6; }
.toc { display: flex; align-items: center; gap: 14px; padding: 11px 0; border-bottom: 1px solid rgba(255,255,255,.08); }
.toc .n { font: 800 20px/1 'Unbounded'; color: transparent; -webkit-text-stroke: 1px #E9B872; width: 40px; }
.toc b { display: block; font: 800 15px/1.2 'Manrope'; color: #F4EFE7; } .toc small { font: 500 12.5px/1.3 'Manrope'; color: #9E978C; }
"""

# ---------------------------------------------------------------- SVG-помощники
DEFS = """
<svg width="0" height="0" style="position:absolute">
 <defs>
  <marker id="ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M0,0 L10,5 L0,10 z" fill="#E9B872"/></marker>
  <marker id="ahw" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M0,0 L10,5 L0,10 z" fill="#F4EFE7"/></marker>
  <marker id="ahr" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M0,0 L10,5 L0,10 z" fill="#FF5A4E"/></marker>
  <linearGradient id="fov" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#E9B872" stop-opacity=".45"/><stop offset="1" stop-color="#E9B872" stop-opacity="0"/></linearGradient>
  <linearGradient id="gGold" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#F4CD8A"/><stop offset="1" stop-color="#FF8A3D"/></linearGradient>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#16121F"/><stop offset=".45" stop-color="#3A2140"/>
    <stop offset=".72" stop-color="#A2463B"/><stop offset=".9" stop-color="#EE8B3F"/><stop offset="1" stop-color="#F7C46C"/></linearGradient>
  <linearGradient id="skyS" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1F1830"/><stop offset=".6" stop-color="#8B3E3C"/><stop offset="1" stop-color="#F2A653"/></linearGradient>
  <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#3B2230"/><stop offset="1" stop-color="#09090C"/></linearGradient>
  <radialGradient id="sun" cx=".5" cy=".5" r=".5">
    <stop offset="0" stop-color="#FFF3D6"/><stop offset=".35" stop-color="#FFD08A"/><stop offset="1" stop-color="#FF8A3D" stop-opacity="0"/></radialGradient>
  <linearGradient id="tower" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#0B0A10"/><stop offset=".6" stop-color="#17131C"/><stop offset="1" stop-color="#0B0A10"/></linearGradient>
  <linearGradient id="dim" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".85"/></linearGradient>
 </defs>
</svg>
"""


def svg(w, h, body, bg=None):
    b = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{b}{body}</svg>'


def grid_dots(w, h, step=20):
    out = []
    for x in range(step, w, step):
        for y in range(step, h, step):
            out.append(f'<circle cx="{x}" cy="{y}" r=".8" fill="rgba(255,255,255,.08)"/>')
    return "".join(out)


def person_top(x, y, label=None, color=GOLD):
    s = (f'<g transform="translate({x},{y})">'
         f'<ellipse rx="17" ry="10" fill="#26262C" stroke="{color}" stroke-width="1.5"/>'
         f'<circle r="8" fill="{color}"/></g>')
    if label:
        s += f'<text x="{x}" y="{y + 28}" text-anchor="middle" font-family="Manrope" font-weight="700" font-size="11" fill="#9E978C">{label}</text>'
    return s


def phone_top(x, y, ang, ghost=False, cone=True, length=120, spread=24):
    import math
    op = .35 if ghost else 1
    t = math.tan(math.radians(spread))
    c = ""
    if cone and not ghost:
        c = f'<polygon points="0,0 {length},{-length * t:.1f} {length},{length * t:.1f}" fill="url(#fov)"/>'
    return (f'<g transform="translate({x},{y}) rotate({ang})" opacity="{op}">{c}'
            f'<rect x="-4" y="-13" width="8" height="26" rx="2.5" fill="#F4EFE7"/>'
            f'<circle cx="4" cy="-8" r="2" fill="#E9B872"/></g>')


def arrow(d, color="#E9B872", dash=False, w=2.2, marker="ah"):
    da = ' stroke-dasharray="5 6"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"{da} marker-end="url(#{marker})"/>'


def label(x, y, t, size=11, color="#9E978C", anchor="middle", weight=700):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Manrope" font-weight="{weight}" font-size="{size}" fill="{color}">{t}</text>'


def leaf(x, y, s=1.0, rot=0):
    return (f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">'
            f'<path d="M0,0 C12,-14 34,-14 46,0 C34,14 12,14 0,0 Z" fill="#2E6B4F"/>'
            f'<path d="M2,0 L44,0" stroke="#1E4A36" stroke-width="1.5"/></g>')


def ground_side(w=390, gy=190):
    return f'<line x1="14" y1="{gy}" x2="{w - 14}" y2="{gy}" stroke="rgba(255,255,255,.18)" stroke-width="1.5"/>'


def person_side(x, gy=190, h=1.0, color=GOLD):
    return (f'<g transform="translate({x},{gy}) scale({h})">'
            f'<rect x="-6" y="-48" width="5" height="48" rx="2.5" fill="#3A3A42"/>'
            f'<rect x="1" y="-48" width="5" height="48" rx="2.5" fill="#3A3A42"/>'
            f'<rect x="-13" y="-102" width="26" height="58" rx="12" fill="#26262C" stroke="{color}" stroke-width="1.5"/>'
            f'<circle cx="0" cy="-116" r="11" fill="{color}"/></g>')


def phone_side(x, y, ang, ghost=False, cone=True, length=110, spread=22):
    return phone_top(x, y, ang, ghost, cone, length, spread)


def diagram(body, h=220, w=390):
    return '<div class="fig">' + svg(w, h, grid_dots(w, h) + body) + '</div>'


# ---------------------------------------------------------------- сцены (кадры 9:16)
def mini_scene(kind="city"):
    """Маленькая сцена 90x160: закат, башни, человек."""
    return (
        '<rect width="90" height="160" fill="url(#skyS)"/>'
        '<circle cx="62" cy="92" r="16" fill="url(#sun)"/>'
        '<rect x="0" y="100" width="90" height="60" fill="#120E14"/>'
        '<rect x="8" y="70" width="10" height="34" fill="#0E0B12"/><rect x="20" y="82" width="8" height="22" fill="#0E0B12"/>'
        '<path d="M40,104 L40,58 L42,58 L43,34 L44,58 L46,58 L46,104 Z" fill="#0C0910"/>'
        '<rect x="70" y="76" width="12" height="28" fill="#0E0B12"/>'
    )


def frame(x, y, w, content, label_text=None, crop=None):
    """Рамка 9:16 со сценой. crop = (cx, cy, scale) — увеличение."""
    h = w * 16 / 9
    vb = "0 0 90 160"
    if crop:
        cx, cy, sc = crop
        vw, vh = 90 / sc, 160 / sc
        vb = f"{cx - vw / 2:.1f} {cy - vh / 2:.1f} {vw:.1f} {vh:.1f}"
    s = (f'<svg x="{x}" y="{y}" width="{w}" height="{h:.1f}" viewBox="{vb}" preserveAspectRatio="xMidYMid slice">{content}</svg>'
         f'<rect x="{x}" y="{y}" width="{w}" height="{h:.1f}" rx="6" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="1"/>')
    if label_text:
        s += label(x + w / 2, y + h + 15, label_text, 11, "#D9D2C6", weight=800)
    return s


def scene_person():
    """Сцена 90x160 с человеком в центре на фоне города."""
    return mini_scene() + (
        '<g transform="translate(45,160)">'
        '<rect x="-15" y="-62" width="30" height="62" rx="12" fill="#2A2A31"/>'
        '<circle cx="0" cy="-74" r="11" fill="#D9A777"/>'
        '<path d="M-11,-78 Q0,-92 11,-78 L11,-74 Q0,-82 -11,-74 Z" fill="#1A1210"/>'
        '</g>')


# ---------------------------------------------------------------- страницы
PAGES = []
TOTAL_MARK = "%%TOTAL%%"


def page(body, section="", cls="", bare=False):
    n = len(PAGES) + 1
    head = "" if bare else (f'<div class="ph"><span><b>{section}</b></span><span>{TITLE}</span></div>'
                            f'<div class="pf"><span>{AUTHOR}</span><span>{n:02d} / {TOTAL_MARK}</span></div>')
    PAGES.append(f'<section class="page {cls}">{head}{body}</section>')


def tip(t, title="Фишка"):
    return f'<div class="tip"><div class="t">{title}</div><p>{t}</p></div>'


def warn(t, title="Частая ошибка"):
    return f'<div class="warn"><div class="t">{title}</div><p>{t}</p></div>'


def rule(t, title="Правило"):
    return f'<div class="rule"><div class="t">{title}</div><p>{t}</p></div>'


def opener(num, title, sub, lessons):
    les = "".join(f'<div><span>{i + 1:02d}</span>{x}</div>' for i, x in enumerate(lessons))
    art = svg(450, 800,
              '<circle cx="380" cy="250" r="230" fill="none" stroke="rgba(233,184,114,.10)" stroke-width="1"/>'
              '<circle cx="380" cy="250" r="170" fill="none" stroke="rgba(233,184,114,.08)" stroke-width="1"/>'
              + "".join(f'<line x1="380" y1="250" x2="{380 + 230 * __import__("math").cos(a * 3.14159 / 3):.0f}" '
                        f'y2="{250 + 230 * __import__("math").sin(a * 3.14159 / 3):.0f}" stroke="rgba(233,184,114,.06)"/>' for a in range(6)))
    body = (f'<div style="position:absolute;inset:0">{art}</div>'
            f'<div style="position:absolute;inset:0;background:radial-gradient(90% 55% at 15% 100%, rgba(255,138,61,.20), transparent 70%)"></div>'
            f'<div class="bgnum">{num}</div>'
            f'<div class="inner"><div class="kicker">Модуль {num}</div><h1>{title}</h1>'
            f'<div class="sub">{sub}</div><div class="les">{les}</div></div>')
    page(body, f"Модуль {num}", "opener")


# ================================================================ ОБЛОЖКА
def cover():
    import math
    towers = ""
    # силуэты башен (обобщённые, без узнаваемых брендов)
    xs = [(0, 70, 120), (62, 50, 150), (104, 40, 105), (318, 40, 160), (352, 30, 118), (376, 74, 140), (224, 40, 44), (290, 30, 64)]
    for x, w, h in xs:
        towers += f'<rect x="{x}" y="{560 - h}" width="{w}" height="{h + 2}" fill="url(#tower)"/>'
        for wy in range(560 - h + 10, 556, 12):
            for wx in range(x + 6, x + w - 4, 9):
                if (wx * 7 + wy * 3) % 5 == 0:
                    towers += f'<rect x="{wx}" y="{wy}" width="3" height="4" fill="#F4CD8A" opacity=".55"/>'
    # высокая башня-игла
    needle = ('<path d="M170,560 L170,330 L176,330 L176,260 L181,260 L181,200 L185,200 L185,150 L188,150 L189,70 L190,150 '
              'L193,150 L193,200 L197,200 L197,260 L202,260 L202,330 L208,330 L208,560 Z" fill="url(#tower)"/>'
              '<circle cx="189" cy="70" r="1.8" fill="#FF5A4E"/>')
    refl = "".join(f'<rect x="{268 - 70 + i * 3 + (i % 3) * 4}" y="{572 + i * 9}" width="{150 - i * 8}" height="2.4" fill="#FFC27A" opacity="{0.55 - i * 0.045:.2f}"/>'
                   for i in range(11))
    corners = ""
    for (x, y, dx, dy) in ((22, 22, 1, 1), (428, 22, -1, 1), (22, 778, 1, -1), (428, 778, -1, -1)):
        corners += f'<path d="M{x},{y + 26 * dy} L{x},{y} L{x + 26 * dx},{y}" fill="none" stroke="#F4EFE7" stroke-width="2" opacity=".85"/>'
    grid = ('<g stroke="rgba(255,255,255,.10)" stroke-width="1">'
            '<line x1="150" y1="0" x2="150" y2="800"/><line x1="300" y1="0" x2="300" y2="800"/>'
            '<line x1="0" y1="266" x2="450" y2="266"/><line x1="0" y1="533" x2="450" y2="533"/></g>')
    art = svg(450, 800,
              '<rect width="450" height="800" fill="url(#sky)"/>'
              '<circle cx="268" cy="498" r="130" fill="url(#sun)" opacity=".95"/>'
              '<circle cx="268" cy="498" r="40" fill="#FFE7B8"/>'
              + towers + needle +
              '<rect x="0" y="560" width="450" height="240" fill="url(#sea)"/>' + refl +
              '<rect x="0" y="600" width="450" height="200" fill="url(#dim)"/>' + grid + corners)
    hud = ('<div style="position:absolute;top:40px;left:40px;right:40px;display:flex;justify-content:space-between;'
           'font:700 11px/1 Manrope;letter-spacing:.12em;color:#F4EFE7">'
           '<span><span style="display:inline-block;width:9px;height:9px;border-radius:50%;background:#FF5A4E;margin-right:7px;vertical-align:-1px"></span>REC</span>'
           '<span>4K · 25 к/с</span><span>00:00:07:12</span></div>')
    title = ('<div style="position:absolute;left:34px;right:34px;top:108px">'
             '<div class="kicker" style="color:#F4CD8A">Мини-курс видеографа</div>'
             '<div style="font:800 54px/1.0 Unbounded;letter-spacing:-.02em;color:#fff">КИНО<br>НА <span class="grad">iPHONE</span></div>'
             '<div style="font:600 17px/1.4 Manrope;color:#F2E6D6;margin-top:18px;max-width:330px">'
             'Как снимать рилсы, которые выглядят дорого. Без камеры, без команды — только iPhone.</div></div>')
    bottom = ('<div style="position:absolute;left:34px;right:34px;bottom:52px">'
              '<div style="margin-bottom:14px"><span class="chip g">7 уроков</span><span class="chip">10 движений камеры</span>'
              '<span class="chip">30 крючков</span><span class="chip">3 рецепта цвета</span><span class="chip">чек-листы</span></div>'
              f'<div style="font:700 11px/1.4 Manrope;letter-spacing:.14em;text-transform:uppercase;color:#CFC8BC">Автор — {AUTHOR}'
              + (f' · {HANDLE}' if HANDLE else '') + '</div></div>')
    page(f'<div style="position:absolute;inset:0">{art}</div>{hud}{title}{bottom}', cls="", bare=True)


# ================================================================ ВСТУПЛЕНИЕ
def intro():
    toc = [
        ("01", "Настройка iPhone", "5 минут — и камера готова к работе"),
        ("02", "Свет", "почему у профи картинка «дорогая»"),
        ("03", "Кадр", "композиция и безопасные зоны Reels"),
        ("04", "Движения камеры", "10 приёмов видеографа со схемами"),
        ("05", "Звук", "чтобы вас было приятно слушать"),
        ("06", "Сценарий", "30 крючков и 5 готовых сценариев"),
        ("07", "Монтаж и цвет", "CapCut за 15 минут + 3 рецепта цвета"),
        ("+", "Бонусы", "чек-лист съёмки и челлендж «7 рилсов за 7 дней»"),
    ]
    body = '<div class="kicker">Что внутри</div><h2>8 шагов от «снял как есть» до «это реклама?»</h2>'
    body += "".join(f'<div class="toc"><div class="n">{n}</div><div><b>{t}</b><small>{s}</small></div></div>' for n, t, s in toc)
    body += tip("Читайте по одному модулю и сразу пробуйте. Урок — это 5–10 минут чтения и 15 минут практики с телефоном в руках.",
                "Как проходить")
    page(body, "Содержание")

    body = ('<div class="kicker">Перед стартом</div>'
            '<h2>Дорого выглядит не камера, а 5 решений</h2>'
            '<p class="lead">Люди думают: у видеографа красиво, потому что у него дорогая камера. Но на iPhone 16 Pro '
            'снимают рекламу и клипы, и в ленте Instagram их не отличить от кинокамеры.</p>'
            '<p>Разницу делают пять решений, которые вы принимаете <b class="gold">до</b> нажатия на кнопку записи:</p>')
    items = [("Свет", "где солнце, окно или лампа"), ("Кадр", "что в кадре и что за ним"),
             ("Движение", "камера не стоит на месте"), ("Звук", "чистый голос без эха"),
             ("Монтаж", "ритм, цвет и текст")]
    pill = ""
    for i, (a, b) in enumerate(items):
        y = 14 + i * 50
        pill += (f'<rect x="12" y="{y}" width="366" height="40" rx="12" fill="#1C1C20" stroke="rgba(233,184,114,.25)"/>'
                 f'<circle cx="36" cy="{y + 20}" r="13" fill="url(#gGold)"/>'
                 f'<text x="36" y="{y + 24.5}" text-anchor="middle" font-family="Unbounded" font-weight="800" font-size="12" fill="#111">{i + 1}</text>'
                 f'<text x="60" y="{y + 25}" font-family="Manrope" font-weight="800" font-size="15" fill="#F4EFE7">{a}</text>'
                 f'<text x="368" y="{y + 25}" text-anchor="end" font-family="Manrope" font-weight="600" font-size="12.5" fill="#9E978C">{b}</text>')
    body += '<div class="fig" style="background:transparent;border:0">' + svg(390, 262, pill) + '</div>'
    body += rule("Этот курс — только про эти пять решений. Без теории ради теории: то, что я делаю на съёмках каждый день.", "Обещание")
    page(body, "Вступление")


# ================================================================ МОДУЛЬ 1
def module1():
    opener("01", "Настройка iPhone", "Один раз потратьте 5 минут — и камера будет работать как у профи, а не «как получится».",
           ["Настройки записи видео", "Частота кадров: 24, 25, 30, 60, 120", "Какой объектив выбрать",
            "Экспозиция и фокус", "Профи-уровень: ручные настройки"])

    rows = [
        (1, "Запись видео", "4K, 25 к/с", None),
        (2, "Улучшенная стабилизация", None, True),
        (3, "HDR-видео", None, False),
        (4, "Автоматическая частота кадров", "Выкл.", None),
        (5, "Фиксация камеры", None, True),
        (6, "Фиксация баланса белого", None, True),
        (7, "Показывать форматы PAL", None, True),
    ]
    its = ""
    for n, t, v, on in rows:
        right = f'<span class="v">{v} ›</span>' if v else f'<span class="tg{" on" if on else ""}"></span>'
        its += f'<div class="it"><span class="lab"><span class="num">{n}</span>{t}</span>{right}</div>'
    body = ('<div class="kicker">Настройки → Камера → Запись видео</div>'
            '<h2>Главный экран настроек</h2>'
            f'<div class="phone"><div class="island"></div><div class="nav">‹ Камера</div><div class="ttl">Запись видео</div>'
            f'<div class="grp">{its}</div></div>'
            '<p class="muted" style="font-size:12.5px">Названия могут немного отличаться в разных версиях iOS. '
            'Если телефон на английском — английские названия даны на следующей странице.</p>')
    page(body, "Модуль 01 · Настройка")

    body = '<div class="kicker">Что включить и зачем</div><h2>Разбор по пунктам</h2><ol class="n">'
    body += ''.join(f'<li>{x}</li>' for x in [
        '<b>Запись видео</b> <span class="en">(Record Video)</span> — 4K, 25 к/с. Почему 25 — на следующей странице.',
        '<b>Улучшенная стабилизация</b> <span class="en">(Enhanced Stabilization)</span> — включить для съёмки на ходу. Кадр чуть уже, зато не трясётся.',
        '<b>HDR-видео</b> <span class="en">(HDR Video)</span> — выключить на старте. В CapCut и Instagram цвета HDR часто «плывут» и пересвечиваются.',
        '<b>Автоматическая частота кадров</b> <span class="en">(Auto FPS)</span> — выключить. Иначе в темноте iPhone сам снизит частоту, и движение станет рваным.',
        '<b>Фиксация камеры</b> <span class="en">(Lock Camera)</span> — включить. iPhone не будет сам переключать объективы во время записи: картинка не «прыгнет».',
        '<b>Фиксация баланса белого</b> <span class="en">(Lock White Balance)</span> — включить. Цвет не поменяется посреди дубля.',
        '<b>Показывать форматы PAL</b> <span class="en">(Show PAL Formats)</span> — включить, появятся 25 и 50 к/с.',
    ]) + '</ol>'
    body += tip('Там же, в <b>Настройки → Камера</b>: <b>Форматы</b> <span class="en">(Formats)</span> → «Высокая эффективность»; '
                '<b>Сетка</b> <span class="en">(Grid)</span> и <b>Уровень</b> <span class="en">(Level)</span> — включить; '
                '<b>Сохранение настроек</b> <span class="en">(Preserve Settings)</span> — включить всё, чтобы камера не сбрасывала ваш выбор.',
                "И ещё 3 настройки")
    page(body, "Модуль 01 · Настройка")

    # частота кадров
    bars = ""
    data = [("24", "Кино", "лёгкая «киношная» смазанность", .30),
            ("25", "Мой выбор", "кино без мерцания ламп (сеть 50 Гц)", .32),
            ("30", "Стандарт", "под лампами 50 Гц может мерцать", .38),
            ("50/60", "Плавно", "можно замедлить в 2 раза", .6),
            ("120", "Слоумо", "в 4–5 раз медленнее: вода, ткань", 1.0)]
    for i, (f, t, d, k) in enumerate(data):
        y = 10 + i * 58
        bars += (f'<text x="14" y="{y + 26}" font-family="Unbounded" font-weight="800" font-size="20" fill="{GOLD if f == "25" else "#F4EFE7"}">{f}</text>'
                 f'<rect x="96" y="{y + 8}" width="{280 * k:.0f}" height="10" rx="5" fill="{"url(#gGold)" if f == "25" else "#3A3A42"}"/>'
                 f'<text x="96" y="{y + 36}" font-family="Manrope" font-weight="800" font-size="12.5" fill="#F4EFE7">{t}</text>'
                 f'<text x="96" y="{y + 51}" font-family="Manrope" font-weight="500" font-size="11.5" fill="#9E978C">{d}</text>')
    body = ('<div class="kicker">Частота кадров</div><h2>24, 25, 30, 60 или 120?</h2>'
            + diagram(bars, h=300) +
            '<p>В ОАЭ, России и Европе электросеть работает на 50 Гц. Если снимать в помещении при лампах на 30 или 60 к/с, '
            'на видео могут появиться полосы и мерцание. <b class="gold">25 и 50 к/с</b> этой проблемы не имеют.</p>')
    body += rule("Обычные кадры снимайте с одной частотой — 25 (или 30). Кадры для замедления — 50, 60 или 120: "
                 "в монтаже их всё равно замедлите.")
    page(body, "Модуль 01 · Настройка")

    # объективы
    sc = scene_person()
    fr = (frame(12, 14, 82, sc, "0,5×", crop=(45, 110, .72)) +
          frame(108, 14, 82, sc, "1×") +
          frame(204, 14, 82, sc, "2×", crop=(45, 105, 1.7)) +
          frame(300, 14, 82, sc, "5×", crop=(45, 92, 3.2)))
    body = ('<div class="kicker">Объективы iPhone 16 Pro</div><h2>Какой выбрать</h2>'
            + diagram(fr, h=184) +
            '<div class="mv-meta">'
            '<div class="k">0,5×</div><div class="v">Широкий. Тесные интерьеры, архитектура, динамичные проходы. Не ставьте лицо к краю — растянется.</div>'
            '<div class="k">1×</div><div class="v"><b>Главная камера.</b> Лучшее качество, особенно вечером. Снимайте на неё 80% времени.</div>'
            '<div class="k">2×</div><div class="v">Портрет. Естественные пропорции лица — идеально для разговорных видео.</div>'
            '<div class="k">5×</div><div class="v">«Сжимает» пространство: город за спиной человека кажется ближе и больше. Детали, проходы. Нужен хороший свет.</div>'
            '</div>')
    body += warn("Не зумьте пальцем во время записи — это сразу выдаёт любителя. Выберите объектив до записи, а «приближайтесь» ногами.")
    page(body, "Модуль 01 · Настройка")

    # экспозиция
    scr = (
        '<rect x="95" y="6" width="200" height="300" rx="26" fill="#000" stroke="#2A2A2F" stroke-width="6"/>'
        '<svg x="104" y="15" width="182" height="282" viewBox="0 0 90 140" preserveAspectRatio="xMidYMid slice">' + scene_person() + '</svg>'
        '<rect x="168" y="118" width="54" height="54" fill="none" stroke="#FFD60A" stroke-width="2"/>'
        '<line x1="232" y1="104" x2="232" y2="186" stroke="#FFD60A" stroke-width="1.6"/>'
        '<circle cx="232" cy="156" r="7" fill="none" stroke="#FFD60A" stroke-width="1.6"/>'
        '<g stroke="#FFD60A" stroke-width="1.3">' + "".join(
            f'<line x1="{232 + 10 * __import__("math").cos(a * 0.785):.1f}" y1="{156 + 10 * __import__("math").sin(a * 0.785):.1f}" '
            f'x2="{232 + 13 * __import__("math").cos(a * 0.785):.1f}" y2="{156 + 13 * __import__("math").sin(a * 0.785):.1f}"/>' for a in range(8)) + '</g>'
        '<rect x="148" y="28" width="94" height="18" rx="4" fill="#FFD60A"/>'
        '<text x="195" y="41" text-anchor="middle" font-family="Manrope" font-weight="800" font-size="9.5" fill="#000">ФИКСАЦИЯ AE/AF</text>'
        + arrow("M262,140 L262,184", "#F4EFE7", w=1.8, marker="ahw") +
        label(300, 150, "вниз =", 11, "#F4EFE7", "start") + label(300, 164, "темнее", 11, "#F4EFE7", "start") +
        label(40, 140, "удерживайте", 11, "#F4EFE7", "middle") + label(40, 154, "палец", 11, "#F4EFE7", "middle") +
        arrow("M70,146 L160,146", "#F4EFE7", w=1.6, marker="ahw", dash=True)
    )
    body = ('<div class="kicker">Экспозиция и фокус</div><h2>Чтобы картинка не «дышала»</h2>'
            + diagram(scr, h=314) +
            '<ol class="n">'
            '<li><b>Нажмите и удерживайте</b> палец на главном объекте, пока не появится <b>«Фиксация AE/AF»</b> <span class="en">(AE/AF Lock)</span>. Теперь яркость и фокус не будут скакать.</li>'
            '<li><b>Проведите вниз</b> рядом с жёлтой рамкой — картинка станет темнее. Под солнцем Дубая я почти всегда убавляю на −0,3…−0,7: небо не выгорает в белое пятно.</li>'
            '</ol>')
    page(body, "Модуль 01 · Настройка")

    body = ('<div class="kicker">Ещё про экспозицию</div><h2>Кнопка «Управление камерой»</h2>'
            '<p>На iPhone 16 Pro сбоку есть сенсорная кнопка <b>«Управление камерой»</b> <span class="en">(Camera Control)</span>. '
            'Нажатие — запуск камеры и запись, <b>лёгкое двойное нажатие</b> — выбор настройки (экспозиция, зум, объектив), '
            '<b>скольжение пальцем</b> по кнопке — регулировка. Удобно, когда держите телефон одной рукой и не хотите закрывать кадр пальцем.</p>')
    body += rule("Лучше чуть темнее, чем пересвет. Тени можно вытянуть в монтаже, а белое выгоревшее небо — уже никогда.")
    body += tip("Перед каждой съёмкой протрите объективы мягкой тканью. Отпечаток пальца на стекле — причина №1 «мыльной» картинки "
                "и ореолов вокруг фонарей. Это бесплатно и даёт больше, чем любая настройка.", "Главная фишка курса")
    body += warn("Не снимайте на фронтальную камеру, если можно на основную. Основная камера в разы лучше: попросите кого-то "
                 "подержать телефон или поставьте его на штатив и смотрите на себя в отражение / через Apple Watch.", "Ошибка новичка")
    page(body, "Модуль 01 · Настройка")

    body = ('<div class="kicker">Профи-уровень · по желанию</div><h2>Ручные настройки</h2>'
            '<p>Бесплатные приложения <b>Blackmagic Camera</b> и <b>Final Cut Camera</b> дают ручной контроль: выдержка, ISO, баланс белого, фокус. '
            'Начинать с них не обязательно — но когда освоите базу, это следующий шаг.</p>'
            '<div class="card"><h3 class="gold">Правило 180°</h3><p>Выдержка = 1 / (частота кадров × 2).<br>'
            '25 к/с → <b>1/50</b> · 30 к/с → <b>1/60</b> · 60 к/с → <b>1/120</b>.<br>'
            'Движение выглядит естественно и «по-киношному», без дёрганой резкости.</p></div>'
            '<div class="card"><h3 class="gold">ND-фильтр</h3><p>Днём в Дубае при выдержке 1/50 картинка пересвечена. ND-фильтр — '
            '«солнечные очки» для камеры: стёклышко на клипсе или магнитное крепление на чехол.</p></div>'
            '<div class="card"><h3 class="gold">Apple Log и ProRes</h3><p>Плоская картинка для цветокоррекции. Только если вы готовы красить видео. '
            'Файлы огромные: минута 4K ProRes занимает несколько гигабайт.</p></div>')
    page(body, "Модуль 01 · Настройка")


# ================================================================ МОДУЛЬ 2
def module2():
    opener("02", "Свет", "Свет — это 80% «дорогой» картинки. Одно и то же место в полдень и на закате — это два разных ролика.",
           ["Когда снимать: золотой и синий час", "Свет из окна: 3 схемы", "Вечер, ночь и неон"])

    import math
    arc = ""
    pts = []
    for i in range(0, 181, 6):
        a = math.radians(i)
        pts.append(f"{195 - 160 * math.cos(a):.1f},{216 - 140 * math.sin(a):.1f}")
    arc += f'<polyline points="{" ".join(pts)}" fill="none" stroke="rgba(255,255,255,.25)" stroke-width="1.5" stroke-dasharray="3 5"/>'
    arc += '<rect x="14" y="216" width="362" height="2" fill="rgba(255,255,255,.3)"/>'
    for ang, col, lab1, lab2 in ((14, GOLD, "золотой час", "1 час после восхода"), (166, GOLD, "золотой час", "1 час до заката"), (90, RED, "полдень", "жёсткий свет")):
        a = math.radians(ang)
        x, y = 195 - 160 * math.cos(a), 216 - 140 * math.sin(a)
        arc += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{16 if ang == 90 else 13}" fill="{col}" opacity=".95"/>'
        arc += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{26 if ang == 90 else 22}" fill="{col}" opacity=".18"/>'
        if ang == 90:
            arc += label(x, y - 46, lab1, 12, "#F4EFE7", weight=800) + label(x, y - 32, lab2, 10.5)
        else:
            lx = x + 34 if ang < 90 else x - 34
            anc = "start" if ang < 90 else "end"
            arc += label(lx, y - 4, lab1, 12, "#F4EFE7", anchor=anc, weight=800) + label(lx, y + 11, lab2, 10.5, anchor=anc)
    arc += label(195, 240, "синий час — 20–30 минут после заката", 10.5, TEAL)
    body = ('<div class="kicker">Солнце</div><h2>Когда снимать на улице</h2>'
            + diagram(arc, h=252) +
            '<ul class="l">'
            '<li><b>Золотой час</b> — мягкий тёплый свет, длинные тени, кожа выглядит идеально.</li>'
            '<li><b>Синий час</b> — небо глубокое синее, город зажигает огни. Лучшее время для вечернего Дубая.</li>'
            '<li><b>Полдень</b> — свет сверху: тени под глазами, все щурятся. Если снимать днём — уходите в тень здания или под навес: там свет мягкий.</li>'
            '</ul>')
    body += tip("Летом в Дубае жарко даже на закате: iPhone может перегреться, приглушить экран и остановить запись. "
                "Между дублями держите его в тени, не в кармане и не на солнце.")
    page(body, "Модуль 02 · Свет")

    # Перестроим аккуратно: окно сверху; side — человек сбоку от окна, камера напротив
    schemes = ""
    # 1: свет сбоку — окно слева
    ox = 8
    schemes += f'<rect x="{ox}" y="8" width="118" height="168" rx="12" fill="#1A1A1E"/>'
    schemes += f'<rect x="{ox + 6}" y="30" width="6" height="90" rx="3" fill="#BFE6FF"/>'
    schemes += "".join(f'<line x1="{ox + 14}" y1="{40 + k * 18}" x2="{ox + 46}" y2="{40 + k * 18}" stroke="#BFE6FF" stroke-opacity=".35" stroke-width="2"/>' for k in range(5))
    schemes += person_top(ox + 66, 76) + phone_top(ox + 66, 150, -90, length=55, spread=20)
    schemes += label(ox + 59, 196, "Сбоку", 12, "#F4EFE7", weight=800) + label(ox + 59, 212, "✓ объём, «кино»", 10.5, GOLD)
    # 2: в лицо — окно за камерой
    ox = 136
    schemes += f'<rect x="{ox}" y="8" width="118" height="168" rx="12" fill="#1A1A1E"/>'
    schemes += f'<rect x="{ox + 20}" y="164" width="78" height="6" rx="3" fill="#BFE6FF"/>'
    schemes += "".join(f'<line x1="{ox + 28 + k * 16}" y1="160" x2="{ox + 28 + k * 16}" y2="122" stroke="#BFE6FF" stroke-opacity=".35" stroke-width="2"/>' for k in range(5))
    schemes += person_top(ox + 59, 50) + phone_top(ox + 59, 112, -90, length=50, spread=20)
    schemes += label(ox + 59, 196, "В лицо", 12, "#F4EFE7", weight=800) + label(ox + 59, 212, "ровно, но плоско", 10.5)
    # 3: сзади — окно за человеком
    ox = 264
    schemes += f'<rect x="{ox}" y="8" width="118" height="168" rx="12" fill="#1A1A1E"/>'
    schemes += f'<rect x="{ox + 20}" y="14" width="78" height="6" rx="3" fill="#BFE6FF"/>'
    schemes += "".join(f'<line x1="{ox + 28 + k * 16}" y1="22" x2="{ox + 28 + k * 16}" y2="50" stroke="#BFE6FF" stroke-opacity=".35" stroke-width="2"/>' for k in range(5))
    schemes += person_top(ox + 59, 72) + phone_top(ox + 59, 150, -90, length=55, spread=20)
    schemes += f'<rect x="{ox + 92}" y="66" width="5" height="34" rx="2" fill="#F4EFE7" opacity=".8"/>'
    schemes += label(ox + 59, 196, "Сзади", 12, "#F4EFE7", weight=800) + label(ox + 59, 212, "контур + подсветка", 10.5)
    body = ('<div class="kicker">Свет из окна · вид сверху</div><h2>3 схемы, которые работают дома</h2>'
            + diagram(schemes, h=222) +
            '<ul class="l">'
            '<li><b>Сбоку (под 45°)</b> — одна сторона лица светлее, другая в мягкой тени. Объём и глубина — главный секрет «киношной» картинки.</li>'
            '<li><b>В лицо</b> — окно за камерой. Ровно и чисто, подходит для говорящей головы, но без объёма.</li>'
            '<li><b>Сзади</b> — красивый светящийся контур. Лицо подсветите отражателем: белый лист, картон, экран ноутбука.</li>'
            '</ul>')
    body += warn("Выключите верхний свет в комнате. Жёлтые лампы + голубой свет из окна = грязный, «больничный» цвет кожи.")
    page(body, "Модуль 02 · Свет")

    body = ('<div class="kicker">Вечер и ночь</div><h2>Как снимать, когда темно</h2>'
            '<ul class="l">'
            '<li><b>Используйте свет, который уже есть:</b> витрины, неон, фонари, огни набережной. Ставьте человека <b>лицом</b> к источнику, а не спиной.</li>'
            '<li><b>Снимайте на 1×.</b> У основной камеры лучшая светочувствительность. 0,5× и 5× в темноте шумят и «мылят».</li>'
            '<li><b>Не задирайте яркость.</b> Ночь должна оставаться ночью: тёмный фон и яркие пятна света. Пересвеченная ночь выглядит дёшево.</li>'
            '<li><b>Двигайтесь медленнее.</b> В темноте выдержка длиннее — резкие движения смазываются.</li>'
            '</ul>')
    body += warn("Кольцевая лампа прямо в лицо — плоско и «как у всех». Маленький LED-свет сбоку и чуть выше глаз выглядит в разы дороже.")
    body += tip("Лучший ночной кадр — человек в профиль у окна с огнями города, свет от витрины или экрана падает на лицо сбоку.")
    page(body, "Модуль 02 · Свет")


# ================================================================ МОДУЛЬ 3
def module3():
    opener("03", "Кадр", "Что в кадре, где стоит человек и что за его спиной. Тут рождается половина «вау».",
           ["Сетка и горизонт", "Безопасные зоны Reels", "Правило трёх планов", "Глубина и ракурс"])

    sc = scene_person()
    f = (f'<svg x="120" y="10" width="150" height="266.7" viewBox="0 0 90 160">{mini_scene()}'
         '<g transform="translate(30,160)"><rect x="-13" y="-58" width="26" height="58" rx="11" fill="#2A2A31"/>'
         '<circle cx="0" cy="-69" r="10" fill="#D9A777"/><path d="M-10,-73 Q0,-86 10,-73 L10,-69 Q0,-77 -10,-69 Z" fill="#1A1210"/></g></svg>'
         '<rect x="120" y="10" width="150" height="266.7" rx="8" fill="none" stroke="rgba(255,255,255,.4)"/>'
         '<g stroke="#E9B872" stroke-width="1" stroke-dasharray="4 4" opacity=".9">'
         '<line x1="170" y1="10" x2="170" y2="276.7"/><line x1="220" y1="10" x2="220" y2="276.7"/>'
         '<line x1="120" y1="98.9" x2="270" y2="98.9"/><line x1="120" y1="187.8" x2="270" y2="187.8"/></g>'
         '<circle cx="170" cy="98.9" r="5" fill="#E9B872"/>'
         + label(64, 102, "глаза — на", 10.5, "#F4EFE7") + label(64, 116, "верхней линии", 10.5, "#F4EFE7")
         + arrow("M100,108 L162,100", "#F4EFE7", w=1.4, marker="ahw")
         + label(330, 190, "горизонт —", 10.5, "#F4EFE7") + label(330, 204, "на трети,", 10.5, "#F4EFE7") + label(330, 218, "не по центру", 10.5, "#F4EFE7")
         + arrow("M300,196 L276,190", "#F4EFE7", w=1.4, marker="ahw"))
    body = ('<div class="kicker">Композиция</div><h2>Сетка третей</h2>' + diagram(f, h=286) +
            '<ul class="l">'
            '<li>Ставьте человека или объект <b>на вертикальную линию</b>, а глаза — <b>на верхнюю горизонтальную</b>.</li>'
            '<li>Оставляйте «воздух» в ту сторону, куда человек смотрит или идёт.</li>'
            '<li>Горизонт — ровно (помогает «Уровень») и на нижней или верхней трети.</li>'
            '<li>Исключение — симметрия: коридоры, дороги, фасады отлично смотрятся строго по центру.</li></ul>')
    page(body, "Модуль 03 · Кадр")

    # безопасные зоны
    W, H = 170, 302
    x0, y0 = 110, 8
    sz = (f'<svg x="{x0}" y="{y0}" width="{W}" height="{H}" viewBox="0 0 90 160" preserveAspectRatio="xMidYMid slice">{sc}</svg>'
          f'<rect x="{x0}" y="{y0}" width="{W}" height="{H * .115:.0f}" fill="#FF5A4E" opacity=".38"/>'
          f'<rect x="{x0}" y="{y0 + H * .78:.0f}" width="{W}" height="{H * .22:.0f}" fill="#FF5A4E" opacity=".38"/>'
          f'<rect x="{x0 + W * .86:.0f}" y="{y0 + H * .115:.0f}" width="{W * .14:.0f}" height="{H * .665:.0f}" fill="#FF5A4E" opacity=".3"/>'
          f'<rect x="{x0 + 6}" y="{y0 + H * .13:.0f}" width="{W * .86 - 12:.0f}" height="{H * .63:.0f}" rx="6" fill="none" stroke="#5CC8C2" stroke-width="2" stroke-dasharray="6 4"/>'
          f'<rect x="{x0}" y="{y0}" width="{W}" height="{H}" rx="8" fill="none" stroke="rgba(255,255,255,.45)"/>')
    # иконки интерфейса
    for k in range(4):
        sz += f'<circle cx="{x0 + W * .93:.0f}" cy="{y0 + H * .52 + k * 24:.0f}" r="6" fill="#fff" opacity=".85"/>'
    sz += f'<rect x="{x0 + 10}" y="{y0 + H * .84:.0f}" width="90" height="6" rx="3" fill="#fff" opacity=".85"/>'
    sz += f'<rect x="{x0 + 10}" y="{y0 + H * .88:.0f}" width="120" height="5" rx="2.5" fill="#fff" opacity=".6"/>'
    sz += f'<rect x="{x0 + 10}" y="{y0 + 12}" width="50" height="7" rx="3" fill="#fff" opacity=".85"/>'
    sz += label(56, 26, "верх ≈ 12%", 11, "#FF7A70", weight=800) + label(56, 40, "название, кнопки", 10)
    sz += label(56, 268, "низ ≈ 22%", 11, "#FF7A70", weight=800) + label(56, 282, "подпись, музыка", 10)
    sz += label(336, 150, "справа ≈ 14%", 11, "#FF7A70", weight=800) + label(336, 164, "лайк, коммент,", 10) + label(336, 177, "репост", 10)
    sz += label(195, 140, "ТЕКСТ И ЛИЦО —", 10.5, TEAL, weight=800) + label(195, 154, "ЗДЕСЬ", 10.5, TEAL, weight=800)
    body = ('<div class="kicker">Instagram Reels</div><h2>Безопасные зоны</h2>' + diagram(sz, h=318) +
            '<p>Интерфейс Instagram перекрывает края видео. Текст, лицо и всё важное держите в центральной зоне. '
            'Субтитры у самого низа кадра просто никто не прочитает.</p>')
    body += tip("Обложка рилса в сетке профиля обрезается примерно до 3:4 — главное тоже держите по центру. "
                "Instagram время от времени меняет интерфейс: перед публикацией посмотрите превью.")
    page(body, "Модуль 03 · Кадр")

    # три плана
    plans = (frame(12, 12, 82, sc, "Общий", crop=(45, 100, .9)) +
             frame(108, 12, 82, sc, "Средний", crop=(45, 118, 1.6)) +
             frame(204, 12, 82, sc, "Крупный", crop=(45, 90, 3.4)) +
             frame(300, 12, 82,
                   '<rect width="90" height="160" fill="#2A1C16"/><circle cx="45" cy="80" r="26" fill="#F2EBDD"/>'
                   '<circle cx="45" cy="80" r="19" fill="#6B3E21"/><ellipse cx="40" cy="74" rx="7" ry="3" fill="#C9935F" opacity=".7"/>'
                   '<path d="M71,74 q12,6 0,14" stroke="#F2EBDD" stroke-width="5" fill="none"/>', "Деталь"))
    body = ('<div class="kicker">Монтаж начинается на съёмке</div><h2>Правило трёх планов</h2>' + diagram(plans, h=182) +
            '<div class="mv-meta">'
            '<div class="k">Общий</div><div class="v">Где мы? Локация, атмосфера.</div>'
            '<div class="k">Средний</div><div class="v">Что происходит? Человек по пояс, действие.</div>'
            '<div class="k">Крупный</div><div class="v">Что он чувствует? Лицо, эмоция.</div>'
            '<div class="k">Деталь</div><div class="v">Фактура: руки, чашка, логотип, капли воды.</div></div>')
    body += rule("Каждую сцену снимайте минимум в трёх планах. Тогда монтаж собирается сам: общий → средний → деталь → крупный. "
                 "Так и делается «дорогой» ролик из кусочков по 1–2 секунды.")
    page(body, "Модуль 03 · Кадр")

    # глубина
    gy = 196
    dep = (ground_side(390, gy) +
           '<rect x="230" y="60" width="26" height="136" fill="#2A2533"/><rect x="262" y="96" width="22" height="100" fill="#2A2533"/>'
           '<path d="M300,196 L300,70 L304,70 L306,36 L308,70 L312,70 L312,196 Z" fill="#2A2533"/>'
           '<rect x="322" y="110" width="30" height="86" fill="#2A2533"/>'
           + person_side(170, gy, .95) +
           leaf(70, 120, 1.0, -30) + leaf(64, 150, 1.1, 10) + leaf(76, 176, .9, -10) +
           '<rect x="62" y="110" width="4" height="86" fill="#1E4A36"/>' +
           phone_side(24, 120, 0, length=360, spread=12) +
           label(72, 214, "передний план", 11, "#F4EFE7", weight=800) +
           label(170, 214, "герой", 11, "#F4EFE7", weight=800) +
           label(292, 214, "задний план", 11, "#F4EFE7", weight=800))
    body = ('<div class="kicker">Объём</div><h2>Три слоя глубины</h2>' + diagram(dep, h=226) +
            '<p>Снимайте <b>сквозь</b> что-то: листья, стекло, перила, край стола. Передний план + герой + фон = объём. '
            'Человек на фоне белой стены = плоско.</p>'
            '<div class="mv-meta">'
            '<div class="k">Снизу</div><div class="v">Сила и масштаб: машины, здания, уверенный человек.</div>'
            '<div class="k">Сверху</div><div class="v">Уют и порядок: еда, стол, продукт, руки за работой.</div>'
            '<div class="k">Глаза</div><div class="v">Разговор, доверие: говорящая голова.</div></div>')
    body += tip("Дороги, перила, ряды пальм, линии плитки — «ведущие линии». Ставьте героя туда, куда они ведут взгляд.")
    page(body, "Модуль 03 · Кадр")


# ================================================================ МОДУЛЬ 4
def module4():
    opener("04", "Движения камеры", "Статичный кадр с рук — это «снял на телефон». Плавное движение — это «снял видеограф».",
           ["Как держать телефон", "10 движений со схемами", "Когда какое использовать"])

    body = ('<div class="kicker">Основа всех движений</div><h2>Как держать iPhone</h2>'
            '<ol class="n">'
            '<li><b>Две руки, локти прижаты к корпусу.</b> Ваше тело — это стабилизатор.</li>'
            '<li><b>«Шаг ниндзя»:</b> колени слегка согнуты, шаг с пятки на носок, корпус плывёт ровно.</li>'
            '<li><b>Медленнее, чем кажется нужным.</b> На видео любое движение выглядит быстрее, чем в жизни.</li>'
            '<li><b>2 секунды до и после.</b> Включили запись — стоим 2 секунды — движение — стоим 2 секунды. Запас для монтажа.</li>'
            '<li><b>Режим «Экшн»</b> <span class="en">(Action Mode)</span> — для бега и тряски. Почти как со стабилизатором, но нужен хороший свет.</li>'
            '</ol>')
    body += tip("Стабилизатор (гимбал) не обязателен. iPhone 16 Pro сам отлично стабилизирует видео. Сначала научитесь ходить плавно — гимбал купите потом, если понадобится.")
    body += rule("Одно движение = один кадр. Не надо в одном дубле и наезжать, и поворачиваться, и поднимать камеру. "
                 "Простое и чистое движение выглядит дороже сложного.")
    page(body, "Модуль 04 · Движения")

    moves = [
        ("Наезд", "Push in",
         person_top(300, 110, "герой") + phone_top(70, 110, 0) + phone_top(200, 110, 0, ghost=True) + arrow("M92,140 L196,140"),
         "Медленно идите к объекту, камера на уровне груди.",
         "Эмоция, акцент, «смотрите, что здесь».",
         "На 0,5× наезд выглядит быстрее и драматичнее."),
        ("Отъезд", "Pull out",
         person_top(300, 110, "деталь") + phone_top(230, 110, 0, length=60) + phone_top(80, 110, 0, ghost=True) + arrow("M214,140 L96,140"),
         "Начните близко к детали и медленно отходите назад.",
         "Раскрыть локацию: «чашка кофе → весь вид на море». Отличный финальный кадр.",
         "Отходите назад осторожно — пусть кто-то страхует и смотрит под ноги."),
        ("Параллакс", "Parallax",
         person_top(195, 48, None) + label(232, 52, "герой", 11, anchor="start") + leaf(150, 128, 1.0, -8) + leaf(188, 134, .9, 14) + label(280, 140, "передний план", 10.5) +
         phone_top(120, 196, -72, length=150, spread=14) + phone_top(272, 196, -108, ghost=True) + arrow("M140,212 L258,212"),
         "Идите боком. Между вами и героем — передний план: пальма, колонна, стекло.",
         "Показать человека или продукт «дорого», вход в заведение.",
         "Чем ближе передний план к камере, тем сильнее эффект."),
        ("Облёт", "Orbit",
         person_top(195, 110, None) +
         '<circle cx="195" cy="110" r="78" fill="none" stroke="rgba(233,184,114,.35)" stroke-width="1.5" stroke-dasharray="4 6"/>' +
         phone_top(117, 110, 0, length=70) + phone_top(195, 188, -90, ghost=True) +
         arrow("M128,150 A78,78 0 0,0 172,184"),
         "Обходите объект по кругу, держа его в центре кадра. Шаги маленькие, боком.",
         "Машина, блюдо, продукт, человек — «герой» ролика.",
         "0,5× + низкая точка съёмки = кадр как из рекламы авто."),
        ("Подъём", "Rise",
         ground_side() + person_side(290, 190) + phone_side(90, 178, -8, length=190, spread=14) + phone_side(90, 70, 0, ghost=True) +
         arrow("M60,172 L60,78"),
         "Начните у самой земли и плавно поднимите телефон до уровня глаз.",
         "Открыть вид, начать ролик, показать масштаб.",
         "В начале кадра пусть будут трава, песок, вода или плитка — это ещё и передний план."),
        ("Низкий проход", "Low tracking",
         ground_side() + '<rect x="250" y="150" width="96" height="30" rx="12" fill="#26262C" stroke="#E9B872" stroke-width="1.5"/>'
         '<circle cx="270" cy="184" r="9" fill="#3A3A42"/><circle cx="326" cy="184" r="9" fill="#3A3A42"/>' +
         phone_side(60, 180, 0, length=180, spread=10) + phone_side(170, 180, 0, ghost=True) + arrow("M78,160 L168,160"),
         "Переверните iPhone объективами вниз — так они ближе к земле — и ведите в 5–10 см над поверхностью.",
         "Дорога, пляж, вода, подиум, машина.",
         "На 0,5× земля «летит» под камерой — максимум динамики. В монтаже переверните кадр, если нужно."),
        ("Проводка", "Follow",
         person_top(250, 110, "герой идёт") + arrow("M276,110 L330,110", "#F4EFE7", marker="ahw") +
         phone_top(110, 110, 0, length=110) + arrow("M100,140 L180,140"),
         "Идите за человеком на одной дистанции, шаг в шаг.",
         "«Один день из жизни», прогулка, путь к цели.",
         "Снимите и спереди: герой идёт на камеру, вы пятитесь назад (с подстраховкой)."),
        ("Наклон-раскрытие", "Tilt reveal",
         ground_side() + '<rect x="250" y="30" width="40" height="160" fill="#2A2533"/>'
         '<path d="M318,190 L318,60 L322,60 L324,20 L326,60 L330,60 L330,190 Z" fill="#2A2533"/>' +
         phone_side(80, 120, 40, length=130, spread=12) + phone_side(80, 120, -30, ghost=True) +
         arrow("M120,170 A70,70 0 0,0 128,72"),
         "Стойте на месте. Начните с земли или ног героя и плавно поднимите «взгляд» камеры вверх.",
         "Показать масштаб: небоскрёб, интерьер, образ человека.",
         "Одним медленным движением, без остановок и рывков."),
        ("Рывок-переход", "Whip pan",
         phone_top(195, 160, -125, length=110, spread=14) + phone_top(195, 160, -55, ghost=True) +
         arrow("M150,92 Q195,62 240,92") + label(110, 40, "сцена 1", 12, "#F4EFE7", weight=800) + label(285, 40, "сцена 2", 12, "#F4EFE7", weight=800) +
         "".join(f'<line x1="{170 + k * 14}" y1="{70 - (k % 2) * 6}" x2="{180 + k * 14}" y2="{70 - (k % 2) * 6}" stroke="#F4EFE7" stroke-opacity=".5" stroke-width="2"/>' for k in range(4)),
         "В конце кадра резко поверните телефон в сторону. Следующий кадр начните с такого же рывка в ту же сторону. Склейте на смазанных кадрах.",
         "Смена места или времени, «до / после».",
         "Оба рывка — в одну сторону и с одной скоростью. Тогда склейку не видно."),
        ("Перекрытие", "Cover transition",
         frame(30, 14, 84, mini_scene(), "конец кадра 1") +
         frame(153, 14, 84, '<rect width="90" height="160" fill="#0A0A0C"/><ellipse cx="45" cy="80" rx="40" ry="60" fill="#5A3E2E" opacity=".6"/>', "ладонь / колонна") +
         frame(276, 14, 84, '<rect width="90" height="160" fill="#1E2C3A"/><circle cx="45" cy="60" r="18" fill="#F4CD8A"/><rect y="110" width="90" height="50" fill="#16222D"/>', "начало кадра 2") +
         arrow("M118,90 L148,90", "#F4EFE7", marker="ahw", w=1.6) + arrow("M241,90 L271,90", "#F4EFE7", marker="ahw", w=1.6),
         "В конце кадра закройте объектив ладонью или пройдите мимо колонны. Следующий кадр начните с «открытия». Склейте в самый тёмный момент.",
         "Смена одежды, места, «магия» и превращения.",
         "Работает с курткой, дверью, проезжающей машиной — с любым крупным тёмным предметом."),
    ]
    extra = {
        "Наезд": ("0,5× или 1×", "Ускорьте в 1,5–2 раза — наезд станет энергичнее."),
        "Отъезд": ("0,5× — раскрывает больше пространства", "Ставьте последним кадром, под финал музыки."),
        "Параллакс": ("1× или 2×", "Снимайте на 50/60 к/с и замедлите в 2 раза — плавно, «как в кино»."),
        "Облёт": ("0,5× для машин и интерьеров, 1× для людей", "Хватит 2–3 секунд облёта — весь круг показывать не нужно."),
        "Подъём": ("0,5×", "Отличный первый кадр: движение сразу работает на крючок."),
        "Низкий проход": ("0,5×", "Ускорьте в 2 раза — получится эффект скорости."),
        "Проводка": ("0,5× или 1×", "Склейте 3–4 проводки из разных мест — получится история «пути»."),
        "Наклон-раскрытие": ("0,5× для зданий, 1× для людей", "Ставьте раскрытие на сильный удар в музыке."),
        "Рывок-переход": ("1×", "Режьте посередине смаза и добавьте звук «вжух»."),
        "Перекрытие": ("любой", "Склейка — в самом тёмном кадре, плюс звук шороха."),
    }
    for i, (name, en, dg, how, when, trick) in enumerate(moves):
        lens, edit = extra[name]
        body = (f'<div class="kicker">Движение {i + 1:02d} / 10</div>'
                f'<h2 style="margin-bottom:4px">{name}</h2><div class="en" style="font:700 12px Manrope;letter-spacing:.12em;text-transform:uppercase;margin-bottom:12px">{en}</div>'
                + diagram(dg, h=226 if name not in ("Перекрытие",) else 196) +
                '<div class="mv-meta">'
                f'<div class="k">Как</div><div class="v">{how}</div>'
                f'<div class="k">Когда</div><div class="v">{when}</div>'
                f'<div class="k">Объектив</div><div class="v">{lens}</div>'
                f'<div class="k">Монтаж</div><div class="v">{edit}</div>'
                f'<div class="k">Фишка</div><div class="v gold">{trick}</div></div>')
        if i == 0:
            body += tip("Схемы — вид сверху (или сбоку, где так понятнее). Белый прямоугольник — телефон, золотой конус — куда он смотрит, "
                        "полупрозрачный — где телефон в конце движения.", "Как читать схемы")
        page(body, "Модуль 04 · Движения")


# ================================================================ МОДУЛЬ 5
def module5():
    opener("05", "Звук", "Зритель простит среднюю картинку, но не простит эхо, ветер и шум. Половина видео — это звук.",
           ["Микрофон: что купить", "Если микрофона нет", "Микс аудио на iPhone 16 Pro", "Музыка и шумы"])

    body = ('<div class="kicker">Звук</div><h2>Как звучать дорого</h2>'
            '<div class="card"><h3 class="gold">Лучшее вложение — петличка</h3><p>Беспроводной петличный микрофон '
            '(DJI Mic Mini, Rode Wireless GO и аналоги) даёт чистый голос даже на шумной улице. '
            'Если покупать что-то одно — покупайте его.</p></div>'
            '<div class="card"><h3 class="gold">Если микрофона нет</h3><p>Говорите в 30–50 см от телефона, в тихом месте. '
            'Ветер — в спину. Ищите комнату с коврами, шторами и мягкой мебелью: пустая комната и ванная дают эхо.</p></div>'
            '<div class="card"><h3 class="gold">Микс аудио на iPhone 16 Pro</h3><p><b>Фото → Изменить → Микс аудио</b> '
            '<span class="en">(Audio Mix)</span>. Режим «Студия» <span class="en">(Studio)</span> убирает эхо и делает голос «студийным», '
            '«В кадре» <span class="en">(In-Frame)</span> оставляет только голоса людей в кадре.</p></div>')
    body += rule("Музыка — фон. Когда говорит человек, музыку почти не слышно. Голос всегда главнее.")
    body += tip("Добавьте в монтаже звуки: шаги, всплеск, щелчок зажигалки, звон чашки. С такими звуками ролик выглядит в 2 раза дороже — так делают в рекламе.")
    page(body, "Модуль 05 · Звук")

    gear = [("Петличка", "чистый голос — главное вложение", "1"),
            ("Маленький LED-свет", "подсветить лицо вечером и в помещении", "2"),
            ("Мини-штатив с пультом", "снимать себя на основную камеру", "3"),
            ("ND-фильтр", "для ручной выдержки днём (профи-уровень)", "4"),
            ("Гимбал", "в последнюю очередь, когда упрётесь в потолок", "5")]
    body = ('<div class="kicker">Техника · по желанию</div><h2>Минимальный набор</h2>'
            '<p>Всё в этом курсе снимается на один iPhone. Но если хотите вложиться — покупайте в таком порядке:</p>')
    body += "".join(f'<div class="toc"><div class="n">{n}</div><div><b>{t}</b><small>{s}</small></div></div>' for t, s, n in gear)
    body += warn("Не покупайте технику вместо практики. 30 рилсов на голый iPhone научат больше, чем гимбал за 15 000 ₽ в шкафу.")
    page(body, "Модуль 05 · Звук")


# ================================================================ МОДУЛЬ 6
def module6():
    opener("06", "Сценарий", "Красивые кадры без идеи — это просто красивые кадры. Сценарий заставляет досмотреть до конца.",
           ["Формула рилса", "30 крючков-шаблонов", "5 готовых сценариев для бизнеса", "Шот-лист «дорогой ролик за час»"])

    tl = ('<rect x="14" y="40" width="58" height="26" rx="8" fill="url(#gGold)"/>'
          '<rect x="76" y="40" width="240" height="26" rx="8" fill="#3A3A42"/>'
          '<rect x="320" y="40" width="56" height="26" rx="8" fill="#5CC8C2"/>'
          + label(43, 57.5, "0–3 с", 11, "#111", weight=800) + label(196, 57.5, "3–20 с", 11, "#F4EFE7", weight=800)
          + label(348, 57.5, "3 с", 11, "#111", weight=800)
          + label(43, 28, "КРЮЧОК", 10.5, GOLD, weight=800) + label(196, 28, "ЦЕННОСТЬ", 10.5, "#F4EFE7", weight=800)
          + label(348, 28, "ФИНАЛ", 10.5, TEAL, weight=800)
          + "".join(f'<rect x="{80 + k * 30}" y="74" width="26" height="16" rx="3" fill="#26262C" stroke="rgba(255,255,255,.15)"/>' for k in range(8))
          + label(196, 106, "новый кадр каждые 1–2 секунды", 10.5))
    body = ('<div class="kicker">Структура</div><h2>Формула рилса</h2>' + diagram(tl, h=118) +
            '<div class="mv-meta">'
            '<div class="k">Крючок</div><div class="v"><b>0–3 секунды.</b> Движение + текст на экране + интрига. Нет причины смотреть — человек листает дальше.</div>'
            '<div class="k">Ценность</div><div class="v">Раскрываем обещание крючка: показываем, объясняем, удивляем. Монтаж бодрый.</div>'
            '<div class="k">Финал</div><div class="v">Призыв: «напиши слово…», «сохрани», «подпишись». Один, не три.</div></div>')
    body += rule("Первый кадр — самый красивый или самый неожиданный. Никаких «Привет, меня зовут…» в начале: представиться можно в конце.")
    body += tip("Длина: 7–15 секунд для красивых видео под музыку, 20–60 секунд для полезных с голосом. Короче — лучше.")
    page(body, "Модуль 06 · Сценарий")

    hooks = [
        "Этот кадр снят на обычный iPhone",
        "3 ошибки, из-за которых ваше видео выглядит дёшево",
        "Никто не говорит об этом, но…",
        "Я потратил(а) [время/деньги], чтобы вы — нет",
        "Сохрани, пригодится перед [событием]",
        "Как [получить результат] за [короткое время]",
        "Вы точно делаете [действие] неправильно",
        "Что я хотел(а) бы знать, когда начинал(а) [дело]",
        "Самое [красивое/вкусное] место в [городе]",
        "Сколько на самом деле стоит [вещь/услуга]",
        "Один день из жизни [профессия] в [городе]",
        "До и после: [что изменилось]",
        "Не покупайте [вещь], пока не посмотрите это",
        "[Число] мест в [городе], о которых знают только местные",
        "Почему все делают [X], а я — [Y]",
        "Главная ошибка новичков в [теме]",
        "Как выглядит [процесс] изнутри",
        "Отвечаю на вопрос, который мне задают каждый день",
        "Повторите за мной — получится за 5 минут",
        "Это видео сэкономит вам [деньги/время]",
        "Самый частый вопрос клиентов: [вопрос]",
        "Вот что будет, если [неожиданное действие]",
        "Я проверил(а) [популярный совет] — вот результат",
        "Угадайте, сколько это стоит",
        "Никогда не делайте [X] — и вот почему",
        "Секрет, который знают все [профи в теме]",
        "[Число] секунд, которые изменят ваш [результат]",
        "Так выглядит [город/место] в 6 утра",
        "Вы просили — показываю",
        "Если вы [тип людей], это видео для вас",
    ]
    for part in range(3):
        chunk = hooks[part * 10:(part + 1) * 10]
        body = (f'<div class="kicker">Крючки · {part * 10 + 1}–{part * 10 + 10}</div>'
                f'<h2>{"Шаблоны первых фраз" if part == 0 else "Ещё крючки"}</h2>')
        if part == 0:
            body += '<p class="muted" style="font-size:13px">Подставьте свою тему вместо [скобок]. Скажите голосом <b>и</b> напишите текстом на экране.</p>'
        body += "".join(f'<div class="hook"><span>{part * 10 + k + 1:02d}</span>{h}</div>' for k, h in enumerate(chunk))
        if part == 2:
            body += tip("Половина людей смотрит рилсы без звука. Крючок, написанный текстом в первом кадре, удерживает их в 2 раза лучше, чем только голос.")
        page(body, "Модуль 06 · Сценарий")

    scripts = [
        ("Кафе / ресторан", "«Лучший завтрак в [районе] — и вот почему»",
         ["Фасад — подъём от земли", "Руки бариста — деталь, 2×", "Пар над чашкой — слоумо 120 к/с",
          "Тарелку ставят на стол — сверху", "Гость пробует — крупный план", "Вид из окна — отъезд"],
         "«Напишите ЗАВТРАК — пришлём меню»"),
        ("Салон / мастер", "«До и после за 60 минут»",
         ["«До» — статично, запомните ракурс", "Процесс — 3–4 детали по 1 секунде", "Переход перекрытием",
          "«После» — тот же ракурс", "Медленный облёт результата", "Довольная клиентка — крупно"],
         "«Запись — напишите ХОЧУ в директ»"),
        ("Эксперт / услуга", "«3 ошибки, которые стоят вам денег в [теме]»",
         ["Говорящая голова — 2×, свет из окна сбоку", "Ошибка 1 — новый ракурс + перебивка (экран, руки)",
          "Ошибка 2 — новый ракурс + перебивка", "Ошибка 3 — новый ракурс + перебивка", "Вывод — крупный план"],
         "«Сохраните, чтобы не забыть»"),
        ("Недвижимость / интерьер", "«Квартира с видом за [цена] — заходим»",
         ["Дверь открывается — наезд", "Гостиная — медленный проход на 0,5×", "Детали: кран, ручка, текстура",
          "Окно — отъезд на вид", "Балкон в синий час — финальный кадр"],
         "«Хотите планировку и цену — напишите ВИД»"),
        ("Товар / магазин", "«Вещь, которую у нас все спрашивают»",
         ["Товар на красивом фоне — облёт", "Распаковка — руки, деталь", "Товар в деле",
          "3 крупные детали — фактура", "Человек с товаром в жизни"],
         "«Напишите ХОЧУ — пришлём цену»"),
    ]
    for p in range(0, 5, 2):
        body = '<div class="kicker">Готовые сценарии</div><h2>{}</h2>'.format("Сценарии для бизнеса" if p == 0 else "Ещё сценарии")
        for name, hook, shots, cta in scripts[p:p + 2]:
            body += (f'<div class="card" style="padding:12px 14px"><h3 class="gold" style="font-size:14.5px">{name}</h3>'
                     f'<p style="font-weight:800;margin-bottom:8px">{hook}</p>'
                     + "".join(f'<div class="scene"><b>{k + 1}</b><span>{s}</span></div>' for k, s in enumerate(shots)) +
                     f'<p style="margin-top:6px;color:#5CC8C2;font-weight:700">Финал: {cta}</p></div>')
        if p == 4:
            body += tip("Снимите один из этих сценариев для знакомого бизнеса бесплатно — это готовое портфолио и первый клиент.")
        page(body, "Модуль 06 · Сценарий")

    shots = ["Общий план локации — подъём или отъезд", "Вывеска или логотип — наезд", "Герой входит в кадр — проводка",
             "Руки за работой — деталь, 2× или 5×", "Параллакс через передний план", "Лицо крупно — эмоция",
             "Низкий проход", "Слоумо 120 к/с — вода, ткань, пар, волосы", "Облёт героя или продукта",
             "Сверху вниз — стол, продукт", "Переход-перекрытие (две части)", "Финал — отъезд на общий план или закат"]
    body = ('<div class="kicker">Шот-лист</div><h2>Дорогой ролик за 1 час</h2>'
            '<p class="muted" style="font-size:13px">Снимите эти 12 кадров в любом месте — кафе, салоне, офисе, на улице:</p>'
            '<ol class="n">' + "".join(f'<li>{s}</li>' for s in shots) + '</ol>')
    body += tip("Каждый кадр — 2–3 дубля. Из 12 кадров получится 3–4 разных рилса.")
    page(body, "Модуль 06 · Сценарий")


# ================================================================ МОДУЛЬ 7
def module7():
    opener("07", "Монтаж и цвет", "CapCut на телефоне, 15 минут и одна формула: ритм, цвет, текст.",
           ["Монтаж по шагам", "3 рецепта цвета", "Экспорт и публикация без потери качества"])

    tl = ('<g opacity=".9">' + "".join(
        f'<rect x="{14 + k * 3.6:.1f}" y="{40 - (abs(((k * 37) % 23) - 11)) * 1.6:.1f}" width="2" height="{(abs(((k * 37) % 23) - 11)) * 3.2 + 4:.1f}" fill="#5CC8C2" opacity=".55"/>' for k in range(101))
        + '</g>' + "".join(f'<line x1="{14 + b}" y1="12" x2="{14 + b}" y2="112" stroke="#E9B872" stroke-width="1.5" stroke-dasharray="3 3"/>'
                           f'<circle cx="{14 + b}" cy="12" r="3.5" fill="#E9B872"/>' for b in (0, 46, 92, 138, 184, 230, 276, 322, 362))
          + "".join(f'<rect x="{15 + s}" y="72" width="{w - 3}" height="38" rx="6" fill="{c}"/>' for s, w, c in
                    ((0, 46, "#5B3A2A"), (46, 46, "#3A2A44"), (92, 92, "#2A3A44"), (184, 46, "#44382A"), (230, 92, "#2A4436"), (322, 40, "#3A2A2A")))
          + label(195, 132, "склейки — точно на удары музыки", 11, GOLD, weight=800))
    body = ('<div class="kicker">CapCut · монтаж</div><h2>Монтаж по шагам</h2>' + diagram(tl, h=144) +
            '<ol class="n">'
            '<li><b>Музыка — первой.</b> Выберите трек и отметьте удары: в CapCut это функция «Ритм» / «Отметки битов» <span class="en">(Beats)</span>.</li>'
            '<li><b>Сборка по формуле:</b> крючок → раскрытие → финал. Лучший кадр — первым.</li>'
            '<li><b>Режьте смело:</b> кадр 0,5–2 секунды. Начало и конец дубля (где вы стоите) — убрать.</li>'
            '<li><b>Склейки — на удары</b> музыки. Так ролик «качает» даже без спецэффектов.</li>'
            '</ol>')
    page(body, "Модуль 07 · Монтаж")

    body = ('<div class="kicker">CapCut · монтаж</div><h2>Монтаж по шагам — продолжение</h2><ol class="n" start="5">'
            '<li value="5"><b>Скорость.</b> Кадры 50/60/120 к/с замедлите: «Скорость → Обычная» <span class="en">(Speed → Normal)</span>. '
            'Для эффекта «рывок — замедление» — «Скорость → Кривая» <span class="en">(Curve)</span>.</li>'
            '<li><b>Переходы — минимум.</b> Лучшие переходы снимаются камерой (рывок, перекрытие), а не берутся из библиотеки эффектов.</li>'
            '<li><b>Субтитры:</b> «Текст → Автосубтитры» <span class="en">(Auto captions)</span>. Крупно, 2–4 слова на экране, в безопасной зоне.</li>'
            '<li><b>Цвет</b> — один рецепт на весь ролик (следующая страница).</li>'
            '<li><b>Звук:</b> голос громко, музыка тихо, плюс 2–3 звука (шаги, всплеск, щелчок).</li></ol>')
    body += tip("Хотите трендовый звук из Instagram? Смонтируйте в CapCut под этот трек, а при экспорте уберите музыку — "
                "и добавьте этот же звук уже в Instagram при публикации. Так рилс попадёт в тренд.")
    body += warn("Удалите финальную заставку CapCut в конце ролика и не публикуйте видео с водяными знаками других платформ — Instagram показывает такие хуже.")
    page(body, "Модуль 07 · Монтаж")

    def slider(nm, v):
        pos = 50 + v  # шкала −50…+50
        if v >= 0:
            fill = f'<s style="left:50%;width:{v}%"></s>'
        else:
            fill = f'<s style="left:{pos}%;width:{-v}%"></s>'
        return (f'<div class="sl"><span class="nm">{nm}</span><span class="bar">{fill}<i style="left:{pos}%"></i></span>'
                f'<span class="vl">{v:+d}</span></div>')
    recipes = [
        ("Золото Дубая", "закаты, пляж, тёплые локации", "linear-gradient(135deg,#F7C46C,#C4572F)",
         [("Экспозиция", -5), ("Контраст", 10), ("Насыщенность", 8), ("Света", -20), ("Тени", 8), ("Температура", 15), ("Виньетка", 12)]),
        ("Чистый премиум", "интерьеры, бизнес, продукт", "linear-gradient(135deg,#F2EFEA,#8A9AA6)",
         [("Экспозиция", 4), ("Контраст", 6), ("Насыщенность", -8), ("Света", -12), ("Тени", 10), ("Температура", -5), ("Резкость", 8)]),
        ("Кино-вечер", "ночной город, неон, огни", "linear-gradient(135deg,#1E3A4A,#C77A3A)",
         [("Экспозиция", -8), ("Контраст", 14), ("Насыщенность", -10), ("Света", -15), ("Тени", -10), ("Температура", -8), ("Виньетка", 20)]),
    ]
    body = '<div class="kicker">CapCut → Настроить</div><h2 style="margin-bottom:10px">3 рецепта цвета</h2>'
    for nm, use, gr, vals in recipes:
        body += (f'<div class="recipe"><div class="hd"><div class="sw" style="background:{gr}"></div><div><b>{nm}</b><small>{use}</small></div></div>'
                 + "".join(slider(a, b) for a, b in vals) + '</div>')
    body += '<p class="muted" style="font-size:12px;margin:0">Это стартовая точка: подкрутите на глаз под каждое видео. Главное — кожа должна выглядеть естественно.</p>'
    page(body, "Модуль 07 · Цвет")

    body = ('<div class="kicker">Финиш</div><h2>Экспорт и публикация</h2>'
            '<div class="card"><h3 class="gold">Экспорт из CapCut</h3><p>Разрешение <b>1080p или 4K</b>, частота кадров — как при съёмке '
            '(25 или 30), битрейт — «Рекомендуемый» или выше. HDR — выключен.</p></div>'
            '<div class="card"><h3 class="gold">Instagram</h3><p>Настройки → «Использование данных и качество медиа» → включите '
            '«Загружать в самом высоком качестве» <span class="en">(Upload at highest quality)</span>. Загружайте по Wi-Fi.</p></div>'
            '<div class="card"><h3 class="gold">Обложка</h3><p>Самый красивый кадр, текст по центру — в сетке профиля края обрежутся.</p></div>'
            '<div class="card"><h3 class="gold">Подпись</h3><p>Первая строка продолжает крючок. В конце — один понятный призыв к действию.</p></div>')
    body += rule("Единый цвет, шрифт и стиль обложек во всех роликах — и профиль сразу выглядит как у бренда, а не как случайный набор видео.")
    page(body, "Модуль 07 · Монтаж")


# ================================================================ БОНУСЫ
def bonuses():
    items = ["Объективы протёрты", "Заряд больше 50%, свободно больше 20 ГБ", "Режим «Не беспокоить» включён",
             "4K и нужная частота кадров выбраны", "Сетка и уровень включены", "Объектив выбран до записи",
             "Экспозиция зафиксирована и чуть убавлена", "Свет: сбоку, или золотой / синий час", "В фоне нет мусора и лишних людей",
             "Каждая сцена — в трёх планах", "2 секунды до и после движения", "Один «вау»-кадр в слоумо",
             "Звук: петличка или тишина", "Крючок снят и придуман заранее"]
    body = ('<div class="kicker">Бонус 1</div><h2>Чек-лист перед съёмкой</h2>'
            '<p class="muted" style="font-size:13px">Сделайте скриншот и проверяйте перед каждой съёмкой.</p>'
            + "".join(f'<div class="ck"><span class="bx"></span><span>{x}</span></div>' for x in items))
    page(body, "Бонусы")

    days = [("Снято на iPhone", "5 кадров вашего города в золотой час, в каждом — одно движение. Смонтируйте под музыку."),
            ("Движения", "Снимите 5 из 10 движений на одной локации. Склейки — на удары."),
            ("Свет", "Один кадр у окна: свет сбоку, в лицо и сзади. Покажите разницу."),
            ("Детали", "10 крупных планов одного места или продукта. Только детали — никаких общих планов."),
            ("Говорящая голова", "30 секунд о своей теме: свет сбоку, 2×, субтитры."),
            ("Переходы", "Рывок и перекрытие: «было / стало», «день / ночь»."),
            ("Мини-реклама", "Шот-лист из 12 кадров для знакомого бизнеса. Это ваше портфолио.")]
    body = ('<div class="kicker">Бонус 2</div><h2>Челлендж: 7 рилсов за 7 дней</h2>'
            + "".join(f'<div class="day"><div class="d">день<em>{i + 1}</em></div><div><b>{t}</b><p>{d}</p></div></div>' for i, (t, d) in enumerate(days)))
    page(body, "Бонусы")

    contact = (f'<div class="chip g" style="font-size:13px;padding:10px 14px">{HANDLE}</div>' if HANDLE else "")
    art = svg(450, 800,
              '<rect width="450" height="800" fill="url(#sky)"/>'
              '<circle cx="225" cy="600" r="150" fill="url(#sun)"/><circle cx="225" cy="600" r="54" fill="#FFE7B8"/>'
              '<rect x="0" y="640" width="450" height="160" fill="url(#sea)"/><rect width="450" height="800" fill="#000" opacity=".25"/>')
    body = (f'<div style="position:absolute;inset:0">{art}</div>'
            '<div style="position:absolute;left:34px;right:34px;top:120px">'
            '<div class="kicker" style="color:#F4CD8A">Финал</div>'
            '<div style="font:800 40px/1.05 Unbounded;color:#fff;margin-bottom:20px">Теперь —<br><span class="grad">снимать.</span></div>'
            '<p class="lead" style="color:#F2E6D6">Вы знаете больше, чем 90% людей с iPhone в кармане. Осталось одно — практика. '
            'Первые 10 роликов будут неидеальными, и это нормально. К тридцатому вы себя не узнаете.</p>'
            '<p style="color:#F2E6D6">Выкладывайте рилсы по этому курсу и отмечайте меня — лучшие покажу у себя. '
            'Хотите разбор своего видео или съёмку в Дубае — пишите в директ.</p>'
            + contact + '</div>'
            f'<div style="position:absolute;left:34px;right:34px;bottom:30px;font:600 9.5px/1.4 Manrope;color:rgba(255,255,255,.6)">'
            f'© «Кино на iPhone» · {AUTHOR}. Материал только для личного использования, перепродажа запрещена.</div>')
    page(body, bare=True)


def build():
    cover(); intro(); module1(); module2(); module3(); module4(); module5(); module6(); module7(); bonuses()
    total = len(PAGES)
    html = ("<!DOCTYPE html><html lang='ru'><head><meta charset='utf-8'><title>Кино на iPhone — мини-курс</title>"
            f"<style>{CSS}</style></head><body>{DEFS}" + "".join(PAGES).replace(TOTAL_MARK, f"{total:02d}") + "</body></html>")
    os.makedirs(os.path.join(HERE, "output"), exist_ok=True)
    out = os.path.join(HERE, "output", "kino-na-iphone.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(out, total, "страниц")


if __name__ == "__main__":
    build()
