#!/usr/bin/env python3
"""Follow literal TeX inputs from each book main.tex; reject missing/unsafe paths."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
INPUT = re.compile(r"\\(?:input|include)\s*\{([^}]+)\}")

def uncomment(source):
    return "\n".join(re.split(r"(?<!\\)%", line, maxsplit=1)[0]
                     for line in source.splitlines())

def check(book):
    issues = []
    seen = set()
    pending = [book / "main.tex"]
    while pending:
        p = pending.pop()
        if p in seen:
            continue
        seen.add(p)
        if not p.is_file():
            issues.append(f"{book.name}: missing {p}")
            continue
        for ref in INPUT.findall(uncomment(p.read_text(encoding="utf-8"))):
            if "#" in ref or "\\" in ref:
                continue
            rel = Path(ref)
            if rel.is_absolute() or ".." in rel.parts:
                issues.append(f"{book.name}: unsafe TeX input {ref}")
                continue
            target = book / (ref if ref.endswith(".tex") else ref + ".tex")
            if not target.is_file():
                issues.append(f"{book.name}: missing TeX input {ref}")
            elif target not in seen:
                pending.append(target)
    return len(seen), issues

def main():
    books = sorted(p for p in (ROOT / "books").iterdir() if p.is_dir())
    issues = []
    for p in books:
        n, errors = check(p)
        issues.extend(errors)
        print(f"{p.name}: inspected {n} input files")
    for legacy in ("main.tex", "chapters", "solutions", "appendices"):
        if (ROOT / legacy).exists():
            issues.append(f"Legacy book path at repository root: {legacy}")
    for err in issues:
        print("FAIL:", err, file=sys.stderr)
    return 1 if issues else 0

if __name__ == "__main__":
    raise SystemExit(main())
