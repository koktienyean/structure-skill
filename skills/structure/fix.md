# Fix — what is wrong or at risk, even when every sheet is green

Use when the owner types `/structure fix`, or asks what to fix, what is broken, or where the bugs are now that the sheets are done.

**Purpose:** "there is no way a system all bug is fixed." A green sheet proves only its written rules. Fix looks at the running system for what no rule covers yet.

## The five looks
Measure each on real data: logs, the database, disk, git, a test run today. A look you cannot measure → one line "not measured: <why>" in the reply. Never guess a finding.

| Look | Question | Where to measure |
|---|---|---|
| Errors | What fails today? | Server and app logs, as far back as they go (say how far): errors, 4xx and 5xx, crashes; failed or stuck runs in the database |
| Drift | Do the rules still hold? | The check with `--check-only` (it writes nothing). Every rule test the sheets' Test cells name, in every repo; a suite that would write build files → "not run: <why>". Files changed since the sheet's `scanned` date with no sheet change. Settings no code reads. Code map places that nothing reaches |
| Risk | What can hurt it from outside or by accident? | Who reaches it (tunnel, open ports, logins from outside), data that exists in one place only, secrets in git, disk space |
| Lost data | What does the system throw away that someone needs later? | Log rotation, history never saved, rows removed on rescan |
| Waste | What is slow or done twice? | Run times, file sizes, the same work in two places |

- `/structure fix <part or topic>` (e.g. "the phone app screens") → the five looks on that part only.
- The part has screens → also look at them. Render each main screen and read the pictures: for Flutter, a throwaway widget test that loads the SDK's Roboto and MaterialIcons fonts and saves PNGs at phone size (also with the server off); for a web page, a browser screenshot. Keep the throwaway test out of the repo. What the user sees there (raw error text, a wrong status icon) is measured, not guessed.
- A record that does not exist (no log, no history) is itself a finding, under Lost data. Without it, the next fix and ideas runs cannot measure use.
- Check what the data really holds before you call it a risk. An index that a scan rebuilds in minutes is not data loss; a bookmark kept only on one phone is.

## Record
- Inside a step of a sheet → a P item on that sheet: `- **P1.** [fix] <what is wrong> · seen: <number, where, date> · harm: <what the user loses>`.
- Breaks a written rule → ❌ on the code map, as in a scan (SKILL.md section 3).
- Fits no sheet → README → Open questions, or Homeless code.
- A code map entry that is wrong (nothing reaches the place, or the step is done somewhere else) → correct the map now (💀, the real place), as a scan would; deleting the dead code is a P item.
- A finding you recommend to leave gets no P item. It stays in the reply, so the owner can still ask for it.
- Claim the sheet first. A finding for another session's sheet → Hand-offs.
- Fix records only. Code changes after the owner's yes, through the usual path: P → rule (sheet, Decisions, test, check) → planned fix, test first, with the production count when it newly refuses work.

## Reply
Group the findings by harm. These are the big directions; show only groups with findings, in this order:
1. **You lose things** (data, files, history)
2. **Strangers get in**
3. **Wrong result** (a page shows or does the wrong thing)
4. **Nobody is told** (it fails without a message)
5. **Slow or wasted**
6. **The sheet is wrong** (the code map or a step does not match the code)

Each group: its findings, one line each with the number that proves it, and your recommendation: fix · leave (why).
Then one question for all groups at once: "Fix the groups marked fix?" Never ask which group to start; the owner can strike any group in the answer.
Also list what you measured that was fine (e.g. "rule tests: 120 passed in 3 repos"), so the owner sees what the check covered.
