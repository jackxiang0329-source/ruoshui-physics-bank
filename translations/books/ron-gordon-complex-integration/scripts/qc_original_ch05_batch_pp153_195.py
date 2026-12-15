#!/usr/bin/env python3
"""Original PDF pp153-195: independent chapter-5 formula and mathematics audit.

Verify one-to-one numbered displays, LaTeX environments, five critical source
edge cases, and numerical transformations. Not a whole-book typesetting pass.
"""
from pathlib import Path
import mpmath as mp
import re

mp.mp.dps = 37
P = mp.pi
ROOT = Path(__file__).resolve().parents[1]

def close(label, actual, expected, tolerance="1e-19"):
    error = abs(actual-expected)
    assert error < mp.mpf(tolerance), (label, actual, expected, error)

# Contour/Fresnel coefficient: earlier source (5.24) and (5.31) lacked 4.
for k in [mp.mpf(".5"), mp.mpf(2)]:
    z = mp.exp(1j*P/4)*mp.sqrt(P/k)/2
    close("5.30", z, mp.exp(1j*P/4)*mp.quad(
        lambda t:mp.exp(-k*t*t),[0,1,mp.inf]))
    close("5.32", 4*mp.re(z), mp.sqrt(2*P/k))

# Stable Lorentz/Cauchy convolution, including the COALESCENT 2nd-order pole.
for a,b,x in [("1","1","0"),(".6","1.4",".7"),("2","1","-.2")]:
    a,b,x=map(mp.mpf,(a,b,x))
    convolution=mp.quad(lambda t:a*b/P**2/
               ((a*a+t*t)*(b*b+(x-t)**2)),[-mp.inf,-3,0,3,mp.inf])
    close("5.39",convolution,(a+b)/(P*((a+b)**2+x*x)))

# 5.48 and 5.64: compare raw pulse overlap, piecewise rule, sign functions.
def overlap(t,T):
    lo=max(mp.mpf(0),t-2*T); hi=min(T,t)
    return T*(t*(hi-lo)-(hi*hi-lo*lo)/2) if hi>lo else mp.mpf(0)
def piecewise(t,T):
    if t<0 or t>3*T:return mp.mpf(0)
    if t<=T:return T*t*t/2
    if t<=2*T:return T*T*t-T**3/2
    return 3*T**3/2+T*T*t-T*t*t/2
def signs(t,T):
    return ((3*T**3+2*T*T*t-T*t*t)*mp.sign(3*T-t)
       -(4*T**3-T*t*t)*mp.sign(2*T-t)
       -(-T**3+2*T*T*t-T*t*t)*mp.sign(T-t)
       +T*t*t*mp.sign(t))/4
for T in [mp.mpf(1),mp.mpf("1.8")]:
    for q in ["-.25","0",".4","1","1.6","2","2.7","3","3.3"]:
        t=T*mp.mpf(q)
        close("5.48",overlap(t,T),piecewise(t,T))
        close("5.64",signs(t,T),piecewise(t,T))

# Fourier transforms of time-limited pulses: zero frequency is removable.
T=mp.mpf("1.3")
for w in [mp.mpf(".4"),mp.mpf("1.7")]:
    f=mp.quad(lambda t:T*mp.exp(1j*w*t),[0,T])
    g=mp.quad(lambda t:t*mp.exp(1j*w*t),[0,2*T])
    close("5.50",f,T*(mp.exp(1j*w*T)-1)/(1j*w))
    close("5.51",g,(1/w**2-2j*T/w)*mp.exp(2j*w*T)-1/w**2)

# Exact coefficient of F_7 and nontrivial Poisson correction at k=2*pi.
coef=[1,-7,21,-35,35,-21,7,-1]
shifts=[7,5,3,1,-1,-3,-5,-7]
def F7(k):
    return P/mp.mpf(92160)*sum(c*(k+j)**6*mp.sign(k+j)
                                for c,j in zip(coef,shifts))
close("5.114 at 0",F7(0),5887*P/11520)
close("5.114 at 2pi",F7(2*P),P/mp.mpf(46080)*(7-2*P)**6)
close("5.115",F7(0)+2*F7(2*P),
      5887*P/11520+P/mp.mpf(23040)*(7-2*P)**6)

