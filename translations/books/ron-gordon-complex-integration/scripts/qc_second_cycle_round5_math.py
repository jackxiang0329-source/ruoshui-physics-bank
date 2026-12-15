#!/usr/bin/env python3
"""Second-cycle QC batch 5: Ch4 (PDF pp119-152). Independent identities and PV tests."""
import mpmath as m
m.mp.dps=45
def check(tag, v, w, tol="1e-24"):
    error=abs(v-w)
    print(tag, "error",m.nstr(error,8))
    assert error<m.mpf(tol),tag
pi=m.pi
# Invert the x>1 tail by x -> 1/t: PV pairs become ordinary (0,1) integrals.
I=m.quad(lambda x:-2*m.log(x)/(1-x*x),[0,m.mpf(".5"),1])
check("(4.26)",I,pi*pi/4)
check("(4.47)",m.quad(lambda x:m.log(x)**2/(x*x-1)**2,[0,m.mpf(".5"),m.mpf(".9"),1,2,10,m.inf]),pi*pi/4)
check("(4.48) PV",m.quad(lambda x:m.log(x)/(1-x*x),[0,m.mpf(".5"),1]),-pi*pi/8)
check("(4.73)",m.quad(lambda x:m.log(x)*m.log(1+x)/(x*x-1),[0,m.mpf(".5"),1,2,10,m.inf]),m.mpf(7)/8*m.zeta(3)+pi*pi*m.log(2)/4)
check("(4.74) PV",m.quad(lambda x:-m.log(x)/(1-x*x),[0,m.mpf(".5"),1]),pi*pi/8)
check("(4.88)",m.quad(lambda x:x/(1+m.exp(x)),[0,1,10,40,100]),pi*pi/12)
check("(4.111)",m.nsum(lambda k:1/(2*k*k+2*k+1),[0,m.inf]),pi/2*m.tanh(pi/2))
# Hilbert transform (4.116)-(4.117) for u(t)=e^-t^2, v(x)=e^-x^2 erfi(x)
for omega in (m.mpf(".3"),m.mpf("1"),m.mpf("2")):
    u=lambda t:m.exp(-t*t)
    # Subtract the singular value u(omega): PV 1/(t-omega) over symmetric (-L,L).
    L=m.mpf("15")
    regular=m.quad(lambda t:(u(t)-u(omega))/(t-omega),[-L,omega, L])
    pv=regular+u(omega)*m.log((L-omega)/(L+omega))
    check("(4.117)",-pv/pi,m.exp(-omega*omega)*m.erfi(omega),"5e-22")
print("PASS: Chapter 4 second-cycle numeric regression")
