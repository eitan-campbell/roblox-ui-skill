#!/usr/bin/env python3
"""Turn one plan file into an HTML preview, screenshots or Roblox instances.

    python mockup.py preview shop.xml   writes shop.html to show the user
    python mockup.py shot shop.xml      writes shop-desktop.png and shop-phone.png (needs Chrome or Edge)
    python mockup.py luau shop.xml      writes shop.luau to run once in Studio's edit mode

planning.md explains the plan file. Needs only Python 3.8+.
"""
import argparse
import base64
import json
import mimetypes
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Property -> kind of value. "Enum:X" means an item of Enum.X.
GUI = {
    "Name": "string", "Size": "scale2", "Position": "scale2", "AnchorPoint": "vector2",
    "BackgroundColor3": "color", "BackgroundTransparency": "number", "Rotation": "number",
    "Visible": "bool", "ZIndex": "int", "LayoutOrder": "int", "ClipsDescendants": "bool",
    "BorderSizePixel": "int", "Active": "bool", "Selectable": "bool", "Interactable": "bool",
}
TEXT = {
    "Text": "string", "TextColor3": "color", "TextTransparency": "number", "Font": "Enum:Font",
    "TextScaled": "bool", "RichText": "bool", "TextWrapped": "bool",
    "TextXAlignment": "Enum:TextXAlignment", "TextYAlignment": "Enum:TextYAlignment",
}
IMAGE = {
    "Image": "string", "ImageColor3": "color", "ImageTransparency": "number",
    "ScaleType": "Enum:ScaleType", "SliceCenter": "rect", "SliceScale": "number",
}
BUTTON = {"AutoButtonColor": "bool"}
CLASSES = {
    "ScreenGui": {"Name": "string", "DisplayOrder": "int", "IgnoreGuiInset": "bool", "Enabled": "bool",
                  "ResetOnSpawn": "bool", "ZIndexBehavior": "Enum:ZIndexBehavior"},
    "Frame": GUI,
    "ScrollingFrame": {**GUI, "CanvasSize": "scale2", "AutomaticCanvasSize": "Enum:AutomaticSize",
                       "ScrollingDirection": "Enum:ScrollingDirection", "ScrollBarThickness": "int",
                       "ScrollBarImageColor3": "color", "ScrollBarImageTransparency": "number"},
    "TextLabel": {**GUI, **TEXT},
    "TextButton": {**GUI, **TEXT, **BUTTON},
    "TextBox": {**GUI, **TEXT, "PlaceholderText": "string", "PlaceholderColor3": "color", "ClearTextOnFocus": "bool"},
    "ImageLabel": {**GUI, **IMAGE},
    "ImageButton": {**GUI, **IMAGE, **BUTTON},
    "UIListLayout": {"FillDirection": "Enum:FillDirection", "Wraps": "bool", "Padding": "scale1",
                     "HorizontalAlignment": "Enum:HorizontalAlignment", "VerticalAlignment": "Enum:VerticalAlignment",
                     "SortOrder": "Enum:SortOrder"},
    "UIPadding": {"PaddingLeft": "scale1", "PaddingTop": "scale1", "PaddingRight": "scale1", "PaddingBottom": "scale1"},
    "UICorner": {"CornerRadius": "scale1"},
    "UIStroke": {"Thickness": "number", "Color": "color", "Transparency": "number", "ZIndex": "int",
                 "BorderOffset": "scale1", "ApplyStrokeMode": "Enum:ApplyStrokeMode",
                 "BorderStrokePosition": "Enum:BorderStrokePosition", "LineJoinMode": "Enum:LineJoinMode",
                 "StrokeSizingMode": "Enum:StrokeSizingMode"},
    "UIShadow": {"Mode": "Enum:ApplyShadowMode", "Inset": "bool", "Color": "color", "Transparency": "number",
                 "BlurRadius": "scale1", "Offset": "scale2", "Spread": "scale2", "ShowBehindParent": "bool", "ZIndex": "int"},
    "UIGradient": {"Color": "colors", "Rotation": "number"},
    "UIAspectRatioConstraint": {"AspectRatio": "number", "AspectType": "Enum:AspectType", "DominantAxis": "Enum:DominantAxis"},
    "UIScale": {"Name": "string", "Scale": "number"},
}
# The items Roblox accepts, so a misspelled one is caught before Studio.
ENUMS = {
    "ApplyShadowMode": "Shape Text",
    "ApplyStrokeMode": "Border Contextual",
    "AspectType": "FitWithinMaxSize ScaleWithParentSize",
    "AutomaticSize": "None X XY Y",
    "BorderStrokePosition": "Center Inner Outer",
    "DominantAxis": "Height Width",
    "FillDirection": "Horizontal Vertical",
    "Font": (
        "AmaticSC Antique Arcade Arial ArialBold Arimo ArimoBold Bangers Bodoni BuilderSans "
        "BuilderSansBold BuilderSansExtraBold BuilderSansMedium Cartoon Code Creepster DenkOne Fantasy "
        "Fondamento FredokaOne Garamond Gotham GothamBlack GothamBold GothamMedium GrenzeGotisch Highway "
        "IndieFlower JosefinSans Jura Kalam Legacy LuckiestGuy Merriweather Michroma Nunito Oswald "
        "PatrickHand PermanentMarker Roboto RobotoCondensed RobotoMono Sarpanch SciFi SourceSans "
        "SourceSansBold SourceSansItalic SourceSansLight SourceSansSemibold SpecialElite TitilliumWeb "
        "Ubuntu"
    ),
    "HorizontalAlignment": "Center Left Right",
    "LineJoinMode": "Bevel Miter Round",
    "ScaleType": "Crop Fit Slice Stretch Tile",
    "ScrollingDirection": "X XY Y",
    "SortOrder": "Custom LayoutOrder Name",
    "StrokeSizingMode": "FixedSize ScaledSize",
    "TextXAlignment": "Center Left Right",
    "TextYAlignment": "Bottom Center Top",
    "VerticalAlignment": "Bottom Center Top",
    "ZIndexBehavior": "Global Sibling",
}
ENUMS = {name: items.split() for name, items in ENUMS.items()}
OBJECTS = [name for name, props in CLASSES.items() if "Size" in props]
TEXT_OBJECTS = ["TextLabel", "TextButton", "TextBox"]
SHORTHANDS = ["Ratio", "Corner", "Stroke", "TextStroke", "Gradient", "Padding", "Preview", "Style", "Repeat"]


