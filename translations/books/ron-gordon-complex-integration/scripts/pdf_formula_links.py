#!/usr/bin/env python3
"""Validate clickable equation citations from Poppler's actual PDF link XML.

This is different from testing whether PDF named destinations exist:
the visible equation number must be an actual clickable annotation pointing
to the physical page of the matching \label anchor. Standard-library only.
"""
from __future__ import annotations

from collections import Counter
import re
from xml.etree import ElementTree

NUMBER = re.compile(r"[1-6]\.\d+")


def check_clickable_equations(
    source_refs: list[str], aux_text: str, destination_report: str, pdf_xml: str
) -> tuple[list[str], int]:
    """Return errors and verified link count (PDF pages are physical, 1-based)."""
    aux_entries = re.findall(
        r'(?m)^\\newlabel\{eq:([1-6]\.\d+)\}'
        r'\{\{\{([1-6]\.\d+)\}\}\{.*\{(AMS\.\d+)\}\{\}\}$',
        aux_text,
    )
    label_to_target = {
        label: dest for label, printed, dest in aux_entries if label == printed
    }
    destination_pages = {
        name: int(page) for page, name in re.findall(
            r'(?m)^\s*(\d+)\s+\[[^\n]*\]\s+"([^"]+)"\s*$',
            destination_report,
        )
    }
    expected: Counter[tuple[str, int]] = Counter()
    missing_targets: list[str] = []
    for label in source_refs:
        target = label_to_target.get(label)
        page = destination_pages.get(target)
        if page is None:
            missing_targets.append(label)
        else:
            expected[(label, page)] += 1

    try:
        root = ElementTree.fromstring(pdf_xml)
    except ElementTree.ParseError as exc:
        return [f"malformed Poppler clickable-link XML: {exc}"], 0
    actual: Counter[tuple[str, int]] = Counter()
    for link in root.iter("a"):
        label = "".join(link.itertext()).strip()
        if not NUMBER.fullmatch(label):
            continue
        match = re.search(r"#(\d+)$", link.get("href", ""))
        if match:
            actual[(label, int(match.group(1)))] += 1

    missing_clicks = expected - actual
    errors: list[str] = []
    if missing_targets:
        errors.append(
            f"{len(missing_targets)} equation references have no valid "
            f"compiled PDF destination (first 8: {missing_targets[:8]})"
        )
    if missing_clicks:
        errors.append(
            f"{sum(missing_clicks.values())} equation references lack "
            f"clickable links to their own target page "
            f"(first 8: {list(missing_clicks.items())[:8]})"
        )
    return errors, sum(expected.values()) - sum(missing_clicks.values())
