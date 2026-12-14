"""Build a structure's Rules page: its parts and how they link, each part's functions,
its rules with their state (follow, broken, by reading), and what is suggested or still open.

Usage: python rules_page.py FOLDER OUT.html     then publish OUT.html to the url in the settings
Settings: FOLDER/_page/rules-page.json · plain rule lines: FOLDER/_page/short.json
See SKILL.md section 7. Standard library only.
"""
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from structure_check import (LOCAL_FILE, RULES_PAGE, decision_ids, load_folder, load_local, load_repos,  # noqa: E402
                             next_step, parse_table, read_text, section, step_status)

SHORT_FILE = Path("_page") / "short.json"
RULE_ID = re.compile(r"\b[A-Z][A-Z0-9]{1,4}-R\d+\b")
LEAD = re.compile(r"^\W*(?:[A-Z][A-Z0-9]{1,4}-R\d+\b[\s,·/+&]*(?:and\s+)?)+")
SCREEN = re.compile(r'"([^"]{2,70})"')
P_ID = re.compile(r"^[\s*~]*(P\d+)\b")
CLOSED = re.compile(r"accepted|became|taken|answered|fixed|built|closed|(?<!not )decided|checked|recorded|kept as a note|→ ?[A-Z]+-R\d|\bdone\b|rejected|dropped|deleted|moved to|you decided|~~", re.I)


def load_settings(folder: Path) -> dict:
    path = folder / RULES_PAGE
    return json.loads(read_text(path)) if path.is_file() else {}


def resolve(folder: Path, ref: str) -> Path:
    """`repo:path` by the README's Repos table (this PC's own paths win), else a file in _page."""
    repos = load_repos(read_text(folder / "README.md"), folder)
    if LOCAL_FILE.is_file():
        repos.update({n: p for n, p in load_local(read_text(LOCAL_FILE)).items() if n in repos})
    name, sep, rest = ref.partition(":")
    return repos[name] / rest if sep and name in repos else folder / "_page" / ref


def breaking_places(sheet) -> dict:
    """Rule ID -> the code places a sheet marks ❌ for it. Only IDs that open the note: later ones are remarks ("SHP-R9 ... WEB-R2 holds")."""
    out = {}
    for e in sheet.entries:
        if e.status == "❌":
            lead = LEAD.match(e.note)
            for rid in RULE_ID.findall(lead.group(0)) if lead else []:
                out.setdefault(rid, []).append(e.place)
    return out


def rule_row(r, short: dict, places: dict) -> dict:
    t = r.test.strip().strip("`")
    if t.lower().startswith("sheet only"):
        kind, how = "reading", t.split(":", 1)[1].strip() if ":" in t else ""
    elif t.lower().startswith("linked:"):
        kind, how = "linked", t.split(":", 1)[1].strip().strip("`")
    elif t.lower() == "todo":
        kind, how = "todo", ""
    else:
        kind, how = "test", t
    st = r.status.strip()
    here = sorted(set(places.get(r.id, [])))
    state = ("deleted" if r.deleted else "broken" if st.startswith("❌") or here else "pass" if st.startswith("✅")
             else "reading" if kind == "reading" else "notest" if kind == "todo" else "notrun")
    date = re.search(r"\d{4}-\d{2}-\d{2}", st)
    text = r.text.strip("~").strip()
    return dict(id=r.id, text=text, short=short.get(r.id, ""), kind=kind, how=how, state=state,
                date=date.group(0) if date else "", refs=sorted(set(RULE_ID.findall(text)) - {r.id}), places=here)


def text_after_title(text: str, title: str) -> str:
    lines = text.split("\n")
    start = lines.index("# " + title) + 1
    return next((l.strip() for l in lines[start:] if l.strip()), "")


def uses_with_labels(text: str) -> list:
    line = next((l for l in text.split("\n") if l.strip().startswith("Uses:")), "Uses: —")
    out, depth, cur = [], 0, ""
    for ch in line.split(":", 1)[1]:
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    pairs = []
    for part in out:
        name = re.sub(r"\(.*?\)", "", part).strip()
        label = (re.search(r"\((.*?)\)", part) or [None, ""])[1]
        if name and name not in ("—", "-"):
            pairs.append(dict(name=name, why=label.strip()))
    return pairs


def functions(sheet, decisions: set) -> list:
    """Each main step, then any other step the code map names, with its state and screens."""
    out = []
    for name in dict.fromkeys(list(sheet.steps) + [e.step for e in sheet.entries if e.step]):
        entries = [e for e in sheet.entries if e.step == name]
        state, broken = step_status(sheet, name, decisions)
        screens = list(dict.fromkeys(m for e in entries for m in SCREEN.findall(e.note)))[:8]
        bad = [dict(note=e.note, place=e.place) for e in entries if e.status == "❌"][:12]
        out.append(dict(name=name, state="broken" if broken else state, places=len(entries), screens=screens, bad=bad))
    return out


