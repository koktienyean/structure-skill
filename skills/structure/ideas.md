# Ideas — new things to build, talked through with the owner

Use when the owner types `/structure ideas`, asks what to build next, wants new modules or features, or wants to brainstorm.

**Purpose:** "one for discussion of ideas which came from advisor, and allow user to have a brainstorm discussion", with "choices based on big direction". Nothing is built in this mode. An idea becomes work only as a P item the owner picked.

## 1. Facts first (Claude)
Measure; never guess. One line each, with the number and where it came from:
- **Use:** what is used most, and where people give up (server log, database, screens).
- **Repeats:** what the user does again and again by hand.
- **Gaps:** what happens outside the system before or after a flow; repos or tools on the PC that nothing uses.
- No record of use → say so; the first idea is a small record of use (`fix.md`, Lost data).

## 2. The advisor gives ideas
- Send the facts, the README, each sheet's steps, and `_page/rules-page.json` → `about`. Never send Claude's own ideas: the advisor's list must not lean on them.
- Ask for 3 or 4 **big directions** (each one plain sentence about what the user gets, never a technology), 2 to 4 ideas under each. For every idea: what the user gets, the fact behind it (or "a guess"), its sheet (or "new part"), size S (a day or less) · M (a few days) · L (a week or more), one risk or cost. Plus the ideas it dropped because the system already does them.
- Advisor order: Codex → Copilot → Gemini → OpenCode (commands and "out" rules in SKILL.md section 5) → a fresh agent with no chat context (default subagent model, read-only). Name the one used in the reply and in `_Ideas.md`. All five out → say so once; the ideas are Claude's and are marked `Claude`.

## 3. Check and keep
- Check each idea against the sheets and the code. Already there → drop it, with one line why.
- Claude may add ideas; mark them `Claude`. The owner's ideas from the talk are marked `owner`.
- `_Ideas.md` in the structure folder (the check skips `_` files) keeps them across runs. A new run adds to it; it never starts over.

```markdown
# Ideas
| ID | Direction | Idea | From | Fact | Sheet | Size | Status |
|---|---|---|---|---|---|---|---|
| I1 | Find faster | Filter by artist | advisor (Codex) | 20 artists opened twice or more, Nov log | Galleries | S | open |
```
Status: `open` · `talking` · `picked → P<n> on <sheet>` · `dropped: <why>`. IDs are never reused.

## 4. Reply: choose a direction
Show the directions as letters A, B, C, D. Each: one line on what the user gets, then its ideas, one line each with size, and who gave it. Mark the one you recommend and why.
The question is a choice, not yes/no: "Which direction shall we talk about?" The owner may pick two, or answer "all recommended" (then go to step 6 with your picks).
Progress line in this mode: the check's first line, then `ideas: <n> open in _Ideas.md`. A question from `/structure fix` still open → one line under Pending, `Still waiting for your answer: <it>`, and the one question here is the direction.

## 5. Talk it through
One question per message, about the chosen direction:
- Ask about a real moment ("The last time you could not find a gallery, what did you try?"), or give a guess they can correct.
- After each answer, play back what you heard in 3 to 5 short lines, and write new ideas into `_Ideas.md`.
- The owner says "skip questions" or "you decide" → go to step 6 with your recommendation.

## 6. Pick
List the ideas of the direction, each with "put on sheet" or "leave", and your reason.
One question: "Put the ideas marked put on the sheets?" On yes: each picked idea → a P item on its sheet; a new part → a new draft sheet (`agreed: no`) → a Decisions row with the owner's words → `_Ideas.md` status. From there the usual path: the owner agrees the P → rule or step → test → code.
