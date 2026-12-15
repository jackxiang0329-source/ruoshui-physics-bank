# 物理图书翻译与排版工作流

1. 定位 books/<book-id>/，阅读 main.tex、progress.md、quality-check.md 和原著可用页，检查远端实际SHA。
2. 逐页翻译并核对公式、定义域、数值、符号、习题、原图和交叉引用；不把源码录入等同数学审校通过。
3. 仅变更目标书所需 TeX、TikZ 与质检记录；按状态更新 books/catalog.json，运行 scripts/update_book_catalog.py 刷新 CATALOG.md。
4. 严格区分原著来源覆盖、数学、图示、中文行文、PDF视觉、干净复编六类校验。过程语言不能进入读者正文。
5. 在 `translations/` 目录运行索引与入口检查；在目标书目录运行专用脚本与 XeLaTeX；有实际PDF才运行印前核查。
6. 仓库根 `.github/workflows/physics-translation-build.yml` 按书筛选变更并生成 Artifact；手动选择单书或全部；只修改MD不应启动整书PDF构建。
7. 汇报实际提交 SHA、各类质检状态及未完成断点。原书和译稿未经授权不可公开发行。