# Arctan-product Parseval and J(s) with independent finite-interval integral.
for a,b in [(mp.mpf(".7"),mp.mpf("1.5")),(mp.mpf(2),mp.mpf(2))]:
    direct=2*mp.quad(lambda x:mp.atan(a*x)*mp.atan(b*x)/x**2,[0,1,mp.inf])
    close("5.79",direct,P*(a*mp.log(1+b/a)+b*mp.log(1+a/b)))
for s in [mp.mpf("1.3"),mp.mpf(2),mp.mpf(3)]:
    direct=mp.quad(lambda k:1/((s-1j*k)*mp.sqrt(s-1-1j*k)),[-1,1])/2
    q=mp.sqrt((s-1)**2+1)
    r=mp.sqrt(2*q-2*(s-1))
    close("5.84",direct,mp.log((1+q+r)/(1+q-r))/2)

# Shifted Poisson theorem: with positive Fourier exponent the SHIFT is negative.
a=mp.mpf(7);mu=mp.mpf(".37");x=mp.mpf(".23")
samples=mp.fsum(mp.exp(-a*(n+x-mu)**2) for n in range(-10,11))
def transform(k):
    return mp.sqrt(P/a)*mp.exp(-k*k/(4*a))*mp.exp(1j*k*mu)
freq=mp.fsum(mp.exp(-2j*P*n*x)*transform(2*P*n) for n in range(-10,11))
close("5.119 non-even",samples,freq)

# Complex erfi series: check published 'global 5e-17 error' counterexample.
def erf_approx_at_iy(y):
    return 1j/P*(y+2*mp.fsum(mp.exp(-mp.mpf(n*n)/4)*mp.sinh(n*y)/n
                                    for n in range(1,75)))
y=mp.mpf(3)
delta=abs(mp.erf(1j*y)-erf_approx_at_iy(y))
assert delta>mp.mpf("5e-17")
E=2*mp.fsum(mp.exp(-4*P**2*n*n) for n in range(1,8))
bound=2*E/mp.sqrt(P)*mp.quad(lambda u:mp.exp(u*u),[0,y])
assert delta<bound

# Laplace ODE: zero forcing, different roots, both initial values.
for a,b,c,x0,v0,t in [("1","3","2","1",".6",".5"),
                       ("2","5","1","-.3",".2","1.2")]:
    a,b,c,x0,v0,t=map(mp.mpf,(a,b,c,x0,v0,t))
    A=a*x0;B=a*v0+b*x0
    z1=(-b+mp.sqrt(b*b-4*a*c))/(2*a)
    z2=(-b-mp.sqrt(b*b-4*a*c))/(2*a)
    def h(q):
        return ((A*z1+B)*mp.exp(z1*q)/(2*a*z1+b)
               +(A*z2+B)*mp.exp(z2*q)/(2*a*z2+b))
    close("5.151 value",h(0),x0)
    close("5.151 derivative",mp.diff(h,0),v0)
    close("5.151 ODE",a*mp.diff(h,t,2)+b*mp.diff(h,t)+c*h(t),0)

files=[
 "ch05-00-fourier-foundations.tex","ch05-01-convolution-a.tex",
 "ch05-01-convolution-b.tex","ch05-02-parseval.tex",
 "ch05-03-analytic-fourier.tex","ch05-04-poisson-sinc.tex",
 "ch05-05-complex-erf-laplace-intro.tex","ch05-06-laplace-ode-heat.tex"]
sources=[(ROOT/"chapters"/p).read_text("utf-8") for p in files]
combined="\n".join(sources)
for num in range(1,167):
    tag=rf"\tag{{5.{num}}}\label{{eq:5.{num}}}"
    assert combined.count(tag)==1,(num,combined.count(tag))
for path,s in zip(files,sources):
    stack=[]
    for act,env in re.findall(r"\\(begin|end)\{([^}]+)\}",s):
        if act=="begin":stack.append(env)
        else:
            assert stack and stack.pop()==env,(path,env)
    assert not stack,(path,stack)
assert "重合极点的适用域补充" in sources[1]
assert "零频率的可去奇点" in sources[1]
assert r"\frac{\pi}{92160}" in sources[5]
assert "严格误差上界" in sources[6]
print("PASS ch05 original PDF153-195: 166 equations, 8 TeX parts, independent transforms / inversions")
