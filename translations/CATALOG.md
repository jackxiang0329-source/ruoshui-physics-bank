# 三千弱水 · 物理译著总目录 / Physics Translation Catalog

此目录仅索引私有仓库主分支中真实存在的书稿。源码录入、数学复核、真实PDF编译和出版授权是不同阶段。

最后核对：2026-11-14；共 4 本。

| 中文书名 | 英文原名 | 作者 | 方向 | 当前阶段 |
|---|---|---|---|---|
| [《物理数学方法：习题与问题》](books/cicogna-mathematical-methods/README.md) | *Exercises and Problems in Mathematical Methods of Physics* | Giampaolo Cicogna | 数学物理方法、泛函分析与复分析 | 主分支已录入四章350道习题及350份同号详解，并保存作者答案与参考文献。 |
| [《复积分：积分与求和的巧妙方法集萃》](books/ron-gordon-complex-integration/README.md) | *Complex Integration: A Compendium of Smart and Little-Known Techniques for Evaluating Integrals and Sums* | Ron Gordon | 复分析、积分计算与求和技巧 | 八批全书中文 LaTeX 初译源码已录入，覆盖原 PDF 全255页：前言、序章、第1–6章及后记；尚待数学终审、XeLaTeX编译与出版级排版验收。 |
| [《借助复数的积分：复分析初阶》](books/mccluskey-mcmaster-integration-complex/README.md) | *Integration with Complex Numbers: A Primer on Complex Analysis* | Aisling McCluskey、Brian McMaster | 复分析、复积分、留数定理与实积分 | 第1–11章和前后置材料已完成中文LaTeX初译录入；首次生成196页A4完整编译PDF，仍待出版终审。 |
| [《自然哲学的数学原理》](books/newton-principia-zh/README.md) | *Mathematical Principles of Natural Philosophy* | 艾萨克·牛顿 | 经典力学、天体力学与数学物理 | 累计第50轮，原 PDF 扫描对照一校续至第445页。 |

## 分书详细资料

### 《物理数学方法：习题与问题》

- 原著作者：Giampaolo Cicogna；出版年：2018
- 内容简介：希尔伯特空间、复变量、傅里叶与拉普拉斯方法、微分方程及群论的习题与独立详解。
- 翻译进度：主分支已录入四章350道习题及350份同号详解，并保存作者答案与参考文献。
- 质量状态：已建立结构与题号静态检查；逐题独立数学终审、GitHub Actions整书成功构建和逐页出版校样未完成。
- [源码入口](books/cicogna-mathematical-methods/README.md) · [进度](books/cicogna-mathematical-methods/progress.md) · [质检](books/cicogna-mathematical-methods/quality-check.md)
- PDF：尚无已核实的仓库Release，成功构建后从Actions下载。
- 说明：私人研究与校勘用途；未经许可不公开发行。

### 《复积分：积分与求和的巧妙方法集萃》

- 原著作者：Ron Gordon；出版年：2023
- 内容简介：涵盖复积分、留数与围道方法、积分变换和渐近方法的中文翻译工程。
- 翻译进度：八批全书中文 LaTeX 初译源码已录入，覆盖原 PDF 全255页：前言、序章、第1–6章及后记；尚待数学终审、XeLaTeX编译与出版级排版验收。
- 质量状态：六章合计949个原编号公式、36幅TikZ图源有静态覆盖；已记录原印数学差错并对部分闭式独立数值核验。严格逐式校勘、整书成功编译、可验收PDF与印前视觉检查尚未完成。
- [源码入口](books/ron-gordon-complex-integration/README.md) · [进度](books/ron-gordon-complex-integration/progress.md) · [质检](books/ron-gordon-complex-integration/quality-check.md)
- PDF：尚无已核实的仓库Release，成功构建后从Actions下载。
- 说明：仅限私人研究与校勘；原著及翻译权归相应权利人。

### 《借助复数的积分：复分析初阶》

- 原著作者：Aisling McCluskey、Brian McMaster；出版年：2022
- 内容简介：以复数、复函数与路径积分为基础，逐步建立柯西理论、泰勒与洛朗展开、留数方法和实定积分求值技术。
- 翻译进度：第1–11章和前后置材料已完成中文LaTeX初译录入；首次生成196页A4完整编译PDF，仍待出版终审。
- 质量状态：GitHub Actions 41273000958 的书目、源码/数学回归、整书XeLaTeX、纸张字体预检、Artifact上传均通过；全书逐句逐式逐图终审和逐页视觉校样仍待完成。
- [源码入口](books/mccluskey-mcmaster-integration-complex/README.md) · [进度](books/mccluskey-mcmaster-integration-complex/progress.md) · [质检](books/mccluskey-mcmaster-integration-complex/quality-check.md)
- PDF：尚无已核实的仓库Release，成功构建后从Actions下载。
- 说明：私人研究与校勘用途；原著及翻译权归权利人，未经许可不公开发行。

### 《自然哲学的数学原理》

- 原著作者：艾萨克·牛顿；出版年：1687
- 内容简介：赵振江译本的可编辑 LaTeX 重排校样，按原扫描页码组织正文与插图。
- 翻译进度：累计第50轮，原 PDF 扫描对照一校续至第445页。
- 质量状态：第50轮对照第441—445页，局部数值验算一组。完整独立数学二校待做。
- [源码入口](books/newton-principia-zh/README.md) · [进度](books/newton-principia-zh/progress.md) · [质检](books/newton-principia-zh/quality-check.md)
- PDF：尚无已核实的仓库Release，成功构建后从Actions下载。
- 说明：据2006年赵振江译本重排，供私人研究与校勘。

## 登记新书

新项目放入 books/<book-id>/，包含 main.tex、README.md、progress.md、quality-check.md；同步 books/catalog.json 和本目录。使用 python3 scripts/update_book_catalog.py 及 --check。

注意：未经授权不得公开发行原著或整书译本。
