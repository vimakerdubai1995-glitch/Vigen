"""
Tests for the free-Resolve Fuse version (fuse/VigenGrade.fuse + Edit page
template). Run:  python3 tools/test_fuse.py

  1. the files in fuse/ are up to date with plugin/VigenGrade.dctl
  2. Lua syntax (luac) of the .fuse; the .fuse and the .setting are loaded
     with a mock of the Fusion API (tools/fuse_mock.lua): controls, combo
     items, defaults and kernel parameters must match the .dctl
  3. the GPU kernel inside the .fuse compiles as C99, C++14 and OpenCL C
  4. the kernel gives the same pixels as the .dctl for random settings
"""
from __future__ import annotations

import ctypes
import hashlib
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_fuse  # noqa: E402
from vgharness import BUILD, C_SHIM, DCTL_PATH, ROOT, Dctl, parse_ui  # noqa: E402

FAILS: list[str] = []


def check(ok: bool, msg: str) -> None:
    print(("  ok   " if ok else "  FAIL ") + msg)
    if not ok:
        FAILS.append(msg)


def fuse_parts(text: str) -> tuple[str, str]:
    p = re.search(r"VigenGradeParams = \[\[\n(.*?)\]\]", text, re.S).group(1)
    k = re.search(r"VigenGradeKernel = \[==\[\n(.*?)\]==\]", text, re.S).group(1)
    return p, k


KERNEL_C_SHIM = r"""
typedef struct { float x, y, z, w; } float4;
static inline float4 make_float4(float a, float b, float c, float d) { float4 r; r.x = a; r.y = b; r.z = c; r.w = d; return r; }
typedef struct { int w, h; float* data; } VGTex;
#define __KERNEL__
#define __CONSTANTREF__ const
#define __TEXTURE2D__ const VGTex*
#define __TEXTURE2D_WRITE__ VGTex*
static int vg_gx, vg_gy;
#define DEFINE_KERNEL_ITERATORS_XY(a, b) int a = vg_gx; int b = vg_gy
static inline float4 _tex2DVecN(const VGTex* t, int x, int y, int order)
{
    const float* p = t->data + 4 * (y * t->w + x);
    (void)order;
    return make_float4(p[0], p[1], p[2], p[3]);
}
static inline void _tex2DVec4Write(VGTex* t, int x, int y, float4 v)
{
    float* p = t->data + 4 * (y * t->w + x);
    p[0] = v.x; p[1] = v.y; p[2] = v.z; p[3] = v.w;
}
"""

KERNEL_CL_SHIM = r"""
#define __DEVICE__
#define __KERNEL__ __kernel
#define __CONSTANTREF__ __constant
#define __TEXTURE2D__ __read_only image2d_t
#define __TEXTURE2D_WRITE__ __write_only image2d_t
#define DEFINE_KERNEL_ITERATORS_XY(a, b) int a = (int)get_global_id(0); int b = (int)get_global_id(1)
#define _tex2DVecN(t, x, y, o) read_imagef((t), (int2)((x), (y)))
#define _tex2DVec4Write(t, x, y, v) write_imagef((t), (int2)((x), (y)), (v))
#define make_float3(a, b, c) ((float3)((a), (b), (c)))
#define make_float4(a, b, c, d) ((float4)((a), (b), (c), (d)))
#define _powf pow
#define _log2f log2
#define _expf exp
#define _exp2f exp2
#define _fabs fabs
#define _fmaxf fmax
#define _fminf fmin
#define _sqrtf sqrt
#define _cosf cos
#define _sinf sin
#define _atan2f atan2
#define _clampf clamp
#define _saturatef(x) clamp((x), 0.0f, 1.0f)
"""


def kernel_c(params_block: str, kernel: str) -> str:
    return f"""{C_SHIM}
{KERNEL_C_SHIM}
typedef struct {{
{params_block}}} VigenGradeParams;
#line 1 "VigenGrade.fuse kernel"
{kernel}
void vg_run(const VigenGradeParams* P, float* in, float* out)
{{
    VGTex s, d;
    s.w = d.w = P->width; s.h = d.h = P->height; s.data = in; d.data = out;
    for (vg_gy = 0; vg_gy < P->height; ++vg_gy)
        for (vg_gx = 0; vg_gx < P->width; ++vg_gx)
            VigenGradeKernel(P, &s, &d);
}}
"""


