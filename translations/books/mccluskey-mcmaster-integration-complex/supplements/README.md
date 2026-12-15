# 第10章章末习题：译者独立补充题解

本目录属于**可编辑独立增补资料**，不属于 McCluskey–McMaster（OUP, 2022）原著所附答案。原著PDF第262–264页（印刷249–251页）§10.6的**18道原编号习题**已分为两份原创中文LaTeX完整写出推导。原著题目和章节正文仍在 `../chapters/ch10-exercises.tex`，没有被替换或改号。

| 独立文稿 | 编号 | 本地独立XeLaTeX实际编译 |
|---|---|---|
| [ch10-exercises-01-09-solutions.tex](ch10-exercises-01-09-solutions.tex) | 1—9 | A4，3页 |
| [ch10-exercises-10-18-solutions.tex](ch10-exercises-10-18-solutions.tex) | 10—18 | A4，4页 |

**复编命令**（需要TeX Live + XeLaTeX、ctex）：

```bash
cd books/mccluskey-mcmaster-integration-complex/supplements
latexmk -pdfxe -interaction=nonstopmode -halt-on-error ch10-exercises-01-09-solutions.tex
latexmk -pdfxe -interaction=nonstopmode -halt-on-error ch10-exercises-10-18-solutions.tex
```

**数值与解析双重检查：** `../scripts/check_ch10_exercise_supplement_01_09.py` 以标准库Simpson/三角代换核验第2—9题；`../scripts/check_ch10_exercise_supplement_10_18.py` 对第10、11题复留数、第12、15题有限极点配对主值、第13、14题恒等式及第16—18题指数与高斯积分作独立检查。两份检查已同步接入线上和线下全册构建前置检查链。

**数学术语：** 第12、14、15题实轴上有真极点，须取有限奇点附近的柯西主值；第7、8、9、16、17、18题虽然原题可能写CPV，实际上普通绝对收敛；第10、11、13题通常按振荡的条件收敛积分理解。详见[18题专项质检报告](../qc-ch10-exercises-18-solutions-20261101.md)。

**正式验收边界：** 本次在本地实际编译两份独立LaTeX并逐页检查合计7页A4中文PDF，字体均嵌入、页码与公式未见截断；并把源码推送私有GitHub。**这一结果不等于最新完整11章书稿`main.tex`成功编译，也不等于全书此前127道章末题均已获得解析**。当前新增解决的是第10章18道题的第一版编辑性补充解析。


## 第9章章末习题1—15：译者独立原创详解（2026-11-01）

新增[第9章15道习题完整中文解答](ch09-exercises-01-15-solutions.tex)，全部为可编辑LaTeX，题目对照原著PDF第208—211页（印刷195—198页），与原书题目文件 `../chapters/ch09-exercises.tex` 分离，不冒充原著原有解析，也不改变原书题号。

解答覆盖：洛朗展开和主要部分（1、3—5题）；孤立奇点类型及复杂留数（2、6、9题）；**复合绕数**（7题）；**同心圆不同次数和相反取向**（8题）；以 $2+i$ 为圆心的不同半径积分阶梯（10题）；大圆估计与留数总和（11题）；单零点的对数导数（12题）；$\cot(\pi z)$矩形积分（13题）；本性奇点的值域稠密与每个复数作为函数值列的极限（14、15题）。

重要易错项：第8题 $z=i$、$2i$ 两个留数分别为 $e^{-1}/6$、$-e^{-2}/6$，**不是两个负号**；所以正向一次积分为 $\pi i(e^{-1}-e^{-2})/3$。第9题三阶极点留数为 $-i/432$。第10题跨过临界半径 $\sqrt2,\sqrt{17},\sqrt{26},\sqrt{65}$ 的5段结果应依次是 $0,-\pi i/81,-\pi i/162,\pi i/162,0$，临界点处因路径过极点不定义。

**独立真实排印：**新题解已用本地 XeLaTeX（连续两次）成功编译，A4、**5页**；`pdffonts`所示字体均嵌入，全部5页PNG渲染后逐页检查，改掉唯一一处超宽行，最终日志无Overfull/Missing character。该局部PDF是第9章新增补充题解，不是11章全书主PDF的成功编译声明。

复编命令：

```bash
cd books/mccluskey-mcmaster-integration-complex/supplements
latexmk -pdfxe -interaction=nonstopmode -halt-on-error ch09-exercises-01-15-solutions.tex
```

本批新[数学回归](../scripts/check_ch09_exercise_supplement_01_15.py)纯Python标准库，通过 exact Fraction 高阶系数、独立数值闭圆留数、正负绕数、4极点半径区间及余切极点数核对；已接入GitHub Actions和离线总构建链。数学回归在本地等价目录结构中实际执行 PASS；由于私有全书文件未在当前本地完整还原，仍需等GitHub Runner可运行后在正式工作树中全套再执行一次。完整证据见[第9章15题专项质检](../qc-ch09-exercises-15-solutions-20261101.md)。
