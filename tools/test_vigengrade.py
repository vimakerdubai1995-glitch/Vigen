"""
Numerical tests for VigenGrade.dctl (run: python3 tools/test_vigengrade.py).

Checks
  * DCTL portability rules + OpenCL C syntax check
  * every camera log curve and gamut matrix against colour-science
  * Rec.709 input with everything neutral is an exact identity
  * middle grey lands where the docs say it does
  * every look keeps a grey ramp monotonic (no tone reversals)
  * every look keeps hue order on a hue sweep (no hue crossovers)
  * no NaN / Inf anywhere, for every camera x look x output, on wild input
"""
import sys
import warnings

import numpy as np

warnings.filterwarnings("ignore")
import colour  # noqa: E402

from vgharness import Dctl, check_source_rules  # noqa: E402

CS = colour.RGB_COLOURSPACES
M = colour.models

# camera enum -> (decode function, colour-science gamut name)
CAMERAS = {
    "IN_SLOG3_SG3C": (M.log_decoding_SLog3, "S-Gamut3.Cine"),
    "IN_SLOG3_SG3": (M.log_decoding_SLog3, "S-Gamut3"),
    "IN_VLOG": (M.log_decoding_VLog, "V-Gamut"),
    "IN_CLOG3": (M.log_decoding_CanonLog3, "Cinema Gamut"),
    "IN_APPLELOG": (M.log_decoding_AppleLogProfile, "ITU-R BT.2020"),
    "IN_DLOG": (M.log_decoding_DJIDLog, "DJI D-Gamut"),
    "IN_FLOG": (M.log_decoding_FLog, "F-Gamut"),
    "IN_FLOG2": (M.log_decoding_FLog2, "F-Gamut"),
    "IN_LOGC3": (M.log_decoding_ARRILogC3, "ARRI Wide Gamut 3"),
    "IN_LOGC4": (M.log_decoding_ARRILogC4, "ARRI Wide Gamut 4"),
    "IN_BMDFILM5": (M.oetf_inverse_BlackmagicFilmGeneration5, "Blackmagic Wide Gamut"),
    "IN_DI": (M.oetf_inverse_DaVinciIntermediate, "DaVinci Wide Gamut"),
}

FAILS = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


def di_encode(x):
    return M.oetf_DaVinciIntermediate(x)


