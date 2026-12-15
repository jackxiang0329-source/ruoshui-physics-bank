# 第 4 章 §4.5 习题 11–22：开闭集、复可导性与复对数

**原始依据：**McCluskey–McMaster 原 PDF 第95–97页（印刷页82–84），对照 chapters/ch04-surprises-exercises.tex；原书习题20、21的**复共轭上划线**已专门核对页图，不依据纯文本提取擅自删去符号。本文件是**独立数学质量检查稿**，不是作者自带答案，不纳入初译正文。

## 11. 有限并和有限交保持开性

若 \(z\in G_1\cup G_2\)，它至少位于一个开集中，因此存在一个以 z 为中心、全部落在该集合（因而落在并集）中的开圆盘。故 \(G_1\cup G_2\) 开。

若 \(z\in G_1\cap G_2\)，分别取正半径 \(r_1,r_2\) 的圆盘包含于两集合；取 \(r=\min(r_1,r_2)\)，则 \(B(z,r)\subseteq G_1\cap G_2\)，故交集开。对有限多个集合分别重复两种论证即可。

## 12. 有限并和有限交保持闭性

\(K\) 闭当且仅当 \(\mathbb C\setminus K\) 开。由德摩根定律
\[
\mathbb C\setminus(K_1\cup K_2)
=(\mathbb C\setminus K_1)\cap(\mathbb C\setminus K_2),
\]
\[
\mathbb C\setminus(K_1\cap K_2)
=(\mathbb C\setminus K_1)\cup(\mathbb C\setminus K_2).
\]
结合第11题，有限并和有限交都是闭集。

## 13. 任意并仍开

若 \(z\in\bigcup_{\alpha\in A}G_\alpha\)，则存在至少一个 \(\alpha_0\) 满足 \(z\in G_{\alpha_0}\)。因 \(G_{\alpha_0}\) 开，存在 \(r>0\) 使 \(B(z,r)\subseteq G_{\alpha_0}\subseteq\bigcup G_\alpha\)。故任意指标集（即使无限）上的开集之并仍开。

## 14. 任意交仍闭

\[
\mathbb C\setminus\bigcap_{\alpha\in A}K_\alpha
=\bigcup_{\alpha\in A}(\mathbb C\setminus K_\alpha).
\]
右端是开集的任意并，故左端开，原交集闭。**不可把第11题的有限交性质不加论证地直接推广为任意交。**

## 15. 无限交、无限并的两个反例

令 \(G_n=\{z:|z|<1/n\}\)，这些都是开集，但
\(\bigcap_{n\ge1}G_n=\{0\}\) 不是开集。

令 \(K_n=\{z:|z|\le1-1/n\}\)（\(n\ge2\)），都是闭集，然而
\(\bigcup_{n\ge2}K_n=\{z:|z|<1\}\) 不是闭集。第二个例子中必须让 n 从2开始，使每项都是非空闭圆盘。

## 16. 正则函数与调和函数

(a) 写 \(f=u+iv\)，正则性及定理4.4.2给出 u,v 的连续二阶偏导和柯西–黎曼：
\(u_x=v_y,\ u_y=-v_x\)。**不能**在推导中把 \(v_x\) 与 \(v_y\) 擅自调换；应分别对正确的柯西–黎曼等式求导。严格写法是
\[
u_{xx}+u_{yy}=(v_y)_x-(v_x)_y=v_{yx}-v_{xy}=0
\]
（其中这里的下标顺序以算子明确规定），且
\[
v_{xx}+v_{yy}=(-u_y)_x+(u_x)_y=-u_{yx}+u_{xy}=0.
\]
混合偏导相等来自已具备的二阶连续性。故两者调和。

