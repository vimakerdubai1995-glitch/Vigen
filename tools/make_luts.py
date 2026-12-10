"""
Bake VigenGrade.dctl looks into 33-point .cube LUTs for DaVinci Resolve
(free version: DCTLs need Resolve Studio, LUTs work everywhere).

    python3 tools/make_luts.py                    # default packs
    python3 tools/make_luts.py IN_DLOG IN_APPLELOG   # extra camera packs

Every LUT is the exact same math as the DCTL with that look at 100% and all
sliders at 0, Rec.709 Gamma 2.4 output.
"""
import sys
from pathlib import Path

import numpy as np

from vgharness import Dctl

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "luts" / "Vigen Grade"
SIZE = 33

# camera enum -> folder name (folders show as sub menus in Resolve's LUT list)
PACKS = {
    "IN_DI": "1 DaVinci Intermediate input",
    "IN_SLOG3_SG3C": "2 Sony S-Log3 SGamut3Cine input",
    "IN_REC709": "3 Rec709 input",
}
EXTRA_NAMES = {
    "IN_SLOG3_SG3": "Sony S-Log3 SGamut3 input",
    "IN_VLOG": "Panasonic V-Log input",
    "IN_CLOG3": "Canon C-Log3 input",
    "IN_APPLELOG": "Apple Log input",
    "IN_DLOG": "DJI D-Log input",
    "IN_FLOG": "Fujifilm F-Log input",
    "IN_FLOG2": "Fujifilm F-Log2 input",
    "IN_LOGC3": "ARRI LogC3 input",
    "IN_LOGC4": "ARRI LogC4 input",
    "IN_BMDFILM5": "Blackmagic Film Gen5 input",
}


def lattice(n: int) -> np.ndarray:
    v = np.linspace(0.0, 1.0, n, dtype=np.float32)
    b, g, r = np.meshgrid(v, v, v, indexing="ij")  # .cube order: red changes fastest
    return np.stack([r, g, b], -1).reshape(-1, 3)


def write_cube(path: Path, title: str, rgb: np.ndarray, comments: list[str]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="\n") as f:
        f.write(f'TITLE "{title}"\n')
        for c in comments:
            f.write(f"# {c}\n")
        f.write(f"LUT_3D_SIZE {SIZE}\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n")
        np.savetxt(f, np.clip(rgb, 0.0, 1.0), fmt="%.4f")


def main(extra: list[str]):
    d = Dctl()
    grid = lattice(SIZE)
    looks = d.enums("p_Look")
    names = d.labels("p_Look")
    cams = dict(PACKS)
    for e in extra:
        cams[e] = EXTRA_NAMES[e]
    cam_labels = dict(zip(d.enums("p_Input"), d.labels("p_Input")))
    for cam, folder in cams.items():
        for i, (look, name) in enumerate(zip(looks, names)):
            if cam == "IN_REC709" and look == "LOOK_NONE":
                continue  # identity, useless as a LUT
            out = d.process(grid, p_Input=cam, p_Look=look, p_Output="OUT_REC709")
            nice = name.replace(" - ", " ").replace("-", " ")
            fname = f"Vigen {i:02d} {nice}.cube"
            write_cube(OUT / folder / fname, f"Vigen Grade - {name} - {cam_labels[cam]} to Rec709",
                       out, ["Vigen Grade v1.0 - baked from plugin/VigenGrade.dctl",
                             f"Input: {cam_labels[cam]}   Output: Rec709 Gamma 2.4",
                             f"Look: {name} at 100 percent, all sliders 0"])
        print("wrote", OUT / folder)


if __name__ == "__main__":
    main(sys.argv[1:])
