#!/usr/bin/env python3
"""Fail early on missing, syntactically broken, or unregistered math QA.

This checks *all* check_*.py source files with ast.parse without executing
their mathematical assertions or requiring TeX. It also requires the active
McCluskey one-line Python QA steps in GitHub Actions and the offline full-book
runner to reference the same scripts. The post-build PDF preflight is separate.
"""
import ast
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
SCRIPTS = ROOT / "scripts"
WORKFLOW = REPO / ".github/workflows/build-pdf.yml"
OFFLINE = SCRIPTS / "build_and_verify_offline.sh"


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def main():
    check(WORKFLOW.is_file(), "PDF workflow missing")
    check(OFFLINE.is_file(), "offline full-book entry point missing")
    pyfiles = sorted(SCRIPTS.glob("check_*.py"))
    check(len(pyfiles) >= 20, "unexpectedly small collection of QA source files")
    for path in pyfiles:
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            raise AssertionError(f"QA source parse failure in {path.name}: {exc}") from exc

    workflow_text = WORKFLOW.read_text(encoding="utf-8")
    offline_text = OFFLINE.read_text(encoding="utf-8")
    ci = set(re.findall(
        r"^\s*run:\s*python3\s+scripts/(check_[A-Za-z0-9_-]+\.py)\s*$",
        workflow_text, flags=re.M))
    offline = set(re.findall(
        r"^\s+scripts/(check_[A-Za-z0-9_-]+\.py)\s*$",
        offline_text, flags=re.M))
    check(len(ci) >= 20, "GitHub Actions no longer lists chapter QA regressions")
    check(len(offline) >= 20, "offline build no longer lists chapter QA regressions")
    check(ci == offline,
          "CI/offline QA lists differ; CI only: "
          + repr(sorted(ci-offline)) + ", offline only: "
          + repr(sorted(offline-ci)))
    all_files = {path.name for path in pyfiles}
    check(ci.issubset(all_files), "CI references unavailable Python files: "
          + repr(sorted(ci-all_files)))
    # The PDF preflight runs after XeLaTeX, so it is not in the prebuild array.
    check("check_pdf_preflight.py" in all_files,
          "whole-PDF preflight module missing")
    print(f"PASS {len(pyfiles)} QA scripts parsed; {len(ci)} matching CI/offline "
          "prebuild checks; PDF preflight retained")
    print("LIMIT: static AST/existence/manifest check, not mathematical execution")


if __name__ == "__main__":
    main()
