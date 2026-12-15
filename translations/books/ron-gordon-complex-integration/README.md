# 《复积分：积分与求和的巧妙方法集萃》中文翻译

**原著**：Ron Gordon, *Complex Integration: A Compendium of Smart and Little-Known Techniques for Evaluating Integrals and Sums*, Springer Nature (2023)。ISBN 978-3-031-24228-1 (eBook)，DOI: 10.1007/978-3-031-24228-1。

原 PDF 共 255 页（含封面及前置资料）。本项目与 Cicogna 译稿均为 books/ 下独立项目，使用本书 main.tex 构建。

## 已录入内容

- frontmatter/preface.tex：作者前言，原 PDF 第 8—12 页，原书页码 vii—xi。
- frontmatter/prologue.tex：序章，原 PDF 第 15 页，原书页码 xv。
- chapters/ch01-01.tex：第一章第 1.1 节起始内容，原 PDF 第 18—22 页，覆盖至式 (1.14)。
- chapters/ch01-01-cont.tex 至 chapters/ch01-problems.tex：第一章剩余中文翻译，原 PDF 第 22—40 页，至式 (1.102)，附章末四题、两幅 TikZ 图。
- chapters/ch02-01-poles.tex 至 chapters/ch02-problems.tex：第二章中文翻译，原 PDF 第 41—64 页，公式 (2.1)–(2.82)，章末习题 2.1–2.4，附三幅 TikZ 围道示意图。
- chapters/ch03-01-halfline-a.tex 至 chapters/ch03-03-wedge-intro.tex：第三批中文翻译，原 PDF 第 65–91 页，公式 (3.1)–(3.130)；包含第 3.1、3.2 节和第 3.3 节起始，附三幅 TikZ 围道图。
- chapters/ch03-03-wedge-rectangle.tex 至 chapters/ch03-problems.tex：第四批原 PDF 第 92–118 页，公式 (3.131)–(3.224)，第三章全部 12 道习题、图 3.4–3.6 的 TikZ 围道示意。第三章中文源码现已完整录入；数学逐式审校及 PDF 实际编译仍未完成。

- chapters/ch04-01-removable-a.tex 至 chapters/ch04-problems.tex：第四章《柯西主值》，原 PDF 第 119–152 页，式 (4.1)–(4.144)，章末习题 4.1–4.9；原图 4.1–4.5 用 TikZ 重绘。Hilbert 变换部分涉及独立校勘，不得视为数学终审通过。


- chapters/ch05-00-fourier-foundations.tex 至 chapters/ch05-05-complex-erf-laplace-intro.tex：第五章第 6 批，原 PDF 153–188 页，公式 (5.1)–(5.134)，傅里叶变换、卷积、帕塞瓦尔、复解析性、泊松求和、复误差函数与拉普拉斯反演起始；原图 5.1–5.6 为 TikZ 矢量重绘。数学勘误另见 notes/errata.md。

- chapters/ch05-06-laplace-ode-heat.tex 至 chapters/ch05-problems.tex：第 7/8 批，原 PDF 第 189–220 页，第五章公式 (5.135)–(5.268)、习题 5.1–5.15，原图 5.7–5.11 以 TikZ 矢量重绘；含拉普拉斯逆变换、热方程、双侧拉普拉斯、梅林变换及其卷积。数学修订与原印勘误详见 notes/errata.md；尚待整稿 XeLaTeX 与出版终审。


- chapters/ch06-01-asymptotic-a.tex 至 chapters/ch06-06-euler-maclaurin-b.tex：第 8/8 批，原 PDF 第 221–252 页，原式 (6.1)–(6.129)，渐近展开、沃森引理、拉普拉斯方法、Mellin h 变换、欧拉–麦克劳林与 Stieltjes 常数；原图 6.1–6.9 均有 TikZ 源码。
- chapters/epilogue.tex：原 PDF 第 253–255 页后记，含黄金比例相关八次多项式分解、留数计算和最终积分值；数值抽检与原印勘误详见 notes/errata.md。

**八批全书中文源码录入完成：** 原著前言、序章、第一至第六章及后记均接入 main.tex；第一至第六章共 949 个原编号公式、36 幅 TikZ 图源。此状态只表示完整初译的源文件入库与静态编号覆盖，**不意味着已经完成严格数学终审、逐页原文对照、完整 XeLaTeX 编译或可出版 PDF 的质量验收**。后续改进阶段以 quality-check.md 中 Q1–Q6 为准。

## 构建

在此目录运行以下命令两次，以生成目录与交叉引用：

    xelatex -interaction=nonstopmode -halt-on-error -file-line-error main.tex

八批录入计划及实际状态见 [progress.md](progress.md)，质量状态见 [quality-check.md](quality-check.md)。构建入口为仓库 .github/workflows/build-pdf.yml。

本目录采用 A4、ctexbook、XeLaTeX，所有公式保留可编辑 LaTeX。只有实际编译及 PDF 校验通过，才能宣称编译成功或达到出版级排版。

## 编辑与质检规范

1. 逐段对照原 PDF；不得直接复制 OCR 损坏的公式、指数、求和号和上下标。
2. 保留原书公式编号与术语；原印疑点另作校勘记录，不静默篡改原式。
3. 每份章节源文件注明原 PDF 页码，并只将已核验的连续范围列为已完成。
4. 读者正文不使用阶段性项目语言，进度只写 progress.md 与 quality-check.md 等项目文件。
5. 原 PDF 不上传 GitHub。本仓库为私人研究与校勘项目，未取得授权不得公开发行。

## 原书目录

1. 基础概念回顾（Review of Foundational Concepts）
2. 定积分求值 I：留数定理及相关方法
3. 定积分求值 II：多类积分的应用
4. 柯西主值
5. 积分变换
6. 渐近方法

本书与现有 Cicogna 译稿分别构建，互不干扰。
