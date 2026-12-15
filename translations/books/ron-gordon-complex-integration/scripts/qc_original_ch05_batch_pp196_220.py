#!/usr/bin/env python3
"""English PDF pp196--220 / Chapter 5 continuation: actual numerical + source QA.
Passing this is not a complete-book XeLaTeX or publisher-grade acceptance.
"""
from pathlib import Path
import re
import mpmath as mp

mp.mp.dps=37
P=mp.pi
ROOT=Path(__file__).resolve().parents[1]
done=0
def close(label,x,y,tol="1e-20"):
    global done
    assert abs(x-y)<mp.mpf(tol),(label,x,y,x-y)
    done+=1

# LOWER side uses principal Arg(theta-2*pi), not upper-sheet root.
for R in [mp.mpf(8),mp.mpf(30)]:
    for theta in [P+mp.mpf(".11"),P*mp.mpf("1.34"),P*mp.mpf("1.51")]:
        z=R*mp.exp(1j*theta)
        close("5.174 branch",mp.sqrt(z),-mp.sqrt(R)*mp.exp(1j*theta/2))

# Check the ACTUAL complete large arc against the new explicit bound.
y=mp.mpf("1.1");t=mp.mpf(".7");tau=mp.mpf(".8")
for R in [mp.mpf(8),mp.mpf(18)]:
    d=mp.asin(tau/R);eta=mp.asin(mp.mpf(".001")/R)
    bound=mp.exp(t*tau)*d+P/(2*t*R)
    for a,b in [(P/2-d,P-eta),(P+eta,3*P/2+d)]:
        fn=lambda th:1j*mp.exp(-y*mp.sqrt(R*mp.exp(1j*th))
                                +t*R*mp.exp(1j*th))
        actual=mp.quad(fn,[a,(a+b)/2,b])
        assert abs(actual)<=bound+mp.mpf("1e-25")
        done+=1

# Heat Dirichlet kernel is a ONE-SIDED approximate identity, not zero at x=0.
for y in [mp.mpf(".2"),mp.mpf(1),mp.mpf(2)]:
    ker=lambda v:y/(2*mp.sqrt(P))*v**(-mp.mpf("1.5"))*mp.exp(-y*y/(4*v))
    for s in [mp.mpf(".5"),mp.mpf(2)]:
        v=mp.quad(lambda v:ker(v)*mp.exp(-s*v),[0,.1,1,5,mp.inf])
        close("5.185 Laplace",v,mp.exp(-y*mp.sqrt(s)))
    close("5.186 trace",mp.quad(ker,[0,.02,.1,.3,1]),mp.erfc(y/2))

# (5.190) corrected historical coefficient, not a new source error.
for a,b in [(mp.mpf(1),mp.mpf(1)),(mp.mpf(".7"),mp.mpf("1.4")),
            (mp.mpf(2),mp.mpf(".3"))]:
    lhs=mp.quad(lambda x:(x*(1-x))**(-mp.mpf("1.5"))*
                  mp.exp(-a*a/x-b*b/(1-x)),[0,.15,.5,.85,1])
    close("5.190",lhs,mp.sqrt(P)*(1/a+1/b)*mp.exp(-(a+b)**2))

# (5.208) direct numerical inverse Laplace.
for t in [mp.mpf(".5"),mp.mpf(1),mp.mpf(2)]:
    rhs=2/mp.sqrt(P)*mp.sqrt(t)*mp.exp(-1/(4*t))-mp.erfc(1/(2*mp.sqrt(t)))
    inv=mp.invertlaplace(lambda s:s**(-mp.mpf("1.5"))*
                        mp.exp(-mp.sqrt(s)),t,method="dehoog")
    close("5.208",rhs,inv,"1e-19")

# Bessel continuous part and independent check that the delta at t=1 is NEEDED.
for t in [mp.mpf("1.1"),mp.mpf(2),mp.mpf(4)]:
    direct=mp.quad(lambda x:mp.sin(mp.sqrt(x*(1-x)))*mp.exp(-t*x),[0,.5,1])
    z=mp.sqrt(t*t-1)/2
    close("5.225",direct,P/2*mp.exp(-t/2)*mp.besseli(1,z)/mp.sqrt(t*t-1))
