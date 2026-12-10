"""Render the helper views (split, false colour, skin mask) for the docs."""
import sys
import warnings
from pathlib import Path

import numpy as np
from PIL import Image

warnings.filterwarnings("ignore")
from make_lookbook import Dctl, label, samples, to_slog3  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def main(dst: Path):
    d = Dctl()
    W = 460
    imgs = samples(W)
    portrait = to_slog3(d, imgs[0][1], stops=0.7)   # a bit over exposed on purpose
    views = [
        ("Before and After Split", dict(p_View="VIEW_SPLIT", p_Look="LOOK_GOLD")),
        ("False Color Exposure Check", dict(p_View="VIEW_FALSE", p_Look="LOOK_GOLD")),
        ("Skin Tone Mask", dict(p_View="VIEW_SKIN", p_Look="LOOK_GOLD")),
    ]
    tiles = []
    for name, kw in views:
        o = d.process(portrait, p_Input="IN_SLOG3_SG3C", **kw)
        tiles.append(label(Image.fromarray((np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8)), name))
    sheet = Image.new("RGB", (len(tiles) * W + (len(tiles) - 1) * 6, tiles[0].height), (10, 10, 12))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i * (W + 6), 0))
    dst.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dst, quality=90)
    print("wrote", dst, sheet.size)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "views.jpg")
