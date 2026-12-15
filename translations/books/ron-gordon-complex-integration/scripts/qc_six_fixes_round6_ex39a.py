#!/usr/bin/env python3
"""QC6 Exercise 3.9(a): branch-cut jump contour and no-extra-poles proof."""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 70
pi = mp.pi


def original_integral():
    return mp.quad(
        lambda x: (mp.coth(x)**2-1)
        /((mp.coth(x)+x)**2+pi**2/4),
        [0, 1, 5, 20, mp.inf],
    )


def transformed_integral():
    return mp.quad(
        lambda x: 1/(
            (1+x*mp.atanh(x))**2+(pi*x/2)**2
        ),
        [0, 1],
    )


I0 = transformed_integral()
I1 = original_integral()
assert abs(I0-mp.mpf("0.5")) < mp.mpf("1e-60")
assert abs(I1-I0) < mp.mpf("1e-60")


def F(z):
    return 1/(z*(1+z*mp.atanh(1/z)))


# The Laurent coefficient 1/(2z) fixes every outer-circle integral
# for R>1. Numerically check the contour itself at several radii.
for radius in (2, 4, 8, 16):
    outer = mp.quad(
        lambda theta: F(radius*mp.exp(1j*theta))
        *1j*radius*mp.exp(1j*theta),
        [0, pi/2, pi, 3*pi/2, 2*pi],
    )
    assert abs(outer-1j*pi) < mp.mpf("1e-55"), (radius, outer)


# Verify the boundary jump F_+(x)-F_-(x)=i*pi/D(x).
eps = mp.mpf("1e-60")
for x in map(mp.mpf, ("0.1", "0.3", "0.5", "0.7", "0.9")):
    upper = F(mp.mpc(x, eps))
    lower = F(mp.mpc(x, -eps))
    D = (1+x*mp.atanh(x))**2+(pi*x/2)**2
    assert abs((upper-lower)-1j*pi/D) < mp.mpf("1e-55"), x


# Independent Stieltjes representation:
# artanh(w)/w = integral_0^1 du/(1-q*u^2), q=w^2.
# For nonreal q, its imaginary part has the sign of Im(q);
# for real q<1 it is positive. Hence it cannot equal -1.
for q in (
    mp.mpc("0.4", "0.8"),
    mp.mpc("2.0", "0.3"),
    mp.mpc("-1.0", "3.0"),
    mp.mpc("0.2", "-0.9"),
):
    stieltjes = mp.quad(lambda u: 1/(1-q*u*u), [0, 1])
    assert mp.im(stieltjes)*mp.im(q) > 0
    assert abs(1+stieltjes) > 1
for q in (mp.mpf("-4"), mp.mpf("-0.2"), mp.mpf("0"), mp.mpf("0.8")):
    stieltjes = mp.quad(lambda u: 1/(1-q*u*u), [0, 1])
    assert stieltjes > 0
    assert 1+stieltjes > 1


# The two lips over [-1,1] contribute 2*pi*i*I; the two
# clockwise indentations at zero contribute -2*pi*i.
jump = 2j*pi*I0
indent = -2j*pi
outer = 1j*pi
assert abs(outer+jump+indent) < mp.mpf("1e-60")

root = Path(__file__).resolve().parents[1]
chapter = root/"chapters/ch03-problems.tex"
text = chapter.read_text(encoding="utf-8")
start = text.index(r"\textbf{习题 3.9(a) 支割线跳跃积分与唯一极点的完整解答")
end = text.index(r"\medskip\noindent\textbf{3.10}", start)
proof = text[start:end]
for required in (
    r"\operatorname{artanh}(1/z)",
    r"\operatorname{Im}q",
    r"F_+(x)-F_-(x)",
    r"-2\pi i",
    r"\pi i+2\pi i I-2\pi i",
    r"\frac12",
    "Stieltjes",
    "非原书内容",
):
    assert required in proof, required

print("PASS QC6 Exercise 3.9(a): original/transformed integral = 1/2")
print("PASS: four outer-circle integrals equal pi*i")
print("PASS: five branch-cut jumps match the real integrand")
print("PASS: Stieltjes sign argument excludes every other pole")
print("PASS: contour balance outer + cut + indentations = 0")
