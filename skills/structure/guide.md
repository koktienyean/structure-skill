# /structure — what you can do

The structure turns every module's work into general rules that all code obeys. Settings switch the
rules on and choose how they work for each company. There is no special code for one customer.

Type `/structure:` and pick from the menu. The old way with a space (`/structure status`) still works.

| You want | Type | Model |
|---|---|---|
| See where we are | `/structure:status` | Opus 5.5 |
| Keep going | `/structure:continue` or `/structure:continue <sheet>` (do an open item, or look in the code for what is not on the structure yet, or say all is done) | Opus 5.5 for a scan or tests · Fable to draft a sheet |
| What is wrong or at risk now, even when every sheet is green | `/structure:fix` (measures logs, tests, risks; you get fixes grouped by harm, one yes) | Fable |
| New ideas: the advisor's ideas by big direction, then talk them through | `/structure:ideas` (you pick a direction, we brainstorm, you pick what goes on the sheets) | Fable |
| A new requirement | `/structure:new-requirement <describe it>` | Fable |
| A new thing or module | `/structure:new-module <describe it>` | Fable |
| A rule the code breaks | `/structure:rule-broken <number> is broken by <what>` | Opus 5.5 |
| See rules | `/structure:rules <topic>` | Opus 5.5 |
| A question about a rule | `/structure:question <your question>` | Opus 5.5 |
| A setting: what it does, add one, or make one customer's code general | `/structure:settings <topic>` | Opus 5.5 |
| Drivers, connectors, workflow step types (one common set of commands) | `/structure:catalog <kind, e.g. label printers>` | Opus 5.5 |
| Tables, fields and how they link (like UML) | `/structure:data <part>` | Opus 5.5 |
| The ways a user can do a step on a screen | `/structure:screens <step, e.g. PO receiving>` | Opus 5.5 |
| Any other change to the structure | `/structure:discuss <topic>` | Fable |
| See or share the whole structure: parts and how they link, functions, every rule (follows, broken, by reading), suggestions | `/structure:rules-page` (every structure has one) | Opus 5.5 |

Model: the cheapest model that does the job well. Fable costs more per turn than
Opus 5.5. Pick the model when you start the session: a change in the middle
makes the session read everything again at full price.

After every change it also updates the dashboard and this guide, and says which.

How it answers you:
- Nothing becomes a rule until you say yes.
- Code that breaks a rule you already agreed is fixed without asking, when the production count shows no live company would be refused. You see it under Done, with the rule number.
- Questions come at the end as a numbered list (at most 5), each with "Today, …" lines, "If yes" and "If no". Reply `yes all` or `yes all but 2`. Not clear? Type `explain simply`.
- It goes on from one sheet to the next in the same session. Only when the session is so long that it was summarised, it asks you to close it and start fresh with `/structure:continue <sheet>`: a long session costs more on every turn.
