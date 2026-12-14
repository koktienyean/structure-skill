"""Check a structure folder and write its dashboard.

Usage: python structure_check.py FOLDER [--check-only] [--local FILE]
Standard library only. Formats: see templates/sheet.md and SKILL.md.
--local: this PC's own paths (default ~/.claude/structure-local.md, see SKILL.md).
"""
import json
import subprocess
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

LAYERS = ["edge", "flow", "shared", "foundation"]
EMOJI = {"✅": "follows", "❌": "breaks", "⬜": "unchecked", "💀": "dead", "❓": "homeless"}
NONE = {"", "—", "-"}


@dataclass
class Entry:
    step: str
    surface: str
    place: str
    status: str  # one EMOJI key, "" if missing
    note: str


@dataclass
class Rule:
    id: str
    text: str
    test: str
    status: str
    deleted: bool


@dataclass
class Sheet:
    file: Path
    title: str = ""
    layer: str = ""
    code: str = ""
    agreed: str = ""
    scanned: str = ""
    steps: list = field(default_factory=list)
    sequential: bool = False
    uses: list = field(default_factory=list)
    rules: list = field(default_factory=list)
    entries: list = field(default_factory=list)
    not_on_sheet: list = field(default_factory=list)
    owns: list = field(default_factory=list)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def front_matter(text: str) -> dict:
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return {}
    out = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" in line:
            key, value = line.split(":", 1)
            out[key.strip()] = value.split(" #")[0].strip()
    return out


def section(text: str, heading: str) -> list:
    out, inside = [], False
    for line in text.split("\n"):
        if line.startswith("## "):
            inside = line[3:].strip().lower() == heading.lower()
            continue
        if inside:
            out.append(line)
    return out


def _cells(line: str) -> list:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def parse_table(lines: list) -> list:
    rows = [l for l in lines if l.strip().startswith("|")]
    if not rows:
        return []
    header = _cells(rows[0])
    out = []
    for line in rows[1:]:
        cells = _cells(line)
        if all(re.fullmatch(r":?-+:?", c) for c in cells if c):
            continue
        out.append(dict(zip(header, cells + [""] * (len(header) - len(cells)))))
    return out


def _first(lines: list) -> str:
    return next((l.strip() for l in lines if l.strip()), "")


def _split_uses(value: str) -> list:
    parts, depth, cur = [], 0, ""
    for ch in value:
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    names = [re.sub(r"\(.*?\)", "", p).strip() for p in parts]
    return [n for n in names if n not in NONE]


ENTRY_RE = re.compile(r"^\s*`([^`]+)`\s*(✅|❌|⬜|💀|❓)?\s*(.*)$")


def parse_sheet(path: Path) -> Sheet:
    text = read_text(path)
    fm = front_matter(text)
    s = Sheet(file=path, layer=fm.get("layer", ""), code=fm.get("code", ""),
              agreed=fm.get("agreed", ""), scanned=fm.get("scanned", ""))
    s.title = next((l[2:].strip() for l in text.split("\n") if l.startswith("# ")), "")

    steps = _first(section(text, "Main steps"))
    if steps not in NONE:
        s.sequential = "→" in steps
        s.steps = [p.strip() for p in re.split(r"→|·", steps) if p.strip()]

    uses = next((l for l in section(text, "Uses / Used by") if l.strip().startswith("Uses:")), "")
    s.uses = _split_uses(uses.split(":", 1)[1]) if uses else []

    for row in parse_table(section(text, "Rules")):
        raw = row.get("ID", "")
        rid = raw.strip("~").strip()
        if rid:
            s.rules.append(Rule(rid, row.get("Rule", ""), row.get("Test", ""), row.get("Status", ""), raw.startswith("~~")))

    for row in parse_table(section(text, "Code map")):
        step = row.get("Step", "")
        for surface, cell in row.items():
            if surface in ("Step", "Note"):
                continue
            for part in re.split(r"<br\s*/?>", cell):
                if part.strip() in NONE:
                    continue
                m = ENTRY_RE.match(part)
                if m:
                    s.entries.append(Entry(step, surface, m.group(1).strip(), m.group(2) or "", m.group(3).strip()))
                else:
                    s.entries.append(Entry(step, surface, part.strip(), "", "not a `place` entry"))

    s.not_on_sheet = [l.strip()[2:].strip() if l.strip().startswith("- ") else l.strip()
                      for l in section(text, "Not on this sheet yet")
                      if l.strip().startswith(("- ", "|"))]
    s.owns = [r.get("Table", "").strip("` ") for r in parse_table(section(text, "Data")) if r.get("Owner?", "").lower().startswith("own")]
    return s


