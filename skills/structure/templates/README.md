# System structure — {{PROJECT}}

The law of this project: every module, its steps and its rules. All code follows it.
Run `/structure` to continue. Nobody edits between the two markers by hand.

<!-- structure:dashboard:start -->
<!-- structure:dashboard:end -->

**How to read this**
- ✅ follows · ❌ breaks a rule · ⬜ not checked · 💀 dead (nothing reaches it) · ❓ fits no step
- Layers, top to bottom: **Edges** (talk to the outside, or only read) → **Flows** (a user walks through steps with its own document) → **Shared parts** (used by 2 or more flows; one owner sheet) → **Foundation** (everything needs it).
- Arrows go down, or sideways inside one layer. Never up, never in a loop.

## Next
(where the last run stopped, and what comes next)

## Sessions on it now
(one line per claimed sheet: `- <Sheet> — <session name> (<date>)`)

## Hand-offs
(findings for another session's sheet: `- <Sheet> ← <from sheet>: <finding> (<date>)`)

## Open questions

## Homeless code
(code found that fits no sheet; each line becomes a question)

## Project notes

### Repos
| Name | Path |
|---|---|

### After a change
- Run the check: `python <skill dir>/structure_check.py <this folder>`
- Rebuild and publish the Rules page when a rule, sheet or suggestion changed: `python <skill dir>/rules_page.py <this folder> <scratchpad>/rules.html`, publish to the url in `_page/rules-page.json`
