"""
Host harness for VigenGrade.dctl.

Compiles the very same .dctl file that Resolve loads into a native shared
library (C99, with a tiny shim that maps the DCTL built-ins to libm), so the
plugin can be tested numerically, rendered to images and baked into .cube
LUTs without DaVinci Resolve. It can also syntax-check the file as OpenCL C
(one of the three GPU back ends Resolve compiles DCTLs for).

Usage from Python:
    from vgharness import Dctl
    d = Dctl()                       # parses + compiles plugin/VigenGrade.dctl
    out = d.process(img, p_Input="IN_SLOG3_SG3C", p_Look="LOOK_GOLD", p_Exposure=0.5)
"""
from __future__ import annotations

import ctypes
import hashlib
import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DCTL_PATH = ROOT / "plugin" / "VigenGrade.dctl"
BUILD = ROOT / "build"

C_SHIM = r"""
#include <math.h>
#include <string.h>
typedef struct { float x, y, z; } float3;
static inline float3 make_float3(float a, float b, float c) { float3 r; r.x = a; r.y = b; r.z = c; return r; }
#define __DEVICE__ static inline
#define __CONSTANT__ static const
#define _powf powf
#define _logf logf
#define _log2f log2f
#define _log10f log10f
#define _expf expf
#define _exp2f exp2f
#define _fabs fabsf
#define _fmaxf fmaxf
#define _fminf fminf
#define _sqrtf sqrtf
#define _cosf cosf
#define _sinf sinf
#define _atan2f atan2f
#define _floorf floorf
static inline float _clampf(float x, float a, float b) { return fminf(fmaxf(x, a), b); }
static inline float _saturatef(float x) { return fminf(fmaxf(x, 0.0f), 1.0f); }
"""

CL_SHIM = r"""
#define __DEVICE__
#define __CONSTANT__ __constant
#define make_float3(a, b, c) ((float3)((a), (b), (c)))
#define _powf pow
#define _logf log
#define _log2f log2
#define _log10f log10
#define _expf exp
#define _exp2f exp2
#define _fabs fabs
#define _fmaxf fmax
#define _fminf fmin
#define _sqrtf sqrt
#define _cosf cos
#define _sinf sin
#define _atan2f atan2
#define _floorf floor
#define _clampf clamp
#define _saturatef(x) clamp((x), 0.0f, 1.0f)
"""


@dataclass
class UIParam:
    name: str
    label: str
    kind: str
    default: float
    minimum: float | None = None
    maximum: float | None = None
    step: float | None = None
    enums: list[str] = field(default_factory=list)
    enum_labels: list[str] = field(default_factory=list)


def _split_top(s: str) -> list[str]:
    """Split on commas that are not inside { }."""
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    out.append(cur.strip())
    return out


def parse_ui(src: str) -> list[UIParam]:
    params = []
    for m in re.finditer(r"^DEFINE_UI_PARAMS\((.*)\)\s*$", src, re.M):
        a = _split_top(m.group(1))
        name, label, kind = a[0], a[1], a[2]
        if kind == "DCTLUI_COMBO_BOX":
            enums = [e.strip() for e in a[4].strip("{} ").split(",")]
            labels = [e.strip() for e in a[5].strip("{} ").split(",")]
            assert len(enums) == len(labels), f"{name}: enum/label count mismatch"
            params.append(UIParam(name, label, kind, int(a[3]), enums=enums, enum_labels=labels))
        elif kind in ("DCTLUI_SLIDER_FLOAT", "DCTLUI_SLIDER_INT"):
            params.append(UIParam(name, label, kind, float(a[3]), float(a[4]), float(a[5]), float(a[6])))
        elif kind in ("DCTLUI_CHECK_BOX", "DCTLUI_VALUE_BOX"):
            params.append(UIParam(name, label, kind, float(a[3])))
        else:
            raise ValueError(f"unknown UI type {kind}")
    return params