# The skill's rules, applied unless the plan says otherwise.
RULES = {
    "ScreenGui": {"ZIndexBehavior": "Sibling"},
    "UIListLayout": {"SortOrder": "LayoutOrder"},
    "UIStroke": {"StrokeSizingMode": "ScaledSize"},
    **{name: {"BorderSizePixel": 0} for name in OBJECTS},
}
for _name in TEXT_OBJECTS:
    RULES[_name].update(Text="", TextScaled=True, RichText=True)
RULES["ScrollingFrame"].update(CanvasSize=[0.0, 0.0], ScrollingDirection="Y", AutomaticCanvasSize="Y")


class PlanError(Exception):
    pass


class Varied(list):
    """One value per copy of a repeated object."""


def numbers(value, where, count=None):
    try:
        found = [float(part) for part in value.replace(",", " ").split()]
    except ValueError:
        raise PlanError(f"{where}: expected numbers, got '{value}'")
    if count and len(found) not in ([count] if isinstance(count, int) else count):
        raise PlanError(f"{where}: expected {count} numbers, got '{value}'")
    return found


def color(value, where):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise PlanError(f"{where}: colors look like #1a2b3c, got '{value}'")
    return value.lower()


def convert(kind, value, where):
    if kind == "string":
        return value
    if kind == "bool":
        if value.lower() not in ("true", "false"):
            raise PlanError(f"{where}: expected true or false, got '{value}'")
        return value.lower() == "true"
    if kind in ("number", "int", "scale1"):
        found = numbers(value, where, 1)[0]
        return int(found) if kind == "int" else found
    if kind in ("scale2", "vector2"):
        found = numbers(value, where, 2)
        if kind == "scale2" and max(map(abs, found)) > 5:
            raise PlanError(f"{where}: use Scale (0 to 1), not pixels, got '{value}'")
        return found
    if kind == "rect":
        return numbers(value, where, 4)
    if kind == "color":
        return color(value, where)
    if kind == "colors":
        return [color(part, where) for part in value.split()]
    if value not in ENUMS[kind[5:]]:
        raise PlanError(f"{where}: '{value}' isn't one of: {', '.join(ENUMS[kind[5:]])}")
    return value


