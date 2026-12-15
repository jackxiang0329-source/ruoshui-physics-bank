# 第 2 章 §2.5 习题 10–17：复数列、级数、双曲函数与原书勘误

**原文依据：**原书PDF第52–53页（印刷页39–40），与 \`chapters/ch02-exercises.tex\` 逐题比对。本文件是**独立数学质检与证明**，不是作者提供的习题解答，不修改原题编号或原书原印公式。

## 10. 复数列的博尔查诺–魏尔斯特拉斯定理

设有界复数列 \(z_n=x_n+iy_n\)，那么 \((x_n)\)、\((y_n)\) 都有界。先由实数列的博尔查诺–魏尔斯特拉斯定理从 \((x_n)\) 提取收敛子列 \(x_{n_k}\to x\)；在相同指标的 \((y_{n_k})\) 中再提取收敛子列 \(y_{n_{k_j}}\to y\)。作为已收敛数列的子列，\(x_{n_{k_j}}\to x\) 仍成立。故
\[
z_{n_{k_j}}\longrightarrow x+iy.
\]
必须进行**两次嵌套子列提取**，不能分别提取实部和虚部子列后直接拼接不同的指标。

## 11. 三个复数列极限

(a) 最高次数同除：
\[
\boxed{\lim_{n\to\infty}
\left(\frac{3n^2-2n+5}{n^2+4}+\frac{n^3}{n^3-6}i\right)=3+i}.
\]

(b) \(12+5i\) 的模是13，取其正主辐角
\(\varphi=\arctan(5/12)\in(0,\pi/2)\)。具有**最小正辐角**的 \(n\) 次根是
\[
w_n=13^{1/n}e^{i\varphi/n}.
\]
模趋于1，辐角趋于0，故 \(\boxed{\lim w_n=1}\)。注意不能误选负角或把辐角除以一个错误的 \(n+1\)。

(c) \(|(5+7i)/9|=\sqrt{74}/9<1\)，因此
\[
\boxed{\lim_{n\to\infty}\left(\frac{5+7i}{9}\right)^n=0}.
\]

## 12. 两个幂级数的求和

当 \(|z|<1\)，几何级数可逐项求导：
\[
\sum_{n=1}^\infty nz^{n-1}
=\frac1{(1-z)^2}.
\]
因此 (a) \(\boxed{(1-z)^{-2}}\)。

再用三次求导（或二项式定理）
\[
(1-z)^{-4}=\sum_{k=0}^\infty\binom{k+3}{3}z^k
=\sum_{k=0}^\infty\frac{(k+1)(k+2)(k+3)}6z^k,
\]
故 (b) \(\boxed{(1-z)^{-4}}\)。逐项求导只在开单位圆盘内使用，符合题目条件。

## 13. 双曲函数的六组恒等式

由
\[
\sinh t=(e^t-e^{-t})/2,\qquad\cosh t=(e^t+e^{-t})/2
\]
直接求导得 \(\sinh'=\cosh,\ \cosh'=\sinh\)。
代入 \(it\) 并使用欧拉公式，得
\[
\cosh(it)=\cos t,\quad
\cos(it)=\cosh t,\quad
\sinh(it)=i\sin t,\quad
\sin(it)=i\sinh t.
\]
其余三式由指数函数加法公式或代数展开：
\[
\boxed{\cosh^2t-\sinh^2t=1,\quad
\sinh(2t)=2\sinh t\cosh t,\quad
\cosh(2t)=\cosh^2t+\sinh^2t}.
\]
这些式子对复数 \(t\) 依然成立，不能只在实变量上做三角形几何证明。

## 14. 多倍角多项式与偶次幂变换

用棣莫弗公式取实部、虚部，可得
\[
\boxed{\cos5\theta=16c^5-20c^3+5c,\quad c=\cos\theta},
\]
\[
\boxed{\sin7\theta=7s-56s^3+112s^5-64s^7,\quad s=\sin\theta}.
\]
利用平方降幂 \(\sin^2\theta=(1-\cos2\theta)/2\)：
\[
\boxed{\sin^4\theta=\frac18\cos4\theta-\frac12\cos2\theta+\frac38},
\]
故原题所需 \(a=1/8,b=-1/2,c=3/8\)。类似地
\[
\boxed{\cos^6\theta=\frac1{32}\cos6\theta
+\frac6{32}\cos4\theta+\frac{15}{32}\cos2\theta+\frac{10}{32}}.
\]
将 \(z=e^{i\theta}\) 代入
\(z^n+z^{-n}=2\cos(n\theta)\) 和
\(z^n-z^{-n}=2i\sin(n\theta)\)，全部结果可由二项式展开逐项得到。

## 15. 根的和与原书题15(c)的确定错误

(a) 若 \(p(t)=a_n\prod_{j=1}^n(t-t_j)\)，比较 \(t^{n-1}\) 系数：
\[
\boxed{\sum_{j=1}^nt_j=-a_{n-1}/a_n}.
\]

(b) 非零 \(w=re^{i\theta}\) 的 \(n\) 个不同 n 次根为
\(r^{1/n}e^{i(\theta+2\pi k)/n}\)，\(0\le k<n\)。对于 \(n\ge2\)，根的和等于
\[
r^{1/n}e^{i\theta/n}\frac{1-e^{2\pi i}}{1-e^{2\pi i/n}}=\boxed0.
\]

(c) **原著第53页印成**
\[
\sum_{k=1}^{16}\sin\frac{k\pi}{17}=0,
\]
但这是**错误命题**，因为每项严格为正。事实上利用有限正弦和公式
\[
\sum_{k=1}^n\sin(k\theta)
=\frac{\sin(n\theta/2)\sin((n+1)\theta/2)}{\sin(\theta/2)}
\]
在 \(n=16,\theta=\pi/17\) 处，得到
\[
\boxed{\sum_{k=1}^{16}\sin\frac{k\pi}{17}
=\cot\frac{\pi}{34}\approx10.79171865726158\ne0}.
\]
题 (b) 可以正确推出的是
\(\sum_{k=1}^{16}\sin(2k\pi/17)=0\)，但**不能悄悄将原题 \(\pi/17\) 改成 \(2\pi/17\)**。原始错误须保留在勘误记录中，出版社正式勘误尚未核实。

(d) 配对 \(k\) 和 \(17-k\)：
\[
\cos\frac{(17-k)\pi}{17}
=\cos\left(\pi-\frac{k\pi}{17}\right)
=-\cos\frac{k\pi}{17}.
\]
故
\[
\boxed{\sum_{k=1}^{16}\cos\frac{k\pi}{17}=0}.
\]
值得强调：**原书 (d) 的答案确实为0，而 (c) 的正弦和不为0**。二者不能混淆。

## 16. 幂级数柯西乘积到七次项

在复数的全平面收敛幂级数意义下，
\[
\sin z=z-\frac{z^3}{3!}+\frac{z^5}{5!}-\frac{z^7}{7!}+\cdots,
\quad
\cos z=1-\frac{z^2}{2!}+\frac{z^4}{4!}-\frac{z^6}{6!}+\cdots.
\]
直接柯西乘积给
\[
\boxed{\sin z\cos z
=z-\frac23z^3+\frac2{15}z^5-\frac4{315}z^7+O(z^9)}.
\]
另一方面
\[
\frac12\sin2z
=z-\frac23z^3+\frac2{15}z^5-\frac4{315}z^7+O(z^9),
\]
所以得到原题所要求的至少到 \(z^7\) 项的部分证据。完整恒等式还可用指数函数证明；不得把有限阶比对冒称为完整恒等证明。

## 17. 复指数幂级数的乘积

由于 \(e^z=\sum_{j=0}^\infty z^j/j!\) 与
\(e^w=\sum_{k=0}^\infty w^k/k!\) 对任意复数绝对收敛，其双重级数可以按总次数重排：
\[
\begin{aligned}
e^ze^w
&=\sum_{n=0}^\infty\sum_{j=0}^n\frac{z^jw^{n-j}}{j!(n-j)!}\\
&=\sum_{n=0}^\infty\frac1{n!}
\sum_{j=0}^n\binom nj z^jw^{n-j}
=\sum_{n=0}^\infty\frac{(z+w)^n}{n!}\\
&=\boxed{e^{z+w}}.
\end{aligned}
\]
这里的换序依据是绝对收敛，并且第二行明确使用二项式定理。

## 核验边界

- 已从原PDF第52–53页核对题10–17的全部原印文字；尤其题15(c) **确认不是纯文本抽取错误**，原书命题本身有误。
- 题14的三角恒等式与题15(c)的正确正弦和值已用SymPy精确/高精度交叉检查。
- 本文件与 qc-ch02-exercises-01-09.md 合计覆盖原书第2章17道习题，属于独立证明档而非新增译文。全书其他章节、全部TikZ图及出版排版仍需后续严格终审。
