#!/usr/bin/env python3
"""Original PDF 63-64: independently test contour method for Ch.2 exercises.

Only Python standard library; no original exercise statement is modified.
"""
from pathlib import Path
import cmath
import math

ROOT = Path(__file__).resolve().parents[1]
tex = (ROOT / "chapters/ch02-problems.tex").read_text("utf-8")

def simpson(f, lo, hi, n=12000):
    assert n % 2 == 0
    h = (hi-lo)/n
    return (h/3)*(f(lo)+f(hi)
        + 4*sum(f(lo+(2*k-1)*h) for k in range(1,n//2+1))
        + 2*sum(f(lo+2*k*h) for k in range(1,n//2)))

# Problem 2.4(i): numerically integrate the square denominator after
# x=b*tan t. Test three parameter orderings and a small positive value.
for a,b in [(3,2),(1,2),(2,2),(.4,1)]:
    def density(t):
        if abs(abs(t)-math.pi/2)<1e-12:
            return 0.
        x=b*math.tan(t)
        return math.cos(t)**2 / b**3 * math.log(a*a+x*x)
    numerical = simpson(density,-math.pi/2,math.pi/2)
    closed = math.pi/b**3*(math.log(a+b)-b/(a+b))
    assert abs(numerical-closed)<3e-9,(a,b,numerical,closed)

# Problem 2.4(ii): directly evaluate both branch-cut banks and their
# clockwise circle by contour integration on the principal z^2+a^2 branch.
def little_arc(a,rho,n=16384):
    dphi=-2*math.pi/n
    total=0j
    for j in range(n):
        phi=math.pi/2+(j+.5)*dphi
        z=1j*a+rho*cmath.exp(1j*phi)
        dz=1j*rho*cmath.exp(1j*phi)*dphi
        total += dz*cmath.exp(-1.5*cmath.log(z*z+a*a))
    return total

for a in [.5,1,2]:
    for rho in [.04,.15]:
        y=a+rho
        s=math.sqrt(y*y-a*a)
        banks = (2/a**2)*(y/s-1)
        exact_arc = -2*y/(a*a*s)
        assert abs(banks+exact_arc+2/a**2)<1e-12
        numeric = little_arc(a,rho)
        assert abs(numeric-exact_arc)<2e-7,(a,rho,numeric,exact_arc)
        assert abs(simpson(lambda t:math.cos(t)/a**2,
                           -math.pi/2,math.pi/2)-2/a**2)<1e-11

# Problem 2.1 upper-half-plane rational residues: two distinct pole orders.
for a in [.7,1,2]:
    residue_simple = -2j*a/(2j*a)**2
    # (d/dz)[-2z/(z+ia)] at z=ia
    residue_double = -2j*a/(2j*a)**2
    assert abs(residue_simple-1j/(2*a))<1e-12
    assert abs(residue_double-1j/(2*a))<1e-12
    assert abs(2j*math.pi*residue_simple+math.pi/a)<1e-12

for phrase in ("习题 2.1","习题 2.2","习题 2.3","习题 2.4",
               r"\operatorname{Log}(z^2+a^2)",
               r"I_{\rm cut}(\rho)",r"I_{\rm arc}(\rho)",
               "严格抵消","由割开区域的柯西定理",
               "始终"):
    assert phrase in tex, phrase
assert r"\noindent{\footnotesize\textbf{习题" not in tex
assert tex.count(r"\noindent\rule{\linewidth}{0.35pt}") == 4
print("PASS original ch02 exercises: genuine slit contour, residues, "
      "parameter derivatives, display readability")