def catalogs(text: str) -> list:
    out = []
    for heading in (l[3:].strip() for l in text.split("\n") if l.startswith("## Catalog:")):
        rows = parse_table(section(text, heading))
        if rows:
            head = list(rows[0])
            out.append(dict(name=heading, head=head, rows=[[r.get(h, "") for h in head] for r in rows]))
    return out


def _proposal(block: str) -> dict:
    text = block[2:].strip() if block.startswith("- ") else block.strip()
    pid = P_ID.match(text)
    rest = re.sub(r"^[\s*~]*P\d+[.:]?\s*(\*\*)?\s*", "", text) if pid else text
    bold = re.match(r"\*\*(.+?)\*\*", rest)
    first = bold.group(1) if bold else re.split(r"(?<![eEiI]\.[gGeE]\.)(?<=[.?!])\s", rest.replace("**", ""), maxsplit=1)[0]
    short = first if len(first) <= 170 else first[:167] + "…"
    head = text[:120]
    closed = CLOSED.search(head) and not re.search("still open", text, re.I)
    state = "note" if not pid else "answered" if closed else "open"
    return dict(id=pid.group(1) if pid else "", short=short, text=text, state=state)


def proposals(text: str) -> list:
    """The lines under `## Proposed changes`: one item per bullet or paragraph."""
    heading = next((l[3:].strip() for l in text.split("\n") if l.startswith("## Proposed")), None)
    if not heading:
        return []
    blocks, cur = [], None
    for line in section(text, heading):
        if not line.strip():
            cur = None
        elif cur is not None and line[0].isspace():  # a wrapped line or a sub-bullet stays in its item
            blocks[cur] += " " + line.strip()
        else:
            blocks.append(line)
            cur = len(blocks) - 1
    return [_proposal(b) for b in blocks]


def open_lines(readme: str, heading: str) -> list:
    return [l[2:].strip() for l in section(readme, heading) if l.startswith("- ") and not l.startswith("- ~~")]


def sheet_parts(text: str) -> list:
    """The optional "## Parts" table of a sheet: [{name, what, to, rules}], the parts inside it and their rules."""
    if "## Parts" not in text:
        return []
    out = []
    for line in re.split(r"\n## ", text.split("## Parts", 1)[1], maxsplit=1)[0].splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and cells[0] not in ("Part", "") and not set(cells[0]) <= {"-"}:
            out.append(dict(name=cells[0], what=cells[1], to="" if cells[2] == "—" else cells[2], rules=RULE_ID.findall(cells[3])))
    return out


def part(sheet, decisions: set, short: dict) -> dict:
    text = read_text(sheet.file)
    places = breaking_places(sheet)
    return dict(title=sheet.title, layer=sheet.layer, code=sheet.code, agreed=sheet.agreed, scanned=sheet.scanned,
                steps=sheet.steps, seq=sheet.sequential, next=next_step(sheet, decisions),
                oneliner=text_after_title(text, sheet.title), uses=uses_with_labels(text),
                rules=[rule_row(r, short, places) for r in sheet.rules], parts=sheet_parts(text), functions=functions(sheet, decisions),
                catalogs=catalogs(text), props=proposals(text), notyet=sheet.not_on_sheet)


def link_rules(data: list) -> None:
    all_ids = {r["id"] for d in data for r in d["rules"]}
    for d in data:
        for r in d["rules"]:
            r["refs"] = [x for x in r["refs"] if x in all_ids]


# ---------- the drawing (static SVG; the page script only toggles classes) ----------
LAYER_ORDER = ["edge", "flow", "shared", "foundation"]
NAMES = {"edge": "Edges: talk to the outside, or only read", "flow": "Flows: a user walks through steps",
         "shared": "Shared parts: used by two or more flows", "foundation": "Foundation: everything needs it"}
W, BW, BH, GAP = 1000, 206, 92, 28
COLS, ROW_GAP, LAYER_GAP = 4, 56, 84  # a layer wraps after 4 parts, so every box stays inside the drawing
STATE_ORDER = ["pass", "broken", "notest", "notrun", "reading"]


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def spread(x, w, items, key):
    items = sorted(items, key=key)
    n = len(items)
    return {it: x + w * (0.22 + 0.56 * (i + 0.5) / n) for i, it in enumerate(items)}