def decision_ids(text: str) -> set:
    return {row.get("ID", "") for row in parse_table(text.split("\n")) if re.fullmatch(r"D-\d+", row.get("ID", ""))}


def advisor_count(text: str, month: str) -> str:
    """Advisor use in one month (YYYY-MM), from the Advisor column; a row that names both counts for both."""
    rows = [r.get("Advisor", "").lower() for r in parse_table(text.split("\n")) if r.get("Date", "").startswith(month)]
    codex = sum("codex" in a or "chatgpt" in a for a in rows)
    copilot = sum("copilot" in a for a in rows)
    gemini = sum("gemini" in a for a in rows)
    opencode = sum("opencode" in a for a in rows)
    none = sum(not re.search("codex|chatgpt|copilot|gemini|opencode", a) for a in rows)
    return f"Advisor {month}: Codex {codex} · Copilot {copilot} · Gemini {gemini} · OpenCode {opencode} · not asked {none}"


def _entry_ok(e: Entry, decisions: set) -> bool:
    if e.status == "✅":
        return True
    return e.status == "💀" and any(d in decisions for d in re.findall(r"D-\d+", e.note))


def _checkable(sheet: Sheet) -> list:
    return [r for r in sheet.rules if not r.deleted and not r.test.lower().startswith("sheet only")]


def step_status(sheet: Sheet, step: str, decisions: set) -> tuple:
    entries = [e for e in sheet.entries if e.step == step]
    broken = any(e.status == "❌" for e in entries)
    if not entries or all(e.status == "⬜" for e in entries):
        return "notdone", broken
    if all(_entry_ok(e, decisions) for e in entries):
        return "done", broken
    return "partial", broken


def load_repos(readme_text: str, base: Path = None) -> dict:
    """Repo paths; a relative path counts from `base` (the structure folder)."""
    lines, inside = [], False
    for line in readme_text.split("\n"):
        if line.startswith("#"):
            inside = line.lstrip("#").strip().lower() == "repos"
            continue
        if inside:
            lines.append(line)
    repos = {r["Name"]: Path(r["Path"]) for r in parse_table(lines) if r.get("Name") and r.get("Path")}
    return {n: p if p.is_absolute() or base is None else base / p for n, p in repos.items()}


# A PC whose folders sit elsewhere keeps a `| Name | Path |` table here; it is not shared.
LOCAL_FILE = Path(__file__).resolve().parents[2] / "structure-local.md"


def load_local(text: str) -> dict:
    """This PC's own paths: Name -> Path."""
    return {r["Name"]: Path(r["Path"]) for r in parse_table(text.split("\n")) if r.get("Name") and r.get("Path")}


SKIP = {"readme.md", "decisions.md"}
RULES_PAGE = Path("_page") / "rules-page.json"  # every structure has one Rules page (SKILL.md section 7)


def rules_page_url(folder: Path) -> str:
    path = folder / RULES_PAGE
    if not path.is_file():
        return ""
    return json.loads(read_text(path)).get("url", "")


def page_check(folder: Path) -> list:
    """The structure's own check of its pages: rules-page.json "check" names a script beside the
    settings and its arguments (for example "menu.py --check"). Each line it prints that starts with
    PROBLEM: is a problem of this structure."""
    path = folder / RULES_PAGE
    if not path.is_file():
        return []
    cmd = json.loads(read_text(path)).get("check", "").split()
    if not cmd:
        return []
    script = (path.parent / cmd[0]).resolve()
    if not script.is_file():
        return [f"{RULES_PAGE.as_posix()}: check script {cmd[0]} not found"]
    run = subprocess.run([sys.executable, str(script), *cmd[1:]], capture_output=True,
                         encoding="utf-8", errors="replace")
    return [line[len("PROBLEM:"):].strip() for line in run.stdout.splitlines() if line.startswith("PROBLEM:")]


def load_folder(folder: Path) -> tuple:
    sheets, problems = [], []
    for p in sorted(folder.glob("*.md")):
        if p.name.lower() in SKIP or p.name.startswith("_"):
            continue
        try:
            s = parse_sheet(p)
        except UnicodeDecodeError:
            problems.append(f"{p.name}: cannot read (not UTF-8)")
            continue
        if not s.layer:
            problems.append(f"{p.name}: not a sheet (no layer)")
        else:
            sheets.append(s)
    return sheets, problems


PLACE_RE = re.compile(r"^(?:(?P<repo>[A-Za-z][\w-]*):(?![\\/]))?(?P<path>[^:]+?)(?:::(?P<symbol>.+))?$")


