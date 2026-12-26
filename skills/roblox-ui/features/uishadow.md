---
summary: Drop shadows, outer glow, inner glow, text glow and screen vignettes. Use for depth, highlights and mood.
status: ready
verified: 2026-12-26
---

# UIShadow

## How to use it

**Where to put it**

- As a child of the object that casts it. It follows that object's `UICorner` and `Rotation`.
- **Drop shadow:** dark, some `Transparency`, `Offset` downward.
- **Outer glow:** bright, no `Offset`, a little `Spread`.
- **Inner glow:** `Inset` on, bright, no `Offset`.
- **Pressed or sunken look:** `Inset` on, dark, `Offset` downward.
- **Text glow or shadow:** `Mode` `Text`, on a text object. It follows the letters. A text object can have both kinds.
- **Vignette:** `Inset` on, dark, in a transparent full-screen frame. Give it its own `ScreenGui` with `IgnoreGuiInset` on and a low `DisplayOrder`, so it covers the screen behind other UI.

**What to set**

- `BlurRadius`: Scale, blur pixels ÷ the object's shorter side. With `Mode` `Text` it is still the box's shorter side, not the font size. The soft edge reaches up to 1.5 times this far. Leave that much room, because layouts ignore it and scrolling frames cut it off.
- `Offset` and `Spread`: Scale, but X goes by width and Y by height. `Spread` is shared by both sides, so 4 pixels all around a 240 × 80 button is `UDim2.fromScale(8 / 240, 8 / 80)`. With `Inset` it grows inward.
- `Color` and `Transparency`: the default is solid black, which is too strong for most shadows.
- `ZIndex`: orders the shadows of one object, lower further back. Give each its own negative number. The default is -1.
- `ShowBehindParent`: turn it off for a see-through object, or its shadow darkens it.
- **Gradient:** put a `UIGradient` inside the `UIShadow`. It colors only the shadow. Set the shadow's `Color` to white so the gradient's colors stay true.

## Example

Run once in Studio's edit mode.

```luau
local StarterGui = game:GetService("StarterGui")

local function addShadow(target: GuiObject, zIndex: number, settings: { [string]: any })
	local shadow: any = Instance.new("UIShadow")
	shadow.ZIndex = zIndex
	for property, value in settings do
		shadow[property] = value
	end
	shadow.Parent = target
	return shadow
end

local screenGui = Instance.new("ScreenGui")
screenGui.Name = "GlowGui"

-- Designed at 240 x 80.
local button = Instance.new("TextButton")
button.Name = "PlayButton"
button.AnchorPoint = Vector2.new(0.5, 0.5)
button.Position = UDim2.fromScale(0.5, 0.5)
button.Size = UDim2.fromScale(0.3, 0.3)
button.BackgroundColor3 = Color3.fromRGB(70, 60, 200)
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
corner.CornerRadius = UDim.new(0.25, 0)
corner.Parent = button

-- Inner glow
addShadow(button, -1, {
	Inset = true,
	Color = Color3.fromRGB(190, 220, 255),
	Transparency = 0.3,
	BlurRadius = UDim.new(16 / 80, 0),
})

-- Drop shadow
addShadow(button, -2, {
	Transparency = 0.5,
	Offset = UDim2.fromScale(0, 6 / 80),
	BlurRadius = UDim.new(10 / 80, 0),
})

-- Outer glow with a gradient
local glow = addShadow(button, -3, {
	Color = Color3.new(1, 1, 1),
	Spread = UDim2.fromScale(8 / 240, 8 / 80), -- 4 px on each side
	BlurRadius = UDim.new(28 / 80, 0),
})
local colors = Instance.new("UIGradient")
colors.Color = ColorSequence.new(Color3.fromRGB(0, 220, 255), Color3.fromRGB(190, 60, 255))
colors.Parent = glow

screenGui.Parent = StarterGui

local vignetteGui = Instance.new("ScreenGui")
vignetteGui.Name = "VignetteGui"
vignetteGui.IgnoreGuiInset = true
vignetteGui.DisplayOrder = -1

local vignette = Instance.new("Frame")
vignette.Name = "Vignette"
vignette.Size = UDim2.fromScale(1, 1)
vignette.BackgroundTransparency = 1
vignette.Parent = vignetteGui
addShadow(vignette, -1, {
	Inset = true,
	Transparency = 0.2,
	BlurRadius = UDim.new(0.5, 0),
})

vignetteGui.Parent = StarterGui
```

## Avoid

- The same `Spread` Scale on X and Y of an object that isn't square. The glow comes out uneven.
- `Spread`, `Inset` or `ShowBehindParent` with `Mode` `Text`. They do nothing.
- Uploaded shadow images, or stacks of see-through strokes. They don't follow the object when its size or corners change.
- An `Outer` `UIStroke` over a thin shadow. The stroke covers it. Add twice the stroke's thickness to `Spread`.
- Shadows on big grids of items. 100 took 200 draw calls. Draw the shadow into a shared image instead. See `sliced-images`.
- Glow on everything. Save it for the one thing that should stand out.

## Docs

[UIShadow](https://create.roblox.com/docs/reference/engine/classes/UIShadow), [Appearance modifiers guide](https://create.roblox.com/docs/ui/appearance-modifiers)
