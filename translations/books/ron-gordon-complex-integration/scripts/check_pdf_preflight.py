#!/usr/bin/env python3
"""Publication preflight for the compiled Ron Gordon Chinese translation.

Usage: python3 scripts/check_pdf_preflight.py main.pdf [main.log]
Requires Poppler's pdfinfo, pdffonts, pdftotext, pdftohtml (installed in GitHub Actions).
This tests *actual PDF output*, unlike source-only check_sources.py.
"""
from __future__ import annotations
import re
import subprocess
import sys
from pathlib import Path
from pdf_formula_links import check_clickable_equations


def run(*args: str) -> str:
    proc = subprocess.run(args, check=False, capture_output=True, text=True)
    if proc.returncode:
        raise RuntimeError(f"{' '.join(args)} failed:\n{proc.stderr[-1200:]}")
    return proc.stdout



def math_destinations(report: str) -> set[str]:
    """PDF named math targets: both equation.* and AMS.*.

    AMS may contain auxiliary anchors, so this is a smoke test, not
    an equation-by-equation certification.
    """
    names = re.findall(
        r'(?m)^\s*\d+\s+\[.*?\]\s+"([^"]+)"\s*$',
        report,
    )
    return {
        name for name in names
        if re.fullmatch(r"equation\.(?:\d+\.)*\d+|AMS\.\d+", name)
    }



def source_math_counts(chapters: Path) -> tuple[int, int]:
    """Count authored display tags and numbered equation environments."""
    if not chapters.is_dir():
        raise FileNotFoundError(f"missing source chapter directory: {chapters}")
    tagged = equation_envs = 0
    for path in sorted(chapters.glob("*.tex")):
        # Skip ordinary TeX comments, but preserve escaped \% in prose.
        source = re.sub(r"(?<!\\)%[^\n]*", "", path.read_text(encoding="utf-8"))
        tagged += len(re.findall(r"\\tag\{[1-6]\.\d+\}", source))
        equation_envs += len(re.findall(r"\\begin\{equation\}", source))
    return tagged, equation_envs


def math_anchor_failures(
    destinations: set[str], source_tags: int, source_equations: int
) -> list[str]:
    """Reject collapsed equation.* even when extra AMS.* hide the defect."""
    equation_count = sum(name.startswith("equation.") for name in destinations)
    ams_count = sum(name.startswith("AMS.") for name in destinations)
    failures: list[str] = []
    if len(destinations) < source_tags:
        failures.append(
            f"only {len(destinations)} unique math destinations for {source_tags} tags"
        )
    if ams_count < source_tags:
        failures.append(
            f"missing AMS tag destinations: {ams_count}/{source_tags}"
        )
    if equation_count < source_equations:
        failures.append(
            f"collapsed equation destinations: {equation_count}/{source_equations}"
        )
    return failures




def expected_equation_anchors(chapters: Path) -> set[str]:
    """Predict hyperref names for every explicitly tagged equation environment.

    This book increments the internal equation counter on entry to both
    equation and align; \tag controls the printed label but not that counter.
    Thus tagged equation (chapter.number) gets equation.chapter.(number+1).
    Tagged align displays use AMS.* and consume a counter step.
    """
    expected: set[str] = set()
    for path in sorted(chapters.glob("*.tex")):
        source = re.sub(
            r"(?<!\\)%[^\n]*", "", path.read_text(encoding="utf-8")
        )
        blocks = re.finditer(
            r"\\begin\{(equation|align)\}(.*?)\\end\{\1\}", source, re.S
        )
        for block in blocks:
            kind, contents = block.group(1, 2)
            tags = re.findall(r"\\tag\{([1-6])\.(\d+)\}", contents)
            if len(tags) != 1:
                raise ValueError(
                    f"{path.name}: expected one source tag in {kind}, "
                    f"found {len(tags)}"
                )
            chapter, index = tags[0]
            if kind == "equation":
                expected.add(f"equation.{chapter}.{int(index) + 1}")
    return expected


