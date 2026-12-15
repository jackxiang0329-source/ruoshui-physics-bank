#!/usr/bin/env python3
"""Six-stage correction 1/6: independently audit recalibrated Chapter 6 Figures 6.1–6.3.

Reproduce: python3 scripts/qc_six_fixes_round1_figures.py
Needs mpmath. Checks ALL plotted points against the equations and the
actual logarithmic axes, not just a representative numerical sample.
"""
from __future__ import annotations

import re
from pathlib import Path

import mpmath as mp

mp.mp.dps = 80
ROOT = Path(__file__).resolve().parent.parent
GRID = (1, 1.4, 2, 3, 4.5, 7, 10, 15, 22, 33, 50, 75,
        110, 165, 250, 375, 560, 800, 1000)
CONFIG = {
    "ch06-loglog-basic.tex": (-3.2, .1, 19, 1),
    "ch06-loglog-next.tex": (-6.1, .1, 19, 2),
    "ch06-stieltjes-error.tex": (-12.2, 1.2, 16, 3),
}
PATTERN = re.compile(r"\\draw\[(?:blue|red)[^]]*\]\s*plot\[smooth\]\s*coordinates\s*"
                     r"\{([^}]*)\}", re.S)
XY = re.compile(r"\(\s*([-.\d]+)\s*,\s*([-.\d]+)\s*\)")


def series(x: mp.mpf, figure: int) -> tuple[mp.mpf, mp.mpf]:
    e = mp.e
    q = mp.exp(x * mp.log1p(1/x))
    if figure == 1:
        return abs(q-e), e/(2*x)
    if figure == 2:
        return abs(q-e+e/(2*x)), 11*e/(24*x*x)
    integral = mp.exp(x)*mp.e1(x)
    exact = abs(integral-1/x+1/x**2-2/x**3+6/x**4)
    return exact, 24/x**5


def main() -> int:
    count = 0
    for name, (lo, hi, n, figure) in CONFIG.items():
        path = ROOT/"figures"/name
        text = path.read_text(encoding="utf-8")
        lines = PATTERN.findall(text)
        assert len(lines) == 2, (name, "expected exact and dashed series")
        extracted = [XY.findall(v) for v in lines]
        assert all(len(v) == n for v in extracted), (name, "point count")
        assert r"\log_{10}x" in text and "node[left,scale" in text
        for i, rawx in enumerate(GRID[:n]):
            x = mp.mpf(str(rawx))
            vals = series(x, figure)
            X = .8 + 1.38*float(mp.log10(x))
            for curve in (0, 1):
                xx, yy = map(float, extracted[curve][i])
                Y = .55 + 2.6*(float(mp.log10(vals[curve]))-lo)/(hi-lo)
                assert abs(xx-X) <= .0012, (name, rawx, curve, "x")
                assert abs(yy-Y) <= .0012, (name, rawx, curve, "y")
                count += 1
        print("PASS", name, n, "actual samples per curve, log ticks present")
    print("PASS", count, "independent plot coordinates and three caption/axis checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
