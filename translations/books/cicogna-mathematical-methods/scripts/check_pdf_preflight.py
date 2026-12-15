#!/usr/bin/env python3
"""Inspect a compiled private manuscript PDF using Poppler; no files are uploaded.

This is a reproducible print preflight, not a substitute for page-by-page visual
proofing or permissions to publish a translation.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


def run(*command: str) -> str:
    process = subprocess.run(
        command, check=False, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    if process.returncode:
        raise RuntimeError(f"{' '.join(command)} failed:\n{process.stderr.strip()}")
    return process.stdout


def preflight(path: Path) -> None:
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"Missing or empty PDF: {path}")
    info = run("pdfinfo", str(path))
    pages = re.search(r"^Pages:\s+(\d+)$", info, re.M)
    size = re.search(r"^Page size:\s*([\d.]+) x ([\d.]+) pts", info, re.M)
    if not pages or not size:
        raise ValueError("PDF metadata lacks page count or dimensions")
    width, height = map(float, size.groups())
    # A4 is 210 x 297 mm: 595.276 x 841.890 points.
    if abs(width - 595.276) > 0.6 or abs(height - 841.890) > 0.6:
        raise ValueError(f"Expected upright A4, got {width:.2f} x {height:.2f} pt")
    page_count = int(pages.group(1))
    if page_count < 30:
        raise ValueError("PDF is unexpectedly short for this multi-chapter book")

    # The cover and every interior page must have the same portrait A4 trim size.
    page_info = run("pdfinfo", "-f", "1", "-l", str(page_count), "-box", str(path))
    page_sizes = re.findall(
        r"^Page\s+(\d+)\s+size:\s*([\d.]+) x ([\d.]+) pts",
        page_info, re.M,
    )
    if len(page_sizes) != page_count:
        raise ValueError(
            f"Cannot verify A4 trim size on all pages ({len(page_sizes)}/{page_count})"
        )
    for number, width_text, height_text in page_sizes:
        page_width, page_height = float(width_text), float(height_text)
        if abs(page_width - 595.276) > 0.6 or abs(page_height - 841.890) > 0.6:
            raise ValueError(
                f"Page {number} is not portrait A4: {page_width:.2f} x {page_height:.2f} pt"
            )

    fonts = run("pdffonts", str(path)).splitlines()
    embedded, unembedded, inspected = 0, [], 0
    for line in fonts[2:]:
        if not line.strip():
            continue
        match = re.search(
            r"\s+(yes|no)\s+(yes|no)\s+(yes|no)\s+\d+\s+\d+\s*$", line
        )
        if not match:
            raise ValueError(f"Unrecognized pdffonts row: {line}")
        inspected += 1
        if match.group(1) == "yes":
            embedded += 1
        else:
            unembedded.append(line.strip())
    if not inspected:
        raise ValueError("PDF has no detectable font entries")
    if unembedded:
        raise ValueError("Unembedded fonts detected:\n" + "\n".join(unembedded))

    extracted = run("pdftotext", "-enc", "UTF-8", str(path), "-")
    if "希尔伯特" not in extracted or "傅里叶" not in extracted:
        raise ValueError("Missing expected Chinese text; check CJK fonts and text layer")
    for label in ("原作者答案", "参考文献"):
        if label not in extracted:
            raise ValueError(f"Missing expected book content: {label}")
    print(
        f"PASS PDF preflight: {pages.group(1)} A4 pages checked individually; "
        f"{embedded} fonts embedded; searchable Chinese text."
    )


if __name__ == "__main__":
    try:
        preflight(Path(sys.argv[1] if len(sys.argv) > 1 else "main.pdf"))
    except (RuntimeError, ValueError) as error:
        sys.exit(f"FAIL PDF preflight: {error}")
