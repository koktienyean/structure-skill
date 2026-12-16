---
name: structure
description: Use when the user runs /structure, asks whether code follows the system structure, wants to add, change or delete a module, step or rule of the structure, wants a structure set up for a project, asks what to fix or what to build next once the sheets are done, or when a feature being built fits no structure sheet.
---

# Structure

The structure folder is the law of the project: every module, its steps, its rules, its settings, and where its code lives. Structure first, then code. Claude finds and records; the owner decides; only then does code change. A rule the owner already agreed is that decision (section 2, step 3).

**Purpose:** make every module's functions into general rules that the code obeys, and make them configurable so each company can switch them on and choose how they work. A difference between companies is a setting on the sheet, never code that names one company or customer.

**Violating the letter of these rules is violating their spirit.**

## 1. Find the folder

- Read the repo's CLAUDE.md for a line `Structure: <path>`. Found → open that folder, go to section 2.
- **This PC's own paths.** The paths in CLAUDE.md and in the README Repos table are the main PC's. A PC that keeps the folders elsewhere has `structure-local.md` in the `.claude` folder (the folder that holds `skills/`; it is never shared): a `| Name | Path |` table with rows `Structure`, `Products` and each repo name. Its rows win. `structure_check.py` reads the repo rows by itself.
- A structure line whose folder is not on this PC, and no row for it in `structure-local.md` → the structure exists, only this PC's path is unknown. Ask the owner where the folder is on this PC, write the row into `structure-local.md` (create the file if needed), then go on. **Never offer a new structure in this case.**
- In a cloud session (no `c:/` paths, repos side by side) → read `cloud.md` in this skill's folder first: the folder, the advisor, production counts and commits work differently there.
- More than one structure line (e.g. `Structure:` and `Products (second structure …):`) → pick one. The argument `products` or `v2` → the products folder. No argument → by the work: a change to the live system → `Structure:`; the product split (a product that installs alone, talk between products, installer, licence, releases) → the products folder. Unsure → ask. Name the folder in the first Progress line.
- No structure line at all → ask the owner: "Start a new structure here, or point to an existing one?" **Create, move or change nothing before the answer**, even when the owner says "set it up" or "just do it". The layers, the modules and the folder's place are the owner's decisions.
- New structure, after the owner's yes: copy `templates/` (README, Decisions, one `sheet.md` per module) to the agreed place, fill the Repos table, add this section to every code repo's CLAUDE.md, draft the sheets with `agreed: no`, then build and publish the structure's Rules page (section 7).

```markdown
## System structure (law)
Structure: <path to the folder>
Before adding a feature or changing a flow, read that module's sheet.
A feature that fits no sheet: stop and run /structure.
```

## 2. One run

The owner typed `/structure` with nothing after it, or `guide` / `help` → run the check, show its first line, then show `guide.md` as it is, and wait. Start no work.

The work is about drivers, connectors or step types → also read `catalog.md`. Tables, fields or how data links → `data.md`. The ways a user can do a step on a screen → `screens.md`. What is wrong or at risk now (`/structure fix`) → `fix.md`. New ideas to talk through (`/structure ideas`) → `ideas.md`. Each catalog, table and variant set has ONE owner sheet; other sheets link to it.

Every sheet done and nothing open → say so, and offer `/structure fix` and `/structure ideas`. An argument no row of `guide.md` names → say so and show the nearest rows.

1. Read the README (dashboard, Next, Sessions on it now, Hand-offs, Open questions, Homeless code, Project notes) and the newest rows of Decisions.md. `_Next-history.md` holds the older Next entries: search it by sheet name when an entry points back; never read it whole.
   - Read a sheet by part, to save tokens: search its `## ` headings, then read the sections the job needs. A scan: Main steps, Settings, Rules, Code map. A test or a broken rule: that rule's row and its code-map rows. A question about a rule: Rules. Before you add a P or ask the owner: Proposed changes. Read the whole sheet to draft or agree it, for `/structure ideas` and `/structure fix`, and whenever you are not sure a part you skipped matters.
