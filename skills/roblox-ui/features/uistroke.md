---
summary: Outlines for borders and text that scale with the UI. Use for any border, outline, layered outline or ring.
status: ready
verified: 2026-12-24
---

# UIStroke

## How to use it

**Where to put it**

- As a child of the object it outlines.
- On text objects it outlines the text. Set `ApplyStrokeMode` to `Border` to outline the box instead. A text object can have both.
- **Layered borders:** add several strokes to one object, each with its own `ZIndex`. Higher draws in front. Equal values have no reliable order. All start from the same edge, so the ones behind must be thicker to show.
- **Text takes one stroke only.** Extra ones are ignored, whatever their `ZIndex`.

**What to set**

- `StrokeSizingMode`: always `ScaledSize`. The default, `FixedSize`, is in pixels.
- `Thickness`: work it out again for every object from its designed size in pixels. The same number is thicker on a bigger object.
  - Border: stroke pixels ÷ the object's shorter side. 4 on a 240 × 80 button is 4 ÷ 80 = 0.05.
  - Text: stroke pixels ÷ font size in pixels. 3 on size 60 text is 0.05. With `TextScaled`, use the size the text is drawn at.
- `BorderStrokePosition`: `Outer` (the default), `Center` or `Inner`.
- `BorderOffset`: moves a border stroke away from the edge. Use Scale, which is also relative to the shorter side: `UDim.new(0.1, 0)`. Positive moves it out and leaves a see-through gap, for a ring. Negative moves it in.
- `LineJoinMode`: keep `Round` (the default) with a `UICorner`. Use `Miter` for sharp corners on objects without one.

## Example

Run once in Studio's edit mode.

```luau
-- pixels is the stroke's designed thickness. width and height are the target's designed size.
local function addBorder(target: GuiObject, pixels: number, width: number, height: number, color: Color3, zIndex: number)
	local stroke = Instance.new("UIStroke")
	stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	stroke.StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize
	stroke.Thickness = pixels / math.min(width, height)
	stroke.Color = color
	stroke.ZIndex = zIndex
	stroke.Parent = target
	return stroke
end

local screenGui = Instance.new("ScreenGui")
screenGui.Name = "PlayGui"

-- Designed at 240 x 80, with size 60 text.
local button = Instance.new("TextButton")
button.Name = "PlayButton"
button.AnchorPoint = Vector2.new(0.5, 0.5)
button.Position = UDim2.fromScale(0.5, 0.5)
button.Size = UDim2.fromScale(0.3, 0.3)
button.BackgroundColor3 = Color3.fromRGB(70, 190, 90)
button.BorderSizePixel = 0
button.Text = "Play"
button.TextColor3 = Color3.new(1, 1, 1)
button.TextScaled = true
button.RichText = true
button.Parent = screenGui

local ratio = Instance.new("UIAspectRatioConstraint")
ratio.AspectRatio = 240 / 80
ratio.Parent = button

local corner = Instance.new("UICorner")
corner.CornerRadius = UDim.new(0.2, 0)
corner.Parent = button

-- 10 px of text room above and below leaves 60 px text.
local padding = Instance.new("UIPadding")
padding.PaddingTop = UDim.new(10 / 80, 0)
padding.PaddingBottom = UDim.new(10 / 80, 0)
padding.Parent = button

-- White 4 px border in front of a dark 8 px one, then a ring outside both.
local dark = Color3.fromRGB(25, 60, 35)
addBorder(button, 4, 240, 80, Color3.new(1, 1, 1), 2)
addBorder(button, 8, 240, 80, dark, 1)
addBorder(button, 2, 240, 80, dark, 3).BorderOffset = UDim.new(12 / 80, 0)

local textStroke = Instance.new("UIStroke")
textStroke.StrokeSizingMode = Enum.StrokeSizingMode.ScaledSize
textStroke.Thickness = 3 / 60
textStroke.Color = dark
textStroke.Parent = button

screenGui.Parent = game:GetService("StarterGui")
```

## Avoid

- Strokes on big grids of items. Each one adds drawing work, and a shared sliced image is far cheaper. See `sliced-images`.
- Working out a text stroke from the box size. It follows the font size, not the box.
- Leaving no room for the stroke. Layouts ignore it, so it overlaps neighbors, and scrolling frames cut it off. Leave a gap or use `Inner`.
- `BorderSizePixel`, `TextStrokeTransparency` and their colors. Set `BorderSizePixel` to 0 and use a `UIStroke`.
- Tweening `Thickness` on text. It can flicker and slow the game down.

## Docs

[UIStroke](https://create.roblox.com/docs/reference/engine/classes/UIStroke), [Appearance modifiers guide](https://create.roblox.com/docs/ui/appearance-modifiers)
