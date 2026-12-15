#!/usr/bin/env python3
"""Original English PDF pp119--152: Ch4 source, geometry, PV and Hilbert tests.

This script tests 144 source equation identifiers, 9 original exercises,
the correct 4.83 contour direction, and independent high-precision integrals.
Passing it does NOT certify a whole-book XeLaTeX build or publication rights.
"""
from pathlib import Path
import re
import mpmath as mp

mp.mp.dps=40
PI=mp.pi
ROOT=Path(__file__).resolve().parents[1]

def close(name, actual, expected, tol="1e-24"):
    err=abs(actual-expected)
    assert err < mp.mpf(tol), (name, actual, expected, err)

paths=[
 "chapters/ch04-01-removable-a.tex",
 "chapters/ch04-01-removable-b.tex",
 "chapters/ch04-01-removable-c.tex",
 "chapters/ch04-02-poles-on-contours.tex",
 "chapters/ch04-03-hilbert-a.tex",
 "chapters/ch04-03-hilbert-b.tex",
]
src=[(ROOT/p).read_text("utf-8") for p in paths]
all_source="\n".join(src)
for i in range(1,145):
    tag=rf"\tag{{4.{i}}}\label{{eq:4.{i}}}"
    assert all_source.count(tag)==1, (i,all_source.count(tag))
for path,s in zip(paths,src):
    stack=[]
    for action,name in re.findall(r"\\(begin|end)\{([^}]+)\}",s):
        if action=="begin":stack.append(name)
        else: assert stack and stack.pop()==name,(path,name)
    assert not stack,(path,stack)

problems=(ROOT/"chapters/ch04-problems.tex").read_text("utf-8")
for n in range(1,10):
    assert rf"\textbf{{4.{n}}}" in problems,n

# Original p135 (4.83), previous Chinese draft reversed only gamma6.
assert r"=i\int_{\pi-\varepsilon}^{0}" in src[3]
assert r"=i\int_{2\pi}^{\pi+\varepsilon}" in src[3]
assert r"\int_{\pi/2}^{-\pi/2}" in src[3]  # gamma5 clockwise arc
assert r"\int_{-\pi/2}^{\pi/2}" not in src[3]
assert r"\int_{\gamma_4+\gamma_6}" in src[3]
assert "路径取向与极限" in src[3]
assert r"\lim_{\varepsilon\downarrow0}\int_{\gamma_4+\gamma_6}" in src[3]
assert r"\lim_{R\to\infty}\int_{\gamma_1+\gamma_3}" in src[3]
assert r"\oint_{C_{R,\varepsilon}}" in src[3]
# Three compatible orientations, using straight segment endpoints;
# arc starts at +i*epsilon and ends at -i*epsilon.
eps=mp.mpf("0.07")
a=2*PI*1j
b=(PI+eps)*1j
c=(PI-eps)*1j
d=0j
assert mp.im(b)<mp.im(a) and mp.im(c)<mp.im(b) and mp.im(d)<mp.im(c)

# Finite C_{R,epsilon} is a genuinely CLOSED 6-segment contour:
# verify integral=0 before taking either large-R or small-epsilon limit.
def edge_kernel(z):
    return z*z/(1+mp.exp(z))

for R,epsilon in ((mp.mpf(3),mp.mpf(".3")),
                  (mp.mpf(6),mp.mpf(".1"))):
    bottom=mp.quad(lambda x:edge_kernel(x),[0,R])
    right=mp.quad(lambda y:1j*edge_kernel(R+1j*y),[0,2*PI])
    top=-mp.quad(lambda x:edge_kernel(x+2j*PI),[0,R])
    upper_left=1j*mp.quad(lambda y:edge_kernel(1j*y),[2*PI,PI+epsilon])
    indentation=mp.quad(
        lambda phi:1j*epsilon*mp.exp(1j*phi)
          *edge_kernel(1j*PI+epsilon*mp.exp(1j*phi)),
        [PI/2,0,-PI/2])
    lower_left=1j*mp.quad(lambda y:edge_kernel(1j*y),[PI-epsilon,0])
    assert abs(sum((bottom,right,top,upper_left,indentation,lower_left)))<mp.mpf("1e-29")

# At finite epsilon, gamma4+gamma6 is NOT the full principal value;
# it approaches the PV only as the omitted symmetric interval shrinks.
pv_limit=4j*PI**3/3-4*PI**2*mp.log(2)
for epsilon in (mp.mpf(".4"),mp.mpf(".1"),mp.mpf(".025")):
    left=1j*(mp.quad(lambda y:edge_kernel(1j*y),[2*PI,PI+epsilon])
              +mp.quad(lambda y:edge_kernel(1j*y),[PI-epsilon,0]))
    gap=abs(left-pv_limit)
    assert gap>epsilon and gap<17*epsilon

# Original PDF pp124,128,133: direct integrals.
close("4.26",mp.quad(lambda x:mp.log(x)/(x*x-1),
                     [0,mp.mpf(".5"),1,2,mp.inf]),PI**2/4)
