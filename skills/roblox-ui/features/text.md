---
summary: Sizing and styling text. Use for any label, button text, title or text box.
status: ready
verified: 2026-12-24
---

# Text

> **Needs work.** This covers sizing only. Fonts, alignment, wrapping and choosing a text object are still to be written, so check the Roblox docs for those.

## How to use it

**Where to put it**

- In a box sized with Scale. The box decides how large the text gets.

**What to set**

- `TextScaled`: always on, so text grows and shrinks with its box.
- `RichText`: on for text that may get larger than size 100. `TextScaled` alone stops there, even in a bigger box.

## Example

Run once in Studio's edit mode. `window` is the one from the `uiaspectratioconstraint` example.

```luau
local window = game:GetService("StarterGui").ShopGui.Shop.Window

local title = Instance.new("TextLabel")
title.Name = "Title"
title.AnchorPoint = Vector2.new(0.5, 0)
title.Position = UDim2.fromScale(0.5, 0.03)
title.Size = UDim2.fromScale(0.6, 0.15)
title.BackgroundTransparency = 1
title.Text = "Shop"
title.TextScaled = true
title.RichText = true
title.Parent = window
```

## Avoid

- Setting `TextSize` to size UI text. Use `TextScaled` and size the box.

## Docs

[TextLabel](https://create.roblox.com/docs/reference/engine/classes/TextLabel), [Rich text guide](https://create.roblox.com/docs/ui/rich-text)