def _strip_ui(src: str) -> str:
    return re.sub(r"^DEFINE_UI_PARAMS\(.*\)\s*$", "", src, flags=re.M)


def _decls(params: list[UIParam], opencl: bool) -> str:
    lines = []
    q = "__constant " if opencl else "static "
    for p in params:
        if p.kind == "DCTLUI_COMBO_BOX":
            lines.append("enum { " + ", ".join(p.enums) + " };")
            lines.append(f"{q}int {p.name} = {int(p.default)};")
        elif p.kind in ("DCTLUI_SLIDER_INT", "DCTLUI_CHECK_BOX"):
            lines.append(f"{q}int {p.name} = {int(p.default)};")
        else:
            lines.append(f"{q}float {p.name} = {p.default!r}f;")
    return "\n".join(lines)


def generate_c(src: str, params: list[UIParam]) -> str:
    setters_i = "\n".join(
        f'    if (!strcmp(n, "{p.name}")) {{ {p.name} = v; return 1; }}'
        for p in params if p.kind in ("DCTLUI_COMBO_BOX", "DCTLUI_SLIDER_INT", "DCTLUI_CHECK_BOX"))
    setters_f = "\n".join(
        f'    if (!strcmp(n, "{p.name}")) {{ {p.name} = v; return 1; }}'
        for p in params if p.kind in ("DCTLUI_SLIDER_FLOAT", "DCTLUI_VALUE_BOX"))
    resets = "\n".join(
        f"    {p.name} = {int(p.default) if p.kind != 'DCTLUI_SLIDER_FLOAT' else repr(p.default) + 'f'};"
        for p in params)
    return f"""{C_SHIM}
{_decls(params, opencl=False)}
#line 1 "VigenGrade.dctl"
{_strip_ui(src)}

int vg_set_int(const char* n, int v) {{
{setters_i}
    return 0;
}}
int vg_set_float(const char* n, float v) {{
{setters_f}
    return 0;
}}
void vg_reset(void) {{
{resets}
}}
void vg_process(const float* in, float* out, int w, int h) {{
    for (int y = 0; y < h; ++y)
        for (int x = 0; x < w; ++x) {{
            const float* p = in + 3 * (y * w + x);
            float3 r = transform(w, h, x, y, p[0], p[1], p[2]);
            float* o = out + 3 * (y * w + x);
            o[0] = r.x; o[1] = r.y; o[2] = r.z;
        }}
}}
"""


def generate_cl(src: str, params: list[UIParam]) -> str:
    return f"""{CL_SHIM}
{_decls(params, opencl=True)}
#line 1 "VigenGrade.dctl"
{_strip_ui(src)}

__kernel void vg_kernel(__global const float* in, __global float* out, int w, int h) {{
    int x = get_global_id(0), y = get_global_id(1);
    __global const float* p = in + 3 * (y * w + x);
    float3 r = transform(w, h, x, y, p[0], p[1], p[2]);
    out[3 * (y * w + x)] = r.x; out[3 * (y * w + x) + 1] = r.y; out[3 * (y * w + x) + 2] = r.z;
}}
"""


def check_source_rules(src: str) -> list[str]:
    """Portability rules for DCTL that a C compiler would not catch."""
    problems = []
    body = _strip_ui(src)
    code = re.sub(r"//.*", "", body)
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
    if any(ord(c) > 127 for c in src):
        problems.append("non-ASCII characters in file")
    if re.search(r"^\s*#\s*define", code, re.M):
        problems.append("#define used")
    for m in re.finditer(r"(?<![\w.])(\d+\.\d*|\.\d+)(?:[eE][-+]?\d+)?(?![\w.])", code):
        problems.append(f"float literal without f suffix: {m.group(0)}")
    for m in re.finditer(r"(?<![\w.])\d+[eE][-+]?\d+(?![fF\w])", code):
        problems.append(f"float literal without f suffix: {m.group(0)}")
    for p in parse_ui(src):
        for text in [p.label] + p.enum_labels:
            if re.search(r"[\"'(),#\\]", text):
                problems.append(f"risky character in UI label: {text!r}")
    return problems