def _check_place(place: str, repos: dict, bad_repos: set) -> tuple:
    """Return (problem or "", file text or None, symbol)."""
    m = PLACE_RE.match(place.strip())
    if not m:
        return f"bad place '{place}'", None, None
    name = m.group("repo") or (next(iter(repos)) if len(repos) == 1 else None)
    if name is None:
        return f"place needs a repo name: {place}", None, None
    if name not in repos:
        return f"unknown repo '{name}' in {place}", None, None
    if name in bad_repos:
        return "", None, None  # already reported once
    path = repos[name] / m.group("path").strip()
    if not path.is_file():
        return f"file not found: {place}", None, None
    text = path.read_text(encoding="utf-8", errors="replace")
    symbol = (m.group("symbol") or "").strip()
    return "", text, symbol


DATE = r"\d{4}-\d{2}-\d{2}"


def _rule_problems(s: Sheet, repos: dict, bad_repos: set) -> list:
    out, seen = [], set()
    for r in s.rules:
        if r.id in seen:
            out.append(f"duplicate rule {r.id}")
        seen.add(r.id)
        if not r.id.startswith(f"{s.code}-R"):
            out.append(f"rule {r.id}: ID prefix must be {s.code}-R")
        if r.deleted:
            continue
        test = r.test.strip()
        sheet_only = test.lower().startswith("sheet only")
        if not test:
            out.append(f"rule {r.id} has no test (write a test place, todo, or sheet only: <reason>)")
        elif not sheet_only and test.lower() != "todo":
            linked = test.lower().startswith("linked:")
            place = (test.split(":", 1)[1] if linked else test).strip().strip("`")
            problem, text, symbol = _check_place(place, repos, bad_repos)
            if problem:
                out.append(f"rule {r.id} test {problem}")
            elif text is not None:
                if symbol and symbol not in text:
                    out.append(f"rule {r.id} test not found in file: {symbol}")
                if not linked and not re.search(r.id.replace("-", "[-_]"), symbol or "", re.I):
                    out.append(f"rule {r.id}: test name must carry the rule ID ({symbol})")
        if sheet_only:
            ok = r.status == "—"
        elif test.lower() == "todo":
            ok = r.status == "⬜"  # no test yet, so nothing can have passed
        else:
            ok = r.status == "⬜" or re.fullmatch(f"[✅❌] {DATE}", r.status)
        if not ok:
            out.append(f"rule {r.id} bad status '{r.status}'")
    return out


def _entry_problems(s: Sheet, repos: dict, bad_repos: set, decisions: set) -> list:
    out = []
    for e in s.entries:
        if not e.status:
            out.append(f"entry has no status emoji: {e.place}")
            continue
        problem, text, symbol = _check_place(e.place, repos, bad_repos)
        if problem:
            out.append(f"code place {problem}")
        elif text is not None and symbol and symbol not in text:
            out.append(f"code place symbol not found: {e.place}")
        if e.status == "💀" and not any(d in decisions for d in re.findall(r"D-\d+", e.note)):
            out.append(f"💀 needs an existing decision (D-<n>): {e.place}")
    return out


def _arrow_problems(sheets: list) -> list:
    out, by_title = [], {s.title: s for s in sheets}
    rank = {layer: i for i, layer in enumerate(LAYERS)}
    for s in sheets:
        for name in s.uses:
            t = by_title.get(name)
            if t is None:
                out.append(f"{s.file.name}: uses unknown sheet '{name}'")
            elif s.layer in rank and t.layer in rank and rank[t.layer] < rank[s.layer]:
                out.append(f"{s.file.name}: arrow goes up: {s.title} ({s.layer}) uses {t.title} ({t.layer})")
    reported, state = set(), {}

    def visit(s, path):
        state[s.title] = "open"
        for name in s.uses:
            t = by_title.get(name)
            if t is None:
                continue
            if state.get(t.title) == "open":
                loop = path[path.index(t.title):] + [t.title]
                if frozenset(loop) not in reported:
                    reported.add(frozenset(loop))
                    out.append("loop: " + " → ".join(loop))
            elif t.title not in state:
                visit(t, path + [t.title])
        state[s.title] = "done"

    for s in sheets:
        if s.title not in state:
            visit(s, [s.title])
    return out


