#!/usr/bin/env python3
"""Original Ron Gordon PDF pp55-63: mixed pole/branch strict regression.

Checks all three parameter regimes, exact finite (2.64), circle endpoint
geometry, cancellation of coincident logarithmic divergences, and TeX guards.
Requires mpmath (already used by other mathematics regressions).
"""
from pathlib import Path
from math import asin, cos, sin, pi, sqrt
import mpmath as mp

mp.mp.dps = 50
ROOT = Path(__file__).resolve().parents[1]
P = [
 (ROOT / f"chapters/ch02-0{i}-{suffix}.tex").read_text(encoding="utf-8")
 for i,suffix in [(3,"mixed-a-gt-b"),(4,"mixed-a-lt-b"),(5,"mixed-coincident")]
]
for src,start,end in zip(P,(37,51,71),(50,70,82)):
 for i in range(start,end+1):
  marker=rf"\tag{{2.{i}}}\label{{eq:2.{i}}}"
  assert src.count(marker)==1,marker

def close(u,v,threshold="1e-39"):
 assert abs(u-v)<mp.mpf(threshold),(u,v,u-v)

def integral(a,b):
 a,b=mp.mpf(a),mp.mpf(b)
 return 2*mp.quad(lambda x:mp.log(a*a+x*x)/(b*b+x*x),[0,1,mp.inf])

# Positive, negative, coincident and degenerate a=0, while b must be nonzero.
for a,b in [("3","2"),("1","2"),("2","2"),("0","2"),
            ("0.4","1"),("-3","-2"),("0.001","2"),("-2","2")]:
 v=integral(a,b)
 expected=2*mp.pi/abs(mp.mpf(b))*mp.log(abs(mp.mpf(a))+abs(mp.mpf(b)))
 close(v,expected)

# Exceptional b=0: the unified formula is undefined, but |a|=1
# gives a genuinely convergent integral with value 2*pi.
special=2*mp.quad(lambda x:mp.log1p(x*x)/(x*x),[0,1,mp.inf])
close(special,2*mp.pi)
assert "|a|=1" in P[2]
assert r"2\pi" in P[2]

# Two independent definite integrations check the exact printed (2.64).
for a,b,eps in [("0.7","2","0.1"),("1","2","0.01"),
                ("0.8","1.2","0.03")]:
 a,b,e=map(mp.mpf,(a,b,eps))
 from_integrals=2*mp.pi*(mp.quad(lambda y:1/(b*b-y*y),[a+e,b-e])-
                          mp.quad(lambda y:1/(y*y-b*b),[b+e,mp.inf]))
 closed=mp.pi/b*mp.log((2*b-e)*(b-a-e)/((2*b+e)*(b+a+e)))
 close(from_integrals,closed)

# 10 contiguous endpoints for original figure 2.3, not only visual presence.
a,b,ea,er,R=1.0,2.2,0.1,0.24,4.0
assert 0<ea<er<min(a,(b-a)/2) and R>b+er
d=sqrt(er*er-ea*ea); Y=sqrt(R*R-ea*ea)
alpha=asin(ea/er); eta=asin(ea/R)
circ=lambda center,r,t: center+r*complex(cos(t),sin(t))
segments=[
 (complex(-R,0),complex(R,0)),
 (circ(0,R,0),circ(0,R,pi/2-eta)),
 (complex(ea,Y),complex(ea,b+d)),
 (circ(1j*b,er,pi/2-alpha),circ(1j*b,er,-pi/2+alpha)),
 (complex(ea,b-d),complex(ea,a+d)),
 (circ(1j*a,er,pi/2-alpha),circ(1j*a,er,-3*pi/2+alpha)),
 (complex(-ea,a+d),complex(-ea,b-d)),
 (circ(1j*b,er,-pi/2-alpha),circ(1j*b,er,-3*pi/2+alpha)),
 (complex(-ea,b+d),complex(-ea,Y)),
 (circ(0,R,pi/2+eta),circ(0,R,pi))
]
for j in range(10):
 end=segments[j][1]; start=segments[(j+1)%10][0]
 assert abs(end-start)<1e-13,(j,end,start)

# Six-piece branch-cut contours for a>b and coincident a=b.
# Only the parameter a enters the cut center; the pole is either below it
# and strictly excluded from the little circle, or coincident with it.
for a,b,R,er in [(3.0,2.0,4.0,0.24),(2.0,2.0,4.0,0.24)]:
 ea=0.1
 assert ea<er<a and R>a+er
 if a>b: assert er<a-b
 d=sqrt(er*er-ea*ea); Y=sqrt(R*R-ea*ea)
 alpha=asin(ea/er); eta=asin(ea/R)
 six=[
  (complex(-R,0),complex(R,0)),
  (circ(0,R,0),circ(0,R,pi/2-eta)),
  (complex(ea,Y),complex(ea,a+d)),
  (circ(1j*a,er,pi/2-alpha),circ(1j*a,er,-3*pi/2+alpha)),
  (complex(-ea,a+d),complex(-ea,Y)),
  (circ(0,R,pi/2+eta),circ(0,R,pi))
 ]
 for j in range(6):
  assert abs(six[j][1]-six[(j+1)%6][0])<1e-13,(a,j)

# (2.79)+(2.80): the divergences cancel only after adding the pieces.
for a,eps in [("0.7","0.05"),("2","0.01"),("2","0.002")]:
 a,e=mp.mpf(a),mp.mpf(eps)
 lines=-mp.pi/a*mp.log((2*a+e)/e)
 def integrand(phi):
  z=1j*a+e*mp.exp(1j*phi)
  return 1j*e*mp.exp(1j*phi)*mp.log(a*a+z*z)/(a*a+z*z)
 arc=mp.quad(integrand,[mp.pi/2,-mp.pi/2,-3*mp.pi/2])
 close(lines+arc,-2*mp.pi/a*mp.log(2*a),threshold="1e-37")
 asympt=-mp.pi/a*mp.log(2*a*e)
 assert abs(arc-asympt) < 4*e/a

# Non-circular formula validation: restrictions and order are encoded in source.
assert r"\varepsilon_R<a-b" in P[0]
assert r"R>a+\varepsilon_R" in P[0]
assert r"\min\!\left\{a,\frac{b-a}{2}\right\}" in P[1]
assert r"R>b+\varepsilon_R" in P[1]
assert r"\varepsilon_R<a" in P[2]
assert r"\lim_{\varepsilon_R\to0^+}\lim_{\varepsilon_A\to0^+}" in P[1]
assert r"\lim_{\varepsilon_R\to0^+}\lim_{\varepsilon_A\to0^+}" in P[2]
assert "b\\in\\mathbb R\\setminus\\{0\\}" in P[2]
assert "控制收敛定理" in P[2]
assert "并非有限参数下的逐点等式" in P[2]
assert all("**" not in s for s in P)
print("PASS original PDF55-63: 46 numbered formulas, 22 contour junctions, "
      "three regimes, a=0 and coincident cancellation")
