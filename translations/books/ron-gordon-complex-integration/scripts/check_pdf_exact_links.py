#!/usr/bin/env python3
"""Final P6 PDF check: actual clickable formula -> exact named AMS target.

Usage: python scripts/check_pdf_exact_links.py main.pdf main.aux
Requires PyMuPDF >=1.26 and the full chapters directory.
"""
from pathlib import Path
import sys

from pdf_exact_links import run_full


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: check_pdf_exact_links.py book.pdf book.aux", file=sys.stderr)
        return 2
    pdf, aux = map(Path, sys.argv[1:])
    if not pdf.is_file() or not aux.is_file():
        print(f"FAIL: PDF or compiled AUX missing: {pdf}, {aux}", file=sys.stderr)
        return 1
    try:
        errors, observed = run_full(
            pdf, aux, Path(__file__).resolve().parents[1] / "chapters"
        )
    except Exception as exc:
        print(f"FAIL: exact PDF formula-link inspection: {exc}", file=sys.stderr)
        return 1
    for problem in errors:
        print("FAIL:", problem, file=sys.stderr)
    if errors:
        return 1
    print(
        f"PASS QC6: {observed} clickable equation links verified by "
        "their exact AMS destinations (not merely by destination page)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
