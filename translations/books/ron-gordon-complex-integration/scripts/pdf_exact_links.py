#!/usr/bin/env python3
"""Audit actual PDF formula clicks by exact named AMS destination.

Page-only checks miss incorrect jumps to another formula on the same page.
Requires PyMuPDF 1.26.x (available in the QC6 CI environment).
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import re

import fitz

LABEL_RE = re.compile(
    r'(?m)^\\newlabel\{eq:([1-6]\.\d+)\}'
    r'\{\{\{([1-6]\.\d+)\}\}\{.*\{(AMS\.\d+)\}\{\}\}$'
)
NUMBER_RE = re.compile(r'(?<!\d)([1-6]\.\d+)(?!\d)')
DEST_RE = re.compile(r'AMS\.\d+')


def source_to_destination(aux_text: str) -> dict[str, str]:
    """Only accept unique LaTeX labels whose printed numbers agree."""
    entries = LABEL_RE.findall(aux_text)
    result: dict[str, str] = {}
    for label, printed, dest in entries:
        if label != printed:
            raise ValueError(f"wrong printed formula number: {label} -> {printed}")
        if label in result:
            raise ValueError(f"duplicate compiled equation label: {label}")
        result[label] = dest
    return result


def named_formula_links(
    pdf_path: str | Path,
) -> tuple[Counter[tuple[str, str]], list[str]]:
    """Read real clickable PDF annotations and their exact AMS names."""
    links: Counter[tuple[str, str]] = Counter()
    issues: list[str] = []
    with fitz.open(str(pdf_path)) as document:
        for page_no, page in enumerate(document, 1):
            for link in page.get_links():
                target = link.get("nameddest")
                # Inspect the annotation text before filtering target namespace.
                # Otherwise a real clickable (1.1) directed to chapter.1 (or
                # to an external URL) silently disappears from the audit.
                visible = page.get_textbox(link["from"])
                numbers = NUMBER_RE.findall(visible)
                is_ams = isinstance(target, str) and bool(DEST_RE.fullmatch(target))
                if not is_ams:
                    # Parenthesized numbers distinguish formula citations
                    # from unparenthesized TOC subsection labels such as 1.1.
                    if re.fullmatch(r"\s*\([1-6]\.\d+\)\s*", visible):
                        issues.append(
                            f"page {page_no}: formula-looking clickable text "
                            f"{visible!r} has non-AMS destination {target!r}"
                        )
                    continue
                if len(numbers) != 1:
                    issues.append(
                        f"page {page_no}: ambiguous formula link to {target}; "
                        f"visible text {visible!r}"
                    )
                    continue
                links[(numbers[0], target)] += 1
    return links, issues


def exact_link_failures(
    source_refs: list[str],
    aux_text: str,
    actual: Counter[tuple[str, str]],
) -> list[str]:
    """Reject incorrect formula targets, including same-page swaps."""
    label_to_target = source_to_destination(aux_text)
    errors: list[str] = []
    absent = [label for label in source_refs if label not in label_to_target]
    if absent:
        errors.append(
            f"no compiled AMS target for {len(absent)} references: {absent[:8]}"
        )
    expected = Counter(
        (label, label_to_target[label])
        for label in source_refs if label in label_to_target
    )
    missing = expected - actual
    unexpected = actual - expected
    if missing:
        errors.append(
            f"{sum(missing.values())} missing or incorrectly targeted formula "
            f"clicks (examples: {list(missing.items())[:8]})"
        )
    if unexpected:
        errors.append(
            f"{sum(unexpected.values())} extraneous formula clicks "
            f"(examples: {list(unexpected.items())[:8]})"
        )
    return errors


def run_full(
    pdf_path: str | Path,
    aux_path: str | Path,
    chapters_dir: str | Path,
) -> tuple[list[str], int]:
    chapters = Path(chapters_dir)
    refs = [
        label
        for tex in sorted(chapters.glob("*.tex"))
        for label in re.findall(
            r"\\eqref\{eq:([1-6]\.\d+)\}",
            re.sub(
                r"(?<!\\)%[^\n]*",
                "",
                tex.read_text(encoding="utf-8"),
            ),
        )
    ]
    if len(refs) < 90:
        return [f"only {len(refs)} source citations (expected >=90)"], 0
    actual, issues = named_formula_links(pdf_path)
    aux = Path(aux_path).read_text(encoding="utf-8", errors="replace")
    errors = issues + exact_link_failures(refs, aux, actual)
    return errors, sum(actual.values())
