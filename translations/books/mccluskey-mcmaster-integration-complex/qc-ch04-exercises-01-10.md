# 第 4 章 §4.5 习题 1–10：复初等函数与柯西–黎曼方程

**原始依据：**原 PDF 第94–95页（印刷页81–82），逐题对照 chapters/ch04-surprises-exercises.tex。注意原 PDF 部分共轭上划线在纯文本提取中容易消失；2026-11-02已重新直接放大原PDF第94页，核实第5题指数含双重共轭、第6题含单重共轭，并纠正旧版审校的反向误读。以下为**独立数学质检解答**，不是作者附带答案，不替换原题或改变数学编号。

## 1. \(\sin z,\cos z\) 的实部和虚部

把 \(z=x+iy\) 代入指数定义：
\[
\boxed{\sin(x+iy)=\sin x\cosh y+i\cos x\sinh y},
\]
\[
\boxed{\cos(x+iy)=\cos x\cosh y-i\sin x\sinh y}.
\]
因此 \(\operatorname{Re}\sin z=\sin x\cosh y\)，
\(\operatorname{Im}\sin z=\cos x\sinh y\)；
\(\operatorname{Re}\cos z=\cos x\cosh y\)，
\(\operatorname{Im}\cos z=-\sin x\sinh y\)。

## 2. 两个指定的非实三角函数值

\(\cos(iy)=\cosh y\)。选择
\(y=\operatorname{arcosh}2=\log(2+\sqrt3)\)，得
\[
\boxed{\cos(i\log(2+\sqrt3))=2}.
\]
\(\sin(iy)=i\sinh y\)，取
\(y=\operatorname{arsinh}4=\log(4+\sqrt{17})\)，得
\[
\boxed{\sin(i\log(4+\sqrt{17}))=4i}.
\]
这些是存在性例子，不必求全部反函数分支。

## 3. 复正弦和余弦的零点

由 \(e^{iz}-e^{-iz}=0\) 得 \(e^{2iz}=1\)，所以
\[
\boxed{\sin z=0\iff z=k\pi,\quad k\in\mathbb Z}.
\]
同理 \(e^{2iz}=-1\)，得到
\[
\boxed{\cos z=0\iff z=\pi/2+k\pi,\quad k\in\mathbb Z}.
\]
没有遗漏非实零点；对复指数取等于1、−1的所有解时须考虑 \(2\pi i\mathbb Z\)。

## 4. 共轭函数及线性分量

对于 \(z\mapsto\bar z\)，在任意 \(z_0\) 处的差商是
\(\overline h/h\)，沿实数 \(h\to0\) 时为1，沿纯虚 \(h\to0\) 时为−1；因此处处不可复导。

对 \(f(z)=a\operatorname{Re}z+ib\operatorname{Im}z=ax+iby\)，有
\(u_x=a,v_y=b,u_y=v_x=0\)。柯西–黎曼方程恰在
\[
\boxed{a=b}
\]
时处处成立；此时 \(f(z)=az\) 确实整函数。要注意这比“只在个别点满足”更强。

## 5. 原版双重共轭：\(ze^{\overline{i\bar z}}\) 在全平面满足柯西–黎曼

**原书PDF第94页原始高清页图核对：**指数部分是 \(\overline{i\bar z}\)，有覆盖整个指数的外层横线，以及单独覆盖 \(z\) 的内层横线。中文旧稿仅录入 \(ze^{i\bar z}\)，**漏掉外层共轭**，从而改变了函数与正确答案。这是正文题干录入错误，不是原书错误。

