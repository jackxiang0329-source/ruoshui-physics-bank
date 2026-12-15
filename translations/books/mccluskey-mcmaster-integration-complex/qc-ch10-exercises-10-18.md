# 第 10 章 §10.6 习题 10–18：主值、矩形与扇形围道

**原文依据：**本聊天上传的 McCluskey–McMaster 原 PDF **第263–264页**（原书印刷页250–251），逐题对照 chapters/ch10-exercises.tex。以下是**独立数学质量审查及解题推导**，不是原著提供的答案，未编入初译正文。对主值、通常反常收敛、在实轴上的极点、复围道缩进方向分别明确约定。

## 10. 六次多项式与正弦积分

令 \(F(z)=z^5e^{iz}/(z^6+64)\)。上半平面三个简单极点为
\[
z_1=\sqrt3+i,\qquad z_2=2i,\qquad z_3=-\sqrt3+i
\]
（模均为2）；在任一极点 \(z_k\) 有
\[
\operatorname{Res}(F,z_k)=\frac{z_k^5e^{iz_k}}{6z_k^5}=\frac{e^{iz_k}}6.
\]
对上半平面半圆应用含 \(e^{iz}\) 的若尔当型估计（避开极点半径），弧积分趋于零。实部 \(\int_{\mathbb R}x^5\cos x/(x^6+64)\,dx=0\)（奇函数），虚部为原题被积函数，故
\[
\boxed{
\operatorname{CPV}\int_{-\infty}^{\infty}\frac{x^5\sin x}{x^6+64}\,dx
=\frac\pi3\left(2e^{-1}\cos\sqrt3+e^{-2}\right).
}
\]
数值约 \(0.0180163886501914\)。函数无实极点；各半轴的尾部与 \(\sin x/x\) 同阶，按狄利克雷判别法**通常条件收敛**，不是绝对收敛。教材写 CPV 并不表示有实轴奇点。

## 11. 平移有理函数的两个三角积分

在上半平面取
\[
F(z)=\frac{ze^{3iz}}{z^2+4z+5}
=\frac{ze^{3iz}}{(z+2-i)(z+2+i)}.
\]
唯一上半平面极点 \(a=-2+i\)，留数 \(ae^{3ia}/(2i)\)；因 \(e^{3iz}\) 在上半平面指数衰减，围道积分等于
\[
2\pi i\operatorname{Res}(F,a)
=\pi(-2+i)e^{-3}e^{-6i}.
\]
分别取实部、虚部：
\[
\boxed{
\operatorname{CPV}\int_{-\infty}^{\infty}
\frac{x\cos(3x)}{x^2+4x+5}\,dx
=\pi e^{-3}(\sin6-2\cos6),
}
\]
\[
\boxed{
\operatorname{CPV}\int_{-\infty}^{\infty}
\frac{x\sin(3x)}{x^2+4x+5}\,dx
=\pi e^{-3}(\cos6+2\sin6).
}
\]
数值分别约 \(-0.344065361078\)、\(0.0627737546014\)。分母实轴严格为正；两积分在 \(\pm\infty\) 各自通常**条件收敛**（乘有界振荡因子后尾部 \(O(1/x)\)）。

## 12. \(x=1\) 处真正需要主值

设 \(H(z)=ze^{iz}/(1-z^4)\)。上半平面唯一非实极点是 \(i\)，留数为 \(e^{-1}/4\)。实轴上的 \(z=\pm1\) 是简单极点，留数分别为
\[
\operatorname{Res}(H,1)=-\frac{e^i}{4},\qquad
\operatorname{Res}(H,-1)=-\frac{e^{-i}}4.
\]
从实轴向**上方**作半圆凹口绕开两个实极点，应用留数定理得到
\[
\operatorname{CPV}\int_{-\infty}^{\infty}
\frac{xe^{ix}}{1-x^4}\,dx
=2\pi i\frac{e^{-1}}4
+i\pi\left(-\frac{e^i+e^{-i}}4\right)
=\frac{\pi i}{2}(e^{-1}-\cos1).
\]
实部为奇函数积分0，虚部为原题正半轴积分的2倍，故
\[
\boxed{
\operatorname{CPV}\int_0^\infty\frac{x\sin x}{1-x^4}\,dx
=\frac\pi4(e^{-1}-\cos1)
\approx-0.135420601260513.
}
\]
此处在 \(x=1\) 的左右两侧各自积分发散，**只存在对称截断的 CPV**。已以 \(\varepsilon=10^{-3},10^{-4}\) 的两侧独立数值积分检查极限趋向上述结果。

