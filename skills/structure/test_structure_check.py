"""Self-test for structure_check.py. Run:
python -m unittest discover -s <skill dir> -p "test_*.py" -v
"""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from structure_check import *  # noqa: E402,F401,F403

INBOUND = """---
layer: flow   # edge | flow | shared | foundation
code: IN
agreed: 2026-10-17
scanned: 2026-10-17
---
# Inbound
Buying and receiving goods.

## Main steps
Purchase Order → Receiving → Put-away

## Uses / Used by
Uses: Stock ledger (IN), Master data (item)
Used by: —

## Rules
| ID | Rule | Test | Status |
|---|---|---|---|
| IN-R1 | Receiving adds stock | app:tests/test_in.py::test_in_r1_adds_stock | ✅ 2026-10-17 |
| IN-R2 | Location defaults to staging | sheet only: set on a setup screen | — |
| ~~IN-R3~~ | ~~Old rule~~ | sheet only: deleted | — |

## Code map
| Step | Web page | API | Note |
|---|---|---|---|
| Purchase Order | `app:po.py::PoView` ✅ | — | |
| Receiving | `app:recv.py::ReceiveView` ✅ | `app:api.py::receive` ❌ IN-R1<br>`app:api2.py` ⬜ | |

## Not on this sheet yet

## Links
"""

STOCK = """---
layer: shared
code: STK
agreed: 2026-10-17
scanned: 2026-10-17
---
# Stock ledger
The one place stock changes.

## Main steps
—

## Uses / Used by
Uses: —
Used by: —

## Rules
| ID | Rule | Test | Status |
|---|---|---|---|
| STK-R1 | Every stock change goes through adjust | app:tests/test_stk.py::test_stk_r1_one_door | ✅ 2026-10-17 |

## Code map
| Step | Web page | API | Note |
|---|---|---|---|
| Adjust | `app:stock.py::adjust` ✅ | — | |

## Not on this sheet yet

## Links
"""

MASTER = """---
layer: shared
code: MD
agreed: no
---
# Master data
Items and locations.

## Uses / Used by
Uses: —
Used by: —
"""

README = """# System structure — Test

<!-- structure:dashboard:start -->
<!-- structure:dashboard:end -->

## Next

## Project notes

### Repos
| Name | Path |
|---|---|
| app | {repo} |
"""

DECISIONS = """# Decisions

| ID | Date | What | Why | Decided by | Advisor |
|---|---|---|---|---|---|
| D-002 | 2026-10-17 | b | b | owner | — |
| D-001 | 2026-10-17 | a | a | owner | — |
"""

REPO_FILES = {
    "po.py": "class PoView: pass\n",
    "recv.py": "class ReceiveView: pass\n",
    "api.py": "def receive(): pass\n",
    "api2.py": "x = 1\n",
    "stock.py": "def adjust(): pass\n",
    "tests/test_in.py": "def test_in_r1_adds_stock(): pass\ndef test_adds_stock(): pass\n",
    "tests/test_stk.py": "def test_stk_r1_one_door(): pass\n",
}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def write(self, name, text, folder=None):
        p = (folder or self.tmp) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode("utf-8"))
        return p

    def sheet(self, text, name="S.md"):
        return parse_sheet(self.write(name, text))


