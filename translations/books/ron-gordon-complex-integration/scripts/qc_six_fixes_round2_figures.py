#!/usr/bin/env python3
"""Six-fix batch 2: independently recalculate every data point in figures
5.9 (140 samples), 6.7 (14 exact + 14 reference), 6.8 (25 exact + 25 reference).
Run from any directory: python3 scripts/qc_six_fixes_round2_figures.py
Requires mpmath. Sources are checked DIRECTLY, not just formulas in isolation.
"""
import math
import re
from pathlib import Path

import mpmath as mp

mp.mp.dps = 65
ROOT = Path(__file__).resolve().parents[1]
COUNT = 0


def plot_traces(name):
    source = (ROOT / "figures" / name).read_text(encoding="utf-8")
    traces = re.findall(
        r"\\draw\[[^\]]+\]\s*plot(?:\[smooth\])?\s*coordinates\s*\{(.*?)\};",
        source, re.S
    )
    points = []
    for trace in traces:
        pairs = re.findall(r"\((-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)\)", trace)
        if not pairs:
            raise AssertionError(f"{name}: curve contains no numeric data")
        points.append([(float(x), float(y)) for x, y in pairs])
    return source, points


def close(label, value, target, tolerance=0.000055):
    global COUNT
    if abs(float(value) - float(target)) > tolerance:
        raise AssertionError(f"{label}: actual {value} != {target} (tol={tolerance})")
    COUNT += 1


# Fig. 5.9: physical x in [0,20]; u=erfc(x/(2sqrt(t))) in [0,1].
xs = [0, .04, .08, .12, .2, .3, .45, .65, .9, 1.2,
      1.6, 2.2, 3, 4, 5.5, 7, 9, 12, 16, 20]
source, traces = plot_traces("ch05-heat-curves.tex")
assert len(traces) == 7
assert "0/0" in source and "20" in source and r"\log_{10}t" in source
for index, values in enumerate(traces):
    assert len(values) == len(xs)
    t = mp.power(10, index - 2)
    for x, (u, v) in zip(xs, values):
        close(f"Fig5.9 logt={index-2} x={x} (X)", u, .75 + .235*x)
        theory = mp.erfc(mp.mpf(str(x))/(2*mp.sqrt(t)))
        close(f"Fig5.9 logt={index-2} x={x} (Y)", v, .5 + 2.4*theory)
    close(f"Fig5.9 logt={index-2} boundary", values[0][1], 2.9)
print("PASS Figure 5.9: 140 physical erfc points")


# Fig. 6.7: R=2J(M)(2/sqrt(pi))^{-(M-1)}-(M/3)^(-3/2).
# Saddle-point expansion gives R ~ 9sqrt(3)/4 * M^(-5/2).
ms = [10,14,20,28,40,56,80,112,160,224,320,450,640,900]
source, traces = plot_traces("ch06-erf-error.tex")
assert len(traces) == 2 and all(len(t) == len(ms) for t in traces)
assert r"\log_{10}|R(M)|" in source
C = 9*mp.sqrt(3)/4
A = 2/mp.sqrt(mp.pi)
for idx, integer_m in enumerate(ms):
    m = mp.mpf(integer_m)
    integrand = lambda t: (4/mp.sqrt(mp.pi))*t*mp.sin(t) * (
        mp.erf(t)/(A*t))**m if t != 0 else mp.mpf(0)
    val = mp.quad(integrand,[0,mp.mpf(".15"),mp.mpf(".4"),1,2,4,10,mp.inf])
    delta = val-(m/3)**(-mp.mpf("1.5"))
    reference = C*m**(-mp.mpf("2.5"))
    xx = .65 + 1.95*(mp.log10(m)-1)
    yy = .45 + .45*(mp.log10(delta)+7)
    zz = .45 + .45*(mp.log10(reference)+7)
    close(f"Fig6.7 M={integer_m} exact x", traces[0][idx][0], xx)
    close(f"Fig6.7 M={integer_m} ref x", traces[1][idx][0], xx)
    close(f"Fig6.7 M={integer_m} exact y", traces[0][idx][1], yy)
    close(f"Fig6.7 M={integer_m} ref y", traces[1][idx][1], zz)
    assert delta > 0
print("PASS Figure 6.7: 28 high-precision residual/reference points")


# Fig. 6.8: actual f=exp(1/x) E1(1/x)/x; asym=(log x-gamma)/x.
source, traces = plot_traces("ch06-stieltjes-h.tex")
assert len(traces)==2 and all(len(v)==25 for v in traces)
assert r"\log_{10}x" in source and "1.55" in source
for k in range(25):
    x=mp.power(10,mp.mpf(k)/8)
    actual=mp.exp(1/x)*mp.e1(1/x)/x
    approximation=(mp.log(x)-mp.euler)/x
    xx=.6+1.38*mp.log10(x)
    close(f"Fig6.8 k={k} exact x",traces[0][k][0],xx,.00051)
    close(f"Fig6.8 k={k} approx x",traces[1][k][0],xx,.00051)
    close(f"Fig6.8 k={k} exact y",traces[0][k][1],1.55+2*actual)
    close(f"Fig6.8 k={k} approx y",traces[1][k][1],1.55+2*approximation)
assert (mp.log(1)-mp.euler) < 0 and mp.exp(mp.euler) > 1
print("PASS Figure 6.8: 50 true semilog points, including negative early approx")
print("PASS ALL:",COUNT,"independent figure coordinate comparisons")
