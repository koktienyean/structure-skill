# Public post — "Structure first, then code"

Two versions below. Both are clean: no customer names, no product names, no paths.
Pick one, paste, post.

---

## Long version (blog / LinkedIn article)

**Structure first, then code: how I keep an AI coding agent from slowly breaking my system**

I build business software with an AI coding agent every day. It is fast. Too fast.
After a few months I saw the real problem: every new feature was a small "just this once"
change. One `if company == "X"` here, one copied page there. The code still worked,
but nobody could say any more what the *rules* of the system were.

So I wrote the rules down first, and made the agent obey them.

**The idea: one "sheet" per module**

Every module of the system gets one plain-text sheet. It holds:

- **Main steps** — e.g. `Receive → Check → Put away`
- **Rules** — numbered, like `IN-R1`. Each rule has a test, or says why it can't have one.
- **Settings** — every switch a company can turn on. *A difference between customers is a setting, never code that names a customer.*
- **Code map** — every place in the code that does each step, on every surface
  (web page, API, handheld, desktop), marked ✅ follows · ❌ breaks a rule · ❓ unclear · 💀 dead.

Modules sit in four layers — edge, flow, shared, foundation. Arrows only go down.
A small script checks the whole folder: no loops, no upward links, no table owned by two modules.

**The workflow**

1. **Claude finds and records. The owner decides. Only then does code change.**
   The agent may *propose* ideas, but they live in a "Proposed changes" section until I say yes.
2. **A scan never fixes.** It only marks ✅ / ❌ / ❓. Fixing comes after, as a planned task, test first.
3. **One exception:** if code breaks a rule I *already agreed*, the agent may fix it without asking —
   but only after it counts on production how much real work the fix would have refused.
4. **A second AI reviews.** Before I'm asked anything, another model (a different vendor) reads the sheet
   and the code and gives advice. The agent tells me what it said and what it recommends.
5. **Questions come last, in plain words.** At most 5, each one yes/no, with "Today, this goes wrong on that screen",
   "If yes / If no", and a recommendation. I answer `yes all` or `yes all but 2`.

**Two lessons that became rules**

- *Tests were green, a customer was blocked.* A fix made an old check run on a path that skipped it before.
  Tests use fresh test companies. One real company had a setting from an old template, and its handhelds
  stopped on the first morning. Now: any fix that makes a rule run where it didn't, first counts — per company,
  last 30 days — what it would have refused.
- *Tests were green, the server stalled.* A new lookup had no index. On test data: instant.
  On production: over a million rows read per call, dozens at once. Now: any new database search
  gets a real row count and query plan read on production before the commit.

**Why it works**

The agent is not the problem. Missing rules are. Once the rules are written, numbered, tested
and owned by a human, the agent becomes very good at finding where code breaks them —
and very bad at quietly inventing new ones.

Structure first. Then code.

---

## Short version (LinkedIn / X thread)

I code with an AI agent every day. The danger isn't bad code. It's code with no rules.

So I made one rule: **structure first, then code.**

- Every module has a plain sheet: steps, numbered rules, settings, and a map of every code place.
- Each place is marked ✅ follows / ❌ breaks / ❓ unclear.
- Customer differences are *settings*, never `if customer == X`.
- The AI finds and records. I decide. Only then does code change.
- A second AI from another vendor reviews before I'm asked.
- Before any fix ships, it counts on production what real work it would have blocked. (Learned the hard way: tests green, customer blocked.)

Fast agent + written rules + human sign-off = a system that stays understandable.