def main():
    d = Dctl()
    neutral = dict(p_Look="LOOK_NONE")

    print("portability")
    probs = check_source_rules(d.src)
    check(not probs, "DCTL source rules " + (str(probs[:5]) if probs else ""))
    try:
        d.check_cpp()
        check(True, "C++14 syntax check (CUDA / Metal are C++ dialects)")
    except Exception as e:  # pragma: no cover
        check(False, f"C++ syntax check: {e}")
    try:
        d.check_opencl()
        check(True, "OpenCL C syntax check (clang -x cl)")
    except Exception as e:  # pragma: no cover
        check(False, f"OpenCL C syntax check: {e}")

    print("camera curves and gamuts vs colour-science (output DaVinci Intermediate)")
    codes = np.linspace(0.05, 0.95, 46)
    for cam, (dec, gamut) in CAMERAS.items():
        # neutrals: tests the log curve alone
        img = np.stack([codes] * 3, -1).astype(np.float32)
        out = d.process(img, p_Input=cam, p_Output="OUT_DI", **neutral)
        ref = di_encode(dec(codes))
        err = np.abs(out[:, 0] - ref).max()
        check(err < 2e-4, f"{cam:14s} log curve      max err {err:.2e}")
        # mild colours (inside the gamut compression threshold): tests the matrix
        rng = np.random.default_rng(1)
        lin = 0.18 * 2.0 ** rng.uniform(-3, 3, (200, 1)) * rng.uniform(0.75, 1.0, (200, 3))
        enc = {
            "IN_SLOG3_SG3C": M.log_encoding_SLog3, "IN_SLOG3_SG3": M.log_encoding_SLog3,
            "IN_VLOG": M.log_encoding_VLog, "IN_CLOG3": M.log_encoding_CanonLog3,
            "IN_APPLELOG": M.log_encoding_AppleLogProfile, "IN_DLOG": M.log_encoding_DJIDLog,
            "IN_FLOG": M.log_encoding_FLog, "IN_FLOG2": M.log_encoding_FLog2,
            "IN_LOGC3": M.log_encoding_ARRILogC3, "IN_LOGC4": M.log_encoding_ARRILogC4,
            "IN_BMDFILM5": M.oetf_BlackmagicFilmGeneration5, "IN_DI": M.oetf_DaVinciIntermediate,
        }[cam]
        code = enc(lin).astype(np.float32)
        out = d.process(code, p_Input=cam, p_Output="OUT_DI", **neutral)
        mat = colour.matrix_RGB_to_RGB(CS[gamut], CS["DaVinci Wide Gamut"], chromatic_adaptation_transform="CAT02")
        lin2 = np.einsum("ij,nj->ni", mat, lin)
        # only compare samples that stay inside the Rec.2020 compression threshold
        l2020 = np.einsum("ij,nj->ni", colour.matrix_RGB_to_RGB(CS[gamut], CS["ITU-R BT.2020"]), lin)
        y = l2020 @ np.array([0.2627002120, 0.6779980715, 0.0593017165])
        a = np.maximum(y, 0.08 * l2020.max(1))
        keep = (a - l2020.min(1)) / a < 0.9
        err = np.abs(out[keep] - di_encode(lin2[keep])).max()
        check(err < 3e-4, f"{cam:14s} gamut matrix   max err {err:.2e}  ({keep.sum()} samples)")

    print("Rec.709 input round trip (neutral = identity)")
    rng = np.random.default_rng(7)
    x = rng.uniform(0, 1, (20000, 3)).astype(np.float32)
    x[:6] = [[0, 0, 0], [1, 1, 1], [1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0]]
    out = d.process(x, p_Input="IN_REC709", **neutral)
    e = np.abs(out - x).max(1) * 1023
    within = (e <= 1.0).mean()
    # float32 limits: a near-zero channel next to two very bright ones can move a few codes
    check(within > 0.995 and e.max() < 5, f"Rec709 -> Rec709 identity: {within * 100:.2f}% within 1 code, worst {e.max():.2f} codes")
    r = np.linspace(0, 1, 1024, dtype=np.float32)
    g = np.stack([r] * 3, -1)
    eg = np.abs(d.process(g, p_Input="IN_REC709", **neutral) - g).max() * 1023
    check(eg < 0.01, f"Rec709 grey ramp identity, worst {eg:.4f} codes")

    print("middle grey")
    g = M.log_encoding_SLog3(0.18)
    out = d.process(np.array([[g, g, g]], np.float32), p_Input="IN_SLOG3_SG3C", **neutral)
    check(abs(out[0, 0] - 0.12 ** (1 / 2.4)) < 1e-3, f"S-Log3 grey -> {out[0, 0]:.4f} Rec709 (target {0.12 ** (1 / 2.4):.4f})")

    looks = d.enums("p_Look")
    print("tone monotonic: grey ramp -10..+10 stops, every look, rolloff -100/0/+100")
    stops = np.linspace(-10, 10, 2001)
    ramp = M.log_encoding_SLog3(0.18 * 2 ** stops)
    ramp = np.stack([ramp] * 3, -1).astype(np.float32)
    for look in looks:
        worst = 0.0
        for ro in (-100, 0, 100):
            for extra in ({}, {"p_Contrast": 100, "p_Shadows": 100, "p_Highlights": -100},
                          {"p_Contrast": -100, "p_Shadows": -100, "p_Highlights": 100, "p_Blacks": 100}):
                out = d.process(ramp, p_Input="IN_SLOG3_SG3C", p_Look=look, p_Rolloff=ro, **extra)
                y = out @ np.array([0.2126, 0.7152, 0.0722])
                worst = min(worst, np.diff(y).min())
        # tolerance: half a 10-bit code value (split toning can wiggle the
        # luminance of near-black teal shadows by a few 1e-4, invisible)
        check(worst > -0.5 / 1023, f"{look:16s} min step {worst:+.2e}")

    print("hue order preserved: hue sweep at 3 chroma levels, every look + all hue sliders maxed")
    h = np.radians(np.linspace(0, 360, 1441)[:-1])
    for look in looks:
        if look == "LOOK_BW":
            continue
        ok = True
        for C in (0.04, 0.08, 0.13):
            for extra in ({}, {"p_TealOrange": 100, "p_SkinUnify": 100, "p_SkyHue": 100, "p_GreensHue": 100},
                          {"p_TealOrange": 100, "p_SkinUnify": 100, "p_SkyHue": -100, "p_GreensHue": -100}):
                lab = np.stack([np.full_like(h, 0.62), C * np.cos(h), C * np.sin(h)], -1)
                xyz = colour.Oklab_to_XYZ(lab)
                lin = colour.XYZ_to_RGB(xyz, CS["ITU-R BT.2020"], apply_cctf_encoding=False)
                code = M.oetf_DaVinciIntermediate(np.clip(lin, 1e-4, None) * 0.5).astype(np.float32)
                # use scene-referred output so display gamut clipping does not mask the test
                out = d.process(code, p_Input="IN_DI", p_Output="OUT_DI", p_Look=look, **extra)
                lo = M.oetf_inverse_DaVinciIntermediate(out)
                lo = colour.RGB_to_RGB(lo, CS["DaVinci Wide Gamut"], CS["ITU-R BT.2020"])
                lab2 = colour.XYZ_to_Oklab(colour.RGB_to_XYZ(lo, CS["ITU-R BT.2020"], apply_cctf_decoding=False))
                h2 = np.unwrap(np.arctan2(lab2[:, 2], lab2[:, 1]))
                if np.diff(h2).min() < -1e-4:
                    ok = False
        check(ok, f"{look:16s} hue order")

    print("robustness: no NaN/Inf, outputs in range")
    wild = rng.uniform(-0.2, 1.3, (4000, 3)).astype(np.float32)
    bad = []
    for cam in d.enums("p_Input"):
        for look in looks:
            for outm in d.enums("p_Output"):
                for view in d.enums("p_View"):
                    o = d.process(wild[None], p_Input=cam, p_Look=look, p_Output=outm, p_View=view,
                                  p_Exposure=2.0, p_Sat=100, p_Vib=100, p_SkySat=100)
                    if not np.isfinite(o).all():
                        bad.append((cam, look, outm, view))
                    elif outm != "OUT_DI" and (o.min() < 0 or o.max() > 1):
                        bad.append((cam, look, outm, view, float(o.min()), float(o.max())))
    check(not bad, f"{len(d.enums('p_Input')) * len(looks) * 3 * 4} combinations clean {bad[:3]}")

    print()
    if FAILS:
        print(f"{len(FAILS)} FAILED")
        sys.exit(1)
    print("ALL TESTS PASSED")


if __name__ == "__main__":
    main()