(b) 设期望实部是 \(u=x^5+ax^3y^2+bxy^4\)。必要条件 \(\Delta u=0\) 给
\[
u_{xx}=20x^3+6axy^2,\quad
u_{yy}=2ax^3+12bxy^2.
\]
在**任意非空开圆盘**上恒等为零时，系数分别为零：
\[
20+2a=0,\qquad6a+12b=0
\quad\Longrightarrow\quad\boxed{a=-10,\ b=5}.
\]
此时 \(u=\operatorname{Re}z^5\)，故整函数 \(f(z)=z^5\) 确实实现要求。**若 a,b 不是这些值，就不可能。**

## 17. 递减非空集合的空交

(a) 取 \(G_n=\{z:0<|z|<1/n\}\)，它们非空、开、有界，随 n 递减，且
\(\bigcap_nG_n=\varnothing\)。与第15题不同：此处故意排除0，使极限交集为空。

(b) 取 \(K_n=\{z:\operatorname{Re}z\ge n\}\)，它们非空、闭、**无界**，随 n 递减，但不存在复数实部同时大于所有正整数，所以交集为空。不要误以为闭集只要递减就必然有公共点；该紧致性结论需要有界性等额外条件。

## 18. 原点满足 CR 但不可复导的反例

对 \(z\ne0\)，定义 \(f(z)=z^5/|z|^4\)，且 \(f(0)=0\)。写 \(z=re^{i\theta}\)，则 \(f(z)=re^{5i\theta}\)。沿正负实轴有 \(f(x)=x\)，沿纯虚轴有 \(f(iy)=iy\)。故在0点
\[
u_x(0)=1,\quad v_y(0)=1,\quad u_y(0)=v_x(0)=0;
\]
**柯西–黎曼成立**。