def smooth(t):
    return (mp.exp(-t/2)*mp.besseli(1,mp.sqrt(t*t-1)/2)/
            (2*mp.sqrt(t*t-1))) if t>1 else mp.mpf(0)
for s in [mp.mpf("1.2"),mp.mpf("2.5")]:
    continuous=mp.quad(lambda t:smooth(t)*mp.exp(-s*t),
                       [1,1.5,2,4,8,mp.inf])
    delta=mp.exp(-s-mp.mpf(".5"))
    close("5.227 including delta",continuous+delta,mp.exp(-mp.sqrt(s*s+s)))
    assert abs(continuous-mp.exp(-mp.sqrt(s*s+s)))>mp.mpf("1e-5")
    done+=1

# Mellin beta transform: x=v^8 plus x=1/v^8 stabilizes endpoints.
for s in [mp.mpf(".25"),mp.mpf(".72")]:
    direct=mp.quad(lambda v:8*(v**(8*s-1)+v**(7-8*s))/
                   mp.sqrt(1+v**16),[0,1])
    close("5.240",direct,mp.gamma(s/2)*mp.gamma((1-s)/2)/(2*mp.sqrt(P)))

# log Mellin transforms; use log1p to avoid false endpoint failures.
def mellin_log(s,p):
    lo=mp.quad(lambda v:16*v**(16*s-1)*mp.log1p(v**16)**p,[0,1])
    hi=mp.quad(lambda v:16*v**(-16*s-1)*
               (mp.log1p(v**16)-16*mp.log(v))**p,[0,1])
    return lo+hi
for s in [mp.mpf("-.25"),mp.mpf("-.7")]:
    close("5.248",mellin_log(s,1),P/(s*mp.sin(P*s)))
for s in [mp.mpf("-.5"),mp.mpf("-1.2")]:
    close("5.258",mellin_log(s,2),
          -2*P*(mp.digamma(-s)+mp.euler)/(s*mp.sin(P*s)))

# Right closure valid x>1; left closure required 0<x<1.
for x in [mp.mpf(".2"),mp.mpf(".8")]:
    v=mp.fsum((-1)**(n+1)*x**n/n for n in range(1,400))
    close("5.262 left",v,mp.log(1+x))
for x in [mp.mpf("1.3"),mp.mpf(3)]:
    v=mp.log(x)-mp.fsum((-1)**n/(n*x**n) for n in range(1,300))
    close("5.262 right",v,mp.log(1+x),"1e-28")

chapters=[
 "ch05-07-heat-branch-convolution.tex",
 "ch05-08-stretched-exponential.tex",
 "ch05-09-bessel-two-branches.tex",
 "ch05-10-bilateral-mellin-intro.tex",
 "ch05-11-mellin-log-powers.tex",
 "ch05-12-mellin-inversion-convolution.tex",
 "ch05-problems.tex"]
sources=[(ROOT/"chapters"/f).read_text("utf-8") for f in chapters]
merged="\n".join(sources)
for i in range(167,269):
    tag=rf"\tag{{5.{i}}}\label{{eq:5.{i}}}"
    assert merged.count(tag)==1,(i,merged.count(tag))
for file,src in zip(chapters,sources):
    stack=[]
    for action,env in re.findall(r"\\(begin|end)\{([^}]+)\}",src):
        if action=="begin":stack.append(env)
        else:
            assert stack and stack.pop()==env,(file,env)
    assert not stack,(file,stack)
for i in range(1,16):
    assert rf"\textbf{{5.{i}}}" in sources[6],i
assert r"e^{+y\sqrt R\,e^{i\theta/2}}" in sources[0]
assert "e^{t\\tau_0}\\delta_R" in sources[0]
assert "近似恒等核" in sources[0]
assert "0<x<1" in sources[5] and "x>1" in sources[5]
assert r"e^{-1/2}\delta(t-1)" in sources[2]
print("PASS PDF196-220:",done,"numeric checks + 102 formulas + 15 exercises")