## 13. 正弦积分居然等于零

原分母 \(x^4+8x^2+16=(x^2+4)^2\)。上半平面仅有二阶极点 \(2i\)。对
\[
H(z)=\frac{z^3e^{iz}}{(z^2+4)^2}
\]
在 \(2i\) 的留数，依二阶极点公式为
\[
\left.\frac d{dz}
\frac{z^3e^{iz}}{(z+2i)^2}\right|_{z=2i}.
\]
被求导函数在该点非零，其对数导数为
\(3/z+i-2/(z+2i)\)；代入 \(z=2i\) 恰等于
\(-3i/2+i+i/2=0\)。故整个实轴上的复积分为零。实部是奇函数积分0，虚部是所求半轴积分的2倍，所以
\[
\boxed{\int_0^\infty\frac{x^3\sin x}{x^4+8x^2+16}\,dx=0}.
\]
该积分没有实轴奇点，在无穷远处近似 \(\sin x/x\)，两侧条件收敛；不能仅因数值截断近似非零就否认解析结论。SymPy 对上述导数在 \(2i\) 的值独立验证为0。

## 14. 两个实轴奇点的主值：明确处理倒数换元的截断误差

令 \(x=7t\)，有
\[
\operatorname{CPV}\int_{-\infty}^{\infty}
\frac{x^2}{2401-x^4}\,dx
=\frac2{7}\operatorname{CPV}\int_0^\infty
\frac{t^2}{1-t^4}\,dt.
\]
分母在 \(t=1\) 有简单零点。为严格保留原变量的对称挖孔，令
\[
I_\epsilon=\int_0^{1-\epsilon}\frac{t^2}{1-t^4}\,dt
+\int_{1+\epsilon}^{\infty}\frac{t^2}{1-t^4}\,dt.
\]
在第二项作 \(u=1/t\)，得到
\[
I_\epsilon=
\int_0^{1-\epsilon}\frac{t^2}{1-t^4}\,dt
-\int_0^{1/(1+\epsilon)}\frac{du}{1-u^4}.
\]
记 \(a_\epsilon=1/(1+\epsilon)\)、\(b_\epsilon=1-\epsilon\)，则
\[
a_\epsilon-b_\epsilon=\frac{\epsilon^2}{1+\epsilon}.
\]
于是
\[
I_\epsilon
=-\int_0^{b_\epsilon}\frac{dt}{1+t^2}
-\int_{b_\epsilon}^{a_\epsilon}\frac{du}{1-u^4}.
\]
第二项趋于零，因为
\[
0\le\int_{b_\epsilon}^{a_\epsilon}\frac{du}{1-u^4}
\le\frac{a_\epsilon-b_\epsilon}{1-a_\epsilon^4}
=O(\epsilon)\longrightarrow0.
\]
所以
\[
\operatorname{CPV}\int_0^\infty\frac{t^2}{1-t^4}\,dt
=-\int_0^1\frac{dt}{1+t^2}=-\frac{\pi}{4},
\]
从而
\[
\boxed{\operatorname{CPV}\int_{-\infty}^{\infty}
\frac{x^2}{2401-x^4}\,dx=-\frac{\pi}{14}.}
\]
这里必须在 \(x=-7\) 与 \(x=7\) **分别对称挖孔**；通常的反常积分在两处均发散。

## 15. 唯一实极点与另外两个上半平面极点

令
\[
H(z)=\frac{z}{(z^3-8)(z^2+9)}.
\]
有限极点为 \(2,-1\pm\sqrt3\,i,\pm3i\)，其中 \(2\) 是**实轴上的简单极点**。独立留数计算得
\[
\operatorname{Res}(H,2)=\frac1{78},\quad
\operatorname{Res}(H,3i)=-\frac4{793}+\frac{27i}{1586},
\]
\[
\operatorname{Res}(H,-1+\sqrt3\,i)
=-\frac1{732}-\frac{3\sqrt3}{244}\,i.
\]
由上半平面大半圆、在 \(z=2\) 处向上凹入的标准主值公式
\[
\operatorname{CPV}\int_{\mathbb R}H(x)\,dx
=2\pi i\sum_{\operatorname{Im}a>0}\operatorname{Res}(H,a)
+i\pi\operatorname{Res}(H,2),
\]
取代数简化得到纯实值
\[
\boxed{
\operatorname{CPV}\int_{-\infty}^\infty
\frac{x}{(x^3-8)(x^2+9)}\,dx
=\frac{3\pi(13\sqrt3-18)}{1586}
\approx0.0268401780085464.
}
\]
此式在 \(x=2\) 的通常反常积分发散，CPV 采用同一个 \(\varepsilon\) 在2左右挖孔。SymPy 检查了全部留数与最终代数化简，独立的 \(\varepsilon\downarrow0\) 数值积分也趋于上述值。