但差商 \(f(h)/h=e^{4i\arg h}\)。沿实轴为1，沿 \(\arg h=\pi/4\) 为−1，所以 **\(f'(0)\) 不存在**。这证明“CR仅在一个点成立”并不足以确保该点复可导。

## 19. 两个 \(0/0\) 型复极限：按题意使用序列判别

设任意序列 \(z_n\to3\)，且各项位于原商的定义域中。因
\[
z^4-81=(z-3)(z^3+3z^2+9z+27),
\]
\[
z^5-243=(z-3)(z^4+3z^3+9z^2+27z+81),
\]
对 \(z_n\ne3\) 约去 \(z_n-3\)，得到
\[
\frac{z_n^4-81}{z_n^5-243}
=\frac{z_n^3+3z_n^2+9z_n+27}
{z_n^4+3z_n^3+9z_n^2+27z_n+81}
\longrightarrow\frac{108}{405}=\boxed{\frac4{15}}.
\]

再设任意序列 \(w_n\to i\)，且原商有定义。利用
\[
z^6+1=(z^2+1)(z^4-z^2+1),\qquad
z^4-1=(z^2+1)(z^2-1),
\]
在 \(w_n\ne\pm i\) 时约去 \(w_n^2+1\)，从而
\[
\frac{w_n^6+1}{w_n^4-1}
=\frac{w_n^4-w_n^2+1}{w_n^2-1}
\longrightarrow\frac{1-(-1)+1}{-1-1}
=\boxed{-\frac32}.
\]
这两项均对**任意**趋近目标点且留在定义域内的序列给出同一极限，符合原题要求的序列论证；没有把实数洛必达法则直接移植到复变量。
## 20. 两个 \(\varepsilon\)–\(\delta\) 极限

(a) 原印式为 \(z^2+4\overline z\)，在 \(z_0=2+3i\) 处
\[
z_0^2+4\overline {z_0}=(-5+12i)+(8-12i)=3.
\]
令 \(h=z-z_0\)；则
\[
|(z^2+4\bar z)-3|
=|h(2z_0+h)+4\bar h|
\le |h|(2|z_0|+|h|+4).
\]
给定 \(\varepsilon>0\)，取
\(\delta=\min(1,\varepsilon/(2|z_0|+5))\)，可使误差小于 \(\varepsilon\)。

(b) 若 \(z=x+iy\) 且 \(|z-(1+i)|<\delta<1/2\)，则 \(|y|\ge1-\delta>1/2\)，所以
\[
\left|\frac xy-1\right|
=\frac{|x-y|}{|y|}
\le2(|x-1|+|y-1|)
\le4|z-(1+i)|.
\]
取 \(\delta=\min(1/2,\varepsilon/4)\) 即可。

## 21. 无穷远处的两个极限

对 \(r=|z|\)，由 \((|x|+|y|)^2\le2(x^2+y^2)\)，有
\[
0\le\frac{(\operatorname{Re}z+\operatorname{Im}z)^2}{|z|^3}
\le\frac2r\to0.
\]
第二个式子的原题分母为 \(z^2+5z+29\)，这里**没有复共轭**。除以 \(z^2\)：
\[
\frac{3z^2}{z^2+5z+29}
=\frac3{1+5/z+29/z^2}.
\]
由于 \(|5/z|=5/r\to0\)、\(|29/z^2|=29/r^2\to0\)，分母趋于1，故极限为 \(\boxed3\)。

## 22. 割平面上的复对数

(a) 设 \(w=u+iv\)，则 \(e^w=e^u(\cos v+i\sin v)=z\ne0\) 的必要充分条件是
\[
\boxed{w=\log|z|+i(\theta+2k\pi),\qquad k\in\mathbb Z},
\]
其中 \(\theta\) 是一个固定的辐角；等价地可直接说 \(i\arg z\) 取任意合法辐角。

(b) 在割平面 \(G=\mathbb C\setminus(-\infty,0]\) 的每个点 \(z_0\)，存在一个足够小且不触及负实轴的邻域；在此邻域可连续选择区间 \((-\pi,\pi)\) 中的辐角。因此主辐角 \(\operatorname{Arg}\) 在整个 \(G\) 连续。可以用局部归一化 \(z\mapsto z/|z|\) 的连续性和避开单位圆上 \(-1\) 的辐角映射证明。

(c) \(\log|z|\) 与 \(\operatorname{Arg}z\) 在 \(G\) 都连续，故
\(\operatorname{Log}z=\log|z|+i\operatorname{Arg}z\) 连续。

(d) 固定 $z_0\in G$，令
\[
w(h)=\operatorname{Log}(z_0+h)-\operatorname{Log}(z_0).
\]
由 (c) 已证主对数连续，$h\to0$ 时有 $w(h)\to0$。
利用指数函数的加法法则以及
$e^{\operatorname{Log}z}=z$，得**精确恒等式**
\[
e^{w(h)}=\frac{z_0+h}{z_0}
=1+\frac{h}{z_0},
\qquad
h=z_0(e^{w(h)}-1).
\]
取 $h\ne0$。若 $w(h)=0$ 则上式给出 $h=0$，矛盾；所以
\[
\frac{\operatorname{Log}(z_0+h)-\operatorname{Log}(z_0)}h
=\frac{w(h)}{z_0(e^{w(h)}-1)}
\longrightarrow\boxed{\frac1{z_0}}.
\]
最后一步只用**此前章节已经知道的指数函数导数**
$\lim_{w\to0}(e^w-1)/w=1$，无需预先假定
$\operatorname{Log}$ 可导，亦无需引用第 8 章才证明的
$\operatorname{Log}(1+w)$ 泰勒展开。
原首轮质检稿使用后续泰勒级数论证本章的主对数可导性，
在按照原著章节先后证明时有**循环论证的风险**，此处已消除。

这不是说主对数在**整条负实轴**也有连续/可导延拓；割线边界不能直接跨越。

## 本批审校范围

已核对原 PDF 第95–97页题11–22的文字、集合条件、共轭上划线及极限点。与 qc-ch04-exercises-01-10.md 合并完成 **第4章 §4.5 全部22题**的独立数学质量检查，不意味着全书正文和图形均已出版级审核。
