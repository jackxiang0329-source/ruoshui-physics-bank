#!/usr/bin/env python3
"""Original PDF pp90-118, chapter 3 continuation: independent maths + TeX guards.

Source-faithfulness requires separate human PDF comparison. Passing this script
does not certify an entire book build or print-ready pages.
"""
from __future__ import annotations
from pathlib import Path
import math
import sys
import re
import mpmath as mp

mp.mp.dps=42
PI=mp.pi
ROOT=Path(__file__).resolve().parents[1]
def close(label,x,y,tol="1e-16"):
    assert abs(x-y)<mp.mpf(tol),(label,x,y,x-y)

# Fig. 3.3 and (3.128): both modified Bessel and original real integral.
for a in ["0","0.5","1","1.7"]:
    a=mp.mpf(a)
    integral=mp.quad(lambda t:mp.exp(a*mp.cos(t))*mp.cos(mp.sin(t)),
                     [0,PI,2*PI])
    close("3.128",integral,2*PI*mp.besseli(0,mp.sqrt(a*a-1)))

# Source p92-94, (3.133): three wedge parameter regimes.
for m,n in [(0,2),(1,4),(4,9)]:
    direct=mp.quad(lambda x:x**m/(1+x**n),[0,1,mp.inf])
    close("3.133",direct,PI/(n*mp.sin(PI*(m+1)/n)))

# Source p97: F(z)=sinh(az)sinh(bz)/sinh(cz) has removable origin.
# The repaired *pair* of contours, one truly having residue 1/c,
# determines I1 and I2. Check negative as well as positive a,b.
for aa,bb,cc in [("0.2","0.45","1.3"),("0.3","-0.2","1.2"),
                 ("-0.4","-0.2","1.4")]:
    a,b,c=map(mp.mpf,(aa,bb,cc))
    I1=2*mp.quad(lambda x:mp.sinh(a*x)*mp.sinh(b*x)/mp.cosh(c*x),
                  [0,1,mp.inf])
    I2=2*mp.quad(lambda x:mp.cosh(a*x)*mp.cosh(b*x)/mp.cosh(c*x),
                  [0,1,mp.inf])
    A=PI*a/(2*c);B=PI*b/(2*c)
    u=mp.cos(A)*mp.cos(B);v=mp.sin(A)*mp.sin(B)
    close("3.151 no residue",u*I1-v*I2,0)
    close("3.151 corrected second contour",-v*I1+u*I2,PI/c)
    close("3.149",I1,PI/(2*c)*(mp.sec(A+B)-mp.sec(A-B)))

# Source p100-101: oscillatory Fresnel-like integrals (finite intervals
# prevent severe cancellation errors of a single long quadrature call).
r2=mp.sqrt(2);r3=mp.sqrt(3)
for trig,expected in [(mp.cos,(2+r2-mp.sqrt(6))/8),
                       (mp.sin,(r2+mp.sqrt(6)-2*r3)/8)]:
    direct=mp.quad(lambda x:trig(PI*x*x)/(1+2*mp.cosh(2*PI*x/r3)),
                   [0,1,2,4,8,mp.inf])
    close("3.166/3.167",direct,expected)

# p102-107, dogbone around 0,1 and beta derivative.
close("3.175",mp.quad(lambda x:x**mp.mpf("1.5")/mp.sqrt(1-x),[0,1]),
      3*PI/8)
close("3.185",mp.quad(lambda x:mp.log(x)/mp.sqrt(x*(1-x)),[0,1]),
      -2*PI*mp.log(2))

# Source pp110-112, two different infinite sums.
for aa in ["0.4","1.1","2"]:
    a=mp.mpf(aa)
    close("3.198",mp.nsum(lambda n:1/(n*n+a*a),[1,mp.inf]),
          PI/(2*a)*mp.coth(PI*a)-1/(2*a*a))
    close("3.199",mp.nsum(lambda n:(-1)**(n+1)/(n*n+a*a),
                           [1,mp.inf]),
          1/(2*a*a)-PI/(2*a)*mp.csch(PI*a))
close("3.213",mp.nsum(lambda n:(-1)**(n+1)/
                       (n**3*mp.sinh(PI*n)),[1,mp.inf]),PI**3/360)

# Source p112 (3.212) is not a valid bound for every N:
# N=1 is an explicit counterexample derived from exact finite residues.
for N in (1,2,3):
    contour=2*PI*abs(PI**3/90-4*sum(
        (-1)**(n+1)/(n**3*mp.sinh(PI*n)) for n in range(1,N+1)))
    source_upper=mp.exp(-PI*(N+mp.mpf(".5")))/(2*N+1)**2
    corrected=8*PI/((N+mp.mpf(".5"))**2*
                    mp.sinh(PI*(N+mp.mpf(".5"))))
    assert contour>source_upper and contour<corrected

# p114-115 (3.223) high-order residue, and absolutely convergent sum
# (3.224). Truncation estimate uses bound |sin(pi sqrt(2)n)|>=1/(2n).
a=r2-1
res=PI**3/a*(7*(a**4+1)/360+a*a/36)
close("3.223",res,13*PI**3*a/90)
total=mp.fsum(1/(n**3*mp.sin(r2*PI*n)) for n in range(1,14000))
close("3.224 truncated",total,-13*PI**3/(360*r2),tol="3e-8")

# Original exercise 3.4(b) formula: independent real quadrature.
a=mp.mpf("2")
lhs=mp.quad(lambda x:x**3*mp.sin(x)/
             (1+a*a-2*a*mp.cos(x)),[0,PI])
rhs=PI**3/a*mp.log(1+1/a)+6*PI/a*mp.polylog(3,-1/a)
close("Problem 3.4(b)",lhs,rhs)

if "--numeric-only" not in sys.argv:
    files=[
      "chapters/ch03-02-circle-c.tex",
      "chapters/ch03-03-wedge-intro.tex",
      "chapters/ch03-03-wedge-rectangle.tex",
      "chapters/ch03-03-chirped.tex",
      "chapters/ch03-04-between-branch-points.tex",
      "chapters/ch03-05-sums-a.tex",
      "chapters/ch03-05-sums-b.tex",
    ]
    data=[(ROOT/p).read_text("utf-8") for p in files]
    combined="\n".join(data)
    for i in range(122,225):
        tag=rf"\tag{{3.{i}}}\label{{eq:3.{i}}}"
        assert combined.count(tag)==1,(i,combined.count(tag))
    for file,s in zip(files,data):
        stack=[]
        for act,env in re.findall(r"\\(begin|end)\{([^}]+)\}",s):
            if act=="begin":stack.append(env)
            else:
                assert stack and stack.pop()==env,(file,env)
        assert not stack,(file,stack)
    assert "可去奇点" in data[2] and r"\operatorname{Res}_{z=0}G(z)=1/c" in data[2]
    assert r"\frac{ab}{c}z+O(z^3)" in data[2]
    assert r"\frac{8\pi}{R^2\sinh(\pi R)}" in data[6]
    assert r"\sum_{1\le n<R}" in data[6]
    assert r"\sum_{1\le n<aR}" in data[6]
    assert "丢番图" in data[6]
    assert r"\lim_{N\to\infty}" in data[6]
    problems=(ROOT/"chapters/ch03-problems.tex").read_text("utf-8")
    for number in range(1,13):
        assert rf"\textbf{{3.{number}}}" in problems,number
    assert "a\\in\\mathbb C" in problems
print("PASS PDF90-118: 103 numbered formulas, 12 chapter-end tasks, "
      "fixed pole and square estimates, numerical integrals and sums")