def equation_anchor_mismatches(
    actual: set[str], expected: set[str]
) -> list[str]:
    """Report missing individually expected equation destinations, not counts."""
    missing = sorted(expected - actual)
    if not missing:
        return []
    return [
        f"{len(missing)} numbered equations lack expected PDF destinations "
        f"(first 12: {', '.join(missing[:12])})"
    ]


def main() -> int:
    errors: list[str] = []
    if len(sys.argv) not in (2, 3):
        print("Usage: check_pdf_preflight.py book.pdf [book.log]", file=sys.stderr)
        return 2
    pdf = Path(sys.argv[1])
    log = Path(sys.argv[2]) if len(sys.argv) == 3 else pdf.with_suffix(".log")
    if not pdf.is_file() or pdf.stat().st_size < 20_000:
        print(f"FAIL: no substantial compiled PDF at {pdf}", file=sys.stderr)
        return 1

    info = run("pdfinfo", str(pdf))
    page_match = re.search(r"(?m)^Pages:\s*(\d+)\s*$", info)
    size_match = re.search(r"(?m)^Page size:\s*(.+)$", info)
    pages = int(page_match.group(1)) if page_match else 0
    size = size_match.group(1).strip() if size_match else "UNKNOWN"
    if pages < 70:
        errors.append(f"full-book PDF too short: {pages} pages")
    if "A4" not in size:
        errors.append(f"incorrect paper size (expected A4): {size}")

    # Manual source numbering uses amsmath \\tag on 949 formulas.  A PDF may
    # look correct yet silently collapse all equation hyperlinks to one
    # destination per chapter.  Verify the actual PDF named destinations.
    destinations = run("pdfinfo", "-dests", str(pdf))
    # amsmath uses different anchor namespaces for tagged displays.
    # equation yields equation.<chapter>.<counter>; align with manual \tag
    # yields AMS.<counter>. The old equation-only test missed valid links.
    equation_destinations = math_destinations(destinations)
    numbered_eq = sum(name.startswith("equation.") for name in equation_destinations)
    numbered_ams = sum(name.startswith("AMS.") for name in equation_destinations)
    source_tags, source_equations = source_math_counts(
        Path(__file__).resolve().parents[1] / "chapters"
    )
    if source_tags != 949:
        errors.append(f"unexpected number of source formula tags: {source_tags}/949")
    errors.extend(
        math_anchor_failures(equation_destinations, source_tags, source_equations)
    )
    expected_names = expected_equation_anchors(
        Path(__file__).resolve().parents[1] / "chapters"
    )
    if len(expected_names) != source_equations:
        errors.append(
            f"expected PDF equation anchors not bijective: "
            f"{len(expected_names)} names / {source_equations} sources"
        )
    errors.extend(equation_anchor_mismatches(equation_destinations, expected_names))

    # Source \tag -> compiled \label -> PDF target; count alone is insufficient.
    aux = pdf.with_suffix(".aux")
    if not aux.is_file():
        errors.append(f"missing compiled formula-reference aux: {aux}")
    else:
        compiled = re.findall(
            r'(?m)^\\newlabel\{eq:([1-6]\.\d+)\}'
            r'\{\{\{([1-6]\.\d+)\}\}\{.*\{(AMS\.\d+)\}\{\}\}$',
            aux.read_text(encoding="utf-8", errors="replace"),
        )
        names = [n for n, printed, target in compiled]
        targets = [target for n, printed, target in compiled]
        chapters_dir = Path(__file__).resolve().parents[1] / "chapters"
        source_names = {
            f"{ch}.{number}"
            for tex in chapters_dir.glob("*.tex")
            for ch, number in re.findall(
                r"\\tag\{([1-6])\.(\d+)\}",
                re.sub(r"(?<!\\)%[^\n]*", "", tex.read_text(encoding="utf-8")),
            )
        }
        if len(compiled) != source_tags or set(names) != source_names:
            errors.append(
                f"formula aux does not match source: {len(compiled)} entries, "
                f"{len(set(names))} distinct labels, {len(source_names)} source labels"
            )
        if len(set(names)) != len(names) or len(set(targets)) != len(targets):
            errors.append("duplicate formula label or AMS destination in aux")
        invalid = [
            (n, printed, target)
            for n, printed, target in compiled
            if n != printed or target not in equation_destinations
        ]
        if invalid:
            errors.append(f"invalid formula label or PDF destination: {invalid[:10]}")

    # P6: verify *actual clickable PDF annotations*, not merely named
    # destinations or the LaTeX .aux labels. Poppler pdftohtml preserves
    # link text and the physical destination page in its XML output.
    chapter_dir = Path(__file__).resolve().parents[1] / "chapters"
    source_refs = [
        number
        for chapter in sorted(chapter_dir.glob("*.tex"))
        for number in re.findall(
            r"\\eqref\{eq:([1-6]\.\d+)\}",
            re.sub(
                r"(?<!\\)%[^\n]*", "",
                chapter.read_text(encoding="utf-8"),
            ),
        )
    ]
    if len(source_refs) < 90:
        errors.append(
            f"missing clickable equation citations in source: "
            f"{len(source_refs)} (minimum 90)"
        )
    if aux.is_file():
        try:
            link_xml = run("pdftohtml", "-xml", "-hidden", "-stdout", str(pdf))
            link_errors, verified = check_clickable_equations(
                source_refs,
                aux.read_text(encoding="utf-8", errors="replace"),
                destinations,
                link_xml,
            )
            errors.extend(link_errors)
            print(
                f"PDF clickable equation references: "
                f"{verified}/{len(source_refs)} verified destinations"
            )
        except (RuntimeError, ValueError, OSError) as exc:
            errors.append(f"actual PDF clickable-reference inspection failed: {exc}")

    font_report = run("pdffonts", str(pdf))
    # Poppler lines end with columns: emb, sub, uni, object ID, generation.
    font_lines = font_report.splitlines()[2:]
    embedded = 0
    for line in font_lines:
        values = re.search(r"\s+(yes|no)\s+(yes|no)\s+(yes|no)\s+\d+\s+\d+\s*$", line)
        if values:
            if values.group(1) != "yes":
                errors.append(f"non-embedded PDF font: {line.strip()}")
            else:
                embedded += 1
    if embedded == 0:
        errors.append("no embedded fonts recognized by pdffonts")

    extracted = run("pdftotext", "-layout", "-enc", "UTF-8", str(pdf), "-")
    compact = re.sub(r"\s+", "", extracted)
    for section in ("目录", "后记", "渐近方法", "积分变换", "柯西主值"):
        if section not in compact:
            errors.append(f"required book section not found in PDF text: {section}")
    if "\ufffd" in extracted:
        errors.append("replacement character U+FFFD in extracted PDF text")

    if not log.is_file():
        errors.append(f"missing final XeLaTeX build log: {log}")
    else:
        report = log.read_text(encoding="utf-8", errors="replace")
        for label, pattern in (
            ("missing glyph", r"(?m)^Missing character:"),
            ("undefined reference", r"(?m)(?:LaTeX Warning: Reference .* undefined|There were undefined references)"),
            ("overfull box", r"(?m)^Overfull \\[hv]box"),
            ("LaTeX error", r"(?m)^! (?:LaTeX|Package|Undefined control sequence)"),
            ("unsettled cross reference", r"Rerun to get cross-references right"),
        ):
            matches = re.findall(pattern, report)
            if matches:
                errors.append(f"{label}: {len(matches)} occurrence(s)")

    print(f"Publication PDF preflight: {pages} pages; {size}; {embedded} embedded font records; {len(equation_destinations)} math destinations ({numbered_eq}/{source_equations} equation.*, {numbered_ams}/{source_tags} AMS.*)")
    if errors:
        for error in errors:
            print("FAIL:", error, file=sys.stderr)
        return 1
    print("PASS: PDF format, sections, font embedding, glyphs, layout and references")
    print("Note: passing this automatic preflight does NOT replace manual page-by-page visual proofing.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
