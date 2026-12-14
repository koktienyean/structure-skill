# In a cloud session

Read this when `/structure` runs in a cloud session (SKILL.md section 1).

A cloud session (Claude Code on the web: a Linux container, the repos checked out side by side, no `c:/` paths) is not the owner's PC. The rules above hold, with these changes:

- **Folder:** the path on the `Structure:` line is a PC path. Take its last two folder names and look beside the code repo (e.g. `../my-notes/00-Structure`). The check needs the repos' paths too: write a `| Name | Path |` table for this container (same form as `structure-local.md`) in the scratchpad and run the check with `--local <that file>`. Do not write `structure-local.md` itself: the container is thrown away. Not there → the vault repo is not in this session: say so and stop; never offer a new structure.
- **This skill's folder:** when `~/.claude/skills/structure` is missing, the scripts are in the `claude-config` checkout, `skills/structure/`.
- **Advisor:** no `codex`, `copilot`, `gemini` or `opencode` here → all count as out (section 5). Say so once, continue with the owner only.
- **No production.** There is no way to count on production or to read a live table's plan. So the no-question fix of section 2, step 3 does not exist here, and no fix that needs a count or a plan (section 4) is committed. Record ❌, write the expected-failure test, and list the fix under Pending: "needs a production count, do it from a PC session".
- **Commits** go to the branch the session was given, one commit per repo, pushed. Never to `main`. Tell the owner the branch name of each repo.
- **Rules page:** build it; publish when the Artifact tool takes the url in the settings. Refused → Pending, with the built file's path.
- **After a summary** no hook reminds you here: read this file and the README again yourself.
