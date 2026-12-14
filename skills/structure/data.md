# Data — tables, fields, and who owns them

Use when the work is about tables, fields, or how data links (the owner's "UML" view).

## Owner by hand, fields from the code
- Each sheet has a `## Data` section. A sheet **owns** a table when only its code writes that table (create, change, delete). Every other sheet **reads** it, or changes it through the owner's door.
- Write the owner of each table by hand: the code cannot tell ownership.
- Take the fields and links from the code, never type them. Django: `python <this skill's folder>/data_map.py <file or folder> …` prints each model with its fields and links.
- A table no sheet owns → add it to README → Open questions. A table two sheets own → the check prints a PROBLEM.

## Format

```markdown
## Data
| Table | Owner? | Key fields | Links to |
|---|---|---|---|
| Stock | owns | item, location, quantity | Item (Master data), Location (Master data) |
| Item | reads | code, name | — |
```

`Owner?` is `owns` or `reads`. Key fields: the few fields a rule or a step needs, not all of them.

## Rule a data map brings (propose it as a P item; the owner decides)
- One table, one owner: only the owner's code writes it; other parts call the owner's door.

## Scan
- Code that writes a table its sheet does not own → ❌ with the one-owner rule (or ❓ until it is agreed), on the writer's code map.
