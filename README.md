# Roblox UI skill

A skill that helps Claude and other AI agents build Roblox UI that is **clean**, **organized** and **scaled**, using current Roblox UI features.

> **Early days:** the structure is in place and entries are being added.

## Install

**Claude Code**

```
claude plugin marketplace add eitan-campbell/roblox-ui-skill
claude plugin install roblox-ui@roblox-ui-skill
```

**Other agents**

Copy the `skills/roblox-ui` folder to wherever your agent keeps its skills, or tell it to read `skills/roblox-ui/SKILL.md`.

## Use

Ask for UI the way you normally would:

> Make a shop menu for my Roblox game that works on phones.

For a new screen, the agent plans first:

1. It looks at real game screens that match your style.
2. It shows you an HTML preview you can check at phone, tablet and desktop sizes.
3. You say what to change.
4. Once you approve, it builds the same design in Roblox Studio.

To skip the plan, say "just build it".

If your agent doesn't pick up the skill by itself, add this line to the `CLAUDE.md` or `AGENTS.md` in your game's project:

```
For any Roblox UI work, look at the existing UI first, then use the roblox-ui skill.
```

## How it works

The agent reads one short file, [`SKILL.md`](skills/roblox-ui/SKILL.md), which holds the basic rules and a one-line catalog of everything else. It then opens only the entries it needs, so the catalog can grow without making each task more expensive.

| Folder | What's inside |
| --- | --- |
| [`features`](skills/roblox-ui/features) | How to use each Roblox UI feature |
| [`elements`](skills/roblox-ui/elements) | How to build each kind of UI |
| [`styles`](skills/roblox-ui/styles) | Colors, fonts and shapes for each look |
| [`planning.md`](skills/roblox-ui/planning.md) | How the agent plans a new screen |

## Help improve it

- [Suggest an entry or report a problem](https://github.com/eitan-campbell/roblox-ui-skill/issues/new/choose)
- [Add an entry yourself](CONTRIBUTING.md)

## Credits

Made by [Eitan Campbell](https://github.com/eitan-campbell) with [Claude](https://claude.com) as co-author. Not affiliated with Roblox Corporation.

[MIT license](LICENSE)