def drawing(data: list, order: dict, name: str) -> tuple:
    by_title = {d["title"]: d for d in data}
    box, band_y, y = {}, {}, 34
    layers = [l for l in LAYER_ORDER if any(d["layer"] == l for d in data)]
    for layer in layers:
        titles = [t for t in order.get(layer, []) if t in by_title]
        titles += [d["title"] for d in data if d["layer"] == layer and d["title"] not in titles]
        w = BW if layer != "foundation" or len(titles) > 3 else 300
        band_y[layer] = y - 12
        for i in range(0, len(titles), COLS):
            row = titles[i:i + COLS]
            x = (W - w * len(row) - GAP * (len(row) - 1)) / 2
            for t in row:
                box[t] = (x, y, w, BH)
                x += w + GAP
            y += BH + ROW_GAP
        y += LAYER_GAP - ROW_GAP
    height = y - LAYER_GAP + 20

    edges = [(d["title"], u["name"], u["why"]) for d in data for u in d["uses"] if u["name"] in box]
    outs, ins = {}, {}
    for a, b, _ in edges:
        outs.setdefault(a, []).append(b)
        ins.setdefault(b, []).append(a)
    cx = lambda t: box[t][0] + box[t][2] / 2
    out_x = {a: spread(box[a][0], box[a][2], outs[a], cx) for a in outs}
    in_x = {b: spread(box[b][0], box[b][2], ins[b], cx) for b in ins}

    svg_edges, svg_labels = [], []
    for a, b, why in edges:
        ax, ay, aw, ah = box[a]
        bx, by, bw, bh = box[b]
        code_a, code_b = by_title[a]["code"], by_title[b]["code"]
        if ay == by:  # same row: an arc over the top, so its label clears the boxes
            left = ax < bx
            x1 = ax + aw * (0.88 if left else 0.12)
            x2 = bx + bw * (0.12 if left else 0.88)
            path = f"M{x1:.0f},{ay} C{x1:.0f},{ay - 38} {x2:.0f},{ay - 38} {x2:.0f},{ay - 6}"
            mx, my = (x1 + x2) / 2, ay - 34
        else:  # down to a lower row, or up to a higher row of the same layer
            up = by < ay
            x1, y1 = out_x[a][b], ay if up else ay + ah
            x2, y2 = in_x[b][a], (by + bh + 6) if up else by - 6
            k = (y2 - y1) * 0.5
            path = f"M{x1:.0f},{y1:.0f} C{x1:.0f},{y1 + k:.0f} {x2:.0f},{y2 - k:.0f} {x2:.0f},{y2:.0f}"
            mx, my = (x1 + 3 * x1 + 3 * x2 + x2) / 8, (y1 + 3 * (y1 + k) + 3 * (y2 - k) + y2) / 8
        svg_edges.append(f'<path class="edge" data-from="{code_a}" data-to="{code_b}" d="{path}" marker-end="url(#arrow)"/>')
        if why:
            svg_labels.append(f'<g class="elabel" data-from="{code_a}" data-to="{code_b}"><rect x="{mx - 4 - 3.3 * len(why):.0f}" y="{my - 9:.0f}" '
                              f'width="{8 + 6.6 * len(why):.0f}" height="15" rx="3"/><text x="{mx:.0f}" y="{my + 2:.0f}" text-anchor="middle">{esc(why)}</text></g>')

    svg_boxes = []
    for t, (x, y, w, h) in box.items():
        d = by_title[t]
        rules = [r for r in d["rules"] if r["state"] != "deleted"]
        locked = d["agreed"] not in ("", "no")
        parts = [f'<g class="node" data-code="{d["code"]}" tabindex="0" role="button" aria-label="{esc(t)}: {len(rules)} rules">',
                 f'<rect class="nbox{"" if locked else " draft"}" x="{x:.0f}" y="{y}" width="{w:.0f}" height="{h}" rx="6"/>',
                 f'<text class="nname" x="{x + 12:.0f}" y="{y + 22}">{esc(t if len(t) <= 26 else t[:25] + "…")}</text>',
                 f'<text class="ntag" x="{x + w - 12:.0f}" y="{y + 21}" text-anchor="end">{"Locked" if locked else "Draft"}</text>']
        if d["layer"] == "flow" and d["steps"]:
            steps = (" → " if d["seq"] else " · ").join(d["steps"])
            steps = steps if len(steps) <= 34 else steps[:33] + "…"
            parts.append(f'<text class="nsteps" x="{x + 12:.0f}" y="{y + 40}">{esc(steps)}</text>')
        bx0, bw0, yb = x + 12, w - 24, y + 52
        if rules:
            cur = bx0
            for k in STATE_ORDER:
                n = sum(r["state"] == k for r in rules)
                if n:
                    seg = bw0 * n / len(rules)
                    parts.append(f'<rect class="seg l-{k}" x="{cur:.1f}" y="{yb}" width="{seg:.1f}" height="9"/>')
                    cur += seg
            ok = sum(r["state"] == "pass" for r in rules)
            bad = sum(r["state"] == "broken" for r in rules)
            info = f"{len(rules)} rules · {ok} follow" + (f" · {bad} broken" if bad else "")
        else:
            parts.append(f'<rect class="seg s-none" x="{bx0:.0f}" y="{yb}" width="{bw0:.0f}" height="9"/>')
            info = "no rules yet"
        parts.append(f'<text class="ninfo" x="{x + 12:.0f}" y="{y + 80}">{esc(info)}</text></g>')
        svg_boxes.append("".join(parts))

    bands = "".join(f'<text class="band" x="16" y="{band_y[l]}">{NAMES[l]}</text>' for l in layers)
    svg = (f'<svg id="diagram" viewBox="0 0 {W} {height}" role="img" aria-label="The parts of {esc(name)} by layer; arrows point from a part to the parts it uses, always downward or sideways.">'
           '<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
           '<path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker></defs>'
           f'{bands}<g class="edges">{"".join(svg_edges)}</g>{"".join(svg_boxes)}<g class="labels">{"".join(svg_labels)}</g></svg>')
    return svg, len(edges)


