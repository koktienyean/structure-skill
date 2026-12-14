"""Print Django models as a Markdown table: model, file, fields, links.

Usage: python data_map.py <models.py or folder> [...]
Reads the files with ast, so Django does not need to run. Abstract models are marked.
"""
import ast
import sys
from pathlib import Path

LINKS = {"ForeignKey", "OneToOneField", "ManyToManyField"}


def name(node) -> str:
    """Dotted name or constant of a node. Not ast.unparse: it needs Python 3.9, some repo venvs run 3.8."""
    if isinstance(node, ast.Attribute):
        return name(node.value) + "." + node.attr
    if isinstance(node, ast.Name):
        return node.id
    return str(node.value) if isinstance(node, ast.Constant) else ""


def models_in(path: Path) -> list:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = []
    for c in tree.body:
        if not isinstance(c, ast.ClassDef) or not any("Model" in name(b) for b in c.bases):
            continue
        fields, links, abstract = [], [], False
        for st in c.body:
            if isinstance(st, ast.ClassDef) and st.name == "Meta":
                abstract = any(isinstance(m, ast.Assign) and getattr(m.targets[0], "id", "") == "abstract"
                               and getattr(m.value, "value", None) is True for m in st.body)
            if not (isinstance(st, ast.Assign) and isinstance(st.value, ast.Call) and isinstance(st.targets[0], ast.Name)):
                continue
            kind = name(st.value.func).split(".")[-1]
            if kind in LINKS and st.value.args:
                links.append(f"{st.targets[0].id} → {name(st.value.args[0])}")
            elif kind.endswith("Field"):
                fields.append(st.targets[0].id)
        out.append((c.name + (" (abstract)" if abstract else ""), fields, links))
    return out


def main(argv: list) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    files = []
    for a in argv:
        p = Path(a)
        files += sorted(p.rglob("models*.py")) if p.is_dir() else [p]
    print("| Model | File | Fields | Links |\n|---|---|---|---|")
    for f in files:
        for name, fields, links in models_in(f):
            print(f"| {name} | {f.as_posix()} | {', '.join(fields) or '—'} | {', '.join(links) or '—'} |")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
