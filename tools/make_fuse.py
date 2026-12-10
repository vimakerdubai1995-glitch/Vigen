"""
Build the free-Resolve version of Vigen Grade from plugin/VigenGrade.dctl.

DCTL files only load in DaVinci Resolve Studio. Fusion "Fuses" run in the
free version too, and a Fuse can carry a GPU kernel written in the same DCTL
dialect. This script copies the shared core of VigenGrade.dctl (everything
between the VG CORE markers) into:

  fuse/VigenGrade.fuse         Fusion tool with all the sliders
                               (Fusion page: MediaIn -> Vigen Grade -> MediaOut)
  fuse/Vigen Grade.setting     Edit page effect template that wraps the Fuse,
                               so it can be dropped on a clip or an
                               Adjustment Clip like any other effect

Both outputs are generated; edit the .dctl and run this script again:
    python3 tools/make_fuse.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from vgharness import DCTL_PATH, ROOT, parse_ui  # noqa: E402

FUSE_DIR = ROOT / "fuse"
FUSE_PATH = FUSE_DIR / "VigenGrade.fuse"
SETTING_PATH = FUSE_DIR / "Vigen Grade.setting"

KERNEL = "VigenGradeKernel"
PARAMS = "VigenGradeParams"

# DCTL parameter -> (VGUI field, Fusion input id)
FIELDS = {
    "p_Input": ("cam", "Camera"),
    "p_Look": ("look", "Look"),
    "p_Output": ("outmode", "OutputMode"),
    "p_View": ("view", "View"),
    "p_Strength": ("strength", "Strength"),
    "p_Exposure": ("exposure", "Exposure"),
    "p_Temp": ("temp", "Temperature"),
    "p_Tint": ("tint", "Tint"),
    "p_Contrast": ("contrast", "Contrast"),
    "p_Highlights": ("highlights", "Highlights"),
    "p_Shadows": ("shadows", "Shadows"),
    "p_Blacks": ("blacks", "Blacks"),
    "p_Rolloff": ("rolloff", "Rolloff"),
    "p_Sat": ("sat", "Saturation"),
    "p_Vib": ("vib", "Vibrance"),
    "p_Density": ("density", "Density"),
    "p_TealOrange": ("tealorange", "TealOrange"),
    "p_ShTone": ("shtone", "SplitShadows"),
    "p_HiTone": ("hitone", "SplitHighlights"),
    "p_SkinUnify": ("skinunify", "SkinUnify"),
    "p_SkinBright": ("skinbright", "SkinBrightness"),
    "p_SkySat": ("skysat", "SkySeaSaturation"),
    "p_SkyHue": ("skyhue", "SkySeaHue"),
    "p_SkyDepth": ("skydepth", "SkySeaDepth"),
    "p_GreensHue": ("greenshue", "GreensHue"),
    "p_Fade": ("fade", "Fade"),
    "p_SplitPos": ("splitpos", "SplitPosition"),
}

# Inspector layout: (group title or None for top level, [DCTL params])
LAYOUT = [
    (None, ["p_Input", "p_Look", "p_Strength"]),
    ("Exposure - White Balance", ["p_Exposure", "p_Temp", "p_Tint"]),
    ("Tone", ["p_Contrast", "p_Highlights", "p_Shadows", "p_Blacks", "p_Rolloff"]),
    ("Color", ["p_Sat", "p_Vib", "p_Density", "p_TealOrange"]),
    ("Split Toning", ["p_ShTone", "p_HiTone"]),
    ("Skin", ["p_SkinUnify", "p_SkinBright"]),
    ("Sky - Sea - Greens", ["p_SkySat", "p_SkyHue", "p_SkyDepth", "p_GreensHue"]),
    ("Finish - Output - View", ["p_Fade", "p_Output", "p_View", "p_SplitPos"]),
]

COMBO_ENUM_PREFIX = {"p_Input": "cam", "p_Look": "look", "p_Output": "outmode", "p_View": "view"}


def extract_core(src: str) -> str:
    m = re.search(r"// ==== VG CORE BEGIN ====[^\n]*\n(.*?)// ==== VG CORE END ====", src, re.S)
    if not m:
        raise SystemExit("VG CORE markers not found in VigenGrade.dctl")
    return m.group(1).rstrip() + "\n"


def vgui_fields(core: str) -> list[tuple[str, str]]:
    """(type, name) of every VGUI member, in declaration order."""
    m = re.search(r"typedef struct\s*\{([^}]*)\}\s*VGUI;", core)
    if not m:
        raise SystemExit("VGUI struct not found")
    out = []
    for decl in m.group(1).split(";"):
        decl = decl.strip()
        if not decl:
            continue
        typ, names = decl.split(None, 1)
        out += [(typ, n.strip()) for n in names.split(",")]
    return out


def check_combo_mapping(src: str, params) -> None:
    """The Fuse passes the combo index straight through, so transform() must
    map enum number i to the integer i."""
    for p in params:
        if p.kind != "DCTLUI_COMBO_BOX":
            continue
        field = COMBO_ENUM_PREFIX[p.name]
        for i, enum in enumerate(p.enums):
            m = re.search(rf"{p.name} == {enum}\) U\.{field} = (\d+);", src)
            if m:
                assert int(m.group(1)) == i, f"{enum} maps to {m.group(1)}, expected {i}"
            else:  # the default branch: U.field = N; with no enum test
                d = re.search(rf"U\.{field} = (\d+);\n", src)
                assert d and int(d.group(1)) == i, f"{enum}: no mapping found"


def lua_str(s: str) -> str:
    assert not re.search(r'["\\\n]', s), s
    return f'"{s}"'


def num(v: float) -> str:
    return repr(float(v))


def build_fuse(src: str) -> str:
    params = {p.name: p for p in parse_ui(src)}
    assert set(params) == set(FIELDS), set(params) ^ set(FIELDS)
    assert sorted(sum((g for _, g in LAYOUT), [])) == sorted(FIELDS)
    check_combo_mapping(src, params.values())
    core = extract_core(src)
    fields = vgui_fields(core)
    assert [f for _, f in fields] == [FIELDS[n][0] for n in FIELDS], "VGUI order differs from FIELDS"
    assert "]==]" not in core

    # parameter block shared by Lua and the kernel
    pblock = "\n".join(f"    {t} {n};" for t, n in fields)
    pblock += "\n    int width;\n    int height;\n    int srcCompOrder;\n"

    copy = "\n".join(f"        U.{n} = params->{n};" for _, n in fields)

    # controls
    create = []
    for group, names in LAYOUT:
        ind = "    "
        if group:
            create.append(f'    self:BeginControlNest({lua_str(group)}, {lua_str(group.replace(" - ", "").replace(" ", ""))}, true, {{}})')
            ind = "        "
        for n in names:
            p = params[n]
            field, iid = FIELDS[n]
            var = "In" + iid
            if p.kind == "DCTLUI_COMBO_BOX":
                lines = [f"{ind}{var} = self:AddInput({lua_str(p.label)}, {lua_str(iid)}, {{",
                         f'{ind}    LINKID_DataType = "Number",',
                         f'{ind}    INPID_InputControl = "ComboControl",',
                         f"{ind}    INP_Default = {num(p.default)},",
                         f"{ind}    INP_Integer = true,",
                         f"{ind}    INP_MinAllowed = 0.0,",
                         f"{ind}    INP_MaxAllowed = {num(len(p.enums) - 1)},"]
                lines += [f"{ind}    {{ CCS_AddString = {lua_str(lab)} }}," for lab in p.enum_labels]
                lines += [f"{ind}}})"]
            else:
                bipolar = p.minimum < 0.0 < p.maximum
                prec = 2 if p.step < 1.0 else 0
                lines = [f"{ind}{var} = self:AddInput({lua_str(p.label)}, {lua_str(iid)}, {{",
                         f'{ind}    LINKID_DataType = "Number",',
                         f'{ind}    INPID_InputControl = "SliderControl",',
                         f"{ind}    INP_Default = {num(p.default)},",
                         f"{ind}    INP_MinScale = {num(p.minimum)},",
                         f"{ind}    INP_MaxScale = {num(p.maximum)},",
                         f"{ind}    INP_MinAllowed = {num(p.minimum)},",
                         f"{ind}    INP_MaxAllowed = {num(p.maximum)},",
                         f"{ind}    IC_DisplayedPrecision = {prec},"]
                if bipolar:
                    lines.append(f"{ind}    ICD_Center = 0.0,")
                lines.append(f"{ind}}})")
            create += lines
        if group:
            create.append("    self:EndControlNest()")
        create.append("")
    create_src = "\n".join(create).rstrip() + "\n"

    setp = []
    for n in FIELDS:
        p = params[n]
        field, iid = FIELDS[n]
        if p.kind == "DCTLUI_COMBO_BOX":
            setp.append(f"        params.{field} = ival(In{iid}, req)")
        else:
            setp.append(f"        params.{field} = In{iid}:GetValue(req).Value")
    setp_src = "\n".join(setp)

    return f'''--[[
    VIGEN GRADE  -  Fusion Fuse version (works in the FREE DaVinci Resolve)

    Same color science and controls as plugin/VigenGrade.dctl (Resolve Studio),
    running as a GPU kernel inside Fusion.

    Install: copy this file to the Fusion "Fuses" folder and restart Resolve
      macOS:   ~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Fuses/
      Windows: %APPDATA%\\Blackmagic Design\\DaVinci Resolve\\Support\\Fusion\\Fuses\\
      Linux:   ~/.local/share/DaVinciResolve/Fusion/Fuses/

    Use: Fusion page -> MediaIn1 -> Vigen Grade -> MediaOut1
         or the Edit page effect "Vigen Grade" (fuse/Vigen Grade.setting).

    GENERATED by tools/make_fuse.py from plugin/VigenGrade.dctl - edit the
    .dctl and run the script again instead of editing this file.
]]--

FuRegisterClass("VigenGrade", CT_Tool, {{
    REGS_Name = "Vigen Grade",
    REGS_Category = "Color",
    REGS_OpIconString = "VGr",
    REGS_OpDescription = "Vigen Grade: camera log to Rec709 with looks, tone and color controls",
    REG_Version = 100,
    REG_Fuse_NoEdit = false,
    REG_Fuse_NoReload = false,
    REG_SupportsDoD = false,
}})

{PARAMS} = [[
{pblock}]]

{KERNEL} = [==[
{core}
__KERNEL__ void {KERNEL}(__CONSTANTREF__ {PARAMS} *params, __TEXTURE2D__ src, __TEXTURE2D_WRITE__ dst)
{{
    DEFINE_KERNEL_ITERATORS_XY(x, y);
    if (x < params->width && y < params->height)
    {{
        float4 c = _tex2DVecN(src, x, y, params->srcCompOrder);
        VGUI U;
{copy}
        float3 o = vg_main(make_float3(c.x, c.y, c.z), x, params->width, U);
        _tex2DVec4Write(dst, x, y, make_float4(o.x, o.y, o.z, c.w));
    }}
}}
]==]

function Create()
{create_src}
    InImage = self:AddInput("Input", "Input", {{
        LINKID_DataType = "Image",
        LINK_Main = 1,
    }})
    OutImage = self:AddOutput("Output", "Output", {{
        LINKID_DataType = "Image",
        LINK_Main = 1,
    }})
end

local function ival(inp, req)
    return math.floor(inp:GetValue(req).Value + 0.5)
end

function Process(req)
    local src = InImage:GetValue(req)
    local dst = Image({{ IMG_Like = src, IMG_DeferAlloc = true }})

    if not req:IsPreCalc() then
        local node = DVIPComputeNode(req, "{KERNEL}", {KERNEL}, "{PARAMS}", {PARAMS})
        local params = node:GetParamBlock({PARAMS})

{setp_src}
        params.width = src.Width
        params.height = src.Height
        params.srcCompOrder = src:IsMask() and 1 or 15

        node:SetParamBlock(params)
        node:AddInput("src", src)
        node:AddOutput("dst", dst)

        local ok = node:RunSession(req)
        if not ok then
            dst = nil
            print("Vigen Grade: GPU kernel failed")
            print(node:GetErrorLog())
        end
    end

    OutImage:Set(req, dst)
end
'''


def build_setting(src: str) -> str:
    params = {p.name: p for p in parse_ui(src)}
    order = sum((g for _, g in LAYOUT), [])
    inputs = ['''				MainInput1 = InstanceInput {
					SourceOp = "VigenGrade1",
					Source = "Input",
				},''']
    for i, n in enumerate(order, 1):
        p = params[n]
        field, iid = FIELDS[n]
        inputs.append(f'''				Input{i} = InstanceInput {{
					SourceOp = "VigenGrade1",
					Source = {lua_str(iid)},
					Name = {lua_str(p.label)},
					Default = {num(p.default)},
				}},''')
    inner = "\n".join(f"						{FIELDS[n][1]} = Input {{ Value = {num(params[n].default)}, }},"
                      for n in order)
    return f'''{{
	Tools = ordered() {{
		VigenGrade = MacroOperator {{
			CtrlWZoom = false,
			NameSet = true,
			Inputs = ordered() {{
{chr(10).join(inputs)}
			}},
			Outputs = {{
				MainOutput1 = InstanceOutput {{
					SourceOp = "VigenGrade1",
					Source = "Output",
				}}
			}},
			ViewInfo = GroupInfo {{ Pos = {{ 0, 0 }} }},
			Tools = ordered() {{
				VigenGrade1 = Fuse.VigenGrade {{
					CtrlWZoom = false,
					Inputs = {{
{inner}
					}},
					ViewInfo = OperatorInfo {{ Pos = {{ 0, 0 }} }},
				}}
			}},
		}}
	}},
	ActiveTool = "VigenGrade"
}}
'''


def main() -> None:
    src = DCTL_PATH.read_text()
    FUSE_DIR.mkdir(exist_ok=True)
    FUSE_PATH.write_text(build_fuse(src))
    SETTING_PATH.write_text(build_setting(src))
    print(f"wrote {FUSE_PATH.relative_to(ROOT)}")
    print(f"wrote {SETTING_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
