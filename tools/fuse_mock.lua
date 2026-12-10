-- Minimal stand-in for the Fusion Fuse API, used by tools/test_fuse.py.
-- Loads fuse/VigenGrade.fuse, runs Create() and Process() against mock
-- objects, then loads the Edit page template and prints what it found as
-- tab separated lines for the Python test to compare with the .dctl.
--
-- usage: luajit tools/fuse_mock.lua fuse/VigenGrade.fuse "fuse/Vigen Grade.setting"

local fuse_path, setting_path = arg[1], arg[2]

local function fail(msg)
    io.stderr:write("MOCK FAIL: " .. msg .. "\n")
    os.exit(1)
end

local function emit(...)
    print(table.concat({ ... }, "\t"))
end

-- ---------------------------------------------------------------------------
-- Fuse environment
-- ---------------------------------------------------------------------------
local env = setmetatable({}, { __index = _G })
local registered = nil
local inputs, input_order, nest_depth, outputs = {}, {}, 0, {}

env.CT_Tool = 1
env.FuRegisterClass = function(name, kind, attrs)
    if kind ~= env.CT_Tool then fail("FuRegisterClass: not CT_Tool") end
    registered = { name = name, attrs = attrs }
end

local mock_src = {
    Width = 64, Height = 36,
    IsMask = function(self) return false end,
}

local tool = {}
function tool:AddInput(name, id, attrs)
    if inputs[id] then fail("duplicate input id " .. id) end
    if type(name) ~= "string" or type(id) ~= "string" or type(attrs) ~= "table" then
        fail("AddInput arguments")
    end
    if not id:match("^[%a][%w]*$") then fail("bad input id " .. id) end
    local inp = { name = name, id = id, attrs = attrs }
    function inp:GetValue(req)
        if attrs.LINKID_DataType == "Image" then return mock_src end
        return { Value = attrs.INP_Default }
    end
    inputs[id] = inp
    input_order[#input_order + 1] = inp
    return inp
end
function tool:AddOutput(name, id, attrs)
    local out = { name = name, id = id, attrs = attrs }
    function out:Set(req, img) out.value = img end
    outputs[id] = out
    return out
end
function tool:BeginControlNest(name, id, expanded, attrs)
    if type(name) ~= "string" or type(id) ~= "string" or type(attrs) ~= "table" then
        fail("BeginControlNest arguments")
    end
    nest_depth = nest_depth + 1
end
function tool:EndControlNest()
    nest_depth = nest_depth - 1
    if nest_depth < 0 then fail("EndControlNest without Begin") end
end
env.self = tool

env.Image = function(t)
    if t.IMG_Like ~= mock_src then fail("Image: IMG_Like is not the source") end
    return { attrs = t }
end

local param_fields, param_types, param_values = {}, {}, {}
local session = {}

env.DVIPComputeNode = function(req, kname, ksrc, pname, psrc)
    if type(ksrc) ~= "string" or not ksrc:find("__KERNEL__ void " .. kname .. "%(", 1) then
        fail("kernel " .. kname .. " not found in kernel source")
    end
    if not ksrc:find("__CONSTANTREF__ " .. pname .. " %*params", 1) then
        fail("kernel does not take " .. pname)
    end
    for typ, field in psrc:gmatch("(%a+)%s+([%w_]+)%s*;") do
        param_fields[#param_fields + 1] = field
        param_types[field] = typ
    end
    local node = {}
    function node:GetParamBlock(src)
        if src ~= psrc then fail("GetParamBlock with another block") end
        return setmetatable({}, {
            __newindex = function(t, k, v)
                if not param_types[k] then fail("unknown param field " .. tostring(k)) end
                if type(v) ~= "number" then fail("param " .. k .. " is not a number") end
                if param_types[k] == "int" and v ~= math.floor(v) then fail("int param " .. k .. " gets " .. v) end
                param_values[k] = v
            end,
        })
    end
    function node:SetParamBlock(p) session.params_set = true end
    function node:AddInput(name, img) session.input = name; session.input_img = img end
    function node:AddOutput(name, img) session.output = name; session.output_img = img end
    function node:RunSession(r) session.ran = true; return true end
    function node:GetErrorLog() return "" end
    return node
end

local chunk, err = loadfile(fuse_path)
if not chunk then fail(err) end
setfenv(chunk, env)
chunk()

if not registered then fail("FuRegisterClass not called") end
emit("REGISTER", registered.name, registered.attrs.REGS_Name)

env.Create()
if nest_depth ~= 0 then fail("unbalanced control nests") end
if not inputs.Input or inputs.Input.attrs.LINK_Main ~= 1 then fail("no main image input") end
if not outputs.Output or outputs.Output.attrs.LINK_Main ~= 1 then fail("no main image output") end

for _, inp in ipairs(input_order) do
    local a = inp.attrs
    emit("INPUT", inp.id, inp.name, a.LINKID_DataType, a.INPID_InputControl or "",
         tostring(a.INP_Default), tostring(a.INP_MinAllowed), tostring(a.INP_MaxAllowed))
    if a.INPID_InputControl == "ComboControl" then
        for i, item in ipairs(a) do emit("COMBO", inp.id, tostring(i - 1), item.CCS_AddString) end
    end
end

-- precalc pass must not touch the GPU
local precalc_req = { IsPreCalc = function() return true end }
env.Process(precalc_req)
if session.ran then fail("kernel ran during precalc") end

local req = { IsPreCalc = function() return false end }
env.Process(req)
if not session.ran then fail("RunSession not called") end
if not session.params_set then fail("SetParamBlock not called") end
if session.input ~= "src" or session.input_img ~= mock_src then fail("kernel input") end
if session.output ~= "dst" or outputs.Output.value ~= session.output_img then fail("kernel output") end
for _, f in ipairs(param_fields) do
    if param_values[f] == nil then fail("param " .. f .. " never set") end
    emit("PARAM", f, param_types[f], tostring(param_values[f]))
end

-- ---------------------------------------------------------------------------
-- Edit page template (.setting)
-- ---------------------------------------------------------------------------
local senv = {}
local function ctor(class)
    return function(t) t.__class = class; return t end
end
senv.ordered = function() return function(t) return t end end
for _, c in ipairs({ "MacroOperator", "GroupOperator", "InstanceInput", "InstanceOutput",
                     "GroupInfo", "OperatorInfo", "Input" }) do
    senv[c] = ctor(c)
end
senv.Fuse = setmetatable({}, { __index = function(_, k) return ctor("Fuse." .. k) end })

local f = io.open(setting_path, "rb")
if not f then fail("cannot open " .. setting_path) end
local text = f:read("*a")
f:close()
local schunk, serr = loadstring("return " .. text, "setting")
if not schunk then fail(serr) end
setfenv(schunk, senv)
local setting = schunk()

local macro_name, macro
for k, v in pairs(setting.Tools) do macro_name, macro = k, v end
if setting.ActiveTool ~= macro_name then fail("ActiveTool does not name the macro") end
emit("MACRO", macro_name, macro.__class)
for tname, t in pairs(macro.Tools) do
    emit("TOOL", tname, t.__class)
    for iid, iv in pairs(t.Inputs or {}) do emit("TOOLINPUT", tname, iid, tostring(iv.Value)) end
end
for key, ii in pairs(macro.Inputs) do
    emit("INST", key, ii.SourceOp, ii.Source, ii.Name or "", tostring(ii.Default))
end
for key, io_ in pairs(macro.Outputs) do
    emit("INSTOUT", key, io_.SourceOp, io_.Source)
end
emit("DONE")
