---
summary: One small image for panels, buttons and borders of any size. Use for custom borders, corner designs, big grids.
status: ready
verified: 2026-12-24
---

# Sliced images

## How to use it

**How it works**

`ImageLabel` and `ImageButton` can cut an image into nine parts. The corners keep their shape, the edges stretch along one direction, and only the center stretches both ways. One small image then fits any size without distorting, and every object can share it.

It is also cheap to draw. 100 rounded frames with one `UIStroke` each took 200 draw calls. 100 sliced images sharing one image took 1, each with its own color.

**When to use it**

- Panels, windows and buttons that come in several sizes but share a style.
- Borders, above all ones with corner designs, bevels, textures or soft shadows.
- Lists and grids with many items.

**When not to**

- Icons, pictures and logos. Use a normal image.
- Art with detail along its edges or in its center, such as a pattern or a middle ornament. It smears. Use `ScaleType` `Tile` for patterns, and a separate image for ornaments.
- A few plain boxes. A `Frame` with `UICorner` and `UIStroke` needs no image.
- Objects smaller than two corners. The corners get squashed.

**Making the image**

- Keep all detail inside the corners. Edges must look the same along their whole length.
- Keep it small. The center only needs a few pixels, because it stretches anyway.
- Draw corners at about twice the size they appear at 1920 × 1080, so they stay sharp on 4K.
- Draw it in white and gray, then color it with `ImageColor3`.
- For a border over other content, leave the center transparent. Give transparent pixels the color next to them, or dark fringes appear.

**What to set**

- `ScaleType`: `Slice`. `BackgroundTransparency`: 1.
- `SliceCenter`: the center part in image pixels, as left, top, right, bottom. Put the lines slightly past the corner design, in the plain part, or colors blur into the edges. On a sprite sheet, count from the sprite's own corner, not the sheet's.
- `SliceScale`: corner size on screen at 1920 × 1080 ÷ corner size in the image. 32 on screen from a 64 pixel corner is 0.5.
- Tag it `Sliced`. Corners are drawn in pixels, so without the script below borders look thicker on smaller screens.

## Example

Run once in Studio's edit mode.

```luau
-- Your image. These numbers fit a 160 x 160 one with 64 px corners.
local IMAGE = "rbxassetid://0"

local function slice(image: ImageLabel | ImageButton, cornerPixels: number, color: Color3)
	image.Image = IMAGE
	image.BackgroundTransparency = 1
	image.ScaleType = Enum.ScaleType.Slice
	image.SliceCenter = Rect.new(64, 64, 96, 96)
	image.SliceScale = cornerPixels / 64
	image.ImageColor3 = color
	image:AddTag("Sliced")
end

local screenGui = Instance.new("ScreenGui")
screenGui.Name = "SlicedGui"

local window = Instance.new("ImageLabel")
window.Name = "Window"
window.AnchorPoint = Vector2.new(0.5, 0.5)
window.Position = UDim2.fromScale(0.5, 0.5)
window.Size = UDim2.fromScale(0.6, 0.7)
slice(window, 32, Color3.fromRGB(90, 130, 220))
window.Parent = screenGui

local ratio = Instance.new("UIAspectRatioConstraint")
ratio.AspectRatio = 1.6
ratio.Parent = window

local button = Instance.new("ImageButton")
button.Name = "BuyButton"
button.AnchorPoint = Vector2.new(0.5, 1)
button.Position = UDim2.fromScale(0.5, 0.92)
button.Size = UDim2.fromScale(0.3, 0.16)
slice(button, 24, Color3.fromRGB(90, 200, 110))
button.Parent = window

screenGui.Parent = game:GetService("StarterGui")
```

One `LocalScript` in `StarterPlayerScripts` keeps every tagged image in proportion:

```luau
local CollectionService = game:GetService("CollectionService")

local TAG = "Sliced"
local DESIGN_SIZE = Vector2.new(1920, 1080) -- the screen size SliceScale was set for
local camera = workspace.CurrentCamera

local function rescale(image)
	-- Remember the designed value, so clones and repeat runs start from it.
	local designed = image:GetAttribute("DesignSliceScale")
	if not designed then
		designed = image.SliceScale
		image:SetAttribute("DesignSliceScale", designed)
	end
	local ratio = camera.ViewportSize / DESIGN_SIZE
	image.SliceScale = designed * math.min(ratio.X, ratio.Y)
end

local function rescaleAll()
	for _, image in CollectionService:GetTagged(TAG) do
		rescale(image)
	end
end

CollectionService:GetInstanceAddedSignal(TAG):Connect(rescale)
camera:GetPropertyChangedSignal("ViewportSize"):Connect(rescaleAll)
rescaleAll()
```

## Avoid

- Uploading the same panel at several sizes or colors. Slice and tint one.
- Scaling by screen height alone. Tablets and portrait phones come out too thick. Use the smaller of the width and height ratios, as the script does.
- Changing `SliceScale` from another script. Set the `DesignSliceScale` attribute instead.
- Placing content over the border. Keep it inside with a Scale `UIPadding`.

## Docs

[ImageLabel](https://create.roblox.com/docs/reference/engine/classes/ImageLabel), [9-slice guide](https://create.roblox.com/docs/ui/9-slice)
