#!/usr/bin/env python3
"""QC6: exact formula-label bijection, source order, and navigable references.

Every one of the book's 949 manually tagged displays must carry a matching
\label{eq:chapter.number} inside the same math environment. Labels alone make
formulas addressable; clickable references require actual \eqref in prose and
must be checked in a two-pass compiled PDF. This script verifies source only.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
CHAPTERS = ROOT / "chapters"
COUNTS = {1: 102, 2: 82, 3: 224, 4: 144, 5: 268, 6: 129}
TAG = re.compile(r"\\tag\{([1-6])\.(\d+)\}")
LABEL = re.compile(r"\\label\{eq:([1-6])\.(\d+)\}")
BLOCK = re.compile(r"\\begin\{(equation|align)\}(.*?)\\end\{\1\}", re.S)
EQREF = re.compile(r"\\eqref\{eq:([1-6])\.(\d+)\}")


def strip_comments(source: str) -> str:
    return re.sub(r"(?<!\\)%[^\n]*", "", source)


def audit() -> tuple[int, int]:
    files = sorted(CHAPTERS.glob("*.tex"))
    assert len(files) == 54, f"expected 54 chapter sources; got {len(files)}"
    numbers: dict[int, set[int]] = {chapter: set() for chapter in COUNTS}
    labels: set[str] = set()
    references: set[str] = set()
    displays = 0
    reference_uses = 0
    kinds = {"equation": 0, "align": 0}
    for path in files:
        source = strip_comments(path.read_text(encoding="utf-8"))
        for block in BLOCK.finditer(source):
            kind, content = block.group(1, 2)
            tags = TAG.findall(content)
            local_labels = LABEL.findall(content)
            assert len(tags) == len(local_labels) == 1, (
                f"{path.name}: unpaired/duplicate tag or label "
                f"({len(tags)} tags, {len(local_labels)} labels)"
            )
            assert tags[0] == local_labels[0], (path.name, tags, local_labels)
            chapter, index_str = tags[0]
            chapter, index = int(chapter), int(index_str)
            key = f"eq:{chapter}.{index}"
            assert key not in labels, f"duplicate formula label {key}"
            labels.add(key)
            numbers[chapter].add(index)
            displays += 1
            kinds[kind] += 1
        # Catch any stray tag/label outside a supported display environment.
        assert len(TAG.findall(source)) == len(LABEL.findall(source)) == len(
            list(BLOCK.finditer(source))
        ), f"{path.name}: tag/label outside display environment"
        eqrefs = EQREF.findall(source)
        reference_uses += len(eqrefs)
        references.update(
            f"eq:{chapter}.{index}" for chapter, index in eqrefs
        )
        # Explicit citations in prose must not remain plain, non-clickable text.
        unlinked = re.findall(r"式\s*\(([1-6])\.(\d+)\)", source)
        assert not unlinked, (path.name, unlinked[:12])
    assert displays == 949, displays
    assert kinds == {"equation": 946, "align": 3}, kinds
    for chapter, count in COUNTS.items():
        assert numbers[chapter] == set(range(1, count + 1)), (
            chapter, len(numbers[chapter]), count
        )
    assert references <= labels, sorted(references - labels)
    assert reference_uses >= 90, f"only {reference_uses} clickable formula references"
    return displays, len(references)


if __name__ == "__main__":
    displays, refs = audit()
    print(
        f"PASS QC6: {displays} unique numbered formula labels in 54 sources; "
        f"{refs} distinct source-referenced formulas"
    )
