#!/usr/bin/env python3
"""Second-pass independent regression: chapter 10.4.6--10.5 contour estimates.

Only Python standard library is used. Analytic proof is in the TeX manuscript
and qc-ch10-contour-decay.md; numerical sampling is a secondary check.
"""
import cmath
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PI = math.pi
B = math.sqrt(PI / 2)
GAUSS_A = B * (1 + 1j)

def close(label, actual, expected, tol=3e-8):
    if abs(actual - expected) > tol:
        raise AssertionError(f"{label}: {actual} vs {expected}, tolerance {tol}")

def integrate(f, x0, x1, n=4000):
    """Complex Simpson integral along the straight segment x0 to x1."""
    assert n % 2 == 0
    direction = x1 - x0
    h = 1.0 / n
    total = f(x0) + f(x1)
    for k in range(1, n):
        total += (4 if k % 2 else 2) * f(x0 + direction * (k * h))
    return total * direction * h / 3

def gaussian_g(z):
    return cmath.exp(-z*z) / (1 + cmath.exp(-2 * GAUSS_A * z))

def pv_1046(eps):
    def primitive(x):
        return math.atan(x)/2 + math.log(abs((1 + x)/(1 - x)))/4
    # Sum from 0 to 1-eps and 1+eps to infinity.
    return PI/4 + primitive(1-eps) - primitive(1+eps)