由
\[
\overline{i\bar z}=\bar i\,z=-iz,
\qquad
f(z)=ze^{-iz},
\]
因此 \(f\) 是整函数，并有
\[
\boxed{f'(z)=e^{-iz}(1-iz)}.
\]
由复可导的必要条件，\(u,v\) 在**整个 \(\mathbb C\)** 满足柯西–黎曼方程。反之若错误地删除外层横线得到 \(ze^{i\bar z}\)，则其 \(\partial_{\bar z}f=iz e^{i\bar z}\)，只在原点为零；两题结论相反，不能混用。

## 6. 原书实际为 \(\cos(i\bar z)\)：不存在非空开集上的柯西–黎曼成立

**原书PDF第94页高清核对：**\(\cos(i\bar z)\) 中的 \(z\) 上有清楚的共轭横线，先前二审误称“没有上划线”，是错误的审校结论。正式中文题干此处原本就是正确的 \(\cos(i\bar z)\)，不能因为旧回归脚本而误改正文。

事实上
\[
f(z)=\cos(i\bar z)=\cosh(\bar z),
\quad z=x+iy,
\]
所以
\[
u(x,y)=\cosh x\cos y,\qquad
v(x,y)=-\sinh x\sin y.
\]
四个偏导为
\[
u_x=\sinh x\cos y,\quad u_y=-\cosh x\sin y,\quad
v_x=-\cosh x\sin y,\quad v_y=-\sinh x\cos y.
\]
柯西–黎曼条件 \(u_x=v_y\)、\(u_y=-v_x\) 等价于
\[
\sinh x\cos y=0,\qquad \cosh x\sin y=0.
\]
实数 \(x\) 上 \(\cosh x>0\)，故先得 \(y=k\pi\)；再由 \(\cos y\ne0\) 得 \(x=0\)。因此条件恰在
\[
\boxed{z=k\pi i,\quad k\in\mathbb Z}
\]
成立。此集合没有内点，所以**不存在非空开子集**使条件处处成立。若把空集也计入开子集，则条件在空集上空真；原题的教学意图显然是非空开集，译文/答题必须说明这个限定。

原书若是没有上划线的 \(\cos(iz)=\cosh z\)，才会全平面可导；它不是本题原式。这里同时纠正第一轮质检稿与后来错误的“二审更正”，以原书高清页图为最高证据。

## 7. 已知虚部求整函数

\[
\boxed{f(z)=ia z^2+ib}
\]
的虚部恰为 \(a(x^2-y^2)+b\)，因为
\(iaz^2=ia(x^2-y^2)-2axy\)。
还可任意增加实常数而不改变虚部。

## 8. 非零点的模长函数

对 \(z_0\ne0\)，沿增量 \(h=t z_0/|z_0|\)（实 \(t\to0\)）与
\(h=it z_0/|z_0|\) 取差商。前一方向模长的一阶变化非零，而后一方向模长的一阶变化为0，因此它们的复差商极限不同，故
\[
\boxed{z\mapsto|z|\text{ 在任何 }z_0\ne0\text{ 不可导。}}
\]
等价的 C-R 理由是：实部 \(u=|z|\)、虚部 \(v=0\)，在非零点 \((u_x,u_y)=(x/r,y/r)\) 不可能同时为零。

## 9. \(|z|^2\) 与 \(|z|\) 在零点

\(|z|^2=z\bar z=x^2+y^2\)。C-R 条件为 \(2x=0,2y=0\)，只在 \(z=0\) 满足；直接求差商
\[
\frac{|h|^2-0}{h}=\bar h\longrightarrow0
\]
确实证明它在零点可导、\(f'(0)=0\)，其他点不可导。

而 \(|z|\) 在零点的差商 \(|h|/h\) 沿正、负实方向分别为 \(1,-1\)，极限不存在，故也不可导。

## 10. 已知实部求整函数

因为
\[
\operatorname{Re}(z^3)=x^3-3xy^2,\qquad
\operatorname{Re}(e^z)=e^x\cos y,
\]
故可取
\[
\boxed{f(z)=z^3+e^z}.
\]
增加任意纯虚常数仍符合条件。原题只要求构造一个函数，不必给出全部可能函数。

## 本批质检范围

已对照原PDF第94–95页与原译稿前10题，复共轭与 Wirtinger 计算经独立复核；答案另存本文件、未混入原书中文正文。第11–22题的拓扑/恒等定理/复对数详见本章下一份质检文件。
