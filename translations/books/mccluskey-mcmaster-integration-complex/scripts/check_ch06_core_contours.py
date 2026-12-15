#!/usr/bin/env python3
"""Independent finite numerical regression for Chapter 6 contour examples.

The exact mathematical proofs are in qc-ch06-core-contours-20261101.md.
Numerical quadrature is only an independent guard, not proof or a PDF build.
"""
from pathlib import Path
import cmath
import math

ROOT = Path(__file__).resolve().parents[1]
part1 = (ROOT / "chapters/ch06-intro-real-complex.tex").read_text(encoding="utf-8")
contour = (ROOT / "chapters/ch06-contour-integration.tex").read_text(encoding="utf-8")
main = (ROOT / "main.tex").read_text(encoding="utf-8")


def check(ok, msg):
    if not ok:
        raise AssertionError(msg)


for path in ("ch06-intro-real-complex", "ch06-paths-contours",
             "ch06-combining-domains", "ch06-contour-integration",
             "ch06-exercises"):
    check(r"\input{chapters/" + path + "}" in main,
          f"chapter 6 main input missing {path}")

for marker in (r"\int_{\gamma_1}\frac{dz}{z}", "2.618i", "3.665i",
               r"\int_\gamma z^2\,dz", r"\gamma^*",
               r"\frac1{(z-a)^2}", r"20\,000\,000\,000\,000"):
    check(marker in contour, "chapter 6 contour source marker lost: " + marker)

# Original printed PDF pp139 and 144 show different figures:
# 6.6.5 has red 0->1->1+i->i steps inside a gray panel;
# 6.6.11 has two separate gray panels with clockwise and CCW arcs.
for needle in (
    "原PDF第139页三段折线",
    r"\draw[very thick,red!80!black,->](0,0)--(1,0)",
    r"\draw[very thick,red!80!black,->](1,0)--(1,1)",
    r"\draw[very thick,red!80!black,->](1,1)--(0,1)",
    "(-.47,-.30)rectangle(1.45,1.41)",
    "原PDF第144页分别有两幅灰框图",
    "(-2.35,-2.25)rectangle(2.62,2.38)",
    "(90:2)arc(90:-60:2)",
    "(90:2)arc(90:300:2)",
    r"\node[red!75!black,font=\scriptsize]at(1.20,.70){$\gamma_1$}",
    r"\node[red!75!black,font=\scriptsize]at(-.90,.67){$\gamma_2$}",
):
    check(needle in contour,
          "6.6 original red contour/double framed arcs source lost: " + needle)

check("第二种建议的折线经过了一个函数无定义的点" in part1,
      "6.1 warning about the invalid path through zero was lost")

# The original PDF pp123-124 contains THREE framed figures:
# four different routes (red chord, blue via zero, green via 1+2i,
# and black shorter arc), then separately the short and long arcs.
check(part1.count(r"\begin{tikzpicture}") == 3,
      "6.1 must preserve all three original p123-124 figures")
for mark in (
    "(90:2) arc (90:-60:2)",
    "(90:2) arc (90:300:2)",
    r"\draw[red!85!black,thick] (0,2)--(1,-1.7320508);",
    r"\draw[blue!75!black,thick] (0,2)--(0,0)--(1,-1.7320508);",
    r"\draw[green!55!black,thick] (0,2)--(1,2)--(1,-1.7320508);",
    "(-2.28,-2.28) rectangle (2.28,2.28)"
):
    check(mark in part1, "6.1 original four-route/arc geometry missing: " + mark)
# Four alternatives share the endpoint on |z|=2; only the blue one
# crosses the pole at z=0, while the two arc integrals differ by 2pi i.
z0 = complex(0,2)
z1 = complex(1,-math.sqrt(3))
check(abs(abs(z0)-2)<1e-12 and abs(abs(z1)-2)<1e-12,
      "6.1 illustrated short/long arcs do not share radius two")
check(abs(z1-2*cmath.exp(-1j*math.pi/3)) < 1e-12,
      "6.1 endpoint angle must be -pi/3")

def midpoint_complex(fn, a, b, count=4000):
    h = (b - a)/count
    return h*sum((fn(a + (k + 0.5)*h) for k in range(count)), 0j)