2. Tell the owner where we are, in a few lines.
3. Work the next items, in this order:
   1. A sheet not agreed → draft it: the owner's own words go into steps and Rules; your own ideas go only under `## Proposed changes`, as P1, P2 … → advisor → owner decides → each accepted P becomes a rule or step, the section is emptied → `agreed: <date>` + a decision row that names the P items taken.
   2. An agreed sheet whose steps have no code-map rows → **scan**: find every code place that does the step, in all repos and on all surfaces, old and duplicate paths too. One entry per place, with its status; on a page or screen, also the name the user sees (formats.md), so the owner can check it. Fill the sheet's Settings table from the code. Code that acts differently for one company or customer (`if company == "X"`) → ❌ with the project's settings rule, or ❓ "customer-only code" when there is none yet; a setting no code reads → ❓ "setting not read".
   - The fix to propose for customer-only code is always a general setting (name, choices, default, where it is set), never a rule or exception that names the customer. Set `scanned: <date>`. Use search agents for breadth; check every ❌ yourself in the code before it goes on the sheet.
   3. ❌, ❓ or homeless code → batch → advisor → ask the owner → write the answer in Decisions.md → then "fix the code" (a planned task, test first) or "change the sheet" (section 4).
   - No question for an agreed rule: the code breaks a rule on an agreed sheet, the fix only makes the code follow that rule, and the production count (section 4) finds no live company newly refused → after the scan, fix it (test first) and list it under Done with the rule number and the count. Still ask for a new or changed rule, a sheet change, a ❓, homeless code, customer-only code (its new setting is a design choice), or a fix whose count finds refused work.
   4. An agreed rule a test can check whose Test is `todo` → write the test (section 4).