class ParseTest(Base):
    def test_parse_inbound(self):
        s = self.sheet(INBOUND, "Inbound.md")
        self.assertEqual((s.title, s.layer, s.code, s.agreed), ("Inbound", "flow", "IN", "2026-10-17"))
        self.assertEqual(s.steps, ["Purchase Order", "Receiving", "Put-away"])
        self.assertTrue(s.sequential)
        self.assertEqual(s.uses, ["Stock ledger", "Master data"])
        self.assertEqual([r.id for r in s.rules], ["IN-R1", "IN-R2", "IN-R3"])
        self.assertTrue(s.rules[2].deleted)
        self.assertFalse(s.rules[0].deleted)
        self.assertEqual(len(s.entries), 4)
        e = s.entries[2]
        self.assertEqual((e.step, e.surface, e.place, e.status, e.note), ("Receiving", "API", "app:api.py::receive", "❌", "IN-R1"))
        self.assertEqual(s.not_on_sheet, [])

    def test_dot_steps_are_not_sequential(self):
        s = self.sheet(INBOUND.replace("Purchase Order → Receiving → Put-away", "Transfer · Stock take · Adjust"))
        self.assertEqual(s.steps, ["Transfer", "Stock take", "Adjust"])
        self.assertFalse(s.sequential)

    def test_crlf_and_bom_parse_the_same(self):
        a = self.sheet(INBOUND, "A.md")
        p = self.tmp / "B.md"
        p.write_bytes(b"\xef\xbb\xbf" + INBOUND.replace("\n", "\r\n").encode("utf-8"))
        b = parse_sheet(p)
        self.assertEqual((a.title, a.layer, a.steps, a.uses, len(a.rules), len(a.entries)),
                         (b.title, b.layer, b.steps, b.uses, len(b.rules), len(b.entries)))

    def test_not_on_sheet_items(self):
        s = self.sheet(INBOUND.replace("## Not on this sheet yet\n", "## Not on this sheet yet\n- `app:x.py` supplier return\n"))
        self.assertEqual(s.not_on_sheet, ["`app:x.py` supplier return"])

    def test_decision_ids(self):
        self.assertEqual(decision_ids(DECISIONS), {"D-001", "D-002"})


class StatusTest(Base):
    def test_step_status(self):
        s = self.sheet(INBOUND)
        self.assertEqual(step_status(s, "Purchase Order", set()), ("done", False))
        self.assertEqual(step_status(s, "Receiving", set()), ("partial", True))
        self.assertEqual(step_status(s, "Put-away", set()), ("notdone", False))

    def test_sheet_status(self):
        self.assertEqual(sheet_status(self.sheet(INBOUND, "I.md"), set()), "partial")
        self.assertEqual(sheet_status(self.sheet(STOCK, "S.md"), set()), "done")

    def test_not_agreed_is_notdone(self):
        s = self.sheet(STOCK.replace("agreed: 2026-10-17", "agreed: no"))
        self.assertEqual(sheet_status(s, set()), "notdone")

    def test_no_entries_is_notdone(self):
        self.assertEqual(sheet_status(self.sheet(MASTER.replace("agreed: no", "agreed: 2026-10-17")), set()), "notdone")

    def test_dead_needs_existing_decision(self):
        s = self.sheet(STOCK.replace("`app:stock.py::adjust` ✅", "`app:stock.py::adjust` 💀 D-004"))
        self.assertEqual(sheet_status(s, set()), "partial")
        self.assertEqual(sheet_status(s, {"D-004"}), "done")

    def test_untested_rule_blocks_done(self):
        s = self.sheet(STOCK.replace("✅ 2026-10-17 |", "⬜ |"))
        self.assertEqual(sheet_status(s, set()), "partial")

    def test_unmapped_main_step_blocks_done(self):
        text = INBOUND.replace("| Receiving | `app:recv.py::ReceiveView` ✅ | `app:api.py::receive` ❌ IN-R1<br>`app:api2.py` ⬜ | |\n", "")
        self.assertEqual(sheet_status(self.sheet(text), set()), "partial")

    def test_homeless_blocks_done(self):
        s = self.sheet(STOCK.replace("## Not on this sheet yet\n", "## Not on this sheet yet\n- something\n"))
        self.assertEqual(sheet_status(s, set()), "partial")


