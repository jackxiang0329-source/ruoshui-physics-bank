#!/usr/bin/env python3
"""Exercise 3.7: all-order logarithmic moments and exact cot-polynomial recurrence."""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 60


def next_poly(poly):
    # For R(t)=sum a_k t^k:
    # R_{new}(t) = -t R(t) - (1+t^2) R'(t).
    out = {}
    for k, coeff in poly.items():
        out[k+1] = out.get(k+1, 0) - coeff
        if k:
            out[k-1] = out.get(k-1, 0) - k*coeff
            out[k+1] = out.get(k+1, 0) - k*coeff
    return {degree: coeff for degree, coeff in out.items() if coeff}


polynomials = [{0: 1}]
for i in range(5):
    polynomials.append(next_poly(polynomials[-1]))
assert polynomials[:5] == [
    {0: 1}, {1: -1}, {0: 1, 2: 2},
    {1: -5, 3: -6}, {0: 5, 2: 28, 4: 24},
]


def poly_value(poly, t):
    return sum(coeff*t**k for k, coeff in poly.items())


max_error = mp.mpf(0)
for n_text, m_text in (("3", "0"), ("5", "1"), ("2.5", "-0.2")):
    n = mp.mpf(n_text)
    power = mp.mpf(m_text)
    assert n > power+1 > 0
    theta = mp.pi*(power+1)/n
    for k in range(4):
        integrand = lambda x: x**power*mp.log(x)**k/(1+x**n)
        actual = mp.quad(integrand, [0, 1, mp.inf])
        expected = (mp.pi/n)**(k+1)*mp.csc(theta) * (
            poly_value(polynomials[k], mp.cot(theta))
        )
        diff = abs(actual-expected)
        assert diff < mp.mpf("1e-40"), (n, power, k, diff)
        max_error = max(max_error, diff)
        print("n=", n, "m=", power, "k=", k,
              "absolute error=", mp.nstr(diff, 8))

source_path = Path(__file__).resolve().parents[1] / "chapters/ch03-problems.tex"
source = source_path.read_text(encoding="utf-8")
start = source.index("习题 3.7 任意非负整数阶对数矩的递推闭式")
end = source.index(r"\medskip\noindent\textbf{3.8}", start)
section = source[start:end]
for marker in (
    r"R_0(t)=1",
    r"R_{k+1}(t)",
    r"\csc\theta",
    r"\cot\theta",
    r"\log^2x",
    r"\log^3x",
    r"-1+\eta\le m\le n-1-\eta",
):
    assert marker in section, marker

print("PASS: exact polynomial recurrence through order 5; 12 real integrals")
print("maximum observed absolute error:", mp.nstr(max_error, 8))
