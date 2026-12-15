#!/usr/bin/env python3
"""Post-build PDF/log prepress gate for Ron Gordon Chinese complete volume.

Run only AFTER actual two-pass XeLaTeX of main.tex. Exits nonzero for critical
build defects. Never claims that mechanical checks replace page-by-page review.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import json
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "main.pdf"
LOG = ROOT / "main.log"
REPORT = ROOT / "prepress-summary.json"

def call(binary: str, path: Path) -> str | None:
    exe = shutil.which(binary)
    if not exe:
        return None
    try:
        p = subprocess.run([exe, str(path)], stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return p.stdout if p.returncode == 0 else None

def preflight() -> int:
    errors: list[str] = []
    cautions: list[str] = []
    summary: dict[str, object] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "pdf": str(PDF.relative_to(ROOT)),
        "log": str(LOG.relative_to(ROOT)),
        "whole_book_visually_reviewed": False,
        "copyright_permission_confirmed": False,
    }
    if not PDF.is_file() or PDF.stat().st_size < 10000:
        errors.append("main.pdf missing or unexpectedly small: full-book build NOT verified")
    if not LOG.is_file() or LOG.stat().st_size < 1000:
        errors.append("main.log missing or unexpectedly small: real XeLaTeX log required")

    if LOG.is_file():
        log = LOG.read_text(encoding="utf-8", errors="replace")
        fatal = {
            "TeX fatal error": r"(?m)^! (?:LaTeX|Package|Undefined control sequence|Emergency stop|Missing |\S)",
            "missing font glyph": r"Missing character: There is no ",
            "undefined cross-reference": r"(?i)(?:there were undefined references|reference .{0,140} undefined)",
            "undefined citation": r"(?i)(?:there were undefined citations|citation .{0,140} undefined)",
            "overfull typesetting box": r"Overfull \\[hv]box",
            "duplicate PDF destination": r"(?i)(?:destination with the same identifier|duplicate destination)",
        }
        for label, pattern in fatal.items():
            n = len(re.findall(pattern, log))
            if n:
                errors.append(f"{label}: {n} occurrence(s) in full main.log")
        underfull = len(re.findall(r"Underfull \\[hv]box", log))
        if underfull:
            cautions.append(f"underfull boxes: {underfull}; requires manual typesetting review")
        summary["log_bytes"] = LOG.stat().st_size
        summary["underfull_boxes"] = underfull

    if PDF.is_file():
        summary["pdf_bytes"] = PDF.stat().st_size
        info = call("pdfinfo", PDF)
        if info:
            found = re.search(r"(?m)^Pages:\s*(\d+)", info)
            if found:
                pages = int(found.group(1))
                summary["pages"] = pages
                if pages < 30:
                    errors.append(f"PDF only {pages} pages: likely not the complete book")
        else:
            errors.append("pdfinfo unavailable: page-count verification is required")
        fonts = call("pdffonts", PDF)
        if fonts:
            lines = fonts.splitlines()[2:]
            checked = 0
            for line in lines:
                fields = line.split()
                if len(fields) < 5:
                    continue
                checked += 1
                if fields[3].lower() != "yes":
                    errors.append(f"non-embedded font: {fields[0]}")
            summary["fonts_checked"] = checked
            if checked == 0:
                errors.append("pdffonts found no parseable embedded fonts")
        else:
            errors.append("pdffonts unavailable: font-embedding verification is required")

    # A static validator can never certify the user's all-pages visual and
    # mathematical proof requirements. Keep these checkpoints explicit.
    cautions.append("all-page visual inspection, complete proof review and cover/TOC signoff remain separate")
    summary["errors"] = errors
    summary["cautions"] = cautions
    summary["mechanical_preflight_passed"] = not errors
    REPORT.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for msg in errors:
        print("FAIL:", msg, file=sys.stderr)
    for msg in cautions:
        print("REVIEW:", msg)
    print("FULL-BOOK PDF PREPRESS:", "PASS (mechanical only)" if not errors else "FAIL")
    print("Evidence:", REPORT)
    return 1 if errors else 0

if __name__ == "__main__":
    raise SystemExit(preflight())
