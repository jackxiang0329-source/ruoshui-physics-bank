#!/usr/bin/env python3
"""Post-second-cycle independent Chapter6 QA: gamma endpoint and Figures6.5-6.6.

Reproduce: python scripts/qc_prepress_ch06_gamma_figures.py
Requires mpmath; numerical assertions are NOT substitutes for full 949-formula proof.
"""
import mpmath as mp
mp.mp.dps=65
pi=mp.pi
constant=mp.log(2*pi)/2
checks=0

def nearly(tag,got,want,tol="1e-46"):
    global checks
    err=abs(got-want)
    print(tag,"error",mp.nstr(err,9))
    assert err<mp.mpf(tol),(tag,got,want)
    checks+=1

# True EM formula on [1,n+1] with g=logGamma and B1({x})={x}-1/2.
# If its integral lower endpoint is replaced by 0, then the Raabe
# integral 0.5*log(2*pi) MUST be subtracted from the remainder.
for n in (1,2,4,8):
    S=mp.fsum(mp.loggamma(k) for k in range(1,n+2))
    J=mp.quad(mp.loggamma,[0,mp.mpf(".5"),1,n+1])
    em=mp.fsum(mp.quad(lambda x:(x-k-mp.mpf(".5"))*mp.digamma(x),
                          [k,k+1]) for k in range(1,n+1))
    naive=J+mp.loggamma(n+1)/2+em
    nearly(f"(6.112) corrected n={n}",S,naive-constant)
    nearly(f"(6.112) missing endpoint constant n={n}",S-naive,-constant)

# Fig6.5: the true maximum is theta=0 at the center of [-pi,pi].
for z in (1,10,100):
    f=lambda theta:mp.exp(z*(mp.cos(theta)-1))
    nearly(f"Figure6.5 central peak z={z}",f(0),1)
    assert f(-pi)<f(-mp.mpf(1))<f(0)
    assert f(0)>f(mp.mpf(1))>f(pi)
    nearly(f"Figure6.5 symmetric z={z}",f(-mp.mpf("1.2")),f(mp.mpf("1.2")))

# Fig6.6: I_n=int_0^(pi/4) tan(x)^n dx; evaluate without cancellation
# via digamma and compare with 1/(2n)-1/(2n^3)+5/(2n^5).
for n in (3,4,5,6,8,10,15,20,30,50,80,100,150,200,300,500):
    n=mp.mpf(n)
    exact=(mp.digamma((n+3)/4)-mp.digamma((n+1)/4))/4
    residual=exact-1/(2*n)+1/(2*n**3)
    ratio=residual*n**5/mp.mpf("2.5")
    print("Figure6.6",int(n),"residual",mp.nstr(residual,11),
          "ratio_to_asymptotic",mp.nstr(ratio,10))
    assert residual>0 and 0<ratio<mp.mpf("1.001")
    checks+=1
print("PASS:",checks,"independent mathematical checks")