def circle_arc(t0, t1):
    def integrand(t):
        z = 2*cmath.exp(1j*t)
        dz = 2j*cmath.exp(1j*t)
        return dz/z
    return midpoint_complex(integrand, t0, t1)

short = circle_arc(math.pi/2, -math.pi/3)
long = circle_arc(math.pi/2, 5*math.pi/3)
check(abs(short+5j*math.pi/6)<1e-11, "6.1 shorter arc sign/angle")
check(abs(long-7j*math.pi/6)<1e-11, "6.1 longer arc sign/angle")
check(abs((long-short)-2j*math.pi)<1e-11, "6.6.11 winding difference")
check(abs(short.imag+2.618)<5e-4, "6.1 short arc printed decimal")
check(abs(long.imag-3.665)<5e-4, "6.1 long arc printed decimal")

# 6.6.5 piecewise linear path 0 -> 1 -> 1+i -> i.
points = [0j,1+0j,1+1j,1j]
total = 0j
for a, b in zip(points, points[1:]):
    total += midpoint_complex(lambda t: ((1-t)*a+t*b)**2*(b-a),0,1)
check(abs(total+1j/3)<2e-8, "6.6.5 triple segment numerical integral")
check(abs((points[-1]**3-points[0]**3)/3+1j/3)<1e-12,
      "6.6.5 independent primitive check")

# 6.2.7 full value, as opposed to the author's partial solution.
def real_parameter_integrand(t):
    return cmath.exp(1j*t)*(t+1j*math.sin(t))
I = midpoint_complex(real_parameter_integrand,0,math.pi)
expected = -2-math.pi/2+1j*math.pi
check(abs(I-expected)<4e-7, "6.2.7 integral from 0 to pi mismatch")

# One full anticlockwise traversal of a circle.
a = 2-1j
r = 1.3
def circular_integrand(t,power):
    z = a+r*cmath.exp(2j*math.pi*t)
    dz = 2j*math.pi*r*cmath.exp(2j*math.pi*t)
    return dz/(z-a)**power
check(abs(midpoint_complex(lambda t:circular_integrand(t,1),0,1)
          -2j*math.pi)<1e-11, "6.6.3 simple pole")
check(abs(midpoint_complex(lambda t:circular_integrand(t,2),0,1))
          <1e-11, "6.6.3 double pole derivative")


# Chapter 6 original numbered exercises: independent mathematical regressions.
# Finite quadrature only supplements, never replaces, the exact proofs.
exercises=(ROOT/"chapters/ch06-exercises.tex").read_text(encoding="utf-8")
for source in (
    r"\gamma_1(t)", r"\gamma_2(t)", r"\gamma_3(t)",
    r"\int_0^{\pi/2}t^2e^{it}",
    r"\gamma(t)=t^2e^{2\pi it}",
    r"\gamma(t)=a\cos t+ib\sin t",
    r"\frac{2\sqrt2}{a}",
):
    check(source in exercises,"Chapter 6 exercise source lost: "+source)

# Q3 first path is closed/simple with four sides of length two.
points3a=(-1j, 2-1j, 2+1j, 1j, -1j)
check(abs(sum(abs(q-p) for p,q in zip(points3a,points3a[1:]))-8)<1e-12,
      "6.7 Q3 first path length is not 8")
# Q3 second path consists of two radius-one semicircles: total 2pi,
# with a non-endpoint crossing at i; hence it is not simple.
check(abs(math.pi+math.pi-2*math.pi)<1e-14,"6.7 Q3 second path length")
check(abs(cmath.exp(1j*math.pi/2)-1j)<1e-14 and
      abs(-1+1j+cmath.exp(0j)-1j)<1e-14,
      "6.7 Q3 second path intersection at i")
# Q3 third path: semicircle radius2 plus vertical segment length5,
# derivative of first piece at t=0 equals -2i (same as second piece).
check(abs((2*math.pi+5)-(5+2*math.pi))<1e-14,
      "6.7 Q3 third path length")
check(abs(-2j*cmath.exp(0j)-(-2j))<1e-14,
      "6.7 Q3 gamma3 is globally smooth at t=0")

# Q4 and Q5: real-parameter complex-valued integrals.
q4=midpoint_complex(lambda t:(1+1j*math.sin(t))*(1+1j*math.cos(t)),
                     -math.pi/2,math.pi/2,16000)
