# The Rules page

Read this before you build, publish or change a Rules page (SKILL.md section 7).

Every structure has one Rules page: the owner's picture of the whole structure, to read and to show others. It has the same look on every structure and comes only from the sheets, so nobody writes it by hand. It stands beside any hand-written owner's page; it does not replace one.

It shows:
- **Relations:** the parts by layer, with arrows for "uses". Click a part to see what it uses and who uses it.
- **Functions:** each main step of a part with its state, its screens and the code places that break a rule; the part's catalogs.
- **Rules:** every rule in one plain line. State: follows · broken · no test · test not run · checked by reading. A rule shows broken when its test failed, or when the code map marks a place ❌ with that rule first in the note.
- **Suggestions:** Proposed changes (waiting, answered, notes), code on no sheet, and open questions.
- **Ask the advisor:** the viewer's own Claude answers from the page's data.

How:
- Build: `python <this skill's folder>/rules_page.py <structure folder> <scratchpad>/rules.html`. It prints the rules with no plain line, then the URL to publish to. Look: `rules_page_template.html`.
- Publish: Artifact tool, `url` from the settings. The first publish takes `icon: "rules"` and `capabilities: {sample: {}}`; write the new URL into the settings at once. Later publishes leave `capabilities` out, which keeps the advisor panel.
- `_page/rules-page.json`: `url` (no url = a `PROBLEM:` from the check; with a url, the README dashboard links it), `name`, `about` (a few words for the advisor). Only when needed: `title`, `order` (layer → sheet titles, left to right), `links` (the structure's other pages), `from` (sheets of another structure that bind this one), `menubar` (a file a menu script writes), `habits_title` + `habits`, `builder` (the structure's own script that adds to this one; e.g. one that adds a web-menu check), `check` (the structure's own check of its pages, a script beside the settings and its arguments, e.g. `menu.py --check`; each line it prints starting `PROBLEM:` is a problem of the structure check, so a page that drifts from its look shows up).
- `_page/short.json`: `{"IN-R1": "plain line"}`, one per live rule, 110 characters at most, in words the reader knows, with no code names. Claude's wording: the rule text stays the law. A rule with no line shows its agreed wording until it gets one.

When: a new structure, before its first sheet is agreed. After a rule, sheet or suggestion changes (section 2, step 4): plain line, build, publish. `/structure rules page`: build, publish, give the link.
