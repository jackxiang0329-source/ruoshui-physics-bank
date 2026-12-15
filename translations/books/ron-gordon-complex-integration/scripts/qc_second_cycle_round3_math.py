#!/usr/bin/env python3
"""Second-cycle independent numeric checks: Ron Gordon Chapter 3 (PDF pp65-91).
Run with: python scripts/qc_second_cycle_round3_math.py
Requires mpmath. Precision 45 decimal digits; PV test uses pole subtraction.
"""
import mpmath as mp
mp.mp.dps=45
pi=mp.pi
def check(tag,got,want,tol="5e-27"):
    e=abs(got-want)
    print(f"{tag}: error {mp.nstr(e,5)}")
    if e>=mp.mpf(tol): raise AssertionError(tag)
for a,b in [(.3,.45),(-.42,.65),(0,.55)]:
    a,b=mp.mpf(str(a)),mp.mpf(str(b))
    got=mp.quad(lambda x:x**a/(x*x+2*x*mp.cos(pi*b)+1),[0,1,mp.inf])
    want=pi*mp.sin(pi*a*b)/(mp.sin(pi*a)*mp.sin(pi*b)) if a else pi*b/mp.sin(pi*b)
    check("(3.10)",got,want)
check("(3.24)",mp.quad(lambda x:1/(1+x**3),[0,1,mp.inf]),2*mp.sqrt(3)*pi/9)
check("(3.32)",mp.quad(lambda x:mp.log(x)/(1+x**3),[0,1,mp.inf]),-2*pi*pi/27)
check("(3.51)",mp.quad(lambda x:x/(x*x+1)/(mp.exp(pi*x)+1),[0,1,10,mp.inf]),(mp.log(2)-mp.euler)/2)
for a,b in [(mp.mpf("1.2"),mp.mpf("1.7")),(mp.mpf("-1.2"),mp.mpf("1.7")),(mp.mpf("1"),mp.mpf("1"))]:
    d=lambda x:a*a*mp.cos(x)**2+b*b*mp.sin(x)**2
    check("(3.55)",mp.quad(lambda t:1/d(t),[0,pi/2,pi]),pi/abs(a*b))
    check("(3.76)",mp.quad(lambda t:t/d(t),[0,pi/2,pi]),pi*pi/(2*abs(a*b)))
check("(3.79)",mp.quad(lambda x:x*mp.sin(x)/(1+mp.cos(x)**2),[0,pi/2,pi]),pi*pi/4)
q=mp.sqrt(2);z=q-1
check("(3.121)",mp.quad(lambda x:x*mp.cos(x)/(1+mp.sin(x)**2),[0,pi/2,pi]),mp.log(q+1)**2-pi*pi/4)
check("(3.122)",mp.quad(lambda x:x*(mp.sin(x)+mp.cos(x))*(2-mp.sin(x)*mp.cos(x))/(2+mp.sin(x)**2*mp.cos(x)**2),[0,pi/2,pi]),mp.log(q+1)**2)
for a in (mp.mpf(".3"),mp.mpf("1"),mp.mpf("1.6")):
    check("(3.128)",mp.quad(lambda t:mp.exp(a*mp.cos(t))*mp.cos(mp.sin(t)),[0,pi,2*pi]),2*pi*mp.besseli(0,mp.sqrt(a*a-1)))
D=lambda x:x**4-6*x*x+1
D1=4*z**3-12*z
D2=12*z*z-12
for a in (mp.mpf(".2"),mp.mpf(".64"),mp.mpf("1.2")):
    A=z**(1+a)/D1
    def regular(x):
        if abs(x-z)<mp.mpf("1e-22"):
            return (1+a)*z**a/D1-A*D2/(2*D1)
        return x**(1+a)/D(x)-A/(x-z)
    pv=mp.quad(regular,[0,z/2,z,2*z,1])+A*mp.log((1-z)/z)
    cosval=2*mp.quad(lambda t:mp.cos(a*t)/(1+mp.sin(t)**2),[0,pi])
    sinval=mp.quad(lambda t:mp.sin(a*t)/(1+mp.sin(t)**2),[0,pi])
    check("(3.96)",cosval,-8*mp.sin(pi*a)*pv+pi/q*z**a*(1+mp.cos(pi*a)),"5e-20")
    check("(3.97)",sinval,pi/(2*q)*z**a*mp.sin(pi*a)-8*mp.sin(pi*a/2)**2*pv,"5e-20")
print("PASS: Chapter 3 second-cycle selected numerical checks")
