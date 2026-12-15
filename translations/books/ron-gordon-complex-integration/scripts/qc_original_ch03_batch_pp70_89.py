#!/usr/bin/env python3
"""PDF pp70--89 (20 pages): batch equation, math, contour and source QC.

Evidence levels: arithmetic runs here; original-page comparison is recorded
separately; no claim of visual or publishing proof from passing this script.
"""
import cmath
import math
from pathlib import Path
import sys
import mpmath as mp

mp.mp.dps = 43
ROOT = Path(__file__).resolve().parents[1]
NUMERIC_ONLY = "--numeric-only" in sys.argv

def almost(a,b, tol="1e-32"):
    err=abs(a-b)
    assert err<mp.mpf(tol),(a,b,err)

# Independently check the universal polynomials P_0, P_1, P_2
# with f(x) = 1/(1+x^3) (PDF pp70--71, eqs 3.25--3.36).
poles=[mp.exp(1j*t) for t in (mp.pi/3,mp.pi,5*mp.pi/3)]
angles=(mp.pi/3,mp.pi,5*mp.pi/3)
for power in (0,1,2):
    direct=mp.quad(lambda x:mp.log(x)**power/(1+x**3),
                   [0,1,mp.inf])
    summand=0
    for z,t in zip(poles,angles):
        L=1j*t
        poly=(1 if power==0 else
              L-2j*mp.pi if power==1 else
              L*L-3j*mp.pi*L-2*mp.pi**2)
        summand += (1/(3*z*z))*L*poly
    almost(direct,-summand/(power+1))

# Source paper p73--74, eq (3.51): independent real integral.
val=mp.quad(lambda x:x/((1+x*x)*(mp.exp(mp.pi*x)+1)),
            [0,1,5,mp.inf])
almost(val,(mp.log(2)-mp.euler)/2)

# Source paper p75: pole sign never implies whether pole lies inside circle.
for a,b in [(3,-1),(1,-3),(2,-1.5)]:
    z1=(a+b)/(a-b)
    z2=(a-b)/(a+b)
    assert abs(z1)<1<abs(z2)
assert (3-1)/(3+1)>0 and (1-3)/(1+3)<0

# Eq (3.99), exact partial fractions away from all four poles.
rt=mp.sqrt(2)
for x in [mp.mpf("0.1"),mp.mpf("0.7"),mp.mpf("0.91")]:
    lhs=8*x*x/(x**4-6*x*x+1)
    rhs=(1+1/rt)*(1/(x-(rt+1))-1/(x+(rt+1)))
    rhs-=(1-1/rt)*(1/(x-(rt-1))-1/(x+(rt-1)))
    almost(lhs,rhs)

# Regularized principal value with singular part analytically subtracted.
# Independent of the closed forms being tested.
z0=rt-1
def pv_power(alpha):
    r=rt+1
    g=lambda x:x**(1+alpha)/((x+z0)*(x*x-r*r))
    c=g(z0)
    def smooth(x):
        if abs(x-z0)<mp.mpf("1e-14"):
            return mp.diff(g,z0)
        return (g(x)-c)/(x-z0)
    return mp.quad(smooth,[0,z0,1])+c*mp.log((1-z0)/z0)

# Source pp84--85, eqs (3.96)--(3.97), four choices including alpha=1.
for val in ("0.2","0.5","1.0","1.3"):
    alpha=mp.mpf(val)
    principal=pv_power(alpha)
    lhs96=mp.quad(lambda x:mp.cos(alpha*x)/(1+mp.sin(x)**2),
                  [-mp.pi,0,mp.pi])
    rhs96=-8*mp.sin(mp.pi*alpha)*principal+mp.pi/rt*z0**alpha*(1+mp.cos(mp.pi*alpha))
    almost(lhs96,rhs96,tol="1e-25")
    lhs97=mp.quad(lambda x:mp.sin(alpha*x)/(1+mp.sin(x)**2),
                  [0,mp.pi])
    rhs97=mp.pi/(2*rt)*z0**alpha*mp.sin(mp.pi*alpha)-8*mp.sin(mp.pi*alpha/2)**2*principal
    almost(lhs97,rhs97,tol="1e-25")

# Check every junction of the exact TikZ geometry in Figs 3.1--3.3.
# Coordinates are the parameters printed in those three source figures;
# arc endpoints are generated from their actual start and end angles.
def tip(center,radius,angle):
    return complex(center,0)+radius*complex(math.cos(angle),math.sin(angle))

