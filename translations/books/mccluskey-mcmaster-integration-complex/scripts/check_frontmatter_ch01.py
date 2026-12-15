#!/usr/bin/env python3
"""Focused static regression for the audited front matter and chapter 1.

Checks only presence/structure of previously source-verified items.
It is not a PDF/original-text comparator or a substitute for XeLaTeX.
"""
from pathlib import Path
import math
import re

ROOT = Path(__file__).resolve().parents[1]
ch = (ROOT / "chapters/ch01-background-a.tex").read_text(encoding="utf-8")
main = (ROOT / "main.tex").read_text(encoding="utf-8")
front = (ROOT / "frontmatter/preface.tex").read_text(encoding="utf-8")


def require(yes, message):
    if not yes:
        raise AssertionError(message)


def contains_all(haystack, markers, subject):
    for token in markers:
        require(token in haystack, f"{subject}: missing {token!r}")


# Coverage of the original 1.1--1.4 and 1.2.1--1.4.9 numbering.
sections = re.findall(r"^\\section\{", ch, flags=re.M)
subsections = re.findall(r"^\\subsection\{", ch, flags=re.M)
require(len(sections) == 4, f"chapter 1 sections: {len(sections)} != 4")
require(len(subsections) == 17, f"chapter 1 subsections: {len(subsections)} != 17")
contains_all(ch, [
    "PDF 第 14--23 页", "原书印刷页 1--10",
    r"\varnothing\subseteq A", r"\N=\{1,2,3,4,\ldots\}",
    r"3080", r"a_{n+2}=a_{n+1}+a_n",
    r"n\ge n_\eps", r"|a_n-L|<\eps",
    r"n_1<n_2<n_3<n_4",
    r"\sum_{k=1}^{n}a_k", r"\sqrt[n]{a_n}",
    r"\sum_{n=1}^{\infty}(-1)^{n+1}a_n",
    r"\sum_{n=0}^{\infty}a_nx^n",
    r"\sum_{n=0}^{\infty}a_n(x-a)^n",
    r"\sin x", r"\cos x", r"e^x",
], "chapter-1")
# Original author's sequence/power-series footnotes retained; now four
# notes including a distinct mathematical bound clarification for §1.3.4.
require(ch.count(r"\footnote{") == 4, "chapter-1 footnote count changed")
require("次数成了“无穷大”。" + r"\footnote{" in ch,
        "original power-series explanatory footnote displaced")
require("译者注：严格地说，每一个实幂级数都有收敛半径" in ch,
        "translator's radius endpoint clarification missing")

# Fresh original-PDF line-by-line reset: printed pp.2--4 have ten interval
# types and the p.2 definition of rationals as quotients of integers.
# Source uses a 3-column booktabs table, not ten ragged itemized equations.
contains_all(ch, [
    "有理数集（可写成两个整数之商，其中分母不为零）",
    r"\begin{tabular}{@{}rll@{}}",
    r"\toprule", r"\midrule", r"\bottomrule",
    "第~1--4~类默认 $a<b$",
    r"\emph{第~9~类 $\R$ 同时是开集和闭集}",
    r"|a_n|\le K",
    "以便随后讨论复数数列时不产生歧义",
], "ch1-pdf-pp15--19 exact corrections")
table_block = ch.split(r"\begin{tabular}{@{}rll@{}}", 1)[1].split(r"\end{tabular}", 1)[0]
interval_rows = re.findall(r"(?m)^\s*(?:[1-9]|10)\s+&\s+\$", table_block)
require(len(interval_rows) == 10, f"interval table has {len(interval_rows)} rows, need 10")
for i in range(1, 11):
    require(re.search(r"(?m)^\s*" + str(i) + r"\s+&", table_block) is not None,
            f"missing numbered interval type {i}")
# The old p.4 statement '-K and K' is valid for reals; modulus form is the
# correct formulation that also covers complex-valued convergent sequences.
require(r"\item 每个收敛数列都是\emph{有界}的：" in ch,
        "boundedness theorem moved or lost")

contains_all(front, ["\\chapter*{题献}", "\\chapter*{前言}",
                     "\\chapter*{致授课教师}", "\\chapter*{致学生读者}",
                     "2019 年 10 月", "第~1、3、5~章"], "front matter")
contains_all(main, [
    r"\input{frontmatter/preface}", r"\input{chapters/ch01-background-a}",
    "Personal Professor in Mathematics", "贝尔法斯特女王大学",
    "2021949554", "978-0-19-284607-5", "978-0-19-284643-3",
    "10.1093/oso/9780192846075.001.0001",
    "Fedor Selivanov/Shutterstock.com", r"\textcopyright",
    r"\mbox{Aisling McCluskey}",
    "A Primer on Complex Analysis}," + "\\\\" + "\n" + r"\mbox{Aisling McCluskey}",
    "CPI Group (UK) Ltd", "CR0 4YY", "注册商标",
    "经授权的复制权管理机构", "任何后续取得者附加相同限制",
    "不对被引第三方网站上的材料承担责任",
    "未经授权不得公开出版、发行或传播",
], "main front matter")

# Independent numerical regression: both sums have ratio/root limit 1,
# yet they differ in convergence; the original ratio/root tests do not
# assert a conclusion when L=1. Finite n cannot establish convergence.
for p in (1, 2):
    n = 100_000
    ratio = (n / (n + 1)) ** p
    root = math.exp(-p * math.log(n) / n)
    require(0.999 < ratio < 1 and 0.999 < root < 1,
            f"ratio/root example p={p} inconsistent")

print("frontmatter/ch01 scoped source-symbol, structure, bibliographic and math regression: PASS")
