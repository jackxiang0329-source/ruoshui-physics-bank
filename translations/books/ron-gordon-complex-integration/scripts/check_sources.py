#!/usr/bin/env python3
"""Source coverage / TeX structural smoke check for Ron Gordon's translated book."""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAIN = ROOT / "main.tex"


def uncomment(source: str) -> str:
    return "\n".join(re.split(r"(?<!\\)%", ln, 1)[0]
                     for ln in source.splitlines())


def inputs(source: str) -> list[str]:
    return re.findall(r"\\input\{([^}]+)\}", source)


def check_one(path: pathlib.Path) -> list[str]:
    source = uncomment(path.read_text(encoding="utf-8"))
    bad: list[str] = []

    depth = 0
    for c in source:
        if c == "{":
            depth += 1
        if c == "}":
            depth -= 1
        if depth < 0:
            bad.append(f"{path.relative_to(ROOT)}: stray closing brace")
            break
    if depth != 0:
        bad.append(f"{path.relative_to(ROOT)}: unbalanced braces ({depth})")

    stack: list[str] = []
    for action, name in re.findall(r"\\(begin|end)\{([^}]+)\}", source):
        if action == "begin":
            stack.append(name)
        elif not stack or stack.pop() != name:
            bad.append(f"{path.relative_to(ROOT)}: environment mismatch ({name})")
            break
    if stack:
        bad.append(f"{path.relative_to(ROOT)}: unclosed environments {stack}")
    if len(re.findall(r"(?<!\\)\$", source)) % 2:
        bad.append(f"{path.relative_to(ROOT)}: unpaired inline math dollar")
    return bad


