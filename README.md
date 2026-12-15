# /structure — structure first, then code

A Claude Code skill that keeps an AI coding agent from slowly breaking your system.

Every module of your project gets one plain Markdown **sheet**: its steps, numbered rules,
settings, and a map of every code place that does each step (✅ follows · ❌ breaks · ❓ unclear · 💀 dead).
The agent finds and records. You decide. Only then does code change.

Why it exists and how it works: [POST.md](POST.md).

## Install

Copy the two folders into your Claude Code folder (`~/.claude`, on Windows `%USERPROFILE%\.claude`):

```
skills/structure    →  ~/.claude/skills/structure
commands/structure  →  ~/.claude/commands/structure
```

Needs Python 3.8+ (standard library only). Run the tests once:

```
cd ~/.claude/skills/structure
python -m unittest test_rules_page test_structure_check
```

## Start

In your project, run `/structure`. With no structure yet, it asks where to put the folder
and creates nothing before you say yes. Then type `/structure:` to see every command
(full list in `skills/structure/guide.md`).

## Optional: a second AI as advisor

Before it asks you anything, the skill sends the sheet and code excerpts to another AI for a review:
Codex CLI, then GitHub Copilot CLI, then Gemini CLI, then OpenCode — the first one installed.
None installed → it just asks you. To turn it off, write `Advisor: off` in the structure README's Project notes.
Free tiers of some advisors may use what you send for training. Never put secrets in your sheets.

## Files

| File | What it does |
|---|---|
| `SKILL.md` | The rules the agent follows |
| `guide.md` | The command list shown to you |
| `formats.md` | Exact format of sheets, README and Decisions |
| `templates/` | Empty sheet, README and Decisions for a new structure |
| `structure_check.py` | Checks the whole folder and writes the README dashboard |
| `rules_page.py` | Builds one HTML page with every rule, from the sheets |
| `test_run.py` | Runs pytest through a queue, so several sessions do not all test at once (needs pytest) |
| `data_map.py` | Lists Django model fields and links, for the Data section |