def expand(element, variables, styles, folder, copy_number=None):
    """Turn one XML element into {class, props, kinds, children, preview}, filling in shorthands and the skill's rules."""
    kind = element.tag
    if kind not in CLASSES:
        raise PlanError(f"<{kind}> isn't supported. Use one of: {', '.join(CLASSES)}")
    raw = {}
    if "Style" in element.attrib:
        if element.attrib["Style"] not in styles:
            raise PlanError(f"Style '{element.attrib['Style']}' isn't defined")
        raw.update(styles[element.attrib["Style"]])
    raw.update(element.attrib)

    def fill(value):
        if copy_number is not None and "|" in value:
            options = value.split("|")
            value = options[copy_number % len(options)]

        def variable(match):
            if match.group(1) not in variables:
                raise PlanError(f"${match.group(1)} isn't defined in <Vars>")
            return variables[match.group(1)]
        return re.sub(r"\$([A-Za-z]\w*)", variable, value)

    raw = {key: fill(value) for key, value in raw.items()}
    where = f"<{kind} Name=\"{raw.get('Name', '')}\">"
    is_object = kind in OBJECTS
    if (is_object or kind == "ScreenGui") and not raw.get("Name"):
        raise PlanError(f"{where} needs a Name that says what it is")

    props = {}
    for key, value in raw.items():
        if key in SHORTHANDS and is_object:
            continue
        if key == "Backdrop" and kind == "ScreenGui":
            continue
        if key not in CLASSES[kind]:
            raise PlanError(f"{where} has no property '{key}'. It can have: {', '.join(CLASSES[kind])}"
                            + (f", {', '.join(SHORTHANDS)}" if is_object else ""))
        props[key] = convert(CLASSES[kind][key], value, f"{where} {key}")

    if is_object:
        if "Size" not in props:
            raise PlanError(f"{where} needs a Size")
        if "BackgroundColor3" not in props:
            props.setdefault("BackgroundTransparency", 1.0)
    if props.get("ScrollingDirection") and "AutomaticCanvasSize" not in props:
        props["AutomaticCanvasSize"] = props["ScrollingDirection"]

    node = {"class": kind, "props": props, "children": []}
    if kind == "ScreenGui" and "Backdrop" in raw:
        node["backdrop"] = raw["Backdrop"]
    if is_object:
        node["children"] += shorthand_children(raw, where)
        if "Preview" in raw:
            node["preview"] = embed(raw["Preview"], folder)

    for child in element:
        times = int(numbers(child.attrib.get("Repeat", "1"), f"{where} Repeat", 1)[0])
        copies = [expand(child, variables, styles, folder, index if times > 1 else copy_number) for index in range(times)]
        merged = merge(copies)
        if times > 1:
            merged["times"] = times
        node["children"].append(merged)
    return node


def merge(copies):
    """Fold copies of one object into a single node that lists only what differs."""
    first = copies[0]
    if len(copies) == 1:
        return first
    node = {"class": first["class"], "props": {}}
    for key in first["props"]:
        values = [each["props"][key] for each in copies]
        node["props"][key] = values[0] if all(v == values[0] for v in values) else Varied(values)
    for key in ("preview", "times"):
        if key in first:
            values = [each[key] for each in copies]
            node[key] = values[0] if all(v == values[0] for v in values) else Varied(values)
    node["children"] = [merge(list(group)) for group in zip(*(each["children"] for each in copies))]
    return node


def unroll(node, index=0):
    """The full tree for the preview: every copy written out and every rule filled in."""
    def pick(value):
        return value[index] if isinstance(value, Varied) else value
    full = {**node, "props": {**RULES.get(node["class"], {}), **{k: pick(v) for k, v in node["props"].items()}}, "children": []}
    full.pop("times", None)
    if "preview" in node:
        full["preview"] = pick(node["preview"])
    order = 0
    for child in node["children"]:
        for copy in range(child.get("times", 1)):
            made = unroll(child, copy if "times" in child else index)
            if made["class"] in OBJECTS:
                if "times" in child:
                    made["props"]["Name"] += str(copy + 1)
                order += 1
                made["props"].setdefault("LayoutOrder", order)
            full["children"].append(made)
    return full