def find_problems(sheets: list, repos: dict, decisions: set) -> list:
    out = []
    bad_repos = {n for n, p in repos.items() if not p.is_dir()}
    out += [f"README.md: repo '{n}' path not found: {repos[n]} (on this PC it lives elsewhere? add it to {LOCAL_FILE.name})" for n in sorted(bad_repos)]
    codes = {}
    for s in sheets:
        name = s.file.name
        if not s.code:
            out.append(f"{name}: missing code")
        if s.layer not in LAYERS:
            out.append(f"{name}: bad layer '{s.layer}' (use {', '.join(LAYERS)})")
        if s.code and s.code in codes:
            out.append(f"{name}: duplicate code {s.code} (also {codes[s.code]})")
        codes.setdefault(s.code, name)
        out += [f"{name}: {p}" for p in _rule_problems(s, repos, bad_repos)]
        out += [f"{name}: {p}" for p in _entry_problems(s, repos, bad_repos, decisions)]
    owners = {}
    for s in sheets:
        for t in s.owns:
            owners.setdefault(t, []).append(s.title)
    out += [f"Data: table {t} owned by {' and '.join(o)} (one table, one owner)" for t, o in sorted(owners.items()) if len(o) > 1]
    return out + _arrow_problems(sheets)


def sheet_status(sheet: Sheet, decisions: set) -> str:
    if sheet.agreed.lower() in ("", "no") or not sheet.entries or all(e.status == "⬜" for e in sheet.entries):
        return "notdone"
    if (all(_entry_ok(e, decisions) for e in sheet.entries)
            and all(step_status(sheet, st, decisions)[0] == "done" for st in sheet.steps)
            and all(r.status.startswith("✅") for r in _checkable(sheet))
            and not sheet.not_on_sheet):
        return "done"
    return "partial"


def next_step(sheet: Sheet, decisions: set) -> str:
    """What the sheet waits for, in the loop's order (SKILL.md section 2)."""
    if sheet_status(sheet, decisions) == "done":
        return "done"
    if sheet.agreed.lower() in ("", "no"):
        return "owner locks"
    if any(e.status == "⬜" for e in sheet.entries) or any(step_status(sheet, st, decisions)[0] == "notdone" for st in sheet.steps):
        return "scan"
    if any(r.test.strip() == "todo" for r in _checkable(sheet)):
        return "rule tests"
    return "owner decides"


# ---------- dashboard ----------

START = "<!-- structure:dashboard:start -->"
END = "<!-- structure:dashboard:end -->"
LAYER_NAMES = {"edge": "Edges", "flow": "Flows", "shared": "Shared parts", "foundation": "Foundation"}
COLORS = {"done": ("#c8e6c9", "#2e7d32"), "partial": ("#ffe0b2", "#ef6c00"), "notdone": ("#eeeeee", "#9e9e9e")}
LABELS = {"done": "✅ done", "partial": "🟡 partial", "notdone": "⬜ not done"}


def _id(code: str) -> str:
    return "N_" + re.sub(r"\W", "_", code)  # prefix: a code like "end" is a Mermaid keyword


def _label(text: str) -> str:
    return '["' + text.replace('"', "#quot;") + '"]'


def _style(node: str, status: str, broken: bool) -> str:
    fill, stroke = COLORS[status]
    tail = "stroke:#c62828,stroke-width:3px" if broken else f"stroke:{stroke}"
    return f"    style {node} fill:{fill},{tail},color:#000"


def _ordered(sheets: list) -> list:
    rank = {layer: i for i, layer in enumerate(LAYERS)}
    return sorted(sheets, key=lambda s: (rank.get(s.layer, len(LAYERS)), s.file.name))


def render_dashboard(sheets: list, decisions: set) -> str:
    sheets = _ordered(sheets)
    status = {s.title: sheet_status(s, decisions) for s in sheets}
    counts = {k: list(status.values()).count(k) for k in LABELS}
    locked = sum(s.agreed.lower() not in ("", "no") for s in sheets)
    lines = [f"Sheets: {len(sheets)} · ✅ done {counts['done']} · 🟡 partial {counts['partial']} · ⬜ not done {counts['notdone']}"
             f" · locked {locked} · scanned {sum(bool(s.scanned) for s in sheets)}",
             "", "```mermaid", "flowchart TB"]
    styles, by_title = [], {s.title: s for s in sheets}
    for layer in LAYERS:
        members = [s for s in sheets if s.layer == layer]
        if not members:
            continue
        lines.append(f'  subgraph L_{layer}["{LAYER_NAMES[layer]}"]')
        for s in members:
            node = _id(s.code)
            broken = any(e.status == "❌" for e in s.entries)
            styles.append(_style(node, status[s.title], broken))
            if layer == "flow" and s.steps:
                lines += [f"    subgraph {node}{_label(s.title)}", "      direction LR"]
                for i, step in enumerate(s.steps, 1):
                    lines.append(f"      {node}_s{i}{_label(step)}")
                    styles.append(_style(f"{node}_s{i}", *step_status(s, step, decisions)))
                if s.sequential:
                    lines.append("      " + " --> ".join(f"{node}_s{i}" for i in range(1, len(s.steps) + 1)))
                lines.append("    end")
            else:
                lines.append(f"    {node}{_label(s.title)}")
        lines.append("  end")
    for s in sheets:
        for name in s.uses:
            if name in by_title:
                lines.append(f"  {_id(s.code)} --> {_id(by_title[name].code)}")
    lines += styles + ["```", "",
                       "| Sheet | Layer | Status | Next step | Code places ✅ / ❌ / ❓ / ⬜ / all | Rules ✅ / ❌ / not run | Agreed | Scanned |",
                       "|---|---|---|---|---|---|---|---|"]
    for s in sheets:
        n = {k: sum(e.status == k for e in s.entries) for k in ("✅", "❌", "❓", "⬜")}
        r = [x.status[:1] for x in _checkable(s)]
        lines.append(f"| {s.title} | {s.layer} | {LABELS[status[s.title]]} | {next_step(s, decisions)} "
                     f"| {n['✅']} / {n['❌']} / {n['❓']} / {n['⬜']} / {len(s.entries)} "
                     f"| {r.count('✅')} / {r.count('❌')} / {len(r) - r.count('✅') - r.count('❌')} | {s.agreed or 'no'} | {s.scanned or '—'} |")
    return "\n".join(lines)