class Dctl:
    def __init__(self, path: Path = DCTL_PATH, opt: str = "-O2"):
        self.path = Path(path)
        self.src = self.path.read_text()
        self.params = parse_ui(self.src)
        self.by_name = {p.name: p for p in self.params}
        BUILD.mkdir(exist_ok=True)
        csrc = generate_c(self.src, self.params)
        h = hashlib.sha1(csrc.encode()).hexdigest()[:12]
        cfile = BUILD / f"vg_{h}.c"
        sofile = BUILD / f"vg_{h}.so"
        if not sofile.exists():
            cfile.write_text(csrc)
            cmd = ["gcc", "-std=c99", opt, "-shared", "-fPIC", "-Wall", "-Wextra",
                   "-Werror=double-promotion", "-Werror=float-conversion",
                   "-Wno-unused-parameter", "-Wno-unused-function", "-Wno-unused-variable",
                   "-o", str(sofile), str(cfile), "-lm"]
            subprocess.run(cmd, check=True)
        self.lib = ctypes.CDLL(str(sofile))
        self.lib.vg_set_int.argtypes = [ctypes.c_char_p, ctypes.c_int]
        self.lib.vg_set_float.argtypes = [ctypes.c_char_p, ctypes.c_float]
        self.lib.vg_process.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_int]

    # -- parameters ---------------------------------------------------------
    def set(self, **kw):
        self.lib.vg_reset()
        for k, v in kw.items():
            p = self.by_name[k]
            if p.kind == "DCTLUI_COMBO_BOX":
                idx = p.enums.index(v) if isinstance(v, str) else int(v)
                ok = self.lib.vg_set_int(k.encode(), idx)
            elif p.kind in ("DCTLUI_SLIDER_INT", "DCTLUI_CHECK_BOX"):
                ok = self.lib.vg_set_int(k.encode(), int(v))
            else:
                ok = self.lib.vg_set_float(k.encode(), float(v))
            assert ok, k

    def enums(self, name: str) -> list[str]:
        return self.by_name[name].enums

    def labels(self, name: str) -> list[str]:
        return self.by_name[name].enum_labels

    # -- processing -----------------------------------------------------------
    def process(self, img: np.ndarray, **params) -> np.ndarray:
        """img: (..., 3) float array of code values. Returns same shape."""
        self.set(**params)
        a = np.ascontiguousarray(img, dtype=np.float32)
        shape = a.shape
        if a.ndim == 2:
            a = a[None]
        h, w = a.shape[0], a.reshape(a.shape[0], -1, 3).shape[1]
        a = a.reshape(h, w, 3)
        out = np.empty_like(a)
        self.lib.vg_process(a.ctypes.data, out.ctypes.data, w, h)
        return out.reshape(shape)

    # -- C++ syntax check (CUDA and Metal are C++ dialects) ----------------------
    def check_cpp(self) -> None:
        f = BUILD / "vg_check.cpp"
        f.write_text(generate_c(self.src, self.params))
        subprocess.run(["g++", "-std=c++14", "-fsyntax-only", "-Wall", "-Werror", "-Wno-unused-function",
                        "-Wno-unused-variable", "-Wno-unused-but-set-variable", str(f)], check=True)

    # -- OpenCL syntax check ----------------------------------------------------
    def check_opencl(self) -> None:
        clsrc = generate_cl(self.src, self.params)
        f = BUILD / "vg_check.cl"
        f.write_text(clsrc)
        subprocess.run(["clang", "-x", "cl", "-cl-std=CL1.2", "-Xclang", "-finclude-default-header",
                        "-fsyntax-only", "-Werror", "-Wno-unused-function", str(f)], check=True)
