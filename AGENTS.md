# Guide for agents editing this repo

This repo holds one skill, `skills/roblox-ui/`, that teaches agents to build Roblox UI. This file is about changing the repo. To build UI, read `skills/roblox-ui/SKILL.md` instead.

## Where things go

| Path | Holds |
| --- | --- |
| `skills/roblox-ui/SKILL.md` | Rules for every UI, workflow, generated catalog |
| `skills/roblox-ui/planning.md` | How to plan a new screen: references, HTML preview, approval, build |
| `skills/roblox-ui/scripts/` | `mockup.py` turns a plan file into a preview or Roblox instances. `preview.html` draws the preview |
| `skills/roblox-ui/features/` | One file per Roblox UI feature |
| `skills/roblox-ui/elements/` | One file per kind of UI, such as a button or shop |
| `skills/roblox-ui/styles/` | One file per visual style, such as cartoony or medieval |
| `templates/` | Starting point for each kind of entry |
| `scripts/catalog.py` | Creates, checks and lists entries |
| `tests/shop.xml` | Plan file that GitHub uses to check `mockup.py` |

## Adding or changing an entry

1. Look for an existing entry on the topic. Extend it rather than adding a second one.
2. For a new one, run `python scripts/catalog.py new <feature|element|style> "<Title>"`.
3. Fill in every section. Keep the headings and their order, and add no others, so every entry reads the same way. End a feature with its `create.roblox.com/docs` link, or the line `No Roblox docs page yet.`
4. Set `status: ready` and `verified` to the date the example was last run in Roblox Studio. If it hasn't been run, leave `status: draft` and say so. For a style, use the date its `Vars` were last tried in a preview.
5. Run `python scripts/catalog.py update`, then `python scripts/catalog.py check`, and fix every problem.

## Keeping usage low

`SKILL.md` stays in an agent's context for the whole chat once the skill is used, so every line there costs something on every UI task. An entry costs something only when it is opened.

- Put a rule in `SKILL.md` only if it applies to every UI. Anything narrower belongs in an entry.
- The `summary` is all an agent sees when choosing what to open. Say what it does and when to use it, in words a user would use, in 120 characters or less.
- Write only what an agent would get wrong without the entry: new features, exact property names and values, house style. Skip what it already knows, such as what a Frame is.
- One topic per entry, with one short working example. Aim for under 4,000 characters.
- Give each fact one home. Refer to another entry by name rather than repeating it.

## Changing the mockup tool

- `CLASSES` in `mockup.py` lists what a plan may use. Add a property there only if Roblox has it and `preview.html` can draw it, because the preview is what the user approves.
- `RULES` holds the skill's rules that the tool fills in. When a rule in `SKILL.md` changes, change it there too.
- Match the preview to sizes measured in Studio, not to how CSS would do it.
- Afterwards, run `python skills/roblox-ui/scripts/mockup.py shot tests/shop.xml` and look at both pictures.

## Accuracy

Use what the maintainer or contributor supplied and the current Roblox documentation. If the two disagree, tell them which you followed and why. If something is missing or looks wrong, ask. Don't fill gaps from memory, because outdated knowledge is the problem this skill exists to solve.

## Commits

One topic per commit, with a short imperative subject such as `Add button element`. Commits Claude helped with end with:

```
Co-Authored-By: Claude <noreply@anthropic.com>
```
