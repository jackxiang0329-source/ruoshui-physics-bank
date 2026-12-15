# 物理译著项目长期维护约定

本仓库按数学翻译仓库 ruoshui_math_tran 的逐书管理方式组织；所有新书在 books/<book-id>/ 下，仓库根目录不存单本书的 main.tex。

1. 先读 README.md、CATALOG.md、docs/translation-workflow.md、目标书的 progress.md、quality-check.md、main.tex，核对真实 main 分支提交 SHA。
2. 每本书保持独立的 TeX 文档类、版式和脚本；Cicogna 用 ElegantBook，Ron Gordon 当前用 ctexbook。没有实际复编，不为了形式一致强改文档类。
3. 不删除数学内容、作者答案、插图、原始目录及勘误。维护内容时只编辑目标书，不影响其他书。
4. 每次新增图书必须同批更新 books/catalog.json、CATALOG.md，并建立 README、进度与质量文件；运行跨书一致性检查。
5. Q1覆盖、Q2数学、Q3图形、Q4术语与中文、Q5视觉与字体、Q6复编回归分别记录；没有实证不能标记完成。
6. 要宣称PDF成功，必须有真实XeLaTeX编译文件、字体与页型检查。GitHub Runner 未启动的 failure 不等于源码错误。
7. 读者正文不要残留过程性编辑语言；原印差异在勘误中说明。无授权不得公开发行译著。
8. 仅改报告与进度不能算出版验收；构建脚本支持分书编译。

新会话不依赖过往聊天：以GitHub文件和当前提交SHA为准。
