# 第 3 章 §3.6 全部六道习题：偏导数、调和性与柯西–黎曼关系

**原文依据：**用户上传的原 PDF **第74页**（原书印刷页61），逐题对照 chapters/ch03-partials-exercises.tex 中 §3.6 的6题。以下为独立数学质量检查材料，**不是作者原配答案，未添加至初译正文**。按照原书 §3.5.1，\(u_{xy}\) 表示**先对 x 后对 y** 求导；计算中始终用明确的 \(\partial_{y}\partial_x u\) 避免下标约定歧义。

## 1. 指数与余弦乘积

设 \(u=e^{ax}\cos(by)\)，实参数 \(a,b\)。
\[
u_x=a e^{ax}\cos(by),\qquad
u_y=-b e^{ax}\sin(by);
\]
\[
\boxed{
u_{xx}=a^2u,\quad u_{yy}=-b^2u,\quad
u_{xy}=u_{yx}=-ab e^{ax}\sin(by).
}
\]
因此 \(\Delta u=(a^2-b^2)e^{ax}\cos(by)\)。由于后一个因子不是恒零函数，
\[
\boxed{\Delta u\equiv0\iff a^2=b^2\iff a=\pm b.}
\]
当 \(a=b=0\) 时此条件仍成立。

## 2. 正弦与双曲正弦乘积（注意退化情形）

对 \(u=\sin(ax)\sinh(by)\)，
\[
u_x=a\cos(ax)\sinh(by),\qquad
u_y=b\sin(ax)\cosh(by),
\]
\[
\boxed{
u_{xx}=-a^2u,\quad u_{yy}=b^2u,\quad
u_{xy}=u_{yx}=ab\cos(ax)\cosh(by).}
\]
因此 \(\Delta u=(b^2-a^2)\sin(ax)\sinh(by)\)。
如果 \(a,b\ne0\)，则 \(\Delta u\equiv0\iff a^2=b^2\)。
**不要遗漏额外退化情形**：若 \(a=0\) 或 \(b=0\)，整个 \(u\equiv0\)，因而对另一参数的任何实值也调和。所以完整条件是
\[
\boxed{\Delta u\equiv0\iff (a=0)\ \text{或}\ (b=0)\ \text{或}\ (a^2=b^2).}
\]
这一区分来自题目允许任意实常数 \(a,b\)，而非默认两者非零。

## 3. \(u=(x+y)\cos(xy)\) 的四个二阶偏导

首先
\[
u_x=\cos(xy)-y(x+y)\sin(xy),\qquad
u_y=\cos(xy)-x(x+y)\sin(xy).
\]
逐项求导有
\[
\boxed{
\begin{aligned}
u_{xx}&=-2y\sin(xy)-y^2(x+y)\cos(xy),\\
u_{yy}&=-2x\sin(xy)-x^2(x+y)\cos(xy),\\
u_{xy}=u_{yx}
&=-2(x+y)\sin(xy)-xy(x+y)\cos(xy).
\end{aligned}}
\]
两混合偏导表达式相同，既可逐项计算，也由函数在整个 \(\mathbb R^2\) 无限光滑推出。以上四式已用 SymPy 独立求导验证。

## 4. 两个三次多项式

**(i)** \(u=ax^3+bx^2y+cxy^2+dy^3\)：
\[
\begin{aligned}
u_x&=3ax^2+2bxy+cy^2,&
u_y&=bx^2+2cxy+3dy^2,\\
u_{xx}&=6ax+2by,&
u_{yy}&=2cx+6dy,&
u_{xy}=u_{yx}&=2bx+2cy.
\end{aligned}
\]
故
\[
\boxed{\Delta u=0\text{ 恒成立}\iff c=-3a,\quad b=-3d.}
\]

**(ii)** \(u=x^3+y^3+ax^2+bxy+cy^2\)：
\[
\begin{aligned}
u_x&=3x^2+2ax+by,&
u_y&=3y^2+bx+2cy,\\
u_{xx}&=6x+2a,&
u_{yy}&=6y+2c,&
u_{xy}=u_{yx}&=b.
\end{aligned}
\]
因此 \(\Delta u=6(x+y)+2(a+c)\)；无论怎样选常数 \(a,b,c\)，它都不可能对**所有**实数 \(x,y\) 恒为零。这不是单纯调整 \(a+c\) 可以解决的。

## 5. 四次多项式恒调和时的所有系数

\[
f=ax^4+bx^2y+cxy^2+dy^4.
\]
有 \(f_{xx}=12ax^2+2by,\ f_{yy}=2cx+12dy^2\)，故
\[
\Delta f=12ax^2+12dy^2+2cx+2by.
\]
若它在整个平面恒零，多项式系数逐项为零，从而
\[
\boxed{a=b=c=d=0}.
\]
不应凭“存在非零调和多项式”就误认为本题给出的受限四项形式也必有非零解。

## 6. 两组一阶导数的“巧合”

令
\[
u=e^y(x\cos x+y\sin x),\qquad
v=e^y(y\cos x-x\sin x).
\]
直接求得
\[
\boxed{
\begin{aligned}
u_x&=e^y((1+y)\cos x-x\sin x),\\
u_y&=e^y(x\cos x+(1+y)\sin x),\\
v_x&=-e^y(x\cos x+(1+y)\sin x),\\
v_y&=e^y((1+y)\cos x-x\sin x).
\end{aligned}}
\]
因此真正的巧合是
\[
\boxed{u_x=v_y,\qquad u_y=-v_x.}
\]
这是后续复函数正则性理论中的**柯西–黎曼方程**。在此处只是指出导数关系，未将后续定理冒充原作者在第3章已证明的结果。

## 完成范围与方法

- 原书 PDF 第74页的6题全部逐项对照，并以独立符号微分复核，关键退化参数及“恒等为零”条件均已单独处理。
- 第3章 §3.5.2–3.5.3 的例题此前已进行过符号检查；本文件只标记 **§3.6六题** 新完成的独立质检，不重复计入旧工作。
- 原题及其题序保持不变；全书其他章节和原图仍待后续质量终审。
