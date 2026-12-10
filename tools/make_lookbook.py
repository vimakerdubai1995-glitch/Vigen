"""
Render a look book: sample pictures turned into simulated S-Log3 camera
footage, then graded with every look of VigenGrade.dctl.

    python3 tools/make_lookbook.py [out.jpg]

The sample photos come from scikit-image (public domain / CC0). They are
display images, so they are first "un-rendered" to scene light by the
plugin's own Rec.709 input path, then encoded as Sony S-Log3 / S-Gamut3.Cine,
exactly like footage from the camera would arrive in Resolve.
"""
import sys
import warnings
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

warnings.filterwarnings("ignore")
import colour  # noqa: E402
from skimage import data, transform  # noqa: E402

from vgharness import Dctl  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CS = colour.RGB_COLOURSPACES


def to_slog3(d: Dctl, img709: np.ndarray, stops: float = 0.0) -> np.ndarray:
    di = d.process(img709, p_Input="IN_REC709", p_Look="LOOK_NONE", p_Output="OUT_DI")
    lin_dwg = colour.models.oetf_inverse_DaVinciIntermediate(di) * 2.0 ** stops
    lin = colour.RGB_to_RGB(lin_dwg, CS["DaVinci Wide Gamut"], CS["S-Gamut3.Cine"])
    return colour.models.log_encoding_SLog3(lin).astype(np.float32)


def thumb(img: np.ndarray, w: int) -> np.ndarray:
    h = int(round(img.shape[0] * w / img.shape[1]))
    return transform.resize(img, (h, w), anti_aliasing=True).astype(np.float32)


def samples(w: int) -> list[tuple[str, np.ndarray]]:
    out = []
    for name, im in (("portrait", data.astronaut()), ("sky", data.rocket()), ("warm", data.coffee())):
        a = im[..., :3].astype(np.float32) / 255.0
        if name == "sky":
            a = a[:, 40:-40]
        out.append((name, thumb(a, w)))
    return out


def label(img: Image.Image, text: str, size: int = 18) -> Image.Image:
    font = ImageFont.load_default(size=size)
    bar = Image.new("RGB", (img.width, size + 12), (18, 18, 20))
    ImageDraw.Draw(bar).text((8, 5), text, fill=(235, 235, 235), font=font)
    out = Image.new("RGB", (img.width, img.height + bar.height))
    out.paste(bar, (0, 0))
    out.paste(img, (0, bar.height))
    return out


def main(dst: Path):
    d = Dctl()
    W = 300
    looks = d.enums("p_Look")
    names = d.labels("p_Look")
    rows = []
    for _, img in samples(W):
        log = to_slog3(d, img)
        tiles = [label(Image.fromarray((np.clip(log, 0, 1) * 255).astype(np.uint8)), "S-Log3 original")]
        for lk, nm in zip(looks, names):
            o = d.process(log, p_Input="IN_SLOG3_SG3C", p_Look=lk)
            tiles.append(label(Image.fromarray((np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8)), nm))
        rows.append(tiles)
    cols = 4
    flat = [t for r in rows for t in r]
    per_row = len(rows[0])
    tw, th = W, max(t.height for t in flat)
    gap = 6
    nlines = sum((per_row + cols - 1) // cols for _ in rows)
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * gap, nlines * (th + gap) + gap + 40), (10, 10, 12))
    ImageDraw.Draw(sheet).text((gap, 10), "VIGEN GRADE - looks on simulated Sony S-Log3 footage",
                               fill=(255, 255, 255), font=ImageFont.load_default(size=22))
    y = 40
    for r in rows:
        for i, t in enumerate(r):
            if i and i % cols == 0:
                y += th + gap
            sheet.paste(t, (gap + (i % cols) * (tw + gap), y))
        y += th + gap
    dst.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dst, quality=90)
    print("wrote", dst, sheet.size)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "lookbook.jpg")