def shorthand_children(raw, where):
    made = []

    def add(kind, **props):
        made.append({"class": kind, "props": props, "children": []})

    if "Ratio" in raw:
        add("UIAspectRatioConstraint", AspectRatio=numbers(raw["Ratio"], f"{where} Ratio", 1)[0])
    if "Corner" in raw:
        add("UICorner", CornerRadius=numbers(raw["Corner"], f"{where} Corner", 1)[0])
    if "Padding" in raw:
        sides = numbers(raw["Padding"], f"{where} Padding", (2, 4))
        left, top, right, bottom = sides if len(sides) == 4 else sides * 2
        add("UIPadding", PaddingLeft=left, PaddingTop=top, PaddingRight=right, PaddingBottom=bottom)
    if "Gradient" in raw:
        parts = raw["Gradient"].split()
        turn = 90.0 if parts[-1].startswith("#") else numbers(parts.pop(), f"{where} Gradient", 1)[0]
        add("UIGradient", Color=[color(part, f"{where} Gradient") for part in parts], Rotation=turn)
    if "Stroke" in raw:
        strokes = [part.split() for part in raw["Stroke"].split(",")]
        for index, part in enumerate(strokes):
            if len(part) not in (2, 3):
                raise PlanError(f"{where} Stroke: write 'thickness color' or 'thickness color offset'")
            props = dict(ApplyStrokeMode="Border", 
                         Thickness=numbers(part[0], f"{where} Stroke", 1)[0], Color=color(part[1], f"{where} Stroke"),
                         ZIndex=len(strokes) - index)
            if len(part) == 3:
                props["BorderOffset"] = numbers(part[2], f"{where} Stroke", 1)[0]
            add("UIStroke", **props)
    if "TextStroke" in raw:
        part = raw["TextStroke"].split()
        if len(part) != 2:
            raise PlanError(f"{where} TextStroke: write 'thickness color'")
        add("UIStroke", ApplyStrokeMode="Contextual",
            Thickness=numbers(part[0], f"{where} TextStroke", 1)[0], Color=color(part[1], f"{where} TextStroke"))
    return made


def embed(preview, folder):
    """Preview is an emoji or short text, or the path of a local picture."""
    path = folder / preview
    if re.search(r"\.(png|jpe?g|svg|webp)$", preview, re.I):
        if not path.is_file():
            raise PlanError(f"Preview picture not found: {path}")
        kind = mimetypes.guess_type(path.name)[0] or "image/png"
        return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"
    return preview


def load(path):
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as error:
        raise PlanError(f"{path.name} isn't valid XML: {error}")
    if root.tag != "ScreenGui":
        raise PlanError("the plan must start with <ScreenGui>")
    variables, styles = {}, {}
    for child in list(root):
        if child.tag == "Vars":
            variables.update(child.attrib)
            root.remove(child)
        elif child.tag == "Style":
            settings = dict(child.attrib)
            styles[settings.pop("Name", "")] = settings
            root.remove(child)
    return expand(root, variables, styles, path.parent)


def walk(node):
    yield node
    for child in node["children"]:
        yield from walk(child)


def number(value):
    return f"{value:.4f}".rstrip("0").rstrip(".") if isinstance(value, float) else str(value)


def lua_value(kind, value):
    if isinstance(value, Varied):
        return "V{" + ", ".join(lua_value(kind, each) for each in value) + "}"
    if kind == "string":
        return json.dumps(value, ensure_ascii=False)
    if kind == "bool":
        return "true" if value else "false"
    if kind in ("number", "int"):
        return number(value)
    if kind == "scale1":
        return f"UDim.new({number(value)}, 0)"
    if kind == "scale2":
        return f"S({number(value[0])}, {number(value[1])})"
    if kind == "vector2":
        return f"Vector2.new({number(value[0])}, {number(value[1])})"
    if kind == "rect":
        return f"Rect.new({', '.join(map(number, value))})"
    if kind == "color":
        return f'C"{value}"'
    if kind == "colors":
        return "G{" + ", ".join(f'"{each}"' for each in (value if len(value) > 1 else value * 2)) + "}"
    return f"Enum.{kind[5:]}.{value}"


def lua_node(node, depth):
    tab = "\t" * depth
    kinds = CLASSES[node["class"]]
    parts = [f'"{node["class"]}"'] + [f"{key} = {lua_value(kinds[key], value)}" for key, value in node["props"].items()]
    if "times" in node:
        parts.append(f"Times = {node['times']}")
    line = tab + "{ " + ", ".join(parts)
    if not node["children"]:
        return line + " },"
    return line + ",\n" + "\n".join(lua_node(child, depth + 1) for child in node["children"]) + f"\n{tab}}},"


