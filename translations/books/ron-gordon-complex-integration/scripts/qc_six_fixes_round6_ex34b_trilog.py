#!/usr/bin/env python3
"""QC6: Chapter 3 Exercise 3.4(b) Fourier-trilogarithm evaluation."""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 70
for a_str in ("1.1", "1.4", "2", "5", "20"):
    a = mp.mpf(a_str)
    b = 1/a
    assert a > 1 and 0 < b < 1
    direct = mp.quad(
        lambda x: x**3*mp.sin(x)/(1+a*a-2*a*mp.cos(x)),
        [0, 1, mp.pi],
    )
    exact = mp.pi**3/a*mp.log(1+b)+6*mp.pi/a*mp.polylog(3,-b)
    assert abs(direct-exact) < mp.mpf("1e-60"), (a_str,direct-exact)
    assert direct > 0
for n in range(1, 16):
    x_cos = mp.quad(lambda x: x*x*mp.cos(n*x),[0,mp.pi])
    assert abs(x_cos-2*mp.pi*(-1)**n/n**2) < mp.mpf("1e-60"), n

root = Path(__file__).resolve().parents[1]
source_path = root / "chapters/ch03-problems.tex"
if source_path.exists():
    source = source_path.read_text(encoding="utf-8")
    start = source.index(r"\textbf{习题 3.4(b) 补充完整解答")
    end = source.index(r"\medskip\noindent\textbf{3.5}",start)
    proof = source[start:end]
    for required in (
        r"\operatorname{Li}_3",
        r"\frac{6\pi}{a}",
        r"\frac{\pi^3}{a}",
        r"\frac{2\pi(-1)^n}{n^2}",
        "绝对一致收敛", "非原书内容",
    ):
        assert required in proof, required
print("PASS QC6 Exercise 3.4(b): five exact integrals and 15 Fourier-moment checks")