## 16. 矩形围道上的双曲余弦积分

沿原题矩形 \(-R\to R\to R+i\pi\to-R+i\pi\to-R\)，考察
\(f(z)=e^{iz}/\cosh z\)。带内唯一极点 \(z=i\pi/2\)，其留数为
\(\operatorname{Res}(f,i\pi/2)=e^{-\pi/2}/i\)，故总积分为
\(2\pi e^{-\pi/2}\)。
由于
\[
f(x+i\pi)=-e^{-\pi}f(x),
\]
且上边方向与下边相反，两条水平边积分之和为
\((1+e^{-\pi})\int_{-R}^R f(x)\,dx\)。
两竖边绝对值随 \(R\to\infty\) 指数趋于零。因此
\[
\int_{-\infty}^{\infty}\frac{e^{ix}}{\cosh x}\,dx
=\frac{2\pi e^{-\pi/2}}{1+e^{-\pi}}
=\frac{\pi}{\cosh(\pi/2)}.
\]
取实部并由偶性取一半，得
\[
\boxed{\operatorname{CPV}\int_0^\infty\frac{\cos x}{\cosh x}\,dx
=\frac{\pi}{2\cosh(\pi/2)}\approx0.626020165626074.}
\]
原题虽然称 CPV，但由于 \(1/\cosh x\) 指数衰减，**普通积分已绝对收敛**。原书给出的矩形顶点次序从 \(R\) 出发，但与这里所写路径只差起始点循环平移，不改变围道或方向。

## 17. 上边界凹口与 \(x/(2\sinh x)\)

原题取 \(f(z)=ze^z/(e^{2z}-1)=z/(2\sinh z)\)，并在矩形上边的 \(z=\pi i\) 作凹口；\(z=0\) 处因分子分母同为一阶零点，**可去且取延拓值 \(1/2\)**。按原题可用矩形围道的主值论证。
这里另给一个**完全独立**、不依赖边界缩进方向的级数交叉检验：
对 \(x>0\)，
\[
\frac{x e^x}{e^{2x}-1}
=\frac{x e^{-x}}{1-e^{-2x}}
=\sum_{k=0}^{\infty}x e^{-(2k+1)x}.
\]
由正项 Tonelli 定理交换和积分，
\[
\int_0^\infty\frac{x e^x}{e^{2x}-1}\,dx
=\sum_{k=0}^{\infty}\frac1{(2k+1)^2}
=\frac{\pi^2}{8}.
\]
原实轴被积函数 \(x/(2\sinh x)\) 为偶函数，在0取连续延拓值 \(1/2\)，两端指数衰减，因此
\[
\boxed{
\operatorname{CPV}\int_{-\infty}^{\infty}
\frac{x e^x}{e^{2x}-1}\,dx=\frac{\pi^2}{4}.
}
\]
这里不应误以为实轴有不可去的奇点：**该积分实际上绝对收敛**。

### 第二轮补强：严格按照原题给定的凹口矩形围道计算

原题PDF第264页指定矩形顶点为
$R,\ R+\pi i,\ -R+\pi i,\ -R$，按此顺序及底边返回
$R$，方向为**逆时针**。在其上边 $z=\pi i$ 处遇到
$f(z)=z/(2\sinh z)$ 的简单极点，需要在**矩形内部一侧**
作一个半径为 $\varepsilon$ 的**向下半圆凹口**，这样绕开该极点；
$z=0$ 处可去，令 $f(0)=1/2$。矩形内的开带
$0<\operatorname{Im}z<\pi$ 没有其他极点，
因而缩进后的闭围道内部正则，积分为零。

1. 两条竖边满足
   $|f(\pm R+iy)|=O((R+\pi)e^{-R})$，$0\le y\le\pi$，
   所以竖边积分随 $R\to\infty$ 趋零。
