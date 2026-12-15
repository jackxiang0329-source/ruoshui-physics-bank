#!/usr/bin/env python3
"""QC6: verify original Exercise 3.8's semi-infinite harmonic strip solution.

Independent checks: direct Fourier integral, residue series, PDE Laplacian,
all three boundary limits, and source presence of the contour proof.
"""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 65


def closed(a, x, y):
    return 2/mp.pi*mp.atan(
        mp.sinh(mp.pi*x/(2*a))/mp.cos(mp.pi*y/(2*a))
    )


cases = (
    ("1", ".5", "0"),
    ("1", "1", ".4"),
    ("2", "1.2", "1.2"),
    ("1", ".25", ".75"),
    ("3", ".2", "0"),
)
for sa, sx, sy in cases:
    a, x, y = map(mp.mpf, (sa, sx, sy))
    assert a > 0 and x > 0 and abs(y) < a
    f = lambda k: (
        mp.sin(k*x)/k*mp.cosh(k*y)/mp.cosh(k*a) if k else x
    )
    original_integral = 2/mp.pi*mp.quad(
        f, [0, 1, 5, 15, 40, 90, 250, 600]
    )
    answer = closed(a, x, y)
    assert abs(original_integral-answer) < mp.mpf("1e-55"), (
        sa, sx, sy, original_integral-answer
    )

    t, v = mp.pi*x/(2*a), mp.pi*y/(2*a)
    z = mp.exp(-t+1j*v)
    derivative = 2/a*mp.re(z/(1+z*z))
    residue_sum = 2/a*mp.fsum(
        (-1)**n*mp.exp(-(2*n+1)*t)*mp.cos((2*n+1)*v)
        for n in range(500)
    )
    assert abs(derivative-residue_sum) < mp.mpf("1e-40"), (
        sa, sx, sy, derivative-residue_sum
    )
    laplacian = (
        mp.diff(lambda X: closed(a, X, y), x, 2)
        + mp.diff(lambda Y: closed(a, x, Y), y, 2)
    )
    assert abs(laplacian) < mp.mpf("1e-55"), (sa, sx, sy, laplacian)

    assert 0 < answer < 1
    assert abs(closed(a, mp.mpf("1e-30"), y)) < mp.mpf("1e-26")
    assert abs(closed(a, x, a-mp.mpf("1e-30"))-1) < mp.mpf("1e-26")
    assert abs(closed(a, x, -a+mp.mpf("1e-30"))-1) < mp.mpf("1e-26")
    assert abs(closed(a, 100*a, y)-1) < mp.mpf("1e-50")
    print(
        "case", sa, sx, sy,
        "closed", mp.nstr(answer, 18),
        "integral_error", mp.nstr(original_integral-answer, 5),
    )

root = Path(__file__).resolve().parents[1]
source_path = root / "chapters/ch03-problems.tex"
if source_path.is_file():
    source = source_path.read_text(encoding="utf-8")
    start = source.index(r"\textbf{习题 3.8 补充完整解答")
    end = source.index(r"\medskip\noindent\textbf{3.9}", start)
    proof = source[start:end]
    for expected in (
        r"\operatorname{Res}_{z=z_n}F(z)",
        r"\frac2a\sum_{n=0}^{\infty}",
        r"\operatorname{Re}\arctan",
        r"\frac{\sinh(\pi x/(2a))}",
        r"\cos(\pi y/(2a))",
        "角点",
        "绝对收敛",
        "非原书内容",
    ):
        assert expected in proof, expected

print("PASS QC6 Exercise 3.8: contour, Fourier integral, PDE and boundary values")