def lua_rules(plan):
    """Only the rules for classes this plan uses."""
    used = {node["class"] for node in walk(plan)}
    lines = []
    for name in CLASSES:
        if name in used and name in RULES:
            values = ", ".join(f"{key} = {lua_value(CLASSES[name][key], value)}" for key, value in RULES[name].items())
            lines.append(f"\t{name} = {{ {values} }},")
    return "\n".join(lines)


LUAU = '''-- Made from {source} by the roblox-ui skill. Run once in Studio's edit mode.
-- It saves the UI as real instances in StarterGui.
local S, C = UDim2.fromScale, Color3.fromHex
local function V(values) return {{ varied = values }} end
local function G(colors)
	local points = {{}}
	for i, color in colors do points[i] = ColorSequenceKeypoint.new((i - 1) / (#colors - 1), C(color)) end
	return ColorSequence.new(points)
end

local rules = {{
{rules}
}}

local function build(node, copy, parent, order)
	local object = Instance.new(node[1])
	for _, properties in {{ rules[node[1]] or {{}}, node }} do
		for key, value in properties do
			if type(key) == "string" and key ~= "Times" then
				local varied = type(value) == "table" and value.varied
				object[key] = if varied then varied[copy] else value
			end
		end
	end
	if node.Times then object.Name ..= copy end
	if order and object:IsA("GuiObject") and not node.LayoutOrder then object.LayoutOrder = order end
	if node.ScaleType == Enum.ScaleType.Slice then object:AddTag("Sliced") end
	local count = 0
	for i = 2, #node do
		for each = 1, node[i].Times or 1 do
			count += 1
			build(node[i], if node[i].Times then each else copy, object, count)
		end
	end
	object.Parent = parent
end

local StarterGui = game:GetService("StarterGui")
if StarterGui:FindFirstChild("{name}") then
	error("{name} is already in StarterGui. Rename or remove it first.")
end
build(
{tree}, 1, StarterGui)
'''


def write_luau(plan, path):
    out = path.with_suffix(".luau")
    out.write_text(LUAU.format(source=path.name, name=plan["props"]["Name"], rules=lua_rules(plan), tree=lua_node(plan, 1).rstrip(",")), encoding="utf-8")
    print(f"Wrote {out}")
    missing = [n["props"]["Name"] for n in walk(plan) if "Image" in CLASSES[n["class"]] and not n["props"].get("Image")]
    if missing:
        print("Still need an Image asset ID: " + ", ".join(dict.fromkeys(missing)))
    if any(n["props"].get("ScaleType") == "Slice" for n in walk(plan)):
        print("Uses sliced images. Add the scaling script from features/sliced-images.md.")


def write_preview(plan, path):
    page = (HERE / "preview.html").read_text(encoding="utf-8")
    data = json.dumps(unroll(plan), ensure_ascii=False).replace("</", "<\\/")
    out = path.with_suffix(".html")
    out.write_text(page.replace("/*PLAN*/null", data), encoding="utf-8")
    print(f"Wrote {out}")
    return out


def find_browser():
    names = ["google-chrome", "chromium", "chromium-browser", "chrome", "msedge", "microsoft-edge"]
    places = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
              r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]
    return next((found for found in map(shutil.which, names) if found), None) or \
        next((place for place in places if Path(place).is_file()), None)


def write_shots(plan, path):
    browser = find_browser()
    page = write_preview(plan, path).resolve()
    if not browser:
        raise PlanError("no Chrome or Edge found. Open the .html file in a browser to check it")
    for device, size in {"desktop": "1920,1080", "phone": "844,390"}.items():
        out = path.with_name(f"{path.stem}-{device}.png").resolve()
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) else tempfile.TemporaryDirectory() as profile:
            subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={profile}",
                            f"--window-size={size}", "--virtual-time-budget=4000", f"--screenshot={out}",
                            f"{page.as_uri()}#bare-{device}"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
        print(f"Wrote {out}")


def main():
    parser = argparse.ArgumentParser(description="Turn a UI plan into a preview or Roblox instances.")
    parser.add_argument("command", choices=["preview", "shot", "luau"])
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        plan = load(args.plan)
        {"preview": write_preview, "shot": write_shots, "luau": write_luau}[args.command](plan, args.plan)
    except (PlanError, OSError) as error:
        sys.exit(f"Problem: {error}")


if __name__ == "__main__":
    main()
