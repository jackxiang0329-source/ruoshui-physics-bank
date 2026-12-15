#!/usr/bin/env python3
"""Exercise 3.12: rigorously test a branch-aware cotangent contour summation.

Actual checks:
- 2 finite, fully closed rectangles satisfy the residue theorem.
- 4 independent infinite series versus upward-line contour integrals.
- Positive series truncation remainder obeys the explicit integral-test bound.
- Source contains the exact hypotheses, branch, left-edge sign, and example.

Uses mpmath only. Run from any working directory.
"""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 55
HALF = mp.mpf("0.5")


def g(z, a):
    return 1 / ((z + 1) ** 2 * mp.sqrt(z * z + a * a))


def kernel(z, a):
    return mp.pi * mp.cot(mp.pi * z) * g(z, a)


def line_integral(p, q, a):
    """Contour segment with the complex orientation p -> q."""
    return mp.quad(
        lambda t: kernel(p + (q - p) * t, a) * (q - p),
        [0, 1],
    )


def rectangle_residues(a, n, height):
    """CCW rectangle has precisely the integer poles 1...n."""
    c, r = HALF, mp.mpf(n) + HALF
    t = mp.mpf(height)
    corners = [c - 1j*t, r - 1j*t, r + 1j*t,
               c + 1j*t, c - 1j*t]
    integral = sum(
        line_integral(p, q, a)
        for p, q in zip(corners, corners[1:])
    )
    predicted = sum(g(k, a) for k in range(1, n + 1))
    residue_sum = integral / (2j * mp.pi)
    assert abs(residue_sum - predicted) < mp.mpf("1e-38"), (
        a, n, residue_sum, predicted
    )
    return abs(residue_sum - predicted)


def vertical_integral(a):
    """The contour at Re z=1/2 points UP; the original left edge DOWN."""
    return -mp.quad(
        lambda y: mp.tanh(mp.pi*y) * mp.im(g(HALF + 1j*y, a)),
        [0, 1, 4, 16, mp.inf],
    )


def independent_sum(a):
    return mp.nsum(
        lambda n: 1 / ((n + 1)**2 * mp.sqrt(n*n + a*a)),
        [1, mp.inf],
        method="richardson+shanks",
    )


for a in (mp.mpf(1), mp.mpf(2)):
    err = rectangle_residues(a, 3, 2)
    print("finite CCW rectangle a=", a, "residue error", mp.nstr(err, 6))

for a in map(mp.mpf, ("0.5", "1", "2", "4")):
    lhs = independent_sum(a)
    rhs = vertical_integral(a)
    error = abs(lhs-rhs)
    assert error < mp.mpf("1e-30"), (a, lhs, rhs, error)
    print("branch-aware sum/integral a=", a, "value", mp.nstr(rhs, 32),
          "error", mp.nstr(error, 6))
    n = 20
    partial = sum(g(k, a) for k in range(1, n+1))
    tail = lhs-partial
    assert 0 < tail < 1 / (2*mp.mpf(n)**2), (a, tail)
    print("  certified tail n=20:", mp.nstr(tail, 8),
          "bound", mp.nstr(1/(2*mp.mpf(n)**2), 6))

source = (Path(__file__).resolve().parents[1] /
          "chapters/ch03-problems.tex").read_text(encoding="utf-8")
start = source.index("习题 3.12 含支点级数的完整围道构造")
section = source[start:]
for expected in (
    r"\delta>0",
    r"[-ia,ia]",
    r"\pi\cot(\pi z)",
    r"\Gamma_{N,T}",
    r"\sqrt{z^2+a^2}",
    r"-\frac1{2\pi i}",
    r"\tanh(\pi t)",
    r"\frac1{2N^2}",
    "非原书内容",
):
    assert expected in section, expected
print("PASS: Exercise 3.12 exact finite rectangles, 4 infinite sums, tail bounds and source markers")
