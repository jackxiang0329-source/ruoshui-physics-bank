#!/usr/bin/env python3
"""Select books on material input changes; supports manual book choice."""
from __future__ import annotations
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SUFFIX = {".tex", ".cls", ".sty", ".bib", ".bst", ".png", ".jpg", ".jpeg", ".svg", ".py", ".sh"}
SHARED = {"scripts/select_changed_books.py", ".github/workflows/build-pdf.yml", ".github/workflows/physics-translation-build.yml"}

def main():
    names = sorted(p.name for p in (ROOT / "books").iterdir()
                   if p.is_dir() and (p / "main.tex").exists())
    requested = os.getenv("BUILD_BOOK", "all")
    if os.getenv("GITHUB_EVENT_NAME") == "workflow_dispatch":
        if requested != "all" and requested not in names:
            raise SystemExit("Unknown book: " + requested)
        selected = names if requested == "all" else [requested]
    else:
        event = {}
        path = os.getenv("GITHUB_EVENT_PATH")
        if path and Path(path).is_file():
            event = json.loads(Path(path).read_text(encoding="utf-8"))
        before = event.get("before")
        after = os.getenv("GITHUB_SHA", "HEAD")
        if before and len(before) == 40 and before != "0" * 40:
            try:
                changed = subprocess.check_output(
                    ["git", "diff", "--name-only", before, after], cwd=ROOT, text=True
                ).splitlines()
            except subprocess.CalledProcessError:
                changed = list(SHARED)
        else:
            changed = list(SHARED)
        changed = [p.removeprefix("translations/") for p in changed]
        if SHARED.intersection(changed):
            selected = names
        else:
            selected = sorted({parts[1] for path in changed
                for parts in [path.split("/")]
                if len(parts) >= 3 and parts[0] == "books" and parts[1] in names
                and (Path(path).suffix.lower() in SUFFIX or path.endswith("/Makefile"))})
    result = json.dumps(selected, separators=(",", ":"))
    print("Selected physics books:", result)
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write("books=" + result + "\n")

if __name__ == "__main__":
    main()