class FolderBase(Base):
    """A structure folder `st/` (README, Decisions, 3 sheets) and a repo `repo/`."""

    def setUp(self):
        super().setUp()
        self.repo = self.tmp / "repo"
        for name, text in REPO_FILES.items():
            self.write(name, text, self.repo)
        self.st = self.tmp / "st"
        self.write("README.md", README.format(repo=self.repo), self.st)
        self.write("Decisions.md", DECISIONS, self.st)
        self.write("_page/rules-page.json", '{"url": "https://example.test/rules"}', self.st)
        self.files = {"Inbound.md": INBOUND, "Stock-Ledger.md": STOCK, "Master-Data.md": MASTER}
        for name, text in self.files.items():
            self.write(name, text, self.st)

    def change(self, name, old, new):
        text = self.files[name]
        self.assertIn(old, text)
        self.files[name] = text.replace(old, new)
        self.write(name, self.files[name], self.st)

    def problems(self):
        sheets, problems = load_folder(self.st)
        repos = load_repos(read_text(self.st / "README.md"))
        return problems + find_problems(sheets, repos, decision_ids(read_text(self.st / "Decisions.md")))

    def assertProblem(self, *words):
        found = self.problems()
        self.assertTrue(any(all(w in p for w in words) for p in found), f"{words} not in {found}")