def main() -> None:
    src = DCTL_PATH.read_text()
    ui = {p.name: p for p in parse_ui(src)}
    fuse_text = make_fuse.FUSE_PATH.read_text()
    setting_text = make_fuse.SETTING_PATH.read_text()

    print("generated files up to date")
    check(fuse_text == make_fuse.build_fuse(src), "fuse/VigenGrade.fuse matches the .dctl (run tools/make_fuse.py)")
    check(setting_text == make_fuse.build_setting(src), "fuse/Vigen Grade.setting matches the .dctl")
    check(all(ord(c) < 128 for c in fuse_text + setting_text), "ASCII only")

    print("Lua: syntax and mock Fusion API")
    r = subprocess.run(["luac5.1", "-p", str(make_fuse.FUSE_PATH)], capture_output=True, text=True)
    check(r.returncode == 0, "luac -p VigenGrade.fuse " + r.stderr.strip())
    r = subprocess.run(["luajit", str(ROOT / "tools" / "fuse_mock.lua"),
                        str(make_fuse.FUSE_PATH), str(make_fuse.SETTING_PATH)],
                       capture_output=True, text=True)
    check(r.returncode == 0 and r.stdout.rstrip().endswith("DONE"), "mock run of Create/Process + template load " + r.stderr.strip())
    rows = [line.split("\t") for line in r.stdout.splitlines()]

    reg = [x for x in rows if x[0] == "REGISTER"]
    check(reg == [["REGISTER", "VigenGrade", "Vigen Grade"]], f"registered as Fuse.VigenGrade {reg}")

    inputs = {x[1]: x for x in rows if x[0] == "INPUT"}
    combos: dict[str, list[str]] = {}
    for x in rows:
        if x[0] == "COMBO":
            combos.setdefault(x[1], []).append(x[3])
    params = {x[1]: x for x in rows if x[0] == "PARAM"}

    expected_ids = {iid for _, iid in make_fuse.FIELDS.values()} | {"Input"}
    check(set(inputs) == expected_ids, "one Fusion control per DCTL control")
    bad = []
    for name, (field, iid) in make_fuse.FIELDS.items():
        p, inp = ui[name], inputs.get(iid)
        if inp is None:
            bad.append(iid)
            continue
        _, _, label, dtype, control, default, lo, hi = inp
        if label != p.label or dtype != "Number" or float(default) != p.default:
            bad.append(f"{iid}: label/default")
        if p.kind == "DCTLUI_COMBO_BOX":
            if control != "ComboControl" or combos.get(iid) != p.enum_labels:
                bad.append(f"{iid}: combo items")
            if float(lo) != 0 or float(hi) != len(p.enums) - 1:
                bad.append(f"{iid}: combo range")
        else:
            if control != "SliderControl" or float(lo) != p.minimum or float(hi) != p.maximum:
                bad.append(f"{iid}: slider range")
        pv = params.get(field)
        if pv is None or float(pv[3]) != p.default:
            bad.append(f"{field}: kernel param default")
    check(not bad, f"labels, combo items, ranges and defaults match the .dctl {bad}")
    check(params.get("width", [0, 0, 0, ""])[3] == "64" and params.get("height", [0, 0, 0, ""])[3] == "36"
          and params.get("srcCompOrder", [0, 0, 0, ""])[3] == "15", "image size and channel order passed to kernel")

    tools = [x for x in rows if x[0] == "TOOL"]
    check(tools == [["TOOL", "VigenGrade1", "Fuse.VigenGrade"]], f"template wraps Fuse.VigenGrade {tools}")
    macro = [x for x in rows if x[0] == "MACRO"]
    check(macro == [["MACRO", "VigenGrade", "MacroOperator"]], "template is a MacroOperator")
    inst = {x[1]: x for x in rows if x[0] == "INST"}
    outs = {x[1]: x for x in rows if x[0] == "INSTOUT"}
    check(inst.get("MainInput1", [None] * 4)[2:4] == ["VigenGrade1", "Input"], "MainInput1 -> image input")
    check(outs.get("MainOutput1", [None] * 4)[2:4] == ["VigenGrade1", "Output"], "MainOutput1 -> image output")
    by_id = {iid: name for name, (_, iid) in make_fuse.FIELDS.items()}
    bad = []
    published = set()
    for key, x in inst.items():
        if key == "MainInput1":
            continue
        _, _, op, source, label, default = x
        published.add(source)
        p = ui.get(by_id.get(source, ""), None)
        if op != "VigenGrade1" or p is None or label != p.label or float(default) != p.default:
            bad.append(key)
    check(not bad and published == expected_ids - {"Input"}, f"every control published with its name and default {bad}")

    print("GPU kernel: compiles as C99, C++14, OpenCL C")
    pblock, kernel = fuse_parts(fuse_text)
    csrc = kernel_c(pblock, kernel)
    BUILD.mkdir(exist_ok=True)
    h = hashlib.sha1(csrc.encode()).hexdigest()[:12]
    cfile, sofile = BUILD / f"vgk_{h}.c", BUILD / f"vgk_{h}.so"
    cfile.write_text(csrc)
    r = subprocess.run(["gcc", "-std=c99", "-O2", "-shared", "-fPIC", "-Wall", "-Wextra",
                        "-Werror=double-promotion", "-Werror=float-conversion", "-Wno-unused-parameter",
                        "-Wno-unused-function", "-o", str(sofile), str(cfile), "-lm"],
                       capture_output=True, text=True)
    check(r.returncode == 0, "C99 " + r.stderr.strip()[:2000])
    cpp = BUILD / "vgk_check.cpp"
    cpp.write_text(csrc)
    r = subprocess.run(["g++", "-std=c++14", "-fsyntax-only", "-Wall", "-Werror", "-Wno-unused-function",
                        "-Wno-unused-variable", "-Wno-unused-but-set-variable", str(cpp)],
                       capture_output=True, text=True)
    check(r.returncode == 0, "C++14 " + r.stderr.strip()[:2000])
    cl = BUILD / "vgk_check.cl"
    cl.write_text(f"{KERNEL_CL_SHIM}\ntypedef struct {{\n{pblock}}} VigenGradeParams;\n{kernel}")
    r = subprocess.run(["clang", "-x", "cl", "-cl-std=CL1.2", "-Xclang", "-finclude-default-header",
                        "-fsyntax-only", "-Werror", "-Wno-unused-function", str(cl)],
                       capture_output=True, text=True)
    check(r.returncode == 0, "OpenCL C " + r.stderr.strip()[:2000])
    if FAILS:
        finish()

    print("GPU kernel gives the same pixels as the DCTL")
    fields = re.findall(r"(int|float)\s+(\w+);", pblock)

    class P(ctypes.Structure):
        _fields_ = [(n, ctypes.c_int if t == "int" else ctypes.c_float) for t, n in fields]

    lib = ctypes.CDLL(str(sofile))
    lib.vg_run.argtypes = [ctypes.POINTER(P), ctypes.c_void_p, ctypes.c_void_p]
    d = Dctl()

    rng = np.random.default_rng(7)
    W, H = 48, 32
    img = rng.uniform(-0.02, 1.02, (H, W, 3)).astype(np.float32)
    img[0, :, :] = np.linspace(0, 1, W)[:, None]  # grey ramp row
    rgba = np.concatenate([img, rng.uniform(0, 1, (H, W, 1)).astype(np.float32)], axis=2)

    worst, alpha_ok = 0.0, True
    n_cases = 0
    for case in range(140):
        kw, pv = {}, P()
        for name, (field, _) in make_fuse.FIELDS.items():
            p = ui[name]
            if p.kind == "DCTLUI_COMBO_BOX":
                v = int(rng.integers(0, len(p.enums))) if case else int(p.default)
                kw[name] = v
                setattr(pv, field, v)
            else:
                v = float(np.float32(rng.uniform(p.minimum, p.maximum))) if (case and rng.uniform() < 0.5) else p.default
                kw[name] = v
                setattr(pv, field, v)
        pv.width, pv.height, pv.srcCompOrder = W, H, 15
        ref = d.process(img, **kw)
        src = np.ascontiguousarray(rgba)
        out = np.zeros_like(src)
        lib.vg_run(ctypes.byref(pv), src.ctypes.data, out.ctypes.data)
        worst = max(worst, float(np.max(np.abs(out[..., :3] - ref))))
        alpha_ok &= bool(np.array_equal(out[..., 3], src[..., 3]))
        n_cases += 1
    check(worst == 0.0, f"{n_cases} random settings (all cameras, looks, outputs, views), max difference {worst:.2e}")
    check(alpha_ok, "alpha passes through unchanged")
    finish()


def finish() -> None:
    print()
    if FAILS:
        print(f"{len(FAILS)} FAILED")
        sys.exit(1)
    print("ALL FUSE TESTS PASSED")
    sys.exit(0)


if __name__ == "__main__":
    main()