2. 对直上边（除去 $|\operatorname{Re}z|<\varepsilon$
   的凹口段）有**精确恒等式**
   \[
   f(x+\pi i)=-\frac{x+\pi i}{2\sinh x}
   =-f(x)-\frac{\pi i}{2\sinh x}.
   \]
   该上边从 $x=R$ 向 $x=-R$ 走，
   因此其两段直线积分趋于
   \[
   \int_{-R}^{R}f(x)\,dx+
   \frac{\pi i}{2}
     \operatorname{CPV}\int_{-R}^{R}\frac{dx}{\sinh x}
   =\int_{-R}^{R}f(x)\,dx,
   \]
   因为 $1/\sinh x$ 是奇函数，两个对称截断积分恰好抵消，
   而 $f$ 在0连续。
3. 上边凹口由右向左经过下半圆：
   $z=\pi i+\varepsilon e^{i\theta}$，
   $\theta:0\to-\pi$。在 $z=\pi i$ 的留数是
   \[
   \operatorname{Res}(f,\pi i)
    =\frac{\pi i}{2\cosh(\pi i)}
    =-\frac{\pi i}{2}.
   \]
   因此凹口对积分的贡献趋于
   \[
   -\pi i\,\operatorname{Res}(f,\pi i)
   =-\frac{\pi^2}{2}.
   \]
   **必须用向下凹口的顺时针半圈；若弄反方向，
   会得到错误的符号。**

令 $R\to\infty$、$\varepsilon\downarrow0$，
把底边、上边、竖边及凹口四项相加，由柯西定理得
\[
0=I+I+0-\frac{\pi^2}{2},
\quad I=\int_{-\infty}^{\infty}\frac{x}{2\sinh x}\,dx,
\]
所以再次严格得到
\[
\boxed{I=\frac{\pi^2}{4}}.
\]
这一步补上了首轮解答**没有完整重现原题指定围道方法**
的缺口。所给数学方向、留数、直边关系及估计已单独核对；
但原著配图本身仍需要逐像素/逐元素的版式校样，
不能把上述围道证明等同于原图完成一对一复刻。

## 18. \(\pi/6\) 扇形与复高斯积分

原题要证明
\[
\cos(\pi/6)\int_0^\infty e^{-x^2}\,dx
=\int_0^\infty e^{-t^2/2}
\cos\!\left(\frac{\sqrt3t^2}{2}\right)\,dt.
\]
对整函数 \(e^{-z^2}\) 在由正实轴与倾角 \(\pi/6\) 的射线围成的扇形内积分；因弧上
\(|e^{-z^2}|=e^{-R^2\cos(2\theta)}\)，而
\(\cos2\theta\ge1/2\)（\(0\le\theta\le\pi/6\)），弧积分趋于0。
沿斜射线令 \(z=t e^{i\pi/6}\)，有
\[
e^{-z^2}=e^{-t^2 e^{i\pi/3}}
=e^{-t^2/2}\!\left(\cos\frac{\sqrt3t^2}{2}
-i\sin\frac{\sqrt3t^2}{2}\right).
\]
围道积分为0说明
\[
\int_0^\infty e^{-t^2e^{i\pi/3}}\,dt
=e^{-i\pi/6}\int_0^\infty e^{-x^2}\,dx.
\]
**对这个已旋转到等号右侧的式子取实部**，才得到题中恒等式（不能直接对未移项的 \(e^{i\pi/6}\) 乘积取实部）。因此
\[
\boxed{
\int_0^\infty e^{-t^2/2}
\cos\!\left(\frac{\sqrt3t^2}{2}\right)\,dt
=\frac{\sqrt3}{2}\cdot\frac{\sqrt\pi}{2}
=\frac{\sqrt{3\pi}}4
\approx0.767495030959866.
}
\]
由于模至多 \(e^{-t^2/2}\)，原积分**绝对收敛**，其 CPV 与普通积分无区别。原书扇形边界和衰减条件已经在此明确给出。

## 本批核验与剩余边界

- 原 PDF 263–264页的习题10–18已与译稿逐题对照；与 qc-ch10-exercises-01-09.md 合并后，本章 §10.6 **18道习题全部**有独立解题核验稿。
- 用 SymPy 独立计算题 11、13、15 的留数或解析式；mpmath 数值验证题 12、14、15、16–18。上述数值检验只作为独立交叉检查，不能替代符号论证。
- 第17题原书围道上边凹口的**逐图精确重建**仍未在此完成，文件只独立验证积分值；全书完整数学/插图/版式出版级终审亦未完成。