class ProblemTest(FolderBase):
    def test_load_repos(self):
        self.assertEqual(load_repos(read_text(self.st / "README.md")), {"app": self.repo})

    def test_relative_repo_path_resolves_from_folder(self):
        self.assertEqual(load_repos("### Repos\n| Name | Path |\n|---|---|\n| app | ../repo |\n", self.st), {"app": self.st / "../repo"})

    def test_advisor_count_by_month(self):
        text = DECISIONS + ("| D-003 | 2026-11-02 | c | c | owner | Codex agrees |\n"
                            "| D-004 | 2026-11-03 | d | d | owner | Codex, then Copilot |\n"
                            "| D-005 | 2026-11-04 | e | e | owner | not asked |\n")
        self.assertEqual(advisor_count(text, "2026-11"), "Advisor 2026-11: Codex 2 · Copilot 1 · Gemini 0 · OpenCode 0 · not asked 1")
        self.assertEqual(advisor_count(text, "2026-10"), "Advisor 2026-10: Codex 0 · Copilot 0 · Gemini 0 · OpenCode 0 · not asked 2")

    def test_main_with_relative_repo_path(self):
        self.write("README.md", README.format(repo="../repo"), self.st)
        self.assertEqual(main([str(self.st), "--check-only"]), 0)

    def test_load_local_reads_this_pc_paths(self):
        text = "# Structure paths on this PC\n\n| Name | Path |\n|---|---|\n| Structure | E:/vault/00-Structure |\n| app | E:/work/app |\n"
        self.assertEqual(load_local(text), {"Structure": Path("E:/vault/00-Structure"), "app": Path("E:/work/app")})

    def test_main_uses_this_pc_paths_over_readme(self):
        self.write("README.md", README.format(repo=self.tmp / "not-on-this-pc"), self.st)
        self.assertEqual(main([str(self.st), "--check-only", "--local", str(self.tmp / "none.md")]), 1)
        self.write("structure-local.md", f"| Name | Path |\n|---|---|\n| app | {self.repo} |\n| Structure | {self.st} |\n", self.tmp)
        self.assertEqual(main([str(self.st), "--check-only", "--local", str(self.tmp / "structure-local.md")]), 0)

    def test_clean_folder_has_no_problems(self):
        self.assertEqual(self.problems(), [])

    def test_missing_layer_or_code(self):
        self.change("Master-Data.md", "code: MD\n", "")
        self.assertProblem("Master-Data.md", "missing code")

    def test_bad_layer(self):
        self.change("Master-Data.md", "layer: shared", "layer: middle")
        self.assertProblem("Master-Data.md", "bad layer")

    def test_duplicate_code(self):
        self.change("Master-Data.md", "code: MD", "code: IN")
        self.assertProblem("duplicate code IN")

    def test_not_a_sheet(self):
        self.write("Notes.md", "# Just notes\n", self.st)
        self.write("_Index.md", "# Folder\n", self.st)
        found = self.problems()
        self.assertIn("Notes.md: not a sheet (no layer)", found)
        self.assertFalse(any("_Index.md" in p for p in found))

    def test_rule_id_prefix(self):
        self.change("Inbound.md", "| IN-R2 |", "| XX-R2 |")
        self.assertProblem("Inbound.md", "XX-R2", "prefix")

    def test_duplicate_rule_id(self):
        self.change("Inbound.md", "| IN-R2 |", "| IN-R1 |")
        self.assertProblem("Inbound.md", "duplicate rule IN-R1")

    def test_empty_test_cell(self):
        self.change("Inbound.md", "app:tests/test_in.py::test_in_r1_adds_stock", "")
        self.assertProblem("Inbound.md", "IN-R1", "no test")

    def test_test_file_missing(self):
        self.change("Inbound.md", "app:tests/test_in.py::test_in_r1_adds_stock", "app:tests/nothere.py::test_in_r1_x")
        self.assertProblem("Inbound.md", "IN-R1", "file not found")

    def test_test_name_missing_rule_id(self):
        self.change("Inbound.md", "test_in_r1_adds_stock", "test_adds_stock")
        self.assertProblem("Inbound.md", "IN-R1", "rule ID")

    def test_test_name_not_in_file(self):
        self.change("Inbound.md", "test_in_r1_adds_stock", "test_in_r1_gone")
        self.assertProblem("Inbound.md", "IN-R1", "not found")

    def test_linked_test_skips_id_check(self):
        self.change("Inbound.md", "app:tests/test_in.py::test_in_r1_adds_stock", "linked: app:tests/test_in.py::test_adds_stock")
        self.assertEqual(self.problems(), [])

    def test_backticked_test_place_is_fine(self):
        self.change("Inbound.md", "app:tests/test_in.py::test_in_r1_adds_stock", "`app:tests/test_in.py::test_in_r1_adds_stock`")
        self.change("Stock-Ledger.md", "app:tests/test_stk.py::test_stk_r1_one_door", "linked: `app:tests/test_stk.py::test_stk_r1_one_door`")
        self.assertEqual(self.problems(), [])

    def test_todo_test_is_allowed(self):
        self.change("Inbound.md", "app:tests/test_in.py::test_in_r1_adds_stock | ✅ 2026-10-17", "todo | ⬜")
        self.assertEqual(self.problems(), [])

    def test_bad_rule_status(self):
        self.change("Inbound.md", "✅ 2026-10-17 |", "done |")
        self.assertProblem("Inbound.md", "IN-R1", "bad status")

    def test_todo_test_cannot_show_passed(self):
        self.change("Inbound.md", "app:tests/test_in.py::test_in_r1_adds_stock | ✅ 2026-10-17", "todo | ✅ 2026-10-17")
        self.assertProblem("Inbound.md", "IN-R1", "bad status")

    def test_unreadable_file_is_one_problem(self):
        (self.st / "Odd.md").write_bytes("# Odd\n".encode("utf-16"))
        self.assertIn("Odd.md: cannot read (not UTF-8)", self.problems())

    def test_dash_status_only_for_sheet_only(self):
        self.change("Inbound.md", "✅ 2026-10-17 |", "— |")
        self.assertProblem("Inbound.md", "IN-R1", "bad status")

    def test_code_place_missing_file(self):
        self.change("Inbound.md", "`app:api2.py`", "`app:nothere.py`")
        self.assertProblem("Inbound.md", "app:nothere.py", "file not found")

    def test_code_place_missing_symbol(self):
        self.change("Inbound.md", "app:po.py::PoView", "app:po.py::NoSuchView")
        self.assertProblem("Inbound.md", "NoSuchView", "symbol not found")

    def test_entry_without_emoji(self):
        self.change("Inbound.md", "`app:po.py::PoView` ✅", "`app:po.py::PoView`")
        self.assertProblem("Inbound.md", "app:po.py::PoView", "no status")

    def test_unknown_repo(self):
        self.change("Inbound.md", "app:po.py::PoView", "zzz:po.py::PoView")
        self.assertProblem("Inbound.md", "unknown repo 'zzz'")

    def test_repo_path_does_not_exist(self):
        shutil.rmtree(self.repo)
        found = self.problems()
        self.assertEqual(len([p for p in found if "repo 'app'" in p]), 1, found)
        self.assertFalse(any("file not found" in p for p in found))

    def test_dead_without_decision(self):
        self.change("Inbound.md", "`app:po.py::PoView` ✅", "`app:po.py::PoView` 💀 D-009")
        self.assertProblem("Inbound.md", "decision")

    def test_dead_with_decision_is_fine(self):
        self.change("Inbound.md", "`app:po.py::PoView` ✅", "`app:po.py::PoView` 💀 D-001")
        self.assertEqual(self.problems(), [])

    def test_uses_unknown_sheet(self):
        self.change("Inbound.md", "Uses: Stock ledger (IN), Master data (item)", "Uses: Nowhere")
        self.assertProblem("Inbound.md", "unknown sheet 'Nowhere'")

    def test_arrow_goes_up(self):
        self.change("Stock-Ledger.md", "Uses: —", "Uses: Inbound")
        self.assertProblem("arrow goes up", "Stock ledger", "Inbound")

    def test_arrow_loop(self):
        self.change("Stock-Ledger.md", "Uses: —", "Uses: Master data")
        self.change("Master-Data.md", "Uses: —", "Uses: Stock ledger")
        self.assertProblem("loop", "Stock ledger", "Master data")