def main() -> int:
    errors: list[str] = []
    if not MAIN.is_file():
        print("ERROR: main.tex does not exist", file=sys.stderr)
        return 1

    visited: set[pathlib.Path] = set()
    pending = [MAIN]
    while pending:
        path = pending.pop()
        if path in visited:
            continue
        if not path.is_file():
            errors.append(f"missing referenced file: {path}")
            continue
        if not path.resolve().is_relative_to(ROOT):
            errors.append(f"input escapes project directory: {path}")
            continue
        visited.add(path)
        source = uncomment(path.read_text(encoding="utf-8"))
        references = inputs(source)
        if len(references) != len(set(references)):
            errors.append(f"duplicate input within {path}: {references}")
        for ref in references:
            input_path = ROOT / (ref if ref.endswith(".tex") else ref + ".tex")
            pending.append(input_path)
        errors.extend(check_one(path))


    # 第二轮全书审校：此前遗漏了原著献词与致谢两节。
    # 只统计公式的静态检查无法发现整页前置材料未录入的问题。
    preliminary_files = (
        "frontmatter/dedication.tex",
        "frontmatter/preface.tex",
        "frontmatter/acknowledgements.tex",
        "frontmatter/prologue.tex",
    )
    main_source = uncomment(MAIN.read_text(encoding="utf-8"))
    prelim_positions = []
    for relative in preliminary_files:
        if ROOT / relative not in visited:
            errors.append(f"missing original front matter from master: {relative}")
        prelim_positions.append(main_source.find(f"\\input{{{relative}}}"))
    if all(pos >= 0 for pos in prelim_positions) and prelim_positions != sorted(prelim_positions):
        errors.append("front matter input order differs from original book")

    chapters = sorted(x for x in visited if x.relative_to(ROOT).parts[0] == "chapters")
    chapter_tags: list[int] = []
    for path in chapters:
        src = uncomment(path.read_text(encoding="utf-8"))
        chapter_tags.extend(int(x) for x in re.findall(r"\\tag\{1\.(\d+)\}", src))
    expected = list(range(1, 103))
    if sorted(chapter_tags) != expected:
        missing = sorted(set(expected) - set(chapter_tags))
        duplicates = sorted({x for x in chapter_tags if chapter_tags.count(x) > 1})
        excess = sorted(set(chapter_tags) - set(expected))
        errors.append(f"chapter 1 formula tags: missing={missing}, "
                      f"duplicates={duplicates}, unexpected={excess}")

    chapter_two_tags: list[int] = []
    for path in chapters:
        src = uncomment(path.read_text(encoding="utf-8"))
        chapter_two_tags.extend(int(x) for x in re.findall(r"\\tag\{2\.(\d+)\}", src))
    expected_two = list(range(1, 83))
    if sorted(chapter_two_tags) != expected_two:
        missing_two = sorted(set(expected_two) - set(chapter_two_tags))
        duplicates_two = sorted({x for x in chapter_two_tags
                                 if chapter_two_tags.count(x) > 1})
        excess_two = sorted(set(chapter_two_tags) - set(expected_two))
        errors.append(f"chapter 2 formula tags: missing={missing_two}, "
                      f"duplicates={duplicates_two}, unexpected={excess_two}")


    # Second audit cycle: finite contour segments must join exactly at
    # the intersection of Re z = ±epsilon_A with |z|=R.
    for relative, min_count in (
        ("chapters/ch02-02-branch-points.tex", 4),
        ("chapters/ch02-03-mixed-a-gt-b.tex", 2),
        ("chapters/ch02-04-mixed-a-lt-b.tex", 2),
        ("chapters/ch02-05-mixed-coincident.tex", 2),
    ):
        path = ROOT / relative
        if path not in visited:
            errors.append(f"second-cycle missing Chapter 2 source: {relative}")
            continue
        source = uncomment(path.read_text(encoding="utf-8"))
        if source.count(r"\sqrt{R^2-\varepsilon_A^2}") < min_count:
            errors.append(f"Chapter 2 outer-circle intersection regression: {relative}")
    for relative in ("figures/pole-contour.tex", "figures/branch-contour.tex",
                     "figures/mixed-contour.tex"):
        path = ROOT / relative
        if path in visited and re.search(
                r"\\caption\{图\s*2\.[123]\s*[：:]", path.read_text(encoding="utf-8")):
            errors.append(f"duplicate manually numbered Chapter 2 caption: {relative}")

    chapter_three_tags: list[int] = []
    for path in chapters:
        src = uncomment(path.read_text(encoding="utf-8"))
        chapter_three_tags.extend(
            int(x) for x in re.findall(r"\\tag\{3\.(\d+)\}", src)
        )
    expected_three = list(range(1, 225))
    if sorted(chapter_three_tags) != expected_three:
        missing_three = sorted(set(expected_three) - set(chapter_three_tags))
        duplicates_three = sorted({x for x in chapter_three_tags
                                   if chapter_three_tags.count(x) > 1})
        excess_three = sorted(set(chapter_three_tags) - set(expected_three))
        errors.append(f"chapter 3 batch-3 tags: missing={missing_three}, "
                      f"duplicates={duplicates_three}, unexpected={excess_three}")

    for image_file in ("figures/ch03-keyhole.tex",
                       "figures/ch03-unit-positive.tex",
                       "figures/ch03-unit-negative.tex",
                       "figures/ch03-wedge.tex",
                       "figures/ch03-dogbone-compact.tex",
                       "figures/ch03-dogbone-full.tex"):
        if ROOT / image_file not in visited:
            errors.append(f"missing included Chapter 3 contour: {image_file}")



    # Second-cycle Chapter 3 typography regression: the document class
    # already prints "图 3.x" before \caption, so do not repeat it by hand.
    for relative in ("figures/ch03-keyhole.tex",
                     "figures/ch03-unit-positive.tex",
                     "figures/ch03-unit-negative.tex"):
        path = ROOT / relative
        if path not in visited:
            errors.append(f"missing original Chapter 3 diagram: {relative}")
        elif re.search(r"\\caption\{图\s*3\.[123](?:\s|\\quad|[：:])",
                       path.read_text(encoding="utf-8")):
            errors.append(f"duplicate manual Chapter 3 figure number: {relative}")

    chapter_four_tags: list[int] = []
    for path in chapters:
        src = uncomment(path.read_text(encoding="utf-8"))
        chapter_four_tags.extend(int(x) for x in re.findall(r"\\tag\{4\.(\d+)\}", src))
    expected_four = list(range(1, 145))
    if sorted(chapter_four_tags) != expected_four:
        missing_four = sorted(set(expected_four) - set(chapter_four_tags))
        duplicates_four = sorted({x for x in chapter_four_tags
                                  if chapter_four_tags.count(x) > 1})
        excess_four = sorted(set(chapter_four_tags) - set(expected_four))
        errors.append(f"chapter 4 formula tags: missing={missing_four}, "
                      f"duplicates={duplicates_four}, unexpected={excess_four}")



    # Second QC cycle, batches 4 and 5: captions are numbered automatically
    # by ctexbook. Literal "图 3.x" or "图 4.x" inside caption duplicates it.
    for rel in (
        "figures/ch03-wedge.tex",
        "figures/ch03-dogbone-compact.tex",
        "figures/ch03-dogbone-full.tex",
        "figures/ch04-two-cuts.tex",
        "figures/ch04-edge-dimple.tex",
        "figures/ch04-vertex-dimple.tex",
        "figures/ch04-hilbert-contour.tex",
        "figures/ch04-gaussian-wedge.tex",
    ):
        fp = ROOT / rel
        if fp not in visited:
            errors.append(f"missing QC4/5 figure: {rel}")
        elif re.search(r"\\caption\{图\s*[34]\.\d+", fp.read_text(encoding="utf-8")):
            errors.append(f"repeated manual figure number in caption: {rel}")
    problems_three = ROOT / "chapters/ch03-problems.tex"
    if problems_three in visited:
        text3 = problems_three.read_text(encoding="utf-8")
        if "普通反常积分" not in text3 or "向 $+\\infty$ 发散" not in text3:
            errors.append("Chapter3 exercise 3.9(b) divergence warning missing")


    # Second-cycle batch 6: prevent ctexbook Figure 5.x auto-numbering
    # from being repeated by the handwritten "图 5.x" prefix.
    for relative in (
        "figures/ch05-fourier-upper.tex", "figures/ch05-fourier-lower.tex",
        "figures/ch05-fresnel-wedge.tex", "figures/ch05-pulses.tex",
        "figures/ch05-convolution.tex", "figures/ch05-poisson-strip.tex",
    ):
        diagram = ROOT / relative
        if diagram not in visited:
            errors.append(f"second-cycle batch6 missing diagram: {relative}")
        elif re.search(r"\\caption\{\s*图\s*5\.[1-6](?:\s|\\quad|[：:])",
                       diagram.read_text(encoding="utf-8")):
            errors.append(f"second-cycle batch6 double caption number: {relative}")

    chapter_five_tags: list[int] = []
    for path in chapters:
        src = uncomment(path.read_text(encoding="utf-8"))
        chapter_five_tags.extend(int(x) for x in re.findall(r"\\tag\{5\.(\d+)\}", src))
    expected_five_complete = list(range(1, 269))
    if sorted(chapter_five_tags) != expected_five_complete:
        missing_five = sorted(set(expected_five_complete) - set(chapter_five_tags))
        duplicates_five = sorted({x for x in chapter_five_tags
                                  if chapter_five_tags.count(x) > 1})
        excess_five = sorted(set(chapter_five_tags) - set(expected_five_complete))
        errors.append(f"chapter 5 complete tags: missing={missing_five}, "
                      f"duplicates={duplicates_five}, unexpected={excess_five}")

    for image_file in ("figures/ch05-fourier-upper.tex",
                       "figures/ch05-fourier-lower.tex",
                       "figures/ch05-fresnel-wedge.tex",
                       "figures/ch05-pulses.tex",
                       "figures/ch05-convolution.tex",
                       "figures/ch05-poisson-strip.tex"):
        if ROOT / image_file not in visited:
            errors.append(f"missing included Chapter 5 contour: {image_file}")



    chapter_six_tags: list[int] = []
    for path in chapters:
        src = uncomment(path.read_text(encoding="utf-8"))
        chapter_six_tags.extend(int(n) for n in re.findall(r"\\tag\{6\.(\d+)\}", src))
    expected_six = list(range(1, 130))
    if sorted(chapter_six_tags) != expected_six:
        missing_six = sorted(set(expected_six) - set(chapter_six_tags))
        dup_six = sorted({n for n in chapter_six_tags
                          if chapter_six_tags.count(n) > 1})
        excess_six = sorted(set(chapter_six_tags) - set(expected_six))
        errors.append(f"chapter 6 equation tags: missing={missing_six}, "
                      f"duplicates={dup_six}, unexpected={excess_six}")

    for image_file in ("figures/ch06-loglog-basic.tex",
                       "figures/ch06-loglog-next.tex",
                       "figures/ch06-stieltjes-error.tex",
                       "figures/ch06-bessel-error.tex",
                       "figures/ch06-bessel-peak.tex",
                       "figures/ch06-tangent-error.tex",
                       "figures/ch06-erf-error.tex",
                       "figures/ch06-stieltjes-h.tex",
                       "figures/ch06-dogbone.tex"):
        if ROOT / image_file not in visited:
            errors.append(f"missing Chapter 6 vector figure: {image_file}")

    # QC8: prevent duplicate printed figure numbers in Chapter 6.
    for image_file in ("ch06-loglog-basic", "ch06-loglog-next",
                       "ch06-stieltjes-error", "ch06-bessel-error",
                       "ch06-bessel-peak", "ch06-tangent-error",
                       "ch06-erf-error", "ch06-stieltjes-h", "ch06-dogbone"):
        fig = ROOT / "figures" / (image_file + ".tex")
        if fig.is_file():
            fig_text = uncomment(fig.read_text(encoding="utf-8"))
            if re.search(r"\\caption\{图\s*6\.\d+", fig_text):
                errors.append(f"duplicated figure number in {fig}")
            if re.search(r"\$[^$]*[α-ωΑ-Ω][^$]*\$", fig_text):
                errors.append(f"raw Greek glyph inside math mode in {fig}")


    # Second-cycle QC7: all five Chapter 5 back-half figure captions
    # must leave numbering to the ctexbook figure counter.
    for relative in ("figures/ch05-bromwich-no-branch.tex",
                     "figures/ch05-bromwich-branch.tex",
                     "figures/ch05-heat-curves.tex",
                     "figures/ch05-two-branch.tex",
                     "figures/ch05-mellin-cuts.tex"):
        fp = ROOT / relative
        if fp not in visited:
            errors.append(f"QC7 missing Figure 5.7-5.11: {relative}")
        elif re.search(r"\\caption\{\s*图\s*5\.(?:[7-9]|1[01])(?:\s|[：:])",
                       fp.read_text(encoding="utf-8")):
            errors.append(f"QC7 duplicated figure caption number: {relative}")

    # With arg(z) in [0,2pi), both lips of the NEGATIVE cut have arg(z)=pi.
    # Only log(1+z) jumps by +i*pi/-i*pi. This must not regress to the
    # mathematically inconsistent original signs of (5.245)/(5.251).
    mellin_source = ROOT / "chapters/ch05-11-mellin-log-powers.tex"
    if mellin_source not in visited:
        errors.append("QC7 Mellin contour chapter missing")
    else:
        ms = uncomment(mellin_source.read_text(encoding="utf-8"))
        if ms.count(r"=e^{i\pi s}") < 4 or "=e^{-i\\pi(s+1)}" in ms or "=e^{i\\pi(s+1)}" in ms:
            errors.append("QC7 (5.245)/(5.251) inconsistent negative-cut phase")
        if r"-2\pi i\,e^{i\pi s}\int_1^\infty" not in ms:
            errors.append("QC7 (5.247) contour-jump sign regression")
        if r"&=-4\pi i\,e^{i\pi s}\int_1^\infty" not in ms:
            errors.append("QC7 (5.253) squared-log jump sign regression")
    if not (ROOT / "scripts/qc_second_cycle_round7_math.py").is_file():
        errors.append("QC7 independent Mellin branch regression script missing")


    # Publication-stage, after second-cycle 8/8: avoid regressing the
    # exact constant for the log Gamma Euler-Maclaurin remainder (6.112).
    gamma_section = ROOT / "chapters/ch06-05-euler-maclaurin-a.tex"
    if gamma_section not in visited:
        errors.append("prepress missing Chapter 6 Euler--Maclaurin section")
    elif (r"R_1^{\mathrm{EM}}(n)" not in gamma_section.read_text(encoding="utf-8")
          or r"-\frac12\log(2\pi)" not in gamma_section.read_text(encoding="utf-8")):
        errors.append("prepress (6.112) Raabe lower-endpoint constant not defined")
    # Figures 6.5 and 6.6 require real numerical abscissae, not
    # arbitrary 0..5 display coordinates with no angular/log tick labels.
    angular_figure = ROOT / "figures/ch06-bessel-peak.tex"
    if angular_figure not in visited:
        errors.append("prepress Figure 6.5 source missing")
    else:
        angle_source = angular_figure.read_text(encoding="utf-8")
        if (r"2.500/0" not in angle_source or r"0.162/-3" not in angle_source
                or r"densely dotted" not in angle_source):
            errors.append("prepress Figure 6.5 theta-axis calibration missing")
    tangent_figure = ROOT / "figures/ch06-tangent-error.tex"
    if tangent_figure not in visited:
        errors.append("prepress Figure 6.6 source missing")
    else:
        tangent_source = tangent_figure.read_text(encoding="utf-8")
        if (r"\log_{10}n" not in tangent_source or
                r"\log_{10}|\Delta_n|" not in tangent_source or
                "5/(2n^5)" not in tangent_source):
            errors.append("prepress Figure 6.6 logarithmic calibration missing")
    if not (ROOT / "scripts/qc_prepress_ch06_gamma_figures.py").is_file():
        errors.append("prepress Chapter 6 gamma/figure numeric regression absent")


    # Six-fix phase 1 (after the two eight-batch audits): figures 6.1–6.3
    # must have calibrated logarithmic ticks, TWO distinct data traces,
    # and a checked numerical regeneration script.
    for rel, num, npts in (
        ("figures/ch06-loglog-basic.tex", "6.1", 19),
        ("figures/ch06-loglog-next.tex", "6.2", 19),
        ("figures/ch06-stieltjes-error.tex", "6.3", 16),
    ):
        fig = ROOT / rel
        if fig not in visited:
            errors.append(f"six-fix phase1 missing Figure {num}: {rel}")
            continue
        src = fig.read_text(encoding="utf-8")
        if r"\log_{10}x" not in src or "node[left,scale" not in src:
            errors.append(f"six-fix phase1 Figure {num} uncalibrated axes")
        traces = re.findall(
            r"\\draw\[(?:blue|red)[^]]*\]\s*plot\[smooth\]\s*coordinates\s*\{([^}]*)\}",
            src, re.S)
        if len(traces) != 2 or any(len(re.findall(r"\([^()]+\)", t)) != npts
                                    for t in traces):
            errors.append(f"six-fix phase1 Figure {num} plot data count mismatch")
    if not (ROOT / "scripts/qc_six_fixes_round1_figures.py").is_file():
        errors.append("six-fix phase1 numeric figure audit script missing")


    # Six-fix phase2: drawings must represent physical erfc temperature,
    # true normalized erf-integral residual, and negative semilog approximation.
    for relative, ncurves, npts, required in (
        ("figures/ch05-heat-curves.tex", 7, 20,
         (r"\log_{10}t", "2.9000", "0/0", "5.4500")),
        ("figures/ch06-erf-error.tex", 2, 14,
         (r"\log_{10}|R(M)|", r"9\sqrt3", "2.7768")),
        ("figures/ch06-stieltjes-h.tex", 2, 25,
         (r"\log_{10}x", "-.6/.35", "0.3956")),
    ):
        fp = ROOT / relative
        if fp not in visited:
            errors.append(f"six-fix phase2 missing original figure: {relative}")
            continue
        drawing = fp.read_text(encoding="utf-8")
        traces = re.findall(
            r"\\draw\[[^\]]+\]\s*plot(?:\[smooth\])?\s*coordinates\s*\{(.*?)\};",
            drawing, re.S)
        if len(traces) != ncurves or any(
            len(re.findall(r"\(-?\d+(?:\.\d+)?,-?\d+(?:\.\d+)?\)", tr)) != npts
            for tr in traces
        ):
            errors.append(f"six-fix phase2 figure curve count mismatch: {relative}")
        if any(token not in drawing for token in required):
            errors.append(f"six-fix phase2 figure axis/value labels missing: {relative}")
    if not (ROOT / "scripts/qc_six_fixes_round2_figures.py").is_file():
        errors.append("six-fix phase2 direct 65-digit coordinate regression script missing")


    # Six-fix batch3: mathematical repairs must remain in the formulas,
    # not revert to a note while keeping an invalid equality.
    integral_section = ROOT / "chapters/ch01-02-integrals.tex"
    if integral_section not in visited:
        errors.append("six-fix batch3 missing Chapter 1 integral section")
    else:
        t = integral_section.read_text(encoding="utf-8")
        if (r"\lim_{r\uparrow1}\frac{\arctan r}{r}" not in t
            or r"\sum_{m=0}^{\infty}(-1)^m r^{2m}x^{2m}" not in t):
            errors.append("six-fix batch3 (1.56) rigorous Abel endpoint removed")
    chirp_section = ROOT / "chapters/ch03-03-chirped.tex"
    if chirp_section not in visited:
        errors.append("six-fix batch3 missing (3.154) section")
    else:
        t = chirp_section.read_text(encoding="utf-8")
        if (r"\sum_{\substack{\operatorname{Im}z_j>0" not in t
            or r"\emph{在普通意义下发散}" not in t):
            errors.append("six-fix batch3 (3.154) finite residue repair removed")
    ch3_questions = ROOT / "chapters/ch03-problems.tex"
    if ch3_questions not in visited:
        errors.append("six-fix batch3 missing Chapter 3 questions")
    else:
        t = ch3_questions.read_text(encoding="utf-8")
        for required in (
            r"\operatorname{Li}_2(-\rho)", r"p>|q|",
            r"n>m+1>0", r"\csc\theta\cot\theta",
            r"\log(1+a^{-1})", r"\pi\log2",
            r"\log^4x/(x-1)^2\to0",
        ):
            if required not in t:
                errors.append(f"six-fix batch3 missing repaired exercise math: {required}")
    if not (ROOT / "scripts/qc_six_fixes_round3_math.py").is_file():
        errors.append("six-fix batch3 independent math regression missing")


    # Six-fix batch 4: textbook must contain the CORRECT regularized
    # distribution formulas, including actual impulses and function classes.
    def batch4_require(relative: str, required: tuple[str, ...]) -> None:
        source = ROOT / relative
        if source not in visited:
            errors.append(f"six-fix batch4 unlinked source: {relative}")
            return
        body = source.read_text(encoding="utf-8")
        for signature in required:
            if signature not in body:
                errors.append(f"six-fix batch4 repaired formula missing "
                              f"{relative}: {signature}")

    batch4_require("chapters/ch04-03-hilbert-b.tex", (
        r"\tag{4.140}", r"\tag{4.141}", r"\tag{4.142}",
        r"-Q_\varepsilon*Q_\varepsilon=P_{2\varepsilon}",
        r"\lim_{\varepsilon\downarrow0}",
        r"\varphi\in\mathcal S(\mathbb R)",
    ))
    batch4_require("chapters/ch05-09-bessel-two-branches.tex", (
        r"\tag{5.226}", r"\tag{5.227}",
        r"e^{-1/2}\delta(t-1)", r"\Theta(t-1)",
    ))
    batch4_require("chapters/ch05-01-convolution-b.tex", (
        r"\tag{5.54}", r"\tag{5.63}",
        r"\int_{|\omega|>\varepsilon}",
        r"+O(\varepsilon)",
    ))
    batch4_require("chapters/ch05-problems.tex", (
        r"\frac{\pi}{\sqrt3}\operatorname{sgn}(k)",
        r"\operatorname{erfc}(|a|+|b|)",
        r"\frac{\sqrt\pi}{|a|}", r"\mathcal S(\mathbb R)",
        r"x^{-6/5}", r"\tag{5.268}",
    ))
    batch4_require("chapters/ch04-problems.tex", (
        r"本章习题 4.1", r"原书题号误印为 1.1",
    ))
    if not (ROOT / "scripts/qc_six_fixes_round4_math.py").is_file():
        errors.append("six-fix batch4 independent mathematics regression missing")


    # Six-fix round5: exact EM endpoint, alternating-sign and prepress copy.
    em = ROOT / "chapters/ch06-05-euler-maclaurin-a.tex"
    if em not in visited:
        errors.append("six-fix round5 Chapter6 EM source missing")
    else:
        source = em.read_text(encoding="utf-8")
        if (r"+\frac1{2(1+a^2)}+R_1(a)." not in source
                or r"R_1(a)=O(a^{-4})" not in source):
            errors.append("six-fix round5 (6.103)/(6.104) exact endpoint correction missing")
        if r"R_1^{\mathrm{EM}}(n)" not in source:
            errors.append("six-fix round5 (6.112) Raabe constant definition missing")
    alt = ROOT / "chapters/ch06-06-euler-maclaurin-b.tex"
    if alt not in visited:
        errors.append("six-fix round5 alternating sum source missing")
    else:
        source = alt.read_text(encoding="utf-8")
        if (r"S=\sum_{k=1}^{\infty}(-1)^{k+1}" not in source
                or r"=\frac13\log^32-\gamma\log^22-2\gamma_1\log2" not in source):
            errors.append("six-fix round5 (6.129) original S sign regression")
    for name in (
        "ch06-01-asymptotic-a.tex", "ch06-01-asymptotic-b.tex",
        "ch06-02-htransform-intro.tex", "ch06-04-classic-integral.tex",
        "ch06-05-euler-maclaurin-a.tex", "ch06-06-euler-maclaurin-b.tex"
    ):
        path = ROOT / "chapters" / name
        if path in visited and re.search(
            r"第八轮|出版终验补充|内部质检手段|此前关于系数尚待核实", path.read_text(encoding="utf-8")
        ):
            errors.append(f"six-fix round5 draft language still in Chapter6: {name}")
    if not (ROOT / "scripts/qc_six_fixes_round5_math.py").is_file():
        errors.append("six-fix round5 mathematical regression missing")

    # QC6 publication regression: repair source formulas themselves,
    # never accept a warning note while leaving an invalid printed equality.
    def qc6_tagged_equation(filename: str, tag: str, required: str) -> None:
        path = ROOT / "chapters" / filename
        if path not in visited:
            errors.append(f"QC6 tagged formula source missing: {filename}")
            return
        content = path.read_text(encoding="utf-8")
        signature = r"\tag{" + tag + "}"
        if content.count(signature) != 1:
            errors.append(f"QC6 missing or duplicated numbered formula ({tag})")
            return
        pos = content.index(signature)
        equation = content.rfind(r"\begin{equation}", 0, pos)
        aligned = content.rfind(r"\begin{align}", 0, pos)
        start = max(equation, aligned)
        if start < 0 or required not in content[start:pos]:
            errors.append(f"QC6 formula ({tag}) missing corrected maths: {required}")

    qc6_tagged_equation(
        "ch01-01.tex", "1.6", r"&\ge 1+\frac12+")
    qc6_tagged_equation(
        "ch01-01.tex", "1.7", r"\qquad n\ge3")
    for numbered in ("1.41", "1.42"):
        qc6_tagged_equation(
            "ch01-01-cont.tex", numbered, r"\qquad r\in(-1,1)")
    qc6_tagged_equation(
        "ch01-01-cont.tex", "1.40", r"\qquad |r|<1")
    qc6_tagged_equation(
        "ch01-01-cont.tex", "1.47", r"\qquad a_k>-1")
    qc6_tagged_equation(
        "ch03-02-circle-c.tex", "3.109",
        r"\operatorname{Re}\operatorname{Li}_2(w\pm i0)")
    for script in ("qc_six_fixes_round6_harmonic.py",
                   "qc_six_fixes_round6_domains.py"):
        if not (ROOT / "scripts" / script).is_file():
            errors.append(f"QC6 exact-domain regression script missing: {script}")


    # QC6 (5.125): actual certified Poisson remainder, not merely a caveat.
    erf_path = ROOT / "chapters/ch05-05-complex-erf-laplace-intro.tex"
    if erf_path not in visited:
        errors.append("QC6 missing complex-erf source for rigorous error bound")
    else:
        erf_src = erf_path.read_text(encoding="utf-8")
        for required in (
            r"E_{1/2}", r"\frac{2e^{-4\pi^2}}{1-e^{-12\pi^2}}",
            r"\int_0^{|y|}e^{u^2}", r"T_N(x,y)",
            r"(2N+3)/4", r"3.9577450810861",
        ):
            if required not in erf_src:
                errors.append(f"QC6 (5.125) certified bound missing: {required}")
    if not (ROOT / "scripts/qc_six_fixes_round6_erf_bound.py").is_file():
        errors.append("QC6 (5.125) independent error bound regression missing")

    # QC6 Exercise 3.1(a,b): exact log-contour recurrence,
    # rational polynomial coefficients P3/P4/P5, independent Bernoulli check.
    problem_31 = ROOT / "chapters/ch03-problems.tex"
    if problem_31 not in visited:
        errors.append("QC6 Exercise 3.1(a,b) source not included")
    else:
        text_31 = problem_31.read_text(encoding="utf-8")
        for expected in (
            "习题 3.1(a)、(b) 递推及通用多项式完整证明",
            r"Q_m(\ell)",
            r"\mathcal P_3(\ell)",
            r"\mathcal P_4(\ell)",
            r"\mathcal P_5(\ell)",
            r"\frac{20\pi^2}{3}",
            r"\frac{8\pi^4}{3}",
        ):
            if expected not in text_31:
                errors.append(f"QC6 Exercise 3.1(a,b) algebra missing: {expected}")
    if not (ROOT / "scripts/qc_six_fixes_round6_ex31ab_polynomials.py").is_file():
        errors.append("QC6 symbolic P3/P4/P5 recurrence missing")

    # QC6 Exercise 3.7: exact all-order log-moment derivative recurrence,
    # explicit second/third moments and endpoint-dominating functions.
    problem_37 = ROOT / "chapters/ch03-problems.tex"
    if problem_37 not in visited:
        errors.append("QC6 Exercise 3.7 proof not included in main.tex")
    else:
        text_37 = problem_37.read_text(encoding="utf-8")
        for expected in (
            "习题 3.7 任意非负整数阶对数矩的递推闭式",
            r"R_{k+1}(t)",
            r"R_2(t)",
            r"R_3(t)",
            r"\log^2x",
            r"\log^3x",
            r"-1+\eta\le m\le n-1-\eta",
        ):
            if expected not in text_37:
                errors.append(f"QC6 Exercise 3.7 proof missing: {expected}")
    if not (ROOT / "scripts/qc_six_fixes_round6_ex37.py").is_file():
        errors.append("QC6 Exercise 3.7 polynomial/numerical regression missing")

    # Original-book restart: math and TikZ quality gates (verified sites only).
    first_chapter = ROOT / "chapters/ch01-01.tex"
    if first_chapter not in visited:
        errors.append("Original-QC Chapter 1 source is missing")
    else:
        ch01 = first_chapter.read_text(encoding="utf-8")
        for marker in (
            "原书数列示例校勘",
            r"\operatorname{arccosh}(-a_1)",
            r"a_1<-1,\ n=1",
            r"a_1<-1,\ n\ge2",
            r"a_{n+1}&=(n+1)a_n",
            "若 $a=0$，则它是恒零级数",
        ):
            if marker not in ch01:
                errors.append(f"Original-QC Chapter 1 erratum reverted: {marker}")
    main_source = MAIN.read_text(encoding="utf-8")
    if r"\usetikzlibrary{arrows.meta,calc,decorations.markings}" not in main_source:
        errors.append("Original-QC TikZ contour direction-arrow dependency missing")
    for figure, count in (
        ("pole-contour.tex", 6),
        ("branch-contour.tex", 6),
        ("ch03-keyhole.tex", 4),
        ("ch03-unit-positive.tex", 8),
        ("ch03-unit-negative.tex", 8),
    ):
        fig = ROOT / "figures" / figure
        if fig not in visited:
            errors.append(f"Original-QC figure missing from main.tex: {figure}")
            continue
        text_fig = fig.read_text(encoding="utf-8")
        for i in range(1, count+1):
            if "{$\\gamma_" + str(i) + "$}" not in text_fig:
                errors.append(f"Original-QC segment {i} missing: {figure}")
        if r"\pgfmathsetmacro" not in text_fig or "start angle=" not in text_fig:
            errors.append(f"Original-QC exact TikZ geometry missing: {figure}")
    for regression in (
        "qc_original_figure_endpoints.py",
        "qc_original_ch01_sequences.py",
    ):
        if not (ROOT / "scripts" / regression).is_file():
            errors.append(f"Original-QC mathematical regression script missing: {regression}")

    # QC6 Chapter 2 Exercises 2.2 and 2.3: both six-segment contours
    # need an outer radius that encloses the entire indentation circle.
    for name, label in (
        ("ch02-01-poles.tex", r"\label{tab:gordon-pole-segments}"),
        ("ch02-02-branch-points.tex", r"\label{tab:gordon-branch-segments}"),
    ):
        tab_source = ROOT / "chapters" / name
        if tab_source not in visited or label not in tab_source.read_text(encoding="utf-8"):
            errors.append(f"Original-QC numbered contour table/label missing: {name}")
    for name in ("ch02-01-poles.tex", "ch02-02-branch-points.tex"):
        geometry_tex = ROOT / "chapters" / name
        if geometry_tex not in visited:
            errors.append(f"QC6 missing Chapter 2 contour source: {name}")
        elif r"R>1+\varepsilon_R" not in geometry_tex.read_text(encoding="utf-8"):
            errors.append(f"QC6 Chapter 2 contour radius requirement missing: {name}")
    chapter2_questions = ROOT / "chapters/ch02-problems.tex"
    if chapter2_questions in visited:
        chapter2_text = chapter2_questions.read_text(encoding="utf-8")
        for expected in (
            "习题 2.2 两张围道参数表的逐端点验证",
            "习题 2.3 式(2.11)反正切恒等式的逐步验证",
            "遗漏条件的显式反例",
            r"\arctan\frac{\varepsilon_A^2-1}",
        ):
            if expected not in chapter2_text:
                errors.append(f"QC6 Exercise 2.2/2.3 missing: {expected}")
    if not (ROOT / "scripts/qc_six_fixes_round6_ch02_geometry.py").is_file():
        errors.append("QC6 Chapter 2 six-segment numerical geometry regression missing")

    # QC6 Chapter 2 Exercise 2.1 and 2.4: the true complex branch and
    # pole changes with sign(a), plus the three (a,b) parameter regimes.
    chapter2_problems = ROOT / "chapters/ch02-problems.tex"
    if chapter2_problems not in visited:
        errors.append("QC6 Chapter 2 problems not included in main.tex")
    else:
        chapter2_source = chapter2_problems.read_text(encoding="utf-8")
        for required in (
            "习题 2.1 两种参数符号的上半平面留数证明",
            "习题 2.4 两类积分的全参数严格求值",
            r"R_+(z)",
            r"R_-(z)",
            r"\operatorname{Res}_{z=ib}R_-",
            r"-\frac{\pi}{|a|}",
            r"\log(a+b)-\frac{b}{a+b}",
            r"\log(2b)-\frac12",
            r"\frac2{a^2}",
            "二阶极点",
            "支点",
        ):
            if required not in chapter2_source:
                errors.append(f"QC6 Chapter 2 exercise proof marker missing: {required}")
    if not (ROOT / "scripts/qc_six_fixes_round6_ch02_ex21_ex24.py").is_file():
        errors.append("QC6 Chapter 2 integral/residue independent regression missing")

    # QC6 Exercise 3.12: a fully oriented cotangent contour with a
    # branch-aware square root and a certified convergent example.
    problem_312 = ROOT / "chapters/ch03-problems.tex"
    if problem_312 not in visited:
        errors.append("QC6 Exercise 3.12 source missing from main.tex")
    else:
        text_312 = problem_312.read_text(encoding="utf-8")
        start_312 = text_312.find("习题 3.12 含支点级数的完整围道构造")
        if start_312 < 0:
            errors.append("QC6 Exercise 3.12 complete proof missing")
        else:
            section_312 = text_312[start_312:]
            for expected in (
                r"\delta>0",
                r"[-ia,ia]",
                r"\pi\cot(\pi z)",
                r"\Gamma_{N,T}",
                r"\sqrt{z^2+a^2}",
                r"-\frac1{2\pi i}",
                r"\tanh(\pi t)",
                r"\frac1{2N^2}",
                "非原书内容",
            ):
                if expected not in section_312:
                    errors.append(f"QC6 Exercise 3.12 contour missing: {expected}")
    if not (ROOT / "scripts/qc_six_fixes_round6_ex312.py").is_file():
        errors.append("QC6 Exercise 3.12 residue/branch/tail regression missing")

    # QC6 Exercise 3.9(a): branch-cut jump, the origin's two indentations,
    # and a Stieltjes-sign proof that there are no other poles.
    problem_39 = ROOT / "chapters/ch03-problems.tex"
    if problem_39 not in visited:
        errors.append("QC6 Exercise 3.9(a) source missing from main.tex")
    else:
        text_39 = problem_39.read_text(encoding="utf-8")
        for expected in (
            "习题 3.9(a) 支割线跳跃积分与唯一极点的完整解答",
            r"\operatorname{artanh}(1/z)",
            r"\operatorname{Im}q",
            r"F_+(x)-F_-(x)",
            r"-2\pi i",
            r"\pi i+2\pi i I-2\pi i",
            r"\frac12",
            "Stieltjes",
        ):
            if expected not in text_39:
                errors.append(f"QC6 Exercise 3.9(a) proof marker missing: {expected}")
    if not (ROOT / "scripts/qc_six_fixes_round6_ex39a.py").is_file():
        errors.append("QC6 Exercise 3.9(a) independent branch-contour regression missing")

    # QC6 Exercise 3.6: branch-cut pole indentations and the real
    # boundary-value inversion formula for the dilogarithm.
    problem_36 = ROOT / "chapters/ch03-problems.tex"
    if problem_36 not in visited:
        errors.append("QC6 Exercise 3.6(a,b) source missing from main.tex")
    else:
        text_36 = problem_36.read_text(encoding="utf-8")
        for expected in (
            "习题 3.6(a) 负实轴支割线与双侧极点绕行的完整推导",
            "习题 3.6(b) 二重对数反演关系的分支严格推导",
            r"r_\pm",
            r"I_{\rm cut}",
            r"I_{\rm ind}",
            r"\operatorname{Re}\operatorname{Li}_2(w\pm i0)",
            r"\operatorname{Im}\operatorname{Li}_2(w\pm i0)",
            r"\pm i\pi\log w",
        ):
            if expected not in text_36:
                errors.append(f"QC6 Exercise 3.6 proof marker missing: {expected}")
    if not (ROOT / "scripts/qc_six_fixes_round6_ex36.py").is_file():
        errors.append("QC6 Exercise 3.6 independent contour/dilog regression missing")

    # QC6 Exercise 3.2: explicit pole-avoiding semicircle proof,
    # uniform tanh bound and 65-digit finite-radius verification.
    problem_32 = ROOT / "chapters/ch03-problems.tex"
    if problem_32 not in visited:
        errors.append("QC6 Exercise 3.2 source missing from main.tex")
    else:
        chapter32 = problem_32.read_text(encoding="utf-8")
        for required in (
            "习题 3.2 完整围道估计",
            r"R=2N\ge4",
            r"\coth(\pi/2)",
            r"\cos(\pi/8)",
            r"\lim_{N\to\infty}A_{2N}",
            r"2H_{N-1}+\frac1N",
            "支配收敛定理",
        ):
            if required not in chapter32:
                errors.append(f"QC6 Exercise 3.2 contour proof missing: {required}")
    if not (ROOT / "scripts/qc_six_fixes_round6_ex32_arc.py").is_file():
        errors.append("QC6 Exercise 3.2 independent contour regression missing")

    # QC6 Chapter 3 exercise 3.1(c) Mellin/Fourier regression:
    # guard both exact log moments and the independent (i) verification.
    problems_3_1 = ROOT / "chapters/ch03-problems.tex"
    if problems_3_1 not in visited:
        errors.append("QC6 original exercise 3.1(c) missing from main.tex")
    else:
        source_3_1 = problems_3_1.read_text(encoding="utf-8")
        for expected in (
            "习题 3.1(c) 双重严格解法",
            r"\frac{\pi^3\beta(1-\beta^2)}",
            r"\frac{\pi^5\beta(1-\beta^2)(7-3\beta^2)}",
            "独立检验",
        ):
            if expected not in source_3_1:
                errors.append(f"QC6 Exercise 3.1(c) proof missing: {expected}")
    if not (ROOT / "scripts/qc_six_fixes_round6_ex31c_mellin.py").is_file():
        errors.append("QC6 exercise 3.1(c) numeric regression is missing")

    # QC6 Chapter 3 exercise 3.8 and 3.11 proof regression: these
    # must remain actual solved problems, not just errata annotations.
    chapter_three_problems = ROOT / "chapters/ch03-problems.tex"
    if chapter_three_problems not in visited:
        errors.append("QC6 Chapter 3 exercises missing from main.tex")
    else:
        contents = chapter_three_problems.read_text(encoding="utf-8")
        for required in (
            "习题 3.8 补充完整解答",
            r"\operatorname{Res}_{z=z_n}F(z)",
            r"\phi_{xx}+\phi_{yy}=0",
            "习题 3.11(a) 完整留数解答",
            r"\frac{7\pi^3}{180}",
            r"\frac{17\sqrt2\,\pi^5}{7560}",
            r"\frac{\pi^3}{180\sqrt2}",
            "收敛性证明",
        ):
            if required not in contents:
                errors.append(f"QC6 original exercise solution missing: {required}")
    for regression in (
        "qc_six_fixes_round6_ex38_strip.py",
        "qc_six_fixes_round6_ex311_coth.py",
    ):
        if not (ROOT / "scripts" / regression).is_file():
            errors.append(f"QC6 Chapter 3 independent math regression missing: {regression}")

    chapter_six_a = ROOT / "chapters/ch06-01-asymptotic-a.tex"
    if chapter_six_a.is_file() and r"\frac{e^{-1/(4s)}}{2s}\operatorname{Re}" not in chapter_six_a.read_text(encoding="utf-8"):
        errors.append("QC8 (6.17) Gaussian factor 1/2 regression")

    epilogue = ROOT / "chapters/epilogue.tex"
    if epilogue not in visited:
        errors.append("Epilogue must be included from main.tex")
    elif "4\\pi\\operatorname{arccot}\\sqrt\\varphi" not in epilogue.read_text(encoding="utf-8"):
        errors.append("Epilogue final golden-ratio result missing")

    problems_five = ROOT / "chapters/ch05-problems.tex"
    if problems_five not in visited:
        errors.append("Chapter 5 problem file not included from main.tex")
    elif not all(f"\\textbf{{5.{i}}}" in problems_five.read_text(encoding="utf-8")
                 for i in range(1, 16)):
        errors.append("Chapter 5 problems 5.1 to 5.15 are not all present")

    for image_file in ("figures/ch05-bromwich-no-branch.tex",
                       "figures/ch05-bromwich-branch.tex",
                       "figures/ch05-heat-curves.tex",
                       "figures/ch05-two-branch.tex",
                       "figures/ch05-mellin-cuts.tex"):
        if ROOT / image_file not in visited:
            errors.append(f"missing included Chapter 5 part-7 figure: {image_file}")

    problems_four = ROOT / "chapters/ch04-problems.tex"
    if problems_four not in visited:
        errors.append("Chapter 4 problems file not included from main.tex")
    elif not all(f"\\textbf{{4.{i}}}" in problems_four.read_text(encoding="utf-8")
                 for i in range(1, 10)):
        errors.append("Not all Chapter 4 problem numbers 4.1 to 4.9 appear")

    for image_file in ("figures/ch04-two-cuts.tex",
                       "figures/ch04-edge-dimple.tex",
                       "figures/ch04-vertex-dimple.tex",
                       "figures/ch04-hilbert-contour.tex",
                       "figures/ch04-gaussian-wedge.tex"):
        if ROOT / image_file not in visited:
            errors.append(f"missing included Chapter 4 contour: {image_file}")

    problems_three = ROOT / "chapters/ch03-problems.tex"
    if problems_three not in visited:
        errors.append("Chapter 3 problems file not included from main.tex")
    elif not all(f"\\textbf{{3.{i}}}" in problems_three.read_text(encoding="utf-8")
                 for i in range(1, 13)):
        errors.append("Not all Chapter 3 problem numbers 3.1 to 3.12 appear")

    problems_two = ROOT / "chapters/ch02-problems.tex"
    if problems_two not in visited:
        errors.append("Chapter 2 problems file not included from main.tex")
    elif not all(f"\\textbf{{2.{i}}}" in problems_two.read_text(encoding="utf-8")
                 for i in range(1, 5)):
        errors.append("Not all Chapter 2 problem numbers 2.1 to 2.4 appear")
    for img in ("figures/pole-contour.tex", "figures/branch-contour.tex",
                "figures/mixed-contour.tex"):
        if ROOT / img not in visited:
            errors.append(f"missing included chapter 2 vector drawing: {img}")

    problems = ROOT / "chapters/ch01-problems.tex"
    if problems not in visited:
        errors.append("Chapter 1 problems file not included from main.tex")
    elif not all(f"\\textbf{{1.{i}}}" in problems.read_text(encoding="utf-8")
                 for i in range(1, 5)):
        errors.append("Not all Chapter 1 problem numbers 1.1 to 1.4 appear")

    for img in ("figures/lattice.tex", "figures/goat.tex"):
        if ROOT / img not in visited:
            errors.append(f"missing included vector drawing: {img}")

    # CI audit, 2026-11-03: earlier check_sources verified the PRESENCE of
    # 23 historic math/figure scripts but did not require make check to run
    # any of them. Guard the execution coverage, not just file existence.
    makefile = ROOT / "Makefile"
    if not makefile.is_file():
        errors.append("missing Makefile (cannot verify runnable CI suite)")
    else:
        own_source = pathlib.Path(__file__).read_text(encoding="utf-8")
        referenced_qc = set(re.findall(r"qc_[a-zA-Z0-9_]+\.py", own_source))
        make_source = makefile.read_text(encoding="utf-8")
        executed_qc = set(re.findall(
            r"^\s*python3\s+scripts/(qc_[a-zA-Z0-9_]+\.py)\s*$",
            make_source, flags=re.MULTILINE
        ))
        for test_script in sorted(referenced_qc - executed_qc):
            errors.append(f"historic QC is only present, not executed: {test_script}")
        if not re.search(r"^pdf:\s+check-all\s*$", make_source, re.MULTILINE):
            errors.append("make pdf does not demand check-all source+historic QA")
        if not re.search(r"^check-all:\s+check\s+check-legacy\s*$",
                         make_source, re.MULTILINE):
            errors.append("check-all does not depend on both independent suites")

    # Publication copyediting gate: old revision-history prose belongs in
    # notes/errata.md and not in the pages offered to readers. Keep
    # mathematical corrections themselves in the main text.
    process_language = ("旧译稿", "旧中文稿", "本轮仅", "本批质检",
                        "待核验", "TODO", "FIXME")
    for chapter in chapters:
        body = uncomment(chapter.read_text(encoding="utf-8"))
        for phrase in process_language:
            if phrase in body:
                errors.append(
                    f"publication draft-process phrase in "
                    f"{chapter.relative_to(ROOT)}: {phrase}"
                )

    if errors:
        for error in errors:
            print("ERROR:", error, file=sys.stderr)
        return 1
    print(f"PASS: {len(visited)} TeX sources; Chapter 1: 102 equations, "
          "4 problems, 2 drawings; Chapter 2: 82 equations, 4 problems, "
           "3 drawings; Chapter 3: 224 formulas, 12 problems, 6 drawings; "
          "Chapter 4: 144 formulas, 9 problems, 5 drawings; "
          "Chapter 5: 268 formulas, 15 problems, 11 drawings; Chapter 6: 129 formulas, 9 drawings; Epilogue; balanced environments.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
