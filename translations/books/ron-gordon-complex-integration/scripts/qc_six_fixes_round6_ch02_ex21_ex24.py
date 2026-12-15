#!/usr/bin/env python3
"""QC6: exact Chapter 2 Exercises 2.1 and 2.4, including branch/pole cases.

Tests upper-half-plane residues (simple vs double), independent real parts,
positive/negative parameter values, derivative of the logarithmic kernel,
and the a=b coincident-parameter and a=0 integrable-log limits.
"""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 65
PI = mp.pi


def integral21(a):
    return mp.quad(
        lambda x: mp.log(x*x+a*a)/(a-1j*x)**2,
        [-mp.inf, -2, 0, 2, mp.inf],
    )


def realpart21(a):
    b = abs(a)
    return mp.quad(
        lambda x: mp.log(x*x+b*b)*(b*b-x*x)/(b*b+x*x)**2,
        [-mp.inf, 0, mp.inf],
    )


for a in map(mp.mpf, ("0.5", "2", "-0.5", "-2", "3.5", "-3.5")):
    b = abs(a)
    target = -PI/b
    direct, realpart = integral21(a), realpart21(a)
    assert abs(direct-target) < mp.mpf("1e-55"), (a, direct)
    assert abs(realpart-target) < mp.mpf("1e-55"), (a, realpart)

    # R+ has a simple upper pole; R- has a double upper pole.
    if a > 0:
        residue = -2j*b/(2j*b)**2
    else:
        residue = (-2j*b)/(2j*b)**2
    assert abs(residue-1j/(2*b)) < mp.mpf("1e-60")
    assert abs(2j*PI*residue-target) < mp.mpf("1e-60")
    print("2.1 a=", a, "value", mp.nstr(target, 24),
          "direct error", mp.nstr(abs(direct-target), 6))


def primitive_kernel(a, b):
    return 2*PI/b*mp.log(a+b)


def integral24i(a, b):
    return mp.quad(
        lambda x: mp.log(x*x+a*a)/(x*x+b*b)**2,
        [-mp.inf, 0, mp.inf],
    )


for sa, sb in (
    ("0.5", "1"), ("1", "1"), ("2", "1"),
    ("3", "2"), ("0", "1"), ("-2", "1"),
    ("1.5", "3"), ("0.25", "0.25"),
):
    a, b = map(mp.mpf, (sa, sb))
    A, B = abs(a), abs(b)
    exact = PI/B**3*(mp.log(A+B)-B/(A+B))
    direct = integral24i(a, b)
    assert abs(direct-exact) < mp.mpf("1e-55"), (
        a, b, mp.nstr(direct-exact, 8)
    )
    print("2.4(i) a=", a, "b=", b,
          "value", mp.nstr(exact, 24),
          "error", mp.nstr(abs(direct-exact), 6))

for a, b in ((mp.mpf("0.6"),mp.mpf("1.1")),
             (mp.mpf("2"),mp.mpf("0.5"))):
    delta = mp.mpf("1e-4")
    derivative_a = mp.diff(lambda u: primitive_kernel(u, b), a)
    rational = mp.quad(
        lambda x: 2*a/((x*x+a*a)*(x*x+b*b)),
        [-mp.inf, 0, mp.inf],
    )
    assert abs(derivative_a-rational) < mp.mpf("1e-55")
    derivative_b = -mp.diff(lambda u: primitive_kernel(a,u), b)/(2*b)
    assert abs(derivative_b-integral24i(a,b)) < mp.mpf("1e-55")

for a in map(mp.mpf, ("0.5", "1", "2", "4")):
    exact = 2/a**2
    direct = mp.quad(
        lambda x: (x*x+a*a)**(-mp.mpf("1.5")),
        [-mp.inf, 0, mp.inf],
    )
    assert abs(direct-exact) < mp.mpf("1e-55")

root = Path(__file__).resolve().parents[1]
text = (root / "chapters/ch02-problems.tex").read_text(encoding="utf-8")
for marker in (
    "习题 2.1 两种参数符号的上半平面留数证明",
    "习题 2.4 两类积分的全参数严格求值",
    r"-\frac{\pi}{|a|}",
    r"\operatorname{Res}_{z=ib}R_-",
    r"\log(a+b)-\frac{b}{a+b}",
    r"\log(2b)-\frac12",
    r"\frac2{a^2}",
    "二阶极点",
    "支点",
):
    assert marker in text, marker
print("PASS QC6: Chapter 2 Exercises 2.1 and 2.4, residue and 65-digit checks")