class DashboardTest(FolderBase):
    def block(self):
        sheets, _ = load_folder(self.st)
        return render_dashboard(sheets, decision_ids(read_text(self.st / "Decisions.md")))

    def snapshot(self):
        return {p.name: p.read_bytes() for p in sorted(self.st.glob("*.md"))}

    def test_dashboard_summary(self):
        self.assertIn("Sheets: 3 · ✅ done 1 · 🟡 partial 1 · ⬜ not done 1", self.block())

    def test_dashboard_mermaid(self):
        block = self.block()
        self.assertIn("```mermaid", block)
        self.assertIn('subgraph L_flow["Flows"]', block)
        self.assertIn('subgraph N_IN["Inbound"]', block)
        self.assertIn("N_IN_s1 --> N_IN_s2", block)
        self.assertIn("N_IN --> N_STK", block)
        self.assertIn("N_IN --> N_MD", block)
        self.assertIn("style N_IN_s1 fill:#c8e6c9", block)
        self.assertRegex(block, r"style N_IN_s2 fill:#ffe0b2.*stroke:#c62828")
        self.assertIn("style N_IN_s3 fill:#eeeeee", block)
        self.assertIn("style N_STK fill:#c8e6c9", block)
        self.assertNotIn("L_edge", block)  # empty layer left out

    def test_reserved_word_code_gives_safe_ids(self):
        self.change("Master-Data.md", "code: MD", "code: end")
        block = self.block()
        self.assertNotRegex(block, r"(?m)^\s*end\[|style end |--> end$")
        self.assertIn('N_end["Master data"]', block)

    def test_dot_steps_have_no_arrows(self):
        self.change("Inbound.md", "Purchase Order → Receiving → Put-away", "Transfer · Stock take · Adjust")
        self.assertNotIn("N_IN_s1 --> N_IN_s2", self.block())

    def test_dashboard_table(self):
        block = self.block()
        self.assertIn("| Inbound | flow | 🟡 partial | scan | 2 / 1 / 0 / 1 / 4 | 1 / 0 / 0 | 2026-10-17 | 2026-10-17 |", block)
        self.assertIn("| Master data | shared | ⬜ not done | owner locks | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 | no | — |", block)
        self.assertIn("| Stock ledger | shared | ✅ done | done |", block)

    def test_dashboard_summary_counts_locked_and_scanned(self):
        self.assertIn("· locked 2 · scanned 2", self.block())

    def test_next_step(self):
        decisions = decision_ids(read_text(self.st / "Decisions.md"))
        def step():
            return next_step(parse_sheet(self.st / "Inbound.md"), decisions)
        self.assertEqual(step(), "scan")  # a ⬜ entry and an unmapped step
        self.change("Inbound.md", "`app:api2.py` ⬜", "`app:api2.py` ❓ odd")
        self.change("Inbound.md", "| Receiving |", "| Put-away | `app:po.py` ✅ | — | |\n| Receiving |")
        self.assertEqual(step(), "owner decides")
        self.change("Inbound.md", "| IN-R2 | Location defaults to staging | sheet only: set on a setup screen | — |",
                    "| IN-R2 | Location defaults to staging | todo | ⬜ |")
        self.assertEqual(step(), "rule tests")
        self.change("Inbound.md", "agreed: 2026-10-17", "agreed: no")
        self.assertEqual(step(), "owner locks")

    def test_labels_are_escaped(self):
        self.change("Master-Data.md", "# Master data", '# Tenancy & access "x"')
        self.change("Inbound.md", "Master data (item)", 'Tenancy & access "x"')
        self.assertIn('["Tenancy & access #quot;x#quot;"]', self.block())

    def test_write_dashboard_needs_markers(self):
        readme = self.write("R.md", "# no markers\n")
        with self.assertRaises(ValueError):
            write_dashboard(readme, "x")

    def test_write_dashboard_replaces_between_markers(self):
        readme = self.st / "README.md"
        self.assertTrue(write_dashboard(readme, "hello"))
        text = read_text(readme)
        self.assertIn(f"{START}\nhello\n{END}", text)
        self.assertIn("## Next", text)
        self.assertFalse(write_dashboard(readme, "hello"))

    def test_used_by_written(self):
        sheets, _ = load_folder(self.st)
        changed = write_used_by(sheets)
        self.assertEqual(sorted(p.name for p in changed), ["Master-Data.md", "Stock-Ledger.md"])
        self.assertIn("Used by: Inbound\n", read_text(self.st / "Stock-Ledger.md"))
        self.assertIn("Used by: —\n", read_text(self.st / "Inbound.md"))

    def test_main_writes_and_is_idempotent(self):
        self.assertEqual(main([str(self.st)]), 0)
        first = self.snapshot()
        self.assertIn("```mermaid", read_text(self.st / "README.md"))
        self.assertEqual(main([str(self.st)]), 0)
        self.assertEqual(self.snapshot(), first)

    def test_dashboard_links_the_rules_page(self):
        self.assertEqual(main([str(self.st)]), 0)
        readme = read_text(self.st / "README.md")
        self.assertIn("Rules page: https://example.test/rules\n", readme)
        self.assertIn("```mermaid", readme)

    def test_no_rules_page_is_a_problem(self):
        (self.st / "_page" / "rules-page.json").unlink()
        self.assertEqual(main([str(self.st), "--check-only"]), 1)

    def test_rules_page_with_no_url_is_a_problem(self):
        self.write("_page/rules-page.json", '{"name": "X", "url": ""}', self.st)
        self.assertEqual(main([str(self.st), "--check-only"]), 1)

    def test_page_check_problems_are_the_structures_problems(self):
        # rules-page.json "check": the structure's own check of its pages (Pages sheet, PG rules)
        self.write("_page/rules-page.json",
                   '{"url": "https://example.test/rules", "check": "pagecheck.py --check"}', self.st)
        self.write("_page/pagecheck.py", "import sys\nprint('PROBLEM: page X types a colour' if sys.argv[1:] == ['--check'] else 'no')\n", self.st)
        self.assertEqual(main([str(self.st), "--check-only"]), 1)
        self.write("_page/pagecheck.py", "print('3 pages, 0 problems')\n", self.st)
        self.assertEqual(main([str(self.st), "--check-only"]), 0)

    def test_page_check_script_missing_is_a_problem(self):
        self.write("_page/rules-page.json", '{"url": "https://example.test/rules", "check": "gone.py"}', self.st)
        self.assertEqual(main([str(self.st), "--check-only"]), 1)

    def test_main_keeps_crlf_files_working(self):
        p = self.st / "Stock-Ledger.md"
        p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(main([str(self.st)]), 0)
        self.assertIn("Used by: Inbound", read_text(p))

    def test_main_check_only_writes_nothing(self):
        before = self.snapshot()
        self.assertEqual(main([str(self.st), "--check-only"]), 0)
        self.assertEqual(self.snapshot(), before)

    def test_main_returns_1_on_problem(self):
        self.change("Inbound.md", "tests/test_in.py::", "tests/nothere.py::")
        self.assertEqual(main([str(self.st)]), 1)
        self.assertIn("```mermaid", read_text(self.st / "README.md"))

    def test_duplicate_decision_id_is_a_problem(self):
        self.write("Decisions.md", DECISIONS.replace("| D-001 |", "| D-002 | 2026-10-17 | c | c | owner | — |\n| D-001 |"), self.st)
        self.assertEqual(main([str(self.st), "--check-only"]), 1)


