# 《物理数学方法：习题与问题》中文翻译与校勘

Giampaolo Cicogna, Exercises and Problems in Mathematical Methods of Physics（Springer，2018）。本工程独立于 Ron Gordon 项目。

## 已收录内容

- 四章 350 道习题与对应 350 份独立详解：chapters/、solutions/。
- 原作者答案 272 个不同题号、参考文献 29 条与相关资料：appendices/。
- TikZ 矢量图 8 幅：figures/；前置材料：frontmatter/。
- 原书188页页级校勘、术语规范与勘误：docs/。

## 排版与编译

本项目继续使用原有 ElegantBook 4.7 / A4 双面 / XeLaTeX，不修改正文公式及原有主稿输入关系。

在本目录运行：

    python3 scripts/check_coverage.py
    python3 scripts/check_editorial.py --strict
    latexmk -pdfxe -interaction=nonstopmode -halt-on-error -file-line-error main.tex
    python3 scripts/check_pdf_preflight.py main.pdf

## 校勘

- [当前翻译进度](progress.md)、[六类质量检查](quality-check.md)、[原状态与详细说明](STATUS.md)。
- [中文术语规范](docs/editorial-guide.md)、[源页核验台账](docs/eight-round-page-qa.md)、[勘误表](docs/errata.md)。

只有实际编译并通过逐页检查才能宣称出版级排版。原著及译文权利归权利人，未经授权不得公开发行。