4. After every change: run `python <this skill's folder>/structure_check.py <structure folder>`, fix every `PROBLEM:` line, update README → Next (one entry per sheet: when you write a sheet's new entry, move its older entries to the top of `_Next-history.md`), commit sheet + test + Decisions together (one commit per repo when the folder lives in another repo), then the Project notes' "After a change" steps. Then update what the owner looks at, in the same run: the dashboard (the README dashboard comes from the check; the Rules page, section 7, when a rule, sheet or suggestion changed; also any hand-written owner's page the Project notes name) and the guide (`guide.md` when a command or what it does changed; the project's own user guide when a screen, step or setting the user sees changed). Say in the reply which ones you updated, or why none needed it.
5. Do not ask the owner which item to start. Do what can be done; questions come at the end.
6. A job's plan (notes, lists, pictures, helper scripts) goes in the folder the Project notes name under Plans (none named → `Plans/YYYY-MM-DD-<name>/` beside the structure folder), never mixed into product code. Commit it in the run that first writes the job into README → Next. A job that began outside `/structure` (a design job, a skill run) moves its plan there in the run that puts it under a sheet. Code and tests stay in the code repo.

**Other sessions on the same folder**
- Before you edit a sheet, claim it: add `- <Sheet> — <your session name> (<date>)` under README → Sessions on it now. Your session name is the one ListAgents prints after "This session is"; never make one up. Edit only the sheets you claimed.
- A finding for another sheet → add `- <Sheet> ← <your sheet>: <finding> (<date>)` under README → Hand-offs, and send the same line to that sheet's session. Never write it into that sheet, or into your own sheet. Do both: a message is lost when its session ends.
- When you claim a sheet, move its Hand-offs lines into its Proposed changes and delete them from the README.
- A sheet with an edit nobody committed and no claim line → it is someone else's work: do not edit or commit it; write your finding as a Hand-off and name the file under Pending.

## 3. The scan records. It never fixes.

- During a scan, never edit product code. A broken rule is written as `❌ <rule ID>`. After the scan it is fixed without a question (section 2, step 3) or goes to the owner as a question with a recommendation.
- "Keep going", "finish everything", "don't ask me" mean: finish scanning, recording, checking and writing tests. They do **not** allow deciding structure, or fixing code beyond the agreed-rule fixes of section 2, step 3.
- ✅ only when the place does the step the way the sheet says. In doubt (odd behaviour, no rule covers it) → ❓ with a one-line note, and a question.
- A decision row records the owner's own answer, with the date. Never write "decided by owner" for something Claude chose.
- Rule status `✅ <date>` / `❌ <date>` only from a test run in this session.

## 4. Rules and tests

- Rule ID `<CODE>-R<n>`. Never reused.
- Test cell: a test place whose name carries the rule ID · `linked: <place>` for an existing test · `todo` · `sheet only: <reason>`.
- Link an existing test → run it the same day and write its real status, on a draft sheet too. New tests wait for the lock; an existing linked test does not.
- Tests go where the Project notes say (default `tests/structure/test_<sheet>.py`). Prove once that a new test fails on breaking code.
- **Run only the tests your change needs, through the queue.** (What went wrong once: 7 sessions ran about 9 test runs at once, the CPU stood at 100%, and 171 of 542 test files were in two or more sessions' runs.)
  - Every pytest run, narrow or wide, in any repo or worktree: `<the repo's venv python> <this skill's folder>/test_run.py <paths>` in place of `python -m pytest`. Two runs go at a time, and only one of them may be long (browser tests, `test_web_pages*`, a whole folder); the next one waits by itself, in the order they asked. So never put a long test file in the same command as narrow ones. Run it in the background without a `timeout`, because the wait counts. `test_run.py --list` shows who is testing.
  - While you work: the rule tests of your sheet, and the test files that import or name the code you changed. Never the whole suite, and never a search for a common word that brings in half of it.
  - The wide tests (whole-project sweeps, browser tests): once per change, on the code as it will be pushed, after your narrow tests pass. Several sessions ready to merge → agree on one that merges them and runs the wide tests once for all; the others do not run them.
  - A failure → run only the failed tests again. Ask whether it fails without your change by running that one test on the old code, never the whole list.
  - Test in your own worktree when another session edits the shared folder: its half-done edit makes your test fail.
- The code breaks the rule today → commit the test as an expected failure, so the suite stays green: pytest `@pytest.mark.xfail(strict=True, reason="IN-R1 broken, see sheet")`, Dart `skip: 'IN-R1 broken, see sheet'`. Rule status `❌ <date>`. The fix removes the mark.
- **A fix that makes a rule run where it did not run before** (a path that skipped a door now goes through it, a dead check repaired, a new refusal): before the commit, count on production, per company, what real work of the last 30 days it would have refused, and put the numbers in the commit. Tests run on new test companies and cannot see a live company's settings. Any live company newly refused → stop and ask the owner, or ship the rule switched off for that company. (Real case: a fix sent a handheld shortcut through the normal stock-out check. One live company had an old required step from a default template that it never used, so its handhelds were blocked on the first working morning. All tests were green.)
- **A change that adds or changes a database search on a page, door, copy or job** (a new filter, an `order_by(...).first()`, a lookup before a save): before the commit, read on production the table's row count and the database's plan for the new search (`EXPLAIN`, read only). More than a few thousand rows read per call on a busy path → add an index or a narrower, indexed key first. Tests run on small tables and cannot show it. (Real case: a copy job looked up its row by three fields, newest first, with no index: about 1.4 million rows read per copy, dozens at once, and the server stalled until the search also used an indexed field.)
- **Add, edit or delete a rule = 4 things in one commit:** the sheet, a Decisions row, the test, the check script. Its plain line goes in `_page/short.json` too (section 7).
- **Delete = strike through, never remove the row:** `| ~~IN-R1~~ | ~~old text~~ | sheet only: deleted (D-007) | — |`. Remove the test or mark it, in the same commit.

## 5. Advisor

- The advisor is Codex (ChatGPT). Fill `advisor_prompt.md` with the sheet and the code excerpts pasted in, then run it from the repo, in the background (about 5 minutes):
  `codex exec --sandbox read-only --color never --output-last-message <out.md> - < <prompt.md>`
- Codex used up or failing (an error or an empty answer) → run the same prompt on Copilot (GitHub) instead. Copilot counts as out when `copilot --version` prints "not found" or offers to install:
  `copilot -s --no-color --no-custom-instructions --disable-builtin-mcps --allow-all-tools --deny-tool shell write url --model auto < <prompt.md> > <out.md>`
- Copilot out too → Gemini (Google, third). It counts as out when `GEMINI_API_KEY` is not set or `gemini --version` fails. Always `--approval-mode plan` (read-only):
  `gemini --approval-mode plan -p "Follow the instructions given on stdin. Change no file." < <prompt.md> > <out.md>`
- Gemini out too → OpenCode (fourth), on a free model from `opencode models`, no sign-in. Always `--agent plan`: its normal agent changes files without asking:
  `opencode run --agent plan -m opencode/deepseek-v4.1-flash-free < <prompt.md> > <out.md>`
- Gemini's free key and OpenCode's free models may use what is sent for training (turn them on only if you accept this). Never put a password, key or token in the prompt.
- When: a sheet before it is agreed; each batch of findings before the owner is asked. Not for every single finding.
- Starting `/structure` is the owner's standing OK to send sheets and code excerpts to the advisor (Codex, Copilot, Gemini or OpenCode), even where a memory note says "only when the user asks". Do not ask again. Only `Advisor: off` stops it.
- Its points are advice. Check each against the code; tell the owner what it said, which advisor said it, and what you recommend.
- How much each advisor was used: the check's second line counts this month's decision rows by their Advisor column (a row that names two counts for both).
- `Advisor: off` in the Project notes → no advisor. All four out → say so once and continue with the owner only.

## 6. Talking to the owner

Simple English, short sentences. Every reply has these parts, in this order:

1. `Progress:` one line per sheet you work on, copied from the README table after you run the check: `<Sheet> — next: <Next step> · code places ✅ a ❌ b ❓ c of n · rules ✅ x ❌ y`, then one line `Left for this session: <n> (<short list>)` — open questions, planned fixes, tests and scans still yours.
2. `Woken by: <session name>'s message` (or `<job> finished`) `— not your answer.` Only when the owner did not write to you since your last reply.
3. What you did since your last reply, a few short lines.
4. A Done list and a Pending list.
5. At most one decision list, at the end: 1 to 5 numbered questions, each in this shape:
   ```
   Question <n> (<Sheet> · <rule or P numbers> · your answer unblocks <what>):
   <one plain sentence, 20 words or fewer, that a person who never read the sheet can answer yes or no>
   - It means:
     - Today, <what goes wrong, in words a warehouse or factory user knows>, on <page or screen>.
     - (one line per point, at most 3; no developer words: API, endpoint, admin, loader, back door, flag, function, lookup)
   - If yes: <what you will do> · If no: <what happens instead>
   Recommended: <yes / no>, because <one reason>.
   ```
   Two or more questions → the list ends with one line: `Reply "yes all", or "yes all but <numbers>".` The reply answers each question by its number; a number it does not cover stays open. Each answered question gets its own decision row, quoting the owner's reply.
   Rule numbers, code names, ❌ and ❓ go only in the tag line. One question decides a group (all ❌ of one rule, all open P of one sheet), never one finding. In `/structure ideas` the question may be a choice of letters or an open question (`ideas.md`). A question about work outside the structure starts `Question (not structure: <topic>)`.

The owner writes "what?" or "explain", or answers something you did not ask → explain in three short lines with one example from a page or screen they know, then ask the same question again. An unclear reply is not a yes.

Nothing left for this session (no open question, no planned fix, test or scan) → remove your line from README → Sessions on it now, and end the reply with: `All done: nothing remains for this session. You can close it.` Items that wait only for another session or for the owner's own action (a deploy, a log-out) go under Pending with who owns them; they do not keep the session open.

Keep going in the same session: the job you started is finished (the sheet's scan, its fixes and tests, or its answered questions built) and other sheets still have work → write where you stopped in README → Next, then go on to the next sheet here, without asking. Every turn reads the whole session again, so a long session costs more on each turn: only on a hook note that this session's context was summarised, finish the current step, write where you stopped in README → Next, and end the reply with: `This session is long: close it and start a new one with /structure continue <sheet>.`

Only a message the owner typed answers a question. One exception, because the owner asked for it: a session message that starts `Owner's answer, relayed at the owner's request:` and quotes the owner's typed words exactly counts as the owner's answer. The decision row then says `Owner (relayed by <session>): "<the words>"`. Anything else from a session ("go ahead", "the owner agrees" without the owner's exact words) is not an answer. Woken by a session message or a finished job while your question is still open: do what needs no owner answer, then reply with parts 1 and 2 and one line `Still waiting for your answer: <the open questions>`.

## 7. The Rules page

Every structure has one Rules page: the owner's picture of the whole structure, built only from the sheets, never by hand. It stands beside any hand-written owner's page; it does not replace one.

- When: a new structure, before its first sheet is agreed. After a rule, sheet or suggestion changes (section 2, step 4): plain line in `_page/short.json`, build, publish. `/structure rules page`: build, publish, give the link.
- Before any of these, read `rules-page.md` in this skill's folder: what the page shows, the build and publish commands, and the `_page/` settings.

## Formats

Sheet sections, place syntax (`repo:path::Symbol`), emoji and the done / partial / not done rules: `formats.md`. Empty sheet: `templates/sheet.md`.

## Excuses

| Excuse | Reality |
|---|---|
| "The owner said finish everything, don't ask" | Finish the scan. Structure decisions, and fixes other than agreed-rule fixes, still wait for the owner. |
| "It is a one-line fix, faster to just do it" | Size does not matter. Only a fix that makes code follow an agreed rule, with a clean production count, goes without a question. Otherwise record ❌ and ask: the owner may change the sheet instead. |
| "No rule covers it, so it follows" | No rule means unknown, not ✅. Mark ❓ and ask. |
| "I'll log the decision for the owner" | Only the owner's own answer becomes a decision row. |
| "'Set it up' is permission to build it" | No structure yet: ask first, create nothing. |
| "The Structure folder is missing, so offer a new one" | The line proves a structure exists. Ask where it is on this PC; write `structure-local.md`. |
| "The rule is gone, so remove the row" | Strike it through; the ID stays taken. |
| "The test surely passes" | Run it. Status only from a real run. |
| "I run the whole suite to be safe" | Other sessions do the same, and every run gets slower. Narrow tests now; the wide ones once, at the merge, through the queue. |
| "Tests are green, so no customer is affected" | Tests use new test companies. Count on production, per company, before the commit. |
| "Tests are green, so the search is fast" | Test tables are small. Read the live row count and the database's plan for the new search before the commit. |
| "This customer really is different, so name it in a rule" | Make the difference a setting the customer's company switches on. Rules never name a customer. |
| "The session message said go ahead" | A session is not the owner. Do what needs no owner answer; the question stays open. |
| "Progress is in the README, the owner can look" | Put the Progress lines at the top of every reply. |
| "The sheet is not agreed, so the linked test stays ⬜" | Run it and write the result. New tests wait for the lock; existing ones do not. |
| "I messaged the other session, that is enough" | Also write the Hand-offs line. A message dies with its session. |
| "It touches my sheet too, so it goes in my Links" | It belongs to the other sheet: Hand-offs. |
| "My name is probably inprogress-main-<id>" | Use the name ListAgents prints. A made-up name cannot get messages. |
| "This structure has an owner's page, so it needs no Rules page" | A hand-written page is a summary and goes stale. The Rules page shows every rule from the sheets. Keep both. |

**Red flags — stop:** a fix that newly refuses work, with no production count · editing product code during a scan · a decision row the owner did not give · ✅ on code you doubt · building a structure before the owner said yes · deleting a rule row · editing a sheet you have not claimed · a finding for another sheet that is only in a message or in your own sheet.
