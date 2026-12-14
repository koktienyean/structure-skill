# Structure folder formats

`structure_check.py` reads exactly these. Keep to them.

## Folder

- `README.md` — dashboard between `<!-- structure:dashboard:start -->` and `<!-- structure:dashboard:end -->` (written by the script, never by hand), then Next, Sessions on it now, Hand-offs, Open questions, Homeless code, Project notes (with `### Repos` and `### After a change`).
  - Sessions on it now: `- <Sheet> — <session name> (<date>)`, one line per claimed sheet.
  - Hand-offs: `- <Sheet> ← <from sheet>: <finding> (<date>)`. The sheet's session moves the line onto its sheet and deletes it here.
- `Decisions.md` — table `ID | Date | What | Why | Decided by | Advisor`, IDs `D-001`, … newest on top.
- One `.md` per module (a sheet). Files starting with `_` are skipped.
- `_page/rules-page.json` + `_page/short.json` — the Rules page's settings and plain rule lines (SKILL.md section 7). The check reports a structure with no page URL.

## Layers

Top to bottom: `edge` (talks to the outside, or only reads) → `flow` (a user walks through steps with its own document) → `shared` (used by 2 or more flows; one owner sheet) → `foundation` (everything needs it). Arrows go down, or sideways in one layer; never up, never in a loop. The script reports both.

## Sheet

- **Front matter:** `layer`, `code` (required), `agreed` (`no` or a date), `scanned` (empty or a date).
- **Title:** the first `# ` line. Other sheets name it in their Uses line.
- **Main steps:** first line under `## Main steps`. `A → B → C` = a sequence; `A · B · C` = separate steps; `—` = none.
- **Uses:** `Uses: Stock ledger (IN), Master data (item)` — sheet titles, text in `( )` ignored, `—` = none.
- **Used by:** written by the script. Do not edit.
- **Rules:** `| ID | Rule | Test | Status |`
  - Test: `<place>` (name carries the rule ID) · `linked: <place>` · `todo` · `sheet only: <reason>`
  - Status: `✅ YYYY-MM-DD` / `❌ YYYY-MM-DD` (real run that day) · `⬜` (not run) · `—` (sheet only)
  - Deleted: `| ~~IN-R3~~ | ~~text~~ | sheet only: deleted (D-n) | — |`
- **Settings:** `| Setting | Choices (default) | Where it is set | What it changes |`, one row for every setting this module reads (company settings, feature switches, item or warehouse flags). Every "Turned on by" in Can add, Can join and Modes names a row here. The script ignores this section.
- **Data**, **Screen variants**, **Catalog: <kind>:** formats in `data.md`, `screens.md`, `catalog.md`. The script reads only Data: a table that two sheets mark `owns` is a PROBLEM.
- **Proposed changes (Claude's draft — the owner decides):** Claude's own ideas, `- **P1.** …`, numbered. The script ignores this section. On lock, each accepted P becomes a rule or step, and the section is left empty.
- **Code map:** `| Step | <surface> | <surface> … | Note |`. Each cell: entries separated by `<br>`, each `` `<place>` <emoji> <free text> `` (e.g. `` `django:receiving.py::receive` ❌ IN-R1 ``). `—` = nothing.
  - On a page or screen (Web page, Handheld, Windows), the free text starts with what the user sees, in quotes: the menu path and URL of a web page, the tile or screen title in the app. E.g. `` `django:views_scanning.py::CompleteStockInView` ❌ IN-R1 "Orders › Receiving › Complete Stock In" /inventory-order/complete-stock-in/ `` · `` `flutter:lib/screen/receive_po.dart::ReceivePoScreen` ✅ tile "Receive PO" ``.
- **Parts** (optional, for a product or a big module): `## Parts` before the Rules, a table `| Part | What it does | Hands on to | Rules |`. Every rule of the sheet sits in one part; the Rules page shows the rules under their part.
- **Not on this sheet yet:** `- ` lines for code of this module that fits no step.

## Place

`repo:relative/path::Symbol`. `repo:` may be left out when there is one repo. `::Symbol` is optional; when given it must appear in the file. Repo paths come from the README Repos table; a relative path counts from the structure folder.

## Emoji

✅ follows · ❌ breaks (name the rule) · ⬜ not checked · 💀 dead (needs an existing `D-n` in its note) · ❓ fits no step / in doubt

## Status

- **Step:** no entries or all ⬜ → not done · all ✅ (or 💀 with a decision) → done · else partial. Any ❌ draws a red border.
- **Sheet:** not agreed, no entries, or all ⬜ → not done. Done = every entry ✅ (or 💀 with a decision), every main step done, every checkable rule `✅`, nothing under "Not on this sheet yet". Else partial.
