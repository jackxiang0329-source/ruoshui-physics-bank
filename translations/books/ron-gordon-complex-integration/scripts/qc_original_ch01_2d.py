#!/usr/bin/env python3
"""Original PDF pp30--34: finite lattice, Tonelli, Green, and goat overlap QC.

Uses independent vertical-slice quadrature for the area rather than
repeating the closed-form circle-intersection derivation. Stdlib only.
"""
from math import acos, cos, pi, sin, sqrt, isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
text = (ROOT / "chapters/ch01-03-two-dimensions.tex").read_text("utf-8")
figure = (ROOT / "figures/goat.tex").read_text("utf-8")
for required in ("托内利定理", "H_k\\le1+\\log k",
                 "包含闭包", r"\overline D", "简单闭曲线", "正向"):
    assert required in text, required

# Exact finite triangular-lattice reorder, unlike conditional infinite sums.
for n in (1, 2, 8, 30):
    a = sum(sum(1.0 / (ell * (k + 1)**2)
                for ell in range(1, k + 1)) for k in range(1, n + 1))
    b = sum(sum(1.0 / (ell * (k + 1)**2)
                for k in range(ell, n + 1)) for ell in range(1, n + 1))
    assert isclose(a, b, rel_tol=1e-14)

# The finite path integral (x dy - y dx)/2 is the inscribed polygon area.
N = 20000
polygon_area = N / 2 * sin(2*pi/N)
assert abs(polygon_area - pi) < 1e-7


def slice_overlap(beta: float, n: int = 16000) -> float:
    """Area of intersection of unit disk at 0 and radius-beta disk at x=1."""
    lo, hi = max(-1.0, 1.0-beta), min(1.0, 1.0+beta)
    h = (hi-lo)/n

    def width(x: float) -> float:
        return 2*min(sqrt(max(0.0, 1-x*x)),
                     sqrt(max(0.0, beta*beta-(x-1)**2)))

    return h/3 * (width(lo) + width(hi)
                   + 4*sum(width(lo+(2*k-1)*h) for k in range(1,n//2+1))
                   + 2*sum(width(lo+2*k*h) for k in range(1,n//2)))


for beta in (0.5, 1.0, 1.15873, 1.95):
    theta = acos(1-beta**2/2)
    phi = acos(beta/2)
    # Independently derived from the published area expression (1.85).
    analytical = theta + beta**2*phi-beta*sin(phi)
    numerical = slice_overlap(beta)
    assert abs(analytical-numerical) < 2e-6, (beta, analytical, numerical)

    # Both analytic circle arcs must meet at the same two intersection points.
    R, L = 2.0, 2*beta
    x = R-L**2/(2*R)
    y = sqrt(R**2-x**2)
    angle_a = acos(x/R)
    angle_b = acos(L/(2*R))
    assert isclose(R*cos(angle_a), x, abs_tol=1e-12)
    assert isclose(R*sin(angle_a), y, abs_tol=1e-12)
    assert isclose(R+L*cos(pi-angle_b), x, abs_tol=1e-12)
    assert isclose(L*sin(pi-angle_b), y, abs_tol=1e-12)

for expected in (r"\pgfmathsetmacro{\xx}{\R-\L*\L/(2*\R)}",
                 r"\pgfmathsetmacro{\yy}{sqrt(\R*\R-\xx*\xx)}",
                 r"\pgfmathsetmacro{\angB}{acos(\L/(2*\R))}"):
    assert expected in figure, expected
print("PASS original pp30-34: triangular sum, Green area, goat slices/arcs")
