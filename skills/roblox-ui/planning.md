# Planning a screen

For new screens and redesigns. One plan file makes both the HTML preview and the Roblox UI, so you write the UI once and the user gets what they approved.

## 1. Understand the request

Work out four things from the request and the game: which screen it is (HUD, menu, shop, settings), what the player does there, the style, and the main device. If the screen or style is unclear, ask once, in one message. Decide the rest yourself and say what you chose.

## 2. Look at references

Find 3 to 5 real game screens that match both the screen and the style. Look at them as pictures. A page's text won't show you the design.

- **Interface In Game** filters by link: `https://interfaceingame.com/screenshots/?elements=store&themes=medieval`
  - `elements`: character, dialogue, in-game (HUD), inventory, level-selection, loading, lobby, main-menu, map, overlay, progress, quest, scoreboard, settings, skill-tree, start-screen, stats, store, tutorial
  - `themes`: cartoon, fantasy, horror, medieval, military, modern, pirate, pixel-art, sci-fi, western
- **Game UI Database** (`https://www.gameuidatabase.com`) is larger, but blocks some automated browsers. If it does, leave it and use the other site, or ask the user to pick a few screens there.

Take a screenshot of the results page instead of reading its text, which is very long. Then open only the screens you picked. Don't crawl or download the sites, because their terms forbid it.

If you can't view pictures, ask the user for one to three screenshots they like.

Write one line per reference: its link and the one idea you are taking, such as "price sits on the button". Borrow layout, hierarchy, shapes and color relationships. Never copy artwork, logos, characters or a whole screen.

## 3. Choose a direction

If the catalog has a matching entry under `styles`, start from it. Otherwise decide:

- **Colors:** five or six. One background, one panel, one text, one accent for the main action, one or two for states.
- **Fonts:** one for titles and one for everything else, or a single one.
- **Shape:** one corner size and one border style, used everywhere.
- **Signature:** one memorable detail that fits the game, such as a tilted header. Keep the rest quiet.

Then plan the layout:

- Rank what is on screen. The most important thing is the largest or has the most contrast.
- Group related things, and leave out anything the player doesn't need there.
- On a HUD, keep the center clear. On phones, the bottom left is the thumbstick and the bottom right is the jump button.
- Give the main action one obvious button.

## 4. Write the plan file

XML with real Roblox class and property names. Numbers are Scale. Colors are `#rrggbb`.

```xml
<ScreenGui Name="ShopGui">
  <Vars ink="#2b1a4a" accent="#ffb52e" font="FredokaOne"/>
  <Style Name="Label" Font="$font" TextColor3="#ffffff" TextStroke="0.06 $ink"/>
  <Frame Name="Shop" Size="1 1">
    <Frame Name="Window" AnchorPoint="0.5 0.5" Position="0.5 0.5" Size="0.6 0.7" Ratio="1.6"
           BackgroundColor3="#6a3fd0" Corner="0.06" Stroke="0.012 #ffffff, 0.024 $ink">
      <TextLabel Name="Title" Style="Label" Position="0.3 0.03" Size="0.4 0.12" Text="SHOP"/>
      <Frame Name="Items" Position="0.05 0.2" Size="0.9 0.7">
        <UIListLayout FillDirection="Horizontal" HorizontalAlignment="Center" Padding="0.03"/>
        <Frame Name="Item" Repeat="3" Size="0.31 1" Ratio="0.65" BackgroundColor3="#ffffff" Corner="0.1">
          <ImageLabel Name="Icon" Position="0.1 0.1" Size="0.8 0.55" Preview="🐶|🐱|🐸"/>
          <TextLabel Name="Price" Position="0.1 0.76" Size="0.8 0.15" Text="50|75|120" TextColor3="$ink" Font="$font"/>
        </Frame>
      </Frame>
    </Frame>
  </Frame>
</ScreenGui>
```

- `<Vars>` holds colors, fonts and numbers to use as `$name`, so one edit changes the whole screen. `<Style>` holds shared properties.
- Shorthands on any object: `Ratio`, `Corner`, `Padding="sides top"` or `"left top right bottom"`, `Gradient="#top #bottom 90"`, `Stroke="thickness color offset"` (separate layers with commas, front one first) and `TextStroke="thickness color"`.
- Modifiers without a shorthand, such as `UIListLayout` and `UIShadow`, go in as child elements.
- `Repeat="8"` makes numbered copies. Values split by `|` go to the copies in turn.
- `Preview` stands in for an image: an emoji, or the path of a local picture. `Backdrop` on the `ScreenGui` sets the color behind the UI.
- The skill's rules are filled in for you: `TextScaled`, `RichText`, `ScaledSize` strokes, automatic canvas size. An object without `BackgroundColor3` is transparent.

Run the tool from this folder. It names the problem if something is wrong.

```
python scripts/mockup.py preview <plan>.xml   an HTML page with device sizes
python scripts/mockup.py shot <plan>.xml      desktop and phone screenshots, for you to check
```

Look at the result before the user does. Compare it with your references: is the main thing obvious, is spacing even, can you read everything on the phone? Fix that first.

If you can't run Python, write a plain HTML page using percentages of the parent for every size and position, and carry those numbers over as Scale.

## 5. Ask the user, then stop

Show the HTML preview with a short message: the direction in one sentence, the reference links with what you took from each, and what you had to assume. Ask what to change, and point at one or two real choices, such as "four large cards or eight small ones?" **Show names** in the preview lets them name the part they mean.

Wait for the answer. Don't build in Studio before they approve.

Change the plan file, not the HTML, and show it again until they say yes.

## 6. Build it

1. Run `python scripts/mockup.py luau <plan>.xml`, then run the result once in Studio's edit mode, or have the user paste it into the Command Bar. It stops if that `ScreenGui` already exists.
2. Fill in the images it lists. Ask the user for asset IDs. Don't invent them.
3. Add behavior in scripts: opening, closing, hover, real data. Turn repeated samples into one template to clone.
4. Compare Studio with the approved preview, then finish the workflow in `SKILL.md`.

Later visual changes go in the plan file first, if it still matches what is in Studio. If the user has edited the UI by hand, change it in Studio instead, so their work isn't lost.
