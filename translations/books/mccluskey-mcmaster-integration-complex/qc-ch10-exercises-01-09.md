# 第 10 章 §10.6 习题 1–9：独立数学终审

**原文依据：**用户上传的 *Integration with Complex Numbers*（2022）PDF **第 262–263 页**（原书印刷页 249–250），逐题对照仓库 \`chapters/ch10-exercises.tex\`。本文件为独立数学质检稿，**不是原著附带答案，不能冒充作者证明，也未插入译文正文**。本组第 1–9 题的积分均可证明为普通收敛积分（第 7–9 题即使原题称 CPV，也无实轴奇点）。

## 1. 分母次数至少高二次的有理函数

设 \(f=p/q\) 为实有理函数，\(\deg q-\deg p\ge2\)，且 \(q(x)\ne0\) 对实数 \(x\) 成立。因分母在实轴无零点，\(f\) 在每个有限闭区间连续；而无穷远处有 \(|f(x)|=O(|x|^{-2})\)。所以
\[
\int_{-\infty}^{\infty}|f(x)|\,dx<\infty.
\]
三个题设反常积分（两侧半轴及整个实轴）**都绝对收敛**。另外
\[
|a\cos(kx)+b\sin(kx)|\le |a|+|b|,
\]
故乘三角函数之后的三个反常积分亦均绝对收敛。这一结论比题目要求的收敛性更强。

## 2. 单位圆上的积分

对一般的 \(A>|B|\)，作 \(z=e^{i\theta}\)，有
\[
\int_0^{2\pi}\frac{d\theta}{A+B\cos\theta}
=\oint_{|z|=1}\frac{2\,dz}{i(Bz^2+2Az+B)}
=\frac{2\pi}{\sqrt{A^2-B^2}}.
\]
二次分母的两个实根互为倒数，恰有一个在单位圆内；取其留数即可得到公式。令 \(A=17,B=8\)，
\[
\boxed{\int_0^{2\pi}\frac{d\theta}{17+8\cos\theta}=\frac{2\pi}{15}}.
\]

## 3. 四分之一周期上的正弦分母

注意本题不是整周期积分。用 \(t=\tan(\theta/2)\)，\(t\in[0,1]\)，得
\[
\int_0^{\pi/2}\frac{d\theta}{13-5\sin\theta}
=2\int_0^1\frac{dt}{13t^2-10t+13}
=\frac16\left[\arctan\frac23+\arctan\frac5{12}\right]
=\boxed{\frac16\arctan\frac32}.
\]
两角均为正且角度之和小于 \(\pi/2\)，故反正切合并时没有分支歧义。以 SymPy 精确积分交叉确认，数值约为 \(0.163798953874555\)。

## 4. 同时出现正弦和余弦

令 \(R=\sqrt{3^2+(-2)^2}=\sqrt{13}\)，并写
\(3\cos\theta-2\sin\theta=R\cos(\theta+\varphi)\)。由于整周期平移不改变积分，
\[
\int_0^{2\pi}\frac{d\theta}{7+3\cos\theta-2\sin\theta}
=\frac{2\pi}{\sqrt{49-13}}=\boxed{\frac\pi3}.
\]
亦可用第 2 题的单位圆留数方法。

## 5. 实轴上的有理函数

\[
x^4+10x^2+9=(x^2+1)(x^2+9),
\]
其中奇函数 \(-x/((x^2+1)(x^2+9))\) 的全实轴积分为零，偶函数部分
\[
\frac{x^2+2}{(x^2+1)(x^2+9)}
=\frac1{8(x^2+1)}+\frac7{8(x^2+9)}.
\]
因此
\[
\boxed{\int_{-\infty}^{\infty}\frac{x^2-x+2}{x^4+10x^2+9}\,dx
=\frac{5\pi}{12}}.
\]
这道题与第 5 章 §5.7 的习题 3 **相同**，所以复用先前已独立核实的结果，并在这里再次检查了因式分解与收敛性，而不是把同一题算作两个独立数学发现。

## 6. 四次分母上的半轴积分

取 \(a=3\)。利用标准留数积分（或将半轴积分延拓到全实轴）
\[
\int_0^\infty\frac{dx}{x^4+a^4}=\frac{\pi}{2\sqrt2\,a^3},
\qquad
\int_0^\infty\frac{x^2\,dx}{x^4+a^4}=\frac{\pi}{2\sqrt2\,a}.
\]
由于 \(81=3^4\)，
\[
\boxed{\int_0^\infty\frac{x^2+5}{x^4+81}\,dx
=\frac\pi{6\sqrt2}+\frac{5\pi}{54\sqrt2}
=\frac{7\pi}{27\sqrt2}}.
\]
经 SymPy 精确积分核验，等于 \(7\sqrt2\pi/54\)。

## 7. 四次分母的余弦变换

\(z^4+4\) 的上半平面根为 \(1+i,-1+i\)。对
\(e^{iz}/(z^4+4)\) 的两个简单极点使用上半平面半圆围道，且弧上积分随半径增大趋于零。取最终留数和的实部，可得
\[
\boxed{\operatorname{CPV}\int_{-\infty}^{\infty}
\frac{\cos x}{x^4+4}\,dx
=\frac{\pi e^{-1}}4(\cos1+\sin1)}.
\]
本题在无穷远为 \(O(x^{-4})\)，在实轴上无极点，因此**实际上绝对收敛，CPV 与普通积分相同**。数值约 \(0.3992382958112241\)。

## 8. 三个二次因子的分式

部分分式分解为
\[
\frac1{(x^2+1)(x^2+2)(x^2+3)}
=\frac1{2(x^2+1)}-\frac1{x^2+2}+\frac1{2(x^2+3)}.
\]
利用对 \(a>0\) 的半轴余弦积分公式
\[
\int_0^\infty\frac{\cos x}{x^2+a^2}\,dx
=\frac{\pi e^{-a}}{2a},
\]
有
\[
\boxed{\int_0^\infty
\frac{\cos x}{(x^2+1)(x^2+2)(x^2+3)}\,dx
=\frac\pi4\!\left(e^{-1}-\sqrt2\,e^{-\sqrt2}
+\frac{e^{-\sqrt3}}{\sqrt3}\right)}.
\]
严格绝对收敛（尾部 \(O(x^{-6})\)）。数值约 \(0.0991219324827711\)。

## 9. 平方二次因子的余弦积分

对 \(n\in\mathbb N,a>0\)，从
\(\int_\mathbb R \cos(nx)/(x^2+a^2)\,dx=\pi e^{-an}/a\)
对参数 \(a\) 求导（绝对收敛区间内可在积分号下求导）：
\[
\int_{-\infty}^{\infty}\frac{\cos(nx)}{(x^2+a^2)^2}\,dx
=-\frac1{2a}\frac\partial{\partial a}
\left(\frac{\pi e^{-an}}a\right).
\]
于是
\[
\boxed{\operatorname{CPV}\int_{-\infty}^{\infty}
\frac{\cos(nx)}{(x^2+a^2)^2}\,dx
=\frac{\pi}{2a^3}(1+an)e^{-an}}.
\]
仍为普通的**绝对收敛**积分；公式也适用于 \(n=0\)，如果读者将自然数包含零。

## 核验边界

- 已从原 PDF 第262–263页直接读取题目，核对 §10.6 的第1–9题与中文 TeX；数学解答为独立推导。
- 第 3、5、6 题用 SymPy 独立积分核验；第 7–9 题使用 mpmath 与封闭形式数值交叉检查，非绝对误差较大的直接截断积分仅作辅助判断。
- 第 5 题为第5章重复习题，明确去重；本文件不触碰原书题目、公式编号和 TikZ 图。
