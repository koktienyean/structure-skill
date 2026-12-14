"""Self-test for rules_page.py. Run:
python -m unittest discover -s <skill dir> -p "test_*.py" -v
"""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from rules_page import _proposal, breaking_places, build, functions, main, proposals, rule_row, sheet_parts  # noqa: E402
from structure_check import Entry, Rule, Sheet  # noqa: E402

FLOW = """---
layer: flow
code: IN
agreed: 2026-10-17
scanned: 2026-10-17
---
# Inbound
Buying and receiving goods.

## Main steps
Order → Receive

## Uses / Used by
Uses: Stock ledger (adds stock), Nothing here (ignored)
Used by: —

## Rules
| ID | Rule | Test | Status |
|---|---|---|---|
| IN-R1 | A receipt adds stock once. | linked: app:t.py::test_a | ✅ 2026-10-17 |
| IN-R2 | Each line has an item. | todo | ⬜ |
| IN-R3 | See STK-R1 for the door. | sheet only: read in the code | — |

## Proposed changes (Claude's draft — the owner decides)
- **P1.** Scan the box first, e.g. with a handheld. Then the lines.
- **P2. Refuse a wrong size.** Today it passes.
  It also passes at the desk.
- P3 became IN-R4 (D-001).
Found by the scan. No rule covers these yet.

## Catalog: label printers
| Printer | State |
|---|---|
| Zebra | works |

## Code map
| Step | Web page | Note |
|---|---|---|
| Order | `app:o.py::order` ✅ IN-R2 "Orders › New" | |
| Receive | `app:r.py::receive` ❌ IN-R1 "Orders › Receive" counts twice (IN-R2 holds) | |
| Odd job | `app:x.py::odd` ❓ | |

## Not on this sheet yet
- `app:y.py` an old import
"""
SHARED = """---
layer: shared
code: STK
agreed: no
scanned:
---
# Stock ledger
One door for stock.

## Main steps
—

## Uses / Used by
Uses: —
Used by: Inbound

## Rules
| ID | Rule | Test | Status |
|---|---|---|---|
| STK-R1 | All stock moves use one door. | todo | ⬜ |
"""
README = """# System structure — Testland

<!-- structure:dashboard:start -->
<!-- structure:dashboard:end -->

## Open questions
- ~~Old one~~ answered.
- Which printer first?

## Homeless code
- `app:z.py` nobody knows

## Project notes
### Repos
| Name | Path |
|---|---|
| app | . |
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.st = self.tmp / "st"
        (self.st / "_page").mkdir(parents=True)
        for name, text in {"Inbound.md": FLOW, "Stock.md": SHARED, "README.md": README,
                           "Decisions.md": "| ID | Date | What | Why | Decided by | Advisor |\n|---|---|---|---|---|---|\n"}.items():
            (self.st / name).write_bytes(text.encode("utf-8"))

    def page(self, settings=None, short=None, menu=None):
        out = self.tmp / "page.html"
        build(self.st, out, settings or {"name": "Testland", "about": "a test"}, short=short, menu=menu)
        text = out.read_text(encoding="utf-8")
        data = json.loads(text.split("const DATA = ", 1)[1].split(";\nconst MENU", 1)[0])
        return text, {d["code"]: d for d in data}


class RuleStateTest(unittest.TestCase):
    def state(self, test, status, places=None):
        return rule_row(Rule("IN-R1", "text", test, status, False), {}, places or {})["state"]

    def test_states(self):
        self.assertEqual(self.state("linked: a", "✅ 2026-10-17"), "pass")
        self.assertEqual(self.state("linked: a", "❌ 2026-10-17"), "broken")
        self.assertEqual(self.state("sheet only: read it", "—"), "reading")
        self.assertEqual(self.state("todo", "⬜"), "notest")
        self.assertEqual(self.state("linked: a", "⬜"), "notrun")

    def test_a_place_marked_broken_beats_a_passing_test(self):
        self.assertEqual(self.state("linked: a", "✅ 2026-10-17", {"IN-R1": ["app:r.py"]}), "broken")

    def test_only_the_rule_that_opens_the_note_counts(self):
        s = Sheet(file=Path("x"), entries=[
            Entry("A", "Web", "a.py", "❌", 'IN-R1, IN-R2 "Page" counts twice (IN-R3 holds)'),
            Entry("A", "Web", "b.py", "❌", "no rule named, see IN-R4"),
            Entry("A", "Web", "c.py", "✅", "IN-R5 fine"),
        ])
        self.assertEqual(sorted(breaking_places(s)), ["IN-R1", "IN-R2"])


class ProposalTest(Base):
    def test_kinds(self):
        got = proposals(FLOW)
        self.assertEqual([(p["id"], p["state"]) for p in got],
                         [("P1", "open"), ("P2", "open"), ("P3", "answered"), ("", "note")])

    def test_a_wrapped_line_stays_in_its_item(self):
        self.assertTrue(proposals(FLOW)[1]["text"].endswith("It also passes at the desk."))

    def test_short_line_is_the_bold_lead_or_the_first_sentence(self):
        got = proposals(FLOW)
        self.assertEqual(got[1]["short"], "Refuse a wrong size.")
        self.assertEqual(got[0]["short"], "Scan the box first, e.g. with a handheld.")

    def test_still_open_stays_open(self):
        self.assertEqual(_proposal("- **P2.** Accepted as IN-R1. Still open: the desk.")["state"], "open")
        self.assertEqual(_proposal("- **P2.** Accepted as IN-R1.")["state"], "answered")

    def test_no_proposed_section(self):
        self.assertEqual(proposals("# X\n\n## Rules\n"), [])


class FunctionsTest(unittest.TestCase):
    def test_main_steps_then_other_code_map_steps(self):
        s = Sheet(file=Path("x"), steps=["Order", "Receive"], entries=[
            Entry("Order", "Web", "o.py", "✅", '"Orders › New"'),
            Entry("Receive", "Web", "r.py", "❌", 'IN-R1 "Orders › Receive"'),
            Entry("Odd job", "Web", "x.py", "❓", ""),
        ])
        got = functions(s, set())
        self.assertEqual([(f["name"], f["state"]) for f in got],
                         [("Order", "done"), ("Receive", "broken"), ("Odd job", "partial")])
        self.assertEqual(got[0]["screens"], ["Orders › New"])
        self.assertEqual(got[1]["bad"][0]["place"], "r.py")


class BuildTest(Base):
    def test_page_has_no_placeholder_left(self):
        text, _ = self.page()
        for mark in ("/*TITLE*/", "/*NAME*/", "/*FOLDER*/", "/*ASOF*/", "/*DATA*/", "/*MENU*/", "/*SITE*/", "<!--SVG-->", "<!--MENUBAR-->"):
            self.assertNotIn(mark, text)
        self.assertTrue(text.startswith("<title>Testland Structure Rules</title>"))

    def test_data_for_each_part(self):
        _, data = self.page(short={"IN-R1": "Stock is added once."})
        inbound = data["IN"]
        self.assertEqual(inbound["oneliner"], "Buying and receiving goods.")
        self.assertEqual(inbound["uses"][0], {"name": "Stock ledger", "why": "adds stock"})
        self.assertEqual({r["id"]: r["state"] for r in inbound["rules"]}, {"IN-R1": "broken", "IN-R2": "notest", "IN-R3": "reading"})
        self.assertEqual(inbound["rules"][0]["short"], "Stock is added once.")
        self.assertEqual(inbound["rules"][2]["refs"], ["STK-R1"])
        self.assertEqual(inbound["catalogs"][0]["rows"], [["Zebra", "works"]])
        self.assertEqual(inbound["notyet"], ["`app:y.py` an old import"])
        self.assertEqual(data["STK"]["functions"], [])

    def test_open_lists_skip_answered_lines(self):
        text, _ = self.page()
        self.assertIn('"questions": ["Which printer first?"]', text)
        self.assertIn('"homeless": ["`app:z.py` nobody knows"]', text)

    def test_a_rule_text_cannot_close_the_script(self):
        path = self.st / "Inbound.md"
        path.write_text(FLOW.replace("A receipt adds stock once.", "A </script><!-- trick"), encoding="utf-8")
        out = self.tmp / "o.html"
        build(self.st, out, {"name": "Testland"})
        text = out.read_text(encoding="utf-8")
        self.assertIn("A <\\/script><\\!-- trick", text)
        self.assertNotIn("A </script>", text)

    def test_menubar_and_settings_file(self):
        (self.st / "_page" / "bar.html").write_text('<nav id="bar"></nav>', encoding="utf-8")
        (self.st / "_page" / "rules-page.json").write_text(json.dumps({"name": "Testland", "menubar": "bar.html", "url": "https://x"}), encoding="utf-8")
        (self.st / "_page" / "short.json").write_text(json.dumps({"IN-R2": "Every line names an item."}), encoding="utf-8")
        out = self.tmp / "o.html"
        self.assertEqual(main([str(self.st), str(out)]), 0)
        text = out.read_text(encoding="utf-8")
        self.assertIn('<nav id="bar"></nav>', text)
        self.assertIn("Every line names an item.", text)

    def test_name_comes_from_the_readme_when_not_set(self):
        out = self.tmp / "o.html"
        self.assertEqual(main([str(self.st), str(out)]), 0)
        self.assertTrue(out.read_text(encoding="utf-8").startswith("<title>Testland Structure Rules</title>"))


NL = chr(10)


class PartsTest(unittest.TestCase):
    def test_a_sheets_parts_table_gives_each_part_its_rules(self):
        text = NL.join(["# Shipping", "", "## Parts", "words", "", "| Part | What it does | Hands on to | Rules |", "|---|---|---|---|",
                        "| Couriers | Books a parcel. | the courier | SHP-R15, SHP-R16 |", "| Run | Backup. | — | SHP-R20, DRV-R1 |",
                        "", "## Rules", "| SHP-R1 | x | todo | ⬜ |", ""])
        parts = sheet_parts(text)
        self.assertEqual([p["name"] for p in parts], ["Couriers", "Run"])
        self.assertEqual(parts[0]["rules"], ["SHP-R15", "SHP-R16"])
        self.assertEqual((parts[1]["to"], parts[1]["rules"]), ("", ["SHP-R20", "DRV-R1"]))

    def test_a_sheet_without_parts_has_none(self):
        self.assertEqual(sheet_parts(NL.join(["# X", "", "## Rules", ""])), [])


if __name__ == "__main__":
    unittest.main()