class DataOwnerTest(FolderBase):
    DATA = ('\n' + '## Data' + '\n' + '| Table | Owner? | Key fields | Links to |' + '\n' + '|---|---|---|---|' + '\n')

    def add_data(self, sheet, owner):
        anchor = '\n' + '## Not on this sheet yet'
        self.change(sheet, anchor, self.DATA + '| Stock | ' + owner + ' | quantity | — |' + '\n' + anchor)

    def test_table_owned_by_two_sheets_is_a_problem(self):
        self.add_data('Inbound.md', 'owns')
        self.add_data('Stock-Ledger.md', 'owns')
        self.assertProblem('Stock', 'owned by')

    def test_reading_a_table_is_fine(self):
        self.add_data('Inbound.md', 'reads')
        self.add_data('Stock-Ledger.md', 'owns')
        self.assertEqual([p for p in self.problems() if 'owned by' in p], [])


class DataMapTest(Base):
    def test_models_fields_and_links(self):
        import data_map
        src = '\n'.join(['from django.db import models', 'class Stock(models.Model):',
                       "    item = models.ForeignKey('Item', on_delete=models.PROTECT)", '    quantity = models.DecimalField()',
                       '    def adjust(self): pass', 'class Base(models.Model):', '    class Meta:', '        abstract = True', ''])
        got = data_map.models_in(self.write('models.py', src))
        self.assertEqual(got[0], ('Stock', ['quantity'], ['item → Item']))
        self.assertEqual(got[1][0], 'Base (abstract)')


