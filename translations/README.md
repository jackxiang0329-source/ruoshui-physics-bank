# 三千弱水 · 物理图书翻译与排版仓库

**主要入口** · [双语书目](CATALOG.md) · [图书项目](books/README.md) · [翻译流程](docs/translation-workflow.md) · [全部仓库索引](https://github.com/jackxiang0329-source/ruoshui-math-competition-library/blob/main/delivery-packs/MATH_REPOSITORIES.md)


> 正式整合入口：[统一物理资源库 · 物理译著](https://github.com/jackxiang0329-source/ruoshui-physics-bank/tree/main/translations)。后续研发统一在本仓库 translations/ 下开展。

📚 **[中英双语图书目录](CATALOG.md)** · [机器可读书目](books/catalog.json)

参考[综合学术文库中的数学译著](https://github.com/jackxiang0329-source/ruoshui-academic-library/tree/main/mathematics/translations)的逐书管理方案，全部项目在 books/ 中独立维护。仓库为私人研究与校勘项目。

## 独立图书项目

1. [Giampaolo Cicogna《物理数学方法：习题与问题》](books/cicogna-mathematical-methods/README.md) — 四章350题、350份详解。
2. [Ron Gordon《复积分：积分与求和的巧妙方法集萃》](books/ron-gordon-complex-integration/README.md) — 逐章翻译中。
3. [McCluskey、McMaster《借助复数的积分：复分析初阶》](books/mccluskey-mcmaster-integration-complex/README.md) — 第一章中文初稿已录入。

4. [艾萨克·牛顿《自然哲学的数学原理》](books/newton-principia-zh/README.md) — 赵振江译本重排，第50轮扫描一校续至原 PDF 第445页。

## 仓库布局

- books/<book-id>/main.tex：每本书独立编译入口；章节、解答、图形、源码校验同书保存。
- books/<book-id>/progress.md：翻译进度及下一个校核断点。
- books/<book-id>/quality-check.md：独立质量与PDF验收状态。
- books/catalog.json 和 CATALOG.md：统一中文、英文、作者、学科、进度和可用链接。
- scripts/：跨书的书目一致性、TeX入口及增量构建检查。
- [仓库根工作流](../.github/workflows/)：书目 CI 与按书 XeLaTeX 编译；旧书目、整书构建与历史专项质检配置保留于[迁移审计目录](../docs/migration-audit/workflows/)，原路径及 SHA 见[归档索引](../docs/migration-audit/workflows/nested-workflow-index.md)，不再作为执行入口；专项质检恢复须另行验证。
- docs/：公共维护规范。各书原有详细勘误资料仍在对应书目录。

## 本地构建

切换到所需书籍目录，运行对应 check_*.py，然后运行：

    latexmk -pdfxe -interaction=nonstopmode -halt-on-error -file-line-error main.tex

从仓库根目录进入 `translations/` 后检查索引：

    cd translations

    python3 scripts/update_book_catalog.py --check
    python3 scripts/verify_book_entrypoints.py

手动编译可在 GitHub Actions 的 Build changed physics books 选择 all 或准确的 book ID。只有真正运行成功才有PDF附件。

下次续译先读 [AGENTS.md](AGENTS.md)、[翻译工作流](docs/translation-workflow.md)及目标书 progress.md、quality-check.md。不同书籍不得互相覆盖正文。

版权：原书和翻译权归权利人；未经授权不得公开发行。