def as_script(value) -> str:
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--")


def build(folder, out, settings: dict = None, short: dict = None, menu: dict = None) -> None:
    """Write the page. `short` and `menu` are for a structure with its own builder (see rules-page.md, `builder`)."""
    folder, out = Path(folder), Path(out)
    cfg = load_settings(folder) if settings is None else settings
    if short is None:
        path = folder / SHORT_FILE
        short = json.loads(read_text(path)) if path.is_file() else {}
    readme = read_text(folder / "README.md")
    title_line = next((l for l in readme.split("\n") if l.startswith("# ")), "# ")
    name = cfg.get("name") or title_line[2:].split("—")[-1].strip()

    sheets, _ = load_folder(folder)
    decisions = decision_ids(read_text(folder / "Decisions.md"))
    data = [part(s, decisions, short) for s in sheets]
    for other in cfg.get("from", []):  # sheets of another structure that bind this one
        other_folder = (folder / other["folder"]).resolve()
        other_dec = decision_ids(read_text(other_folder / "Decisions.md"))
        data += [part(s, other_dec, short) for s in load_folder(other_folder)[0] if s.title in other["sheets"]]
    link_rules(data)
    svg, arrows = drawing(data, cfg.get("order", {}), name)

    site = dict(name=name, about=cfg.get("about", "a software system"), links=cfg.get("links", []),
                habits=cfg.get("habits", []), habits_title=cfg.get("habits_title", ""),
                homeless=open_lines(readme, "Homeless code"), questions=open_lines(readme, "Open questions"))
    menubar = read_text(resolve(folder, cfg["menubar"])).strip() if cfg.get("menubar") else ""
    page = read_text(HERE / "rules_page_template.html")
    page = page.replace("/*TITLE*/", cfg.get("title", f"{name} Structure Rules")).replace("/*NAME*/", esc(name))
    page = page.replace("/*FOLDER*/", esc(folder.name)).replace("/*ASOF*/", datetime.now().strftime("%d %b %Y, %H:%M"))
    page = page.replace("<!--MENUBAR-->", menubar).replace("<!--SVG-->", svg)
    page = page.replace("/*MENU*/{}", as_script(menu or {})).replace("/*SITE*/{}", as_script(site))
    page = page.replace("/*DATA*/[]", as_script(data))
    out.write_bytes(page.encode("utf-8"))  # not write_text(newline=): that needs Python 3.10, some repo venvs run 3.8

    rules = [r for d in data for r in d["rules"] if r["state"] != "deleted"]
    count = {k: sum(r["state"] == k for r in rules) for k in STATE_ORDER}
    print("wrote", out, f"({len(page) // 1024} KB)")
    print(len(data), "parts ·", len(rules), "rules ·", count, "·", arrows, "arrows ·",
          sum(p["state"] == "open" for d in data for p in d["props"]), "suggestions waiting")
    print("no plain line yet:", [r["id"] for r in rules if not r["short"]])
    print("publish to:", cfg.get("url") or "(new page: publish, then write its url in " + str(folder / RULES_PAGE) + ")")


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 2:
        print(__doc__)
        return 2
    folder, out = Path(args[0]), Path(args[1])
    cfg = load_settings(folder)
    if cfg.get("builder"):
        return subprocess.call([sys.executable, str(resolve(folder, cfg["builder"])), str(out)])
    build(folder, out, cfg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