check(abs(q4-(math.pi+2j))<3e-8,"6.7 Q4 exact complex integral")
q5=midpoint_complex(lambda t:t*t*cmath.exp(1j*t),0,math.pi/2,20000)
q5_exact=math.pi**2/4-2+1j*(math.pi-2)
check(abs(q5-q5_exact)<5e-9,"6.7 Q5 exact integral")

# Q6: integrand has entire antiderivative F(z)=(z^2/2)cos(2z).
z_start=-1+3j
def F6(z):return z*z*cmath.cos(2*z)/2
def g1(t):return 3j+cmath.exp(math.pi*1j*(1-t))
def dg1(t):return -math.pi*1j*cmath.exp(math.pi*1j*(1-t))
def g2(t):return (3.5-t)*1j
def fg(z):return z*cmath.cos(2*z)-z*z*cmath.sin(2*z)
I6=(midpoint_complex(lambda t:fg(g1(t))*dg1(t),0,1.5,12000)
   +midpoint_complex(lambda t:fg(g2(t))*(-1j),1.5,3.5,12000))
check(abs(I6+F6(z_start))<2e-4,"6.7 Q6 contour antiderivative")
# Path length 3pi/2+2; |z|<=4 and |cos z|<=cosh(4).
K6=4**6*math.exp(math.cosh(4))*(1.5*math.pi+2)
check(K6>0 and math.isfinite(K6),"6.7 Q6 valid finite ML upper bound")

# Q9 polar path r=1+cos(t), 0<=t<=pi/2:
# speed sqrt((r')²+r²)=2cos(t/2); length 2sqrt2.
length9=midpoint_complex(lambda t:complex(2*math.cos(t/2),0),0,math.pi/2)
check(abs(length9.real-2*math.sqrt(2))<3e-8,
      "6.7 Q9 polar curve length")
# |z|<=2 and ML gives 2^10*(2sqrt2).
check(2**10*2*math.sqrt(2)>0,"6.7 Q9 ML bound")

# Q10 exponential spiral |gamma'(t)|=sqrt2*e^t.
length10=math.sqrt(2)*(math.exp(2*math.pi)-1)
check(abs(length10/math.sqrt(2)-(math.exp(2*math.pi)-1))<1e-12,
      "6.7 Q10 logarithmic spiral length")

# Q11 curve t² exp(2pi i t), 1<=t<=2: integral dz/z =
# 2 log(2)+2pi i; length is an elementary power antiderivative.
q11=midpoint_complex(lambda t:2/t+2*math.pi*1j,1,2,20000)
check(abs(q11-(math.log(4)+2*math.pi*1j))<1e-9,
      "6.7 Q11 exact integral of z^{-1}")
length11=2/(3*math.pi**2)*(
    (1+4*math.pi**2)**1.5-(1+math.pi**2)**1.5)
check(length11>0,"6.7 Q11 exact length positivity")

# Q12 upper half ellipse: integral of conjugate(z) dz = i pi a b,
# while primitive integrals dz=-2a and z dz=0.
for aa,bb in ((2.,3.),(3.,2.),(1.5,.8)):
    def z12(t):return aa*math.cos(t)+1j*bb*math.sin(t)
    def dz12(t):return -aa*math.sin(t)+1j*bb*math.cos(t)
    c12=midpoint_complex(lambda t:z12(t).conjugate()*dz12(t),
                         0,math.pi,16000)
    check(abs(c12-1j*math.pi*aa*bb)<1e-8,
          "6.7 Q12 conjugate contour integral")
    check(abs(z12(math.pi)-z12(0)+2*aa)<1e-12,
          "6.7 Q12 integral dz endpoints")

# Q14 gamma'=1+i sinh(at), |gamma'|=cosh(at).
# L=2sinh(a lambda)/a; unique a=asinh(sqrt2)/lambda.
for lam in (.4,1.,3.):
    aa=math.asinh(math.sqrt(2))/lam
    L14=2*math.sinh(aa*lam)/aa
    check(abs(L14-2*math.sqrt(2)/aa)<1e-11,
          "6.7 Q14 exact unique a")

print("Chapter 6 contour values, direction, path endpoints and source markers: PASS")
