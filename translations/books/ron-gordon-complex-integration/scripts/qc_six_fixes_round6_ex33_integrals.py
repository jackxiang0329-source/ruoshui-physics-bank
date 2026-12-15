#!/usr/bin/env python3
"""QC6: Chapter 3 Exercise 3.3(a,b) independent high-precision integral audit."""
from pathlib import Path
import mpmath as mp

mp.mp.dps = 80
for p_string, x_string in (("0.25", "0.3"), ("0.5", "1"), ("0.75", "5")):
    p, x = mp.mpf(p_string), mp.mpf(x_string)
    assert 0 < p < 1 and x > 0
    analytic = mp.pi*x**p / (p*mp.sin(mp.pi*p))
    via_beta = x**p/p * mp.beta(1-p, p)
    assert abs(analytic-via_beta) < mp.mpf("1e-70")
    direct = mp.quad(
        lambda t: t**(-p-1)*mp.log(1+x*t),
        [0, mp.mpf("0.1"), 1, 10, mp.inf],
    )
    assert abs(direct-analytic) < mp.mpf("1e-15"), (
        p_string, x_string, direct-analytic
    )

rational = lambda u: 3*u*u/((1+u)*(1+u**3))
partial = lambda u: u/(u*u-u+1) - 1/(u+1) + 1/(u+1)**2
primitive = lambda u: (
    mp.log(u*u-u+1)/2 - mp.log(1+u)
    + mp.atan((2*u-1)/mp.sqrt(3))/mp.sqrt(3) - 1/(1+u)
)
for us in ("0.1", "0.4", "1", "3", "10"):
    u = mp.mpf(us)
    assert abs(rational(u)-partial(u)) < mp.mpf("1e-70")
    assert abs(mp.diff(primitive,u)-rational(u)) < mp.mpf("1e-70")
value = mp.quad(lambda t: mp.log(1+t**3)/(1+t)**2,[0,1,mp.inf])
exact = 1 + 2*mp.pi/(3*mp.sqrt(3))
assert abs(value-exact) < mp.mpf("1e-70")

root = Path(__file__).resolve().parents[1]
source_path = root / "chapters/ch03-problems.tex"
if source_path.exists():
    source = source_path.read_text(encoding="utf-8")
    start = source.index(r"\textbf{习题 3.3(a)、(b) 补充完整解答")
    end = source.index(r"\medskip\noindent\textbf{3.4}",start)
    proof = source[start:end]
    for required in (
        r"\frac{\pi x^p}{p\sin(\pi p)}",
        r"\frac{3u^2}{(1+u)(1+u^3)}",
        r"\frac{2\pi}{3\sqrt3}",
        "积分绝对收敛", "非原书内容", "分部积分",
    ):
        assert required in proof, required
print("PASS QC6: original Exercise 3.3(a,b) analytic and 80-digit quadrature checks")