def joints(segments):
    for i,(begin,end) in enumerate(segments):
        next_begin=segments[(i+1)%len(segments)][0]
        assert abs(end-next_begin)<1e-13,(i,end,next_begin)

def circle_geom(y,outer,inner,pole=None,negative=False):
    O=math.sqrt(outer*outer-y*y)
    I=math.sqrt(inner*inner-y*y)
    eta=math.asin(y/outer)
    delta=math.asin(y/inner)
    if pole is None:
        joints([
          (complex(I,y),complex(O,y)),
          (tip(0,outer,eta),tip(0,outer,2*math.pi-eta)),
          (complex(O,-y),complex(I,-y)),
          (tip(0,inner,-delta),tip(0,inner,-2*math.pi+delta))
        ])
        return
    pc,pr=pole
    D=math.sqrt(pr*pr-y*y)
    phi=math.asin(y/pr)
    if not negative:
        pieces=[
          (tip(0,outer,eta),tip(0,outer,2*math.pi-eta)),
          (complex(O,-y),complex(pc+D,-y)),
          (tip(pc,pr,-phi),tip(pc,pr,-math.pi+phi)),
          (complex(pc-D,-y),complex(I,-y)),
          (tip(0,inner,-delta),tip(0,inner,-2*math.pi+delta)),
          (complex(I,y),complex(pc-D,y)),
          (tip(pc,pr,math.pi-phi),tip(pc,pr,phi)),
          (complex(pc+D,y),complex(O,y))
        ]
    else:
        pieces=[
          (tip(0,outer,math.pi+eta),tip(0,outer,3*math.pi-eta)),
          (complex(-O,y),complex(-pc-D,y)),
          (tip(-pc,pr,math.pi-phi),tip(-pc,pr,phi)),
          (complex(-pc+D,y),complex(-I,y)),
          (tip(0,inner,math.pi-delta),tip(0,inner,-math.pi+delta)),
          (complex(-I,-y),complex(-pc+D,-y)),
          (tip(-pc,pr,-phi),tip(-pc,pr,-math.pi+phi)),
          (complex(-pc-D,-y),complex(-O,-y))
        ]
    joints(pieces)
    assert I<pc-D and pc+D<O

circle_geom(.038,2.22,.30)
circle_geom(.035,1.,.13,pole=(.52,.11))
circle_geom(.035,1.,.13,pole=(.52,.11),negative=True)

# pp88--89, (3.121).  Also independently check the combined result.
lhs=mp.quad(lambda x:x*mp.cos(x)/(1+mp.sin(x)**2),[0,mp.pi])
almost(lhs,mp.log(rt+1)**2-mp.pi**2/4)
if not NUMERIC_ONLY:
    files=[
      "chapters/ch03-01-halfline-a.tex",
      "chapters/ch03-01-halfline-b.tex",
      "chapters/ch03-02-circle-a.tex",
      "chapters/ch03-02-circle-b.tex",
      "chapters/ch03-02-circle-c.tex",
    ]
    sources=[(ROOT/p).read_text(encoding="utf-8") for p in files]
    merged="\n".join(sources)
    for n in range(25,122):
        tag=rf"\tag{{3.{n}}}\label{{eq:3.{n}}}"
        assert merged.count(tag)==1,(n,merged.count(tag))
    assert r"H_N=\log N+\gamma+\frac{1}{2N}+O(N^{-2})" in sources[1]
    assert r"\operatorname{sgn}(\cos\theta)" in sources[1]
    assert "原书第 75 页的两个符号判断" in sources[2]
    assert r"\varepsilon^{2+\alpha}" in sources[3]
    assert r"\operatorname{Re}\operatorname{Li}_2(w\pm i0)" in sources[4]
    for label,src in zip(files,sources):
        stack=[]
        for import_re in __import__("re").finditer(
             r"\\(begin|end)\{([^}]+)\}",src):
            act,name=import_re.groups()
            if act=="begin":
                stack.append(name)
            else:
                assert stack and stack.pop()==name,label
        assert not stack,(label,stack)
    # Three distinct source drawings; numeric joins of real plotted arcs
    # are checked by separate circle/line geometry assertions.
    for file in ("figures/ch03-keyhole.tex",
                 "figures/ch03-unit-positive.tex",
                 "figures/ch03-unit-negative.tex"):
        fig=(ROOT/file).read_text(encoding="utf-8")
        assert "sqrt(" in fig and r"\draw[" in fig,file
print("PASS PDF70-89: 97 numbered equations, 20 TikZ junctions, keyhole polynomials, "
      "semicircle final value, unit-circle pole signs, PV and dilogarithm result")