def main():
    gtex = (ROOT/"chapters/ch10-gaussian-integral.tex").read_text()
    t8 = (ROOT/"chapters/ch10-indented-contours-part2.tex").read_text()
    t9 = (ROOT/"chapters/ch10-indented-contours-part3.tex").read_text()
    for ok, label in (
        (r"e^{-(z-a)^2}" in gtex, "Gaussian left-side rewriting"),
        (r"e^{-2br}" in gtex, "Gaussian left-side denominator estimate"),
        (r"\frac{2\pi e^{-aS}}" in t8, "10.4.8 left side rate"),
        (r"\frac{\pi}{e^S-e^{-S}}" in t9, "10.4.9 left side rate"),
    ):
        if not ok: raise AssertionError("Missing written proof: " + label)

    # Right-hand side and left-hand side both decay, but the denominator
    # must be rewritten on the left. The integral is numerically evaluated
    # INDEPENDENTLY from the analytic bound.
    for radius in (2.0, 3.0, 4.0):
        bound = 2 * abs(GAUSS_A) * math.exp(-radius**2 + B**2)
        for side in ("left", "right"):
            start = radius if side == "right" else -radius
            actual = abs(integrate(gaussian_g, start, start + GAUSS_A))
            if actual > bound * (1 + 1e-6):
                raise AssertionError(f"10.5 {side} r={radius}: {actual} > {bound}")

    # 10.4.8: f=e^(alpha z)/(e^z+1), horizontal height 2*pi.
    for alpha in (.3, .7):
        def f(z):
            return cmath.exp(alpha*z)/(cmath.exp(z) + 1)
        for radius in (2., 4.):
            left = abs(integrate(f, -radius+2j*PI, -radius))
            left_bound = 2*PI*math.exp(-alpha*radius)/(1-math.exp(-radius))
            right = abs(integrate(f, radius, radius+2j*PI))
            right_bound = 2*PI*math.exp(alpha*radius)/(math.exp(radius)-1)
            if left > left_bound*(1+1e-6) or right > right_bound*(1+1e-6):
                raise AssertionError("10.4.8 vertical-side estimate")

            # 10.4.9: h=e^(i alpha z)/(e^z-e^-z), height pi.
            def h(z):
                return cmath.exp(1j*alpha*z)/(cmath.exp(z)-cmath.exp(-z))
            l = abs(integrate(h,-radius+1j*PI,-radius))
            ceiling = PI/(math.exp(radius)-math.exp(-radius))
            if l > ceiling*(1+1e-6):
                raise AssertionError("10.4.9 left vertical-side estimate")

    # Source examples: 10.4.6 CPV and 10.4.10 sector integral.
    for eps in (1e-3,1e-4,1e-5):
        close(f"10.4.6 PV epsilon {eps}",pv_1046(eps),PI/4,tol=2*eps)
    def integrand(t):
        if t==1: return 0.
        x=t/(1-t)
        return x/(1+x**6)/(1-t)**2
    numerical = integrate(integrand,0.0,1.0,n=8000).real
    close("10.4.10 sector result",numerical,PI*math.sqrt(3)/9,tol=1e-8)

    # Source fidelity: English PDF248 has TWO original red contour panels,
    # downward indentations enclose real-axis poles +/-1; upward ones exclude.
    c248=(ROOT/"chapters/ch10-indented-contours-part1.tex").read_text()
    c255=(ROOT/"chapters/ch10-indented-contours-part3.tex").read_text()
    for marker in ("源PDF248页有两幅",
                   "向下绕行：两实极点包含在围道内部",
                   "向上绕行：两实极点排除在围道外部",
                   "arc[start angle=180,end angle=360,radius=.35]",
                   "arc[start angle=180,end angle=0,radius=.35]",
                   "yshift=-7.00cm",
                   r"\emph{上图}", r"\emph{下图}",
                   "围道内部的奇点集合不相同"):
        if marker not in c248:
            raise AssertionError("10.4.5 original two-panel inclusion/exclusion lost: "+marker)
    for marker in ("原PDF第255页",
                   "arc[start angle=180,end angle=0,radius=.38]",
                   "arc[start angle=0,end angle=-180,radius=.38]",
                   r"\draw[red!78!black,->,thick](3.6,1.07)--(3.6,1.77)",
                   r"\node[red!78!black,font=\scriptsize]at(4.01,1.49){$\Gamma$}"):
        if marker not in c255:
            raise AssertionError("10.4.9 source p255 red rectangle/indents lost: "+marker)
    # Calculate winding from the actual mathematical contours, not
    # "looks counterclockwise" guesses. The segment path is traced
    # from -K to K and then along the upper semicircle K -> -K.
    def phase_winding(points, centre):
        return sum(cmath.phase((v-centre)/(u-centre))
                   for u,v in zip(points,points[1:]))/(2*PI)
    def indented_p248(above,delta=.35,R=4,N=80):
        p=[complex(-R,0)]
        def line(q):
            u=p[-1];p.extend(u+(q-u)*k/N for k in range(1,N+1))
        def arc(c,r,u,v):
            p.extend(c+r*cmath.exp(1j*(u+(v-u)*k/N))
                     for k in range(1,N+1))
        line(-1-delta)
        arc(-1,delta,PI,0 if above else 2*PI)
        line(1-delta)
        arc(1,delta,PI,0 if above else 2*PI)
        line(R);arc(0,R,0,PI)
        return p
    for above in (False,True):
        path=indented_p248(above)
        for pole in (-1,1):
            target=0 if above else 1
            close(f"10.4.5 source p248 winding {pole}, above={above}",
                  phase_winding(path,pole),target,tol=1e-10)
        close("10.4.5 source p248 upper i pole",
              phase_winding(path,1j),1,tol=1e-10)
        close("10.4.5 source p248 lower -i excluded",
              phase_winding(path,-1j),0,tol=1e-10)
    # English PDF255: bottom gap at 0 curves UP (away from bottom),
    # top gap at pi*i curves DOWN (away from top), excluding BOTH poles.
    def rectangle_p255(N=80,eps=.38,R=3.6,S=3.5,H=3.05):
        p=[-S+0j]
        def line(q):
            u=p[-1];p.extend(u+(q-u)*k/N for k in range(1,N+1))
        def arc(c,r,u,v):
            p.extend(c+r*cmath.exp(1j*(u+(v-u)*k/N))
                     for k in range(1,N+1))
        line(-eps);arc(0,eps,PI,0);line(R)
        line(R+1j*H);line(eps+1j*H)
        arc(1j*H,eps,0,-PI);line(-S+1j*H);line(-S)
        return p
    contour=rectangle_p255()
    for centre,target in ((0j,0),(3.05j,0),(1.5j,1),(1+1j,1),(5+1j,0)):
        close(f"10.4.9 p255 contour winding at {centre}",
              phase_winding(contour,centre),target,tol=1e-10)
    print("PASS source pp248,255: two distinct indent modes, +/-1 inclusion,")
    print("      zero/pi*i excluded by rectangular dents, CCW inner-domain winding")

    print("PASS Chapter 10.4.6-10.5: 3 Gaussian paired slants, 8 rectangle sides,")
    print("4 indented-rectangle left sides, CPV and sector value")
    print("Not a proof of source translation fidelity or whole-book PDF rendering.")

if __name__ == "__main__":
    main()
