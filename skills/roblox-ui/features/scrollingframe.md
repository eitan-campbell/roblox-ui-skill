---
summary: Scrolling lists and grids. Use for shops, inventories, leaderboards, long settings, anything that may not fit.
status: ready
verified: 2026-12-24
---

# ScrollingFrame

## How to use it

**Where to put it**

- Inside a window that has a `UIAspectRatioConstraint`. If the list stands alone, give it its own.
- Directly inside it: one `UIListLayout`, one `UIPadding`, a thin edge frame at each end, and one slot per item.
- **Slot:** a transparent holder for each item. Use a `Frame`, or a `TextButton` with empty `Text` if it can be clicked or hovered.
- **Card:** the visible part, centered in the slot and slightly smaller, such as 0.9 × 0.9. The difference is the gap between items.

**What to set** (for vertical scrolling)

- `CanvasSize`: always 0, 0, 0, 0. The default is two windows tall, which leaves empty space to scroll.
- `AutomaticCanvasSize` and `ScrollingDirection`: both `Y`.
- `UIListLayout`: `Wraps` on, `FillDirection` `Horizontal`, `SortOrder` `LayoutOrder`.
- **Padding along the scroll:** edge frames, transparent, `UDim2.fromScale(1, 0.02)`, with the lowest and highest `LayoutOrder`.
- **Padding on the sides:** `UIPadding`, left and right only.
- **Slot size:** width Scale sets how many fit across. Round down, because an exact 1/3 or 1/6 can wrap early: 0.333, 0.249, 0.199, 0.166. Set height Scale to 1 and let a `UIAspectRatioConstraint` in the slot set the real height.
- **Hover:** put the `UIScale` in the card. Keep card size × hover scale at 1 or less so it stays inside its slot.

For sideways scrolling, swap the axes: `X`, `FillDirection` `Vertical`, edge frames `UDim2.fromScale(0.02, 1)`, `UIPadding` top and bottom, and slots with width Scale 1.

## Example

Run once in Studio's edit mode. `window` is the one from the `uiaspectratioconstraint` example.

```luau
local window = game:GetService("StarterGui").ShopGui.Shop.Window

local list = Instance.new("ScrollingFrame")
list.Name = "ItemList"
list.AnchorPoint = Vector2.new(0.5, 1)
list.Position = UDim2.fromScale(0.5, 0.97)
list.Size = UDim2.fromScale(0.94, 0.8)
list.BackgroundTransparency = 1
list.CanvasSize = UDim2.fromScale(0, 0)
list.AutomaticCanvasSize = Enum.AutomaticSize.Y
list.ScrollingDirection = Enum.ScrollingDirection.Y
list.Parent = window

local layout = Instance.new("UIListLayout")
layout.FillDirection = Enum.FillDirection.Horizontal
layout.Wraps = true
layout.SortOrder = Enum.SortOrder.LayoutOrder
layout.Parent = list

local sides = Instance.new("UIPadding")
sides.PaddingLeft = UDim.new(0.02, 0)
sides.PaddingRight = UDim.new(0.02, 0)
sides.Parent = list

for name, order in { TopEdge = -1, BottomEdge = 9999 } do
	local edge = Instance.new("Frame")
	edge.Name = name
	edge.LayoutOrder = order
	edge.Size = UDim2.fromScale(1, 0.02)
	edge.BackgroundTransparency = 1
	edge.Parent = list
end

for i = 1, 12 do
	local slot = Instance.new("TextButton")
	slot.Name = "Slot" .. i
	slot.LayoutOrder = i
	slot.Size = UDim2.fromScale(0.333, 1)
	slot.BackgroundTransparency = 1
	slot.Text = ""
	Instance.new("UIAspectRatioConstraint").Parent = slot

	local card = Instance.new("Frame")
	card.Name = "Card"
	card.AnchorPoint = Vector2.new(0.5, 0.5)
	card.Position = UDim2.fromScale(0.5, 0.5)
	card.Size = UDim2.fromScale(0.9, 0.9)
	Instance.new("UIScale").Parent = card
	card.Parent = slot
	slot.Parent = list
end
```

Hover, in a `LocalScript` inside the list:

```luau
local TweenService = game:GetService("TweenService")

local function addHover(slot: Instance)
	if not slot:IsA("TextButton") then
		return
	end
	local scale = slot:WaitForChild("Card"):WaitForChild("UIScale")
	slot:GetPropertyChangedSignal("GuiState"):Connect(function()
		local active = slot.GuiState == Enum.GuiState.Hover or slot.GuiState == Enum.GuiState.Press
		TweenService:Create(scale, TweenInfo.new(0.1), { Scale = if active then 1.1 else 1 }):Play()
	end)
end

for _, child in script.Parent:GetChildren() do
	task.spawn(addHover, child)
end
script.Parent.ChildAdded:Connect(addHover)
```

## Avoid

- `UIGridLayout` in a scrolling frame. Use the wrapping `UIListLayout`.
- `UIPadding` along the scroll. The canvas doesn't count it, so the last row gets cut off. Use edge frames.
- `Padding` in the `UIListLayout`. It pushes items onto the next row. Use the gap inside each slot.
- `UIScale` on the slot. The slot grows and moves every other item. Put it in the card.
- `MouseEnter` and `MouseLeave` for hover. Cards stay enlarged when the list scrolls under a still mouse. Use `GuiState`.

## Docs

[ScrollingFrame](https://create.roblox.com/docs/reference/engine/classes/ScrollingFrame), [Scrolling frames guide](https://create.roblox.com/docs/ui/scrolling-frames)
