# Ron Gordon 中文译稿整书验收：测试可信度与 CI 修复（2026-11-03）

原 PDF 共255页，已审到最后一页。本轮处理的是整书数学回归、全书排版与 CI 可信度，不再虚构下一批 PDF 页数。

## A. 本轮实际发现并消除的测试假阳性

终章 scripts/qc_original_ch06_batch_pp233_255.py 中，
先前使用了错误的四次多项式导数系数，同时也把期望结果按错误系数写出，
因此出现了「错误计算却通过断言」的假阳性。
后记书稿的正确有理函数恒等式本身没有错。

正确的升幂系数是：

- Q_+'：[4,20,12,4]
- Q_-'：[-4,20,-12,4]
- Q_-'Q_+ - Q_+'Q_-：[-8,0,56,0,-56,0,8,0]

即精确表达式为 8z^6 - 56z^4 + 56z^2 - 8。
已用 SymPy 符号展开独立确认。
先改期望值的过渡提交 03c1880e6c161cca3b36bea98056f8420b974425
尚不充分，最终在 8be91ecd24c46915c3650e36a65da55f522986ed
同时修复真正的导数系数及完整断言。

## B. 本地重新实际执行的数学核心

本轮采用当前容器的 Python/mpmath，独立重构并运行与远端脚本对应的核心计算，
而非只阅读历史日志：

| 原书区间 | 精度及范围 | 本轮真实执行通过 |
|---|---|---:|
| 第四章 PDF119—152 | 40位；反常积分、PV消奇、高斯 Hilbert、正则化 Poisson 核 | 24项 |
| 第五章 PDF153—195 | 37位；卷积、傅里叶、脉冲、泊松、复误差函数、二阶ODE | 62项 |
| 第六章 PDF233—255 | 50位；渐近、Gamma/Stieltjes、欧拉—麦克劳林、八根留数、后记闭式 | 56项 |
| **合计** | **本轮新执行的独立数值/代数断言** | **142项** |

说明：本地运行的是从仓库公式重建的对应数学核心；
由于容器不能从私有 GitHub 仓库直接克隆，
不能把上述142项声称为已逐字执行原仓库所有 Python 文件。

## C. 40个 Python 入口全纳入执行链

原 Makefile check 仅含17个 Python 检查入口（含源码结构检查）。
但 check_sources.py 另要求23个历史数学/插图/习题脚本的存在，
过去竟没有保证它们被真正运行。这是一个确切的质量门禁遗漏。

本轮修复：

- Makefile 新增 check-legacy，覆盖遗漏的23个历史脚本。
- 新增 check-all: check check-legacy，且 make pdf 依赖 check-all。
- check_sources.py 新增覆盖率规则：它提及的全部23个QC脚本必须真正出现在 Makefile 执行命令。
- GitHub 远端回读核实上述23项无遗漏，Makefile 共40个Python命令入口。

对应提交：04bd821188f802c37353293d3b55b6b4f06dc367，
43df52c19bf253e2cbf1f1fdcd5d4c070c9591c0。

## D. GitHub整书CI修复与边界

工作流 .github/workflows/ron-gordon-publishing-qc.yml 现在应独立运行：

1. math-and-structure：原17个入口；
2. historic-regressions：新增23个入口；
3. full-book-xelatex：完整中文 main.tex 编译，不因数学检查失败而跳过；
4. record-qc-results：尝试将前面三项真实结果写入 .github/ron-gordon-qc/latest.md
   和按 GitHub run ID 编号的审计文件；该报告路径不再触发本工作流。

此前新增报告作业时，还发现它误将 actions/checkout@v4 写成 checkout$v4、
机器邮箱的@字符被替换、未加入最新报告文件到 git add；
已在 5c301807d4c84d3dcbce938d51ee0464f62aace9 完整修复。
加入独立历史数学作业的工作流提交：
9d507ff0302ce3e2a8a3129a071cab4ef4bf73ce。

**截至本批检查，GitHub 路径 .github/ron-gordon-qc/latest.md 尚不存在。**
因此目前没有可核实的 GitHub 三组作业成功报告、
没有完整 main.pdf 成品及相应主构建日志。
「工作流已推送」「142项数值检查通过」都不等于整书编译或印前验收通过。

## E. 后续必须用真实失败证据收尾

先取得 GitHub Actions 的三项实际 job 结果及构建产物；
对出现的具体失败命令、LaTeX日志、字体/图像/交叉引用逐个修正，
实际重跑并逐页确认完整中文 PDF。没有成功记录时始终标为待验收，
不再制造虚假的页码或通过统计。
