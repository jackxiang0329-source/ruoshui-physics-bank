#!/usr/bin/env python3
"""Source-wide TeX smoke checks; not a replacement for actual XeLaTeX or mathematical QA.

Verifies source structure for all TeX files in the repository, including diagrams,
book chapters, independent explanations, original author answers and front matter.
GitHub Actions still must actually launch a runner and compile the A4 manuscript.
"""
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parent.parent
files = sorted(p for p in root.rglob("*.tex") if ".git" not in p.parts)
if not files:
    sys.exit("FAIL: No TeX files found")

def escaped(s: str, idx: int) -> bool:
    count = 0
    while idx - count - 1 >= 0 and s[idx - count - 1] == "\\":
        count += 1
    return bool(count % 2)

def strip_comment(line: str) -> str:
    for i, c in enumerate(line):
        if c == "%" and not escaped(line, i):
            return line[:i]
    return line

problems = []
for p in files:
    relative = p.relative_to(root).as_posix()
    source = p.read_text(encoding="utf-8")
    cleaned = "\n".join(strip_comment(line) for line in source.splitlines())
    depth = 0
    negative = False
    dollars = 0
    for i, c in enumerate(cleaned):
        if escaped(cleaned, i):
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth < 0:
                negative = True
        elif c == "$":
            dollars += 1
    if depth or negative:
        problems.append(f"{relative}: unbalanced braces (balance={depth}, premature_close={negative})")
    if dollars % 2:
        problems.append(f"{relative}: odd number of unescaped dollar delimiters")
    # Match delimiters in order, not merely by frequency; ignore "\\" line breaks.
    math_stack = []
    for token in re.finditer(r"(\\+)([\[\]()])", cleaned):
        if len(token.group(1)) % 2 == 0:
            continue
        symbol = token.group(2)
        line_no = cleaned.count("\n", 0, token.start()) + 1
        if symbol in ("[", "("):
            math_stack.append((symbol, line_no))
        else:
            expected = "[" if symbol == "]" else "("
            if not math_stack or math_stack[-1][0] != expected:
                problems.append(f"{relative}:{line_no}: unexpected closing math delimiter \\{symbol}")
            else:
                math_stack.pop()
    for symbol, line_no in math_stack:
        problems.append(f"{relative}:{line_no}: unclosed math delimiter \\{symbol}")

    # A sorted multiset cannot detect crossed or incorrectly nested environments.
    env_stack = []
    for token in re.finditer(r"\\(begin|end)\{([^}]+)\}", cleaned):
        command, env = token.group(1), token.group(2)
        line_no = cleaned.count("\n", 0, token.start()) + 1
        if command == "begin":
            env_stack.append((env, line_no))
        elif not env_stack or env_stack[-1][0] != env:
            problems.append(f"{relative}:{line_no}: unexpected \\end{{{env}}}")
        else:
            env_stack.pop()
    for env, line_no in env_stack:
        problems.append(f"{relative}:{line_no}: unclosed \\begin{{{env}}}")
    for include in re.findall(r"\\input\{([^}]+)\}", cleaned):
        name = include if include.endswith(".tex") else include + ".tex"
        if not (root / name).is_file():
            problems.append(f"{relative}: missing input file: {name}")


# A simplified source tree should contain no unreferenced reader-facing fragments.
main_source = (root / "main.tex").read_text(encoding="utf-8")
# Book navigation and chapter structure are content contracts, not just styling.
book_inputs = [
    r"\input{frontmatter/preface.tex}",
    r"\tableofcontents",
    r"\mainmatter",
    r"\input{chapters/01-hilbert-complete.tex}",
    r"\backmatter",
    r"\input{solutions/01-hilbert-complete.tex}",
    r"\input{appendices/author-answers-ch1.tex}",
    r"\input{appendices/source-bibliography.tex}",
    r"\input{appendices/original-publication-data.tex}",
]
actual_positions = [main_source.find(x) for x in book_inputs]
if any(pos < 0 for pos in actual_positions) or actual_positions != sorted(actual_positions):
    problems.append("main.tex: invalid Chinese reader-first book order")
for chapter in range(1, 5):
    path = root / f"appendices/author-answers-ch{chapter}.tex"
    cn = ("一", "二", "三", "四")[chapter - 1]
    section = rf"\section*{{第{cn}章}}"
    toc_entry = rf"\addcontentsline{{toc}}{{section}}{{第{cn}章}}"
    if section not in path.read_text(encoding="utf-8"):
        problems.append(f"missing original-answer chapter heading: {path.name}")
    if toc_entry not in path.read_text(encoding="utf-8"):
        problems.append(f"missing original-answer TOC entry: {path.name}")

inputs = re.findall(r"\\input\{([^}]+)\}", main_source)
input_paths = [name if name.endswith(".tex") else name + ".tex" for name in inputs]
if len(input_paths) != len(set(input_paths)):
    duplicates = sorted({name for name in input_paths if input_paths.count(name) > 1})
    problems.append(f"main.tex: duplicate input paths: {duplicates}")
content_dirs = ("chapters", "solutions", "appendices", "frontmatter")
for folder in content_dirs:
    for tex in sorted((root / folder).glob("*.tex")):
        relative = tex.relative_to(root).as_posix()
        if relative not in input_paths:
            problems.append(f"main.tex: orphan manuscript content: {relative}")

if problems:
    for problem in problems:
        print("FAIL:", problem)
    sys.exit(f"{len(problems)} TeX structural problems")
print(f"PASS: {len(files)} TeX files scanned for basic structure and input links")