def _write_keep_newlines(path: Path, text: str) -> bool:
    raw = path.read_bytes()
    crlf = b"\r\n" in raw
    new = (text.replace("\n", "\r\n") if crlf else text).encode("utf-8")
    if raw.startswith(b"\xef\xbb\xbf"):
        new = b"\xef\xbb\xbf" + new
    if new == raw:
        return False
    path.write_bytes(new)
    return True


def write_dashboard(readme: Path, block: str) -> bool:
    text = read_text(readme)
    if START not in text or END not in text:
        raise ValueError(f"{readme.name}: dashboard markers missing ({START} ... {END})")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    return _write_keep_newlines(readme, f"{head}{START}\n{block}\n{END}{tail}")


def write_used_by(sheets: list) -> list:
    users = {s.title: [] for s in sheets}
    for s in sheets:
        for name in s.uses:
            if name in users:
                users[name].append(s.title)
    changed = []
    for s in sheets:
        line = "Used by: " + (", ".join(sorted(users[s.title])) or "—")
        text = read_text(s.file)
        new = re.sub(r"(?m)^Used by:.*$", line, text, count=1)
        if new != text and _write_keep_newlines(s.file, new):
            changed.append(s.file)
    return changed


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = list(sys.argv[1:] if argv is None else argv)
    check_only = "--check-only" in args
    args = [a for a in args if a != "--check-only"]
    local = LOCAL_FILE
    if "--local" in args[:-1]:
        i = args.index("--local")
        local = Path(args[i + 1])
        del args[i:i + 2]
    if len(args) != 1:
        print(__doc__)
        return 2
    folder = Path(args[0])
    readme, decisions_file = folder / "README.md", folder / "Decisions.md"
    sheets, problems = load_folder(folder)
    decisions = decision_ids(read_text(decisions_file)) if decisions_file.is_file() else set()
    ids = re.findall(r"(?m)^\|\s*(D-\d+)\s*\|", read_text(decisions_file)) if decisions_file.is_file() else []
    # two sessions writing at once can take the same number
    problems += [f"Decisions.md: {i} used twice; renumber the newer row" for i in sorted({i for i in ids if ids.count(i) > 1})]
    repos = load_repos(read_text(readme), folder) if readme.is_file() else {}
    if local.is_file():
        repos.update({n: p for n, p in load_local(read_text(local)).items() if n in repos})
    problems += find_problems(sheets, repos, decisions)
    problems += page_check(folder)
    block = render_dashboard(sheets, decisions)
    page_url = rules_page_url(folder)
    if page_url:
        first, rest = block.split("\n", 1)
        block = f"{first}\n\nRules page: {page_url}\n{rest}"
    else:
        problems.append(f"no Rules page: build it, publish it, write its url in {RULES_PAGE.as_posix()} (SKILL.md section 7)")
    if not check_only:
        write_used_by(sheets)
        if not readme.is_file():
            problems.append("README.md missing")
        else:
            try:
                write_dashboard(readme, block)
            except ValueError as exc:
                problems.append(str(exc))
    print(block.split("\n", 1)[0])
    if decisions_file.is_file():
        print(advisor_count(read_text(decisions_file), date.today().strftime("%Y-%m")))
    for p in problems:
        print(f"PROBLEM: {p}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
