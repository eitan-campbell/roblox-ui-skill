# Contributing

You don't need to know git or how to code to help.

## Suggest or report something

Open an [issue](https://github.com/eitan-campbell/roblox-ui-skill/issues/new/choose) and pick the form that fits. Rough notes are fine.

## Add an entry

An entry is one short Markdown file about one thing.

| You want to describe | Folder | Template |
| --- | --- | --- |
| Something Roblox provides | `skills/roblox-ui/features/` | [`feature.md`](templates/feature.md) |
| Something you build, like a button or shop | `skills/roblox-ui/elements/` | [`element.md`](templates/element.md) |
| A look, like cartoony or medieval | `skills/roblox-ui/styles/` | [`style.md`](templates/style.md) |

**On github.com**

1. Open the template, choose **Raw**, and copy everything.
2. Go to the matching folder and choose **Add file**, then **Create new file**.
3. Name it in lowercase with hyphens, such as `shop-menu.md`, and paste the template.
4. Replace `{{title}}` and every `TODO`.
5. Choose **Commit changes** and open a pull request.

**On your computer**

```
python scripts/catalog.py new element "Shop menu"
python scripts/catalog.py update
python scripts/catalog.py check
```

**With an agent**

Open the repo in your agent and tell it what to add. It will find its instructions in `AGENTS.md`.

## The settings at the top of an entry

| Setting | Meaning |
| --- | --- |
| `summary` | What it does and when to use it, in 120 characters or less. Agents choose entries by this line alone. |
| `status` | `draft` keeps it out of the catalog. `ready` puts it in. |
| `verified` | Date the example was last run in Roblox Studio, like `2026-01-31`. For a style, the date it was last tried in a preview. |

Every entry of a kind has the same sections in the same order. Feature entries end with a link to their page on [create.roblox.com/docs](https://create.roblox.com/docs), or the line `No Roblox docs page yet.`

Keep entries short. Agents already know the basics, so write down what they get wrong: newer features, exact values, common mistakes.

Pull requests are checked automatically. If a check fails, its log names the file and the problem.
