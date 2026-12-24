---
summary: Stops UI from stretching. Use for nearly every separate piece: windows, buttons, icons, anything square or round.
status: ready
verified: 2026-12-24
---

# UIAspectRatioConstraint

## How to use it

**Where to put it**

- Give every separate piece of UI one, as a child of the object it shapes.
- **Side buttons in a holder frame:** one in each button, not in the holder.
- **Window (a large frame that isn't full screen):** one in the window itself. Everything inside sized with Scale then keeps its shape too, so it needs no constraint of its own.
- **Square or circle:** always needs one, unless it is already inside a constrained object.
- **Scrolling list or grid:** one in each slot. See `scrollingframe`.
- **Grid that doesn't scroll:** one inside the `UIGridLayout`, which shapes every cell. To fit three across, set `CellSize` to `UDim2.fromScale(0.3, 1)`. A 0 on either axis collapses the cells.
- **Anything that opens and closes:** make a transparent holder frame at `UDim2.fromScale(1, 1)` and toggle its `Visible`. Center the visible window in it with `AnchorPoint` and `Position` both at 0.5, 0.5. Only the window gets the constraint.

**What to set**

- `AspectRatio`: width ÷ height, using the designed size in pixels. 250 × 100 gives 2.5, and a square or circle is 1 (the default). It is width ÷ height whichever axis is dominant.
- `AspectType`: keep the default, `FitWithinMaxSize`. The object becomes the largest shape that fits inside its own `Size`, so treat `Size` as the most room it may take. Use `ScaleWithParentSize` when one axis alone should set the size. The other axis of `Size` is then ignored, and the object can grow up to the parent's size.
- `DominantAxis`: which axis sets the size, `Width` (the default) or `Height`. It only has an effect with `ScaleWithParentSize`.

To make a square inside a constrained window, multiply its width Scale by the window's ratio to get its height Scale. In a 1.6 window, 0.1 wide needs 0.16 tall.

## Example

Run once in Studio's edit mode, so the instances are saved in the place.

```luau
local function keepShape(target: GuiObject, width: number, height: number)
	local constraint = Instance.new("UIAspectRatioConstraint")
	constraint.AspectRatio = width / height
	constraint.Parent = target
end

local screenGui = Instance.new("ScreenGui")
screenGui.Name = "ShopGui"

-- Full-screen and transparent. Toggle Visible to open and close.
local shop = Instance.new("Frame")
shop.Name = "Shop"
shop.Size = UDim2.fromScale(1, 1)
shop.BackgroundTransparency = 1
shop.Parent = screenGui

-- The window players see, designed at 800 x 500.
local window = Instance.new("Frame")
window.Name = "Window"
window.AnchorPoint = Vector2.new(0.5, 0.5)
window.Position = UDim2.fromScale(0.5, 0.5)
window.Size = UDim2.fromScale(0.6, 0.7)
keepShape(window, 800, 500)
window.Parent = shop

-- Square without its own constraint, because the window has one.
local closeButton = Instance.new("TextButton")
closeButton.Name = "CloseButton"
closeButton.AnchorPoint = Vector2.new(1, 0)
closeButton.Position = UDim2.fromScale(1, 0)
closeButton.Size = UDim2.fromScale(0.1, 0.16)
closeButton.Parent = window

screenGui.Parent = game:GetService("StarterGui")
```

## Avoid

- Using height ÷ width when `DominantAxis` is `Height`. The ratio is still width ÷ height.
- Changing `DominantAxis` to fix a size while `AspectType` is `FitWithinMaxSize`. Nothing happens. Change `Size` instead.
- Adding one to a full-screen holder. It would no longer cover the screen.
- Adding one to every object inside a constrained window. The window's is enough.
- Expecting a `UIListLayout` to size a constrained object. The constraint overrides the layout.

## Docs

[UIAspectRatioConstraint](https://create.roblox.com/docs/reference/engine/classes/UIAspectRatioConstraint)