class TemplateTest(Base):
    def test_templates_pass_check(self):
        templates = Path(__file__).parent / "templates"
        folder = self.tmp / "st"
        folder.mkdir()
        readme = read_text(templates / "README.md").replace("{{PROJECT}}", "Test")
        readme = readme.replace("| Name | Path |\n|---|---|\n", f"| Name | Path |\n|---|---|\n| app | {self.tmp} |\n")
        self.write("README.md", readme, folder)
        shutil.copy(templates / "Decisions.md", folder / "Decisions.md")
        sheet = read_text(templates / "sheet.md").replace("code: XX", "code: EX")
        self.write("Example.md", sheet, folder)
        page = read_text(templates / "_page" / "rules-page.json").replace("{{PROJECT}}", "Test")
        self.write("_page/rules-page.json", page, folder)
        self.assertEqual(main([str(folder)]), 1)  # the Rules page is not published yet
        self.write("_page/rules-page.json", page.replace('"url": ""', '"url": "https://example.test/rules"'), folder)
        self.assertEqual(main([str(folder)]), 0)
        self.assertIn("⬜ not done 1", read_text(folder / "README.md"))
        self.assertTrue((Path(__file__).parent / "advisor_prompt.md").is_file())


if __name__ == "__main__":
    unittest.main()