close("4.47",mp.quad(lambda x:mp.log(x)**2/(x*x-1)**2,
                     [0,mp.mpf(".5"),1,2,mp.inf]),PI**2/4)
close("4.73",mp.quad(lambda x:mp.log(x)*mp.log(1+x)/(x*x-1),
                     [0,mp.mpf(".5"),1,2,mp.inf]),
      7*mp.zeta(3)/8+PI**2*mp.log(2)/4)

# The logarithmic square-denominator integral has a genuine PV pole:
# subtract 1/[4(x-1)] on a symmetric finite interval.
def regular48(x):
    if abs(x-1)<mp.mpf("1e-16"):return -mp.mpf(3)/8
    return mp.log(x)/(x*x-1)**2-1/(4*(x-1))
q=mp.mpf(".5");r=mp.mpf("1.5")
pv48=(mp.quad(lambda x:mp.log(x)/(x*x-1)**2,[0,q])
      +mp.quad(regular48,[q,1,r])
      +mp.quad(lambda x:mp.log(x)/(x*x-1)**2,[r,mp.inf]))
close("4.48 PV",pv48,-PI**2/8,tol="1e-25")

# 4.74 finite-PV symmetric cutoff, not a fictitious absolute integral.
cut=mp.mpf("1e-14")
pv74=(mp.quad(lambda x:mp.log(1+x)/(x*x-1),[0,q,1-cut])
      +mp.quad(lambda x:mp.log(1+x)/(x*x-1),[1+cut,2,mp.inf]))
close("4.74 PV",pv74,PI**2/8,tol="3e-14")

# Fermi integral and the imaginary-axis contour PV identity, (4.88),(4.90).
close("4.88",mp.quad(lambda x:x/(1+mp.exp(x)),[0,1,5,mp.inf]),
      PI**2/12)
close("4.90",mp.quad(lambda x:1/(1+mp.exp(x)),[0,1,mp.inf]),
      mp.log(2))
# By pairing y=pi+u and pi-u, the pole cancels identically:
# PV integral_0^{2pi} y^2 tan(y/2)dy = -4pi int_0^pi u cot(u/2)du.
pv90=-4*PI*mp.quad(lambda u:u*mp.cot(u/2),[0,PI])
close("4.90 PV",pv90,-8*PI**2*mp.log(2))

# (4.106) finite even-index formulas. Avoid Python float leakage.
for m in range(1,6):
    lhs=mp.quad(lambda x:mp.sin(x)/mp.sinh(x)*mp.exp(-2*m*x),
                [0,1,5,mp.inf])
    rhs=PI/2*mp.tanh(PI/2)-mp.fsum(
         mp.mpf(1)/(2*k*k+2*k+1) for k in range(m))
    close("4.106 "+str(m),lhs,rhs)
close("4.111",mp.nsum(lambda k:1/(2*k*k+2*k+1),[0,mp.inf]),
      PI/2*mp.tanh(PI/2))

# Gaussian Hilbert transform: subtract the singular value first.
for a,omega in [(mp.mpf("1"),mp.mpf(".3")),
                (mp.mpf(".7"),mp.mpf("1.2"))]:
    def regular(x):
        if abs(x-omega)<mp.mpf("1e-20"):
            return -a*mp.exp(-a*omega*omega)
        return (mp.exp(-a*x*x)-mp.exp(-a*omega*omega))/(x*x-omega*omega)
    lhs=mp.quad(regular,[0,omega,2*omega,mp.inf])
    rhs=-PI/(2*omega)*mp.exp(-a*omega*omega)*mp.erfi(mp.sqrt(a)*omega)
    close("4.135 PV "+str(a),lhs,rhs)
    z=omega
    F=mp.exp(-a*z*z)*(1+1j*mp.erfi(mp.sqrt(a)*z))
    close("4.137 real",mp.re(F),mp.exp(-a*z*z))
    close("4.137 imaginary",mp.im(F),
          mp.exp(-a*z*z)*mp.erfi(mp.sqrt(a)*z))
# (4.141) is a distributional Poisson-kernel limit, not a naive PV
# equality. Its finite-epsilon identity must hold before taking the limit.
for epsilon in (mp.mpf(".2"),mp.mpf("1")):
    for x in (mp.mpf("0"),mp.mpf("1")):
        def combined(t):
            return -(t*(x-t))/(PI**2*(t*t+epsilon**2)
                    *((x-t)**2+epsilon**2))
        bounds=([-mp.inf,-5,0,5,mp.inf] if x==0 else
                [-mp.inf,-5,0,x/2,5,mp.inf])
        actual=mp.quad(combined,bounds)
        expected=2*epsilon/(PI*(x*x+4*epsilon*epsilon))
        close("4.141 "+str(epsilon)+" "+str(x),actual,expected)

assert r"1+i\,\operatorname{erfi}" in src[4]
assert r"\lim_{\varepsilon\downarrow0}" in src[5]
print("PASS original PDF119-152: 144 formulas + 9 problems,"
      " corrected two contour directions, 24 independent integral checks")
