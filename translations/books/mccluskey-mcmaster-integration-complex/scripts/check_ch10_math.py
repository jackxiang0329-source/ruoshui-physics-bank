#!/usr/bin/env python3
"""Independent numerical and residue regressions for §10.6 exercises.

This checker uses only Python's standard library. Passing numerical checks
does not mean a theorem proof, page-by-page text match, or visual QA.
"""
import cmath
import math
from pathlib import Path

PI = math.pi


def simpson(f, a, b, n=16000):
    assert n % 2 == 0
    h = (b-a)/n
    acc = f(a)+f(b)
    for k in range(1, n):
        acc += (4 if k%2 else 2)*f(a+k*h)
    return h*acc/3


def close(name, got, target, tol=1e-7):
    if abs(got-target)>tol:
        raise AssertionError(f"{name}: {got} != {target}, tol={tol}")


def run():
    close("10.6.2",simpson(lambda t:1/(17+8*math.cos(t)),0,2*PI),2*PI/15)
    close("10.6.3",simpson(lambda t:1/(13-5*math.sin(t)),0,PI/2),math.atan(1.5)/6)
    close("10.6.4",simpson(lambda t:1/(7+3*math.cos(t)-2*math.sin(t)),0,2*PI),PI/3)
    # x=tan(pi*u/2) maps the whole real axis to u in [-1,1].
    def q5(u):
        if abs(u)==1:return PI/2
        t=PI*u/2;z=math.tan(t)
        return (z*z-z+2)/(z**4+10*z*z+9)*PI/(2*math.cos(t)**2)
    close("10.6.5",simpson(q5,-1,1),5*PI/12)
    def q6(u):
        t=PI*u/2;c=math.cos(t)
        if abs(c)<1e-13:return PI/2
        z=math.tan(t)
        return (z*z+5)/(z**4+81)*PI/(2*c*c)
    close("10.6.6",simpson(q6,0,1),7*PI/(27*math.sqrt(2)))
    close("10.6.7",simpson(lambda x:2*math.cos(x)/(x**4+4),0,45),
          PI/(4*math.e)*(math.cos(1)+math.sin(1)),tol=2e-6)
    close("10.6.8",simpson(lambda x:math.cos(x)/((x*x+1)*(x*x+2)*(x*x+3)),0,50),
          PI/4*(math.exp(-1)-math.sqrt(2)*math.exp(-math.sqrt(2))
                +math.exp(-math.sqrt(3))/math.sqrt(3)))
    close("10.6.9 (n=3,a=1)",simpson(lambda x:2*math.cos(3*x)/(x*x+1)**2,0,80),
          2*PI*math.exp(-3),tol=2e-6)
    # Direct poles, not an evaluation of the real-axis oscillatory integral.
    roots=[math.sqrt(3)+1j,2j,-math.sqrt(3)+1j]
    direct10=2j*PI*sum(cmath.exp(1j*z)/6 for z in roots)
    close("10.6.10",direct10.imag,
          PI/3*(2*math.exp(-1)*math.cos(math.sqrt(3))+math.exp(-2)),1e-12)
    z=-2+1j
    direct11=PI*z*cmath.exp(3j*z)
    close("10.6.11 cos",direct11.real,PI*math.exp(-3)*(math.sin(6)-2*math.cos(6)),1e-12)
    close("10.6.11 sin",direct11.imag,PI*math.exp(-3)*(math.cos(6)+2*math.sin(6)),1e-12)
    # Real-axis pole indentation includes i*pi times real residues.
    direct12=(2j*PI*math.exp(-1)/4
             -1j*PI*(cmath.exp(1j)+cmath.exp(-1j))/4).imag/2
    close("10.6.12",direct12,PI/4*(math.exp(-1)-math.cos(1)),1e-12)
    # Q13 original integral: x³ sin x/(x⁴+8x²+16).
    # Former check 3/(2i)+i-2/(4i)==0 was arithmetic only and did
    # NOT involve the source integrand. Verify the actual double-pole
    # residue of z³ e^{iz}/(z²+4)² at 2i by two different methods.
    ch10_ex=(Path(__file__).resolve().parents[1]/
             "chapters/ch10-exercises.tex").read_text(encoding="utf-8")
    if r"\frac{x^3\sin x}{x^4+8x^2+16}" not in ch10_ex:
        raise AssertionError("10.6 Q13 original integrand changed")
    pole=2j
    F=lambda z:z**3*cmath.exp(1j*z)/(z+2j)**2
    # This is the double-pole residue F'(2i), not a formula imposed
    # by an answer key.
    h=2e-5
    derivative=(F(pole+h)-F(pole-h))/(2*h)
    close("10.6.13 independent finite derivative residue",derivative,0j,1e-8)
    radius=.46
    def residue_integrand(t):
        z=pole+radius*cmath.exp(1j*t)
        dz=1j*radius*cmath.exp(1j*t)
        return z**3*cmath.exp(1j*z)/(z*z+4)**2*dz
    res=simpson(residue_integrand,0,2*PI,4000)/(2j*PI)
    close("10.6.13 actual enclosed-pole contour residue",res,0j,1e-9)
    close("10.6.13 original sine integral", (2j*PI*res).imag,0,1e-8)
    # 10.6.14 PV, after pairing (0,1) with (1,infinity) by t->1/t.
    close("10.6.14",-2/7*simpson(lambda t:1/(1+t*t),0,1),-PI/14)
    def res15(a):
        if abs(a-2)<1e-10:return a/(3*a*a*(a*a+9))
        if abs(a*a+9)<1e-9:return 1/(2*(a*a*a-8))
        return a/(3*a*a*(a*a+9))
    direct15=(2j*PI*(res15(3j)+res15(-1+1j*math.sqrt(3)))+
              1j*PI*res15(2)).real
    close("10.6.15",direct15,3*PI*(13*math.sqrt(3)-18)/1586,1e-12)
    close("10.6.16",simpson(lambda t:math.cos(t)/math.cosh(t),0,22),
          PI/(2*math.cosh(PI/2)))
    close("10.6.17",2*simpson(lambda t:t/(2*math.sinh(t)) if t else .5,0,27),
          PI**2/4)
    close("10.6.18",simpson(lambda t:math.exp(-t*t/2)
          *math.cos(math.sqrt(3)*t*t/2),0,12),math.sqrt(3*PI)/4)
    # 2026-11-02 full-book supplementary proof check: all SIX original
    # source rational integrands in §10.2.4 (PDF232--235). The theorem
    # involves n=0..4, while n=5 is excluded due logarithmic divergence.
    src=(Path(__file__).resolve().parents[1]/
         "chapters/ch10-rational-exercises-trig-lemma.tex").read_text(encoding="utf-8")
    for token in (r"\dfrac1{x^6+1}",r"\dfrac{x}{x^6+1}",
                  r"\dfrac{x^2}{x^6+1}",r"\dfrac{x^3}{x^6+1}",
                  r"\dfrac{x^4}{x^6+1}",r"\dfrac{x^5}{x^6+1}",
                  r"r_1=e^{\pi i/6}",r"r_2=i",r"r_3=e^{5\pi i/6}",
                  r"\operatorname{CPV}\int_{-\infty}^{\infty}"):
        if token not in src:
            raise AssertionError("10.2.4 one of six ORIGINAL source integrands/contours lost: "+token)
    # Endpoint regularization x=t/(1-t) on [0,1]. For n<=4,
    # x^n/(1+x^6) dx = t^n(1-t)^(4-n) dt /
    # ((1-t)^6 + t^6), continuous INCLUDING t=1.
    half={}
    for k in range(5):
        def transformed(t):
            if t==1:
                return 1.0 if k==4 else 0.0
            return t**k*(1-t)**(4-k)/((1-t)**6+t**6)
        half[k]=simpson(transformed,0.,1.,12000)
        exact=PI/(6*math.sin((k+1)*PI/6))
        close(f"10.2.4 n={k} independent beta integral",
              half[k],exact,tol=4e-11)
        # For even k the full-line ordinary integral is 2*half,
        # for odd k it is zero by absolute integrability+oddness.
        full=2*half[k] if k%2==0 else 0.0
        goal=(2*PI/3 if k in (0,4) else PI/3 if k==2 else 0)
        close(f"10.2.4 n={k} full-line source result",
              full,goal,tol=8e-11)
    for k in (1,3):
        # Do an INDEPENDENT integration of the negative half-axis,
        # rather than the vacuous identity half[k]-half[k]==0.
        # x=-t/(1-t) yields the signed integrand below.
        def negative_half(t):
            if t==1:
                return 0.0
            return -t**k*(1-t)**(4-k)/((1-t)**6+t**6)
        neg=simpson(negative_half,0.,1.,12000)
        close(f"10.2.4 n={k} ordinary odd integral",half[k]+neg,0,tol=4e-11)
        close(f"10.2.4 n={k} negative half-axis independently",
              neg,-PI/(6*math.sin((k+1)*PI/6)),tol=4e-11)
    # n=5: integrate x^5/(1+x^6)=log(1+x^6)/6; halfline diverges.
    for R in (10.,100.,1000.):
        actual=math.log1p(R**6)/6
        if actual < math.log(R)-1e-6:
            raise AssertionError("10.2.4 n=5 logarithmic divergence hidden")
    # Independently finite-difference all FOUR complicated source
    # real antiderivatives, including their arctan/log sign patterns.
    def A(u):
        return (math.log1p(u)/6 - math.log(1-u+u*u)/12
                +math.sqrt(3)*math.atan((2*u-1)/math.sqrt(3))/6)
    def B(u):
        return (-math.log1p(u)/6 + math.log(1-u+u*u)/12
                +math.sqrt(3)*math.atan((2*u-1)/math.sqrt(3))/6)
    def C(x, flip=False):
        gplus=1+math.sqrt(3)*x+x*x
        gminus=1-math.sqrt(3)*x+x*x
        return (4*math.atan(x)
                +2*math.atan(math.sqrt(3)+2*x)
                -2*math.atan(math.sqrt(3)-2*x)
                +(1 if not flip else -1)*math.sqrt(3)*math.log(gplus/gminus))/12
    h=1e-5
    for x in (-2.4,-1.15,-.35,0.,.4,1.3,2.7):
        for name,F,target in (
                ("n=1",lambda y:A(y*y), x/(1+x**6)),
                ("n=3",lambda y:B(y*y), x**3/(1+x**6)),
                ("n=0",lambda y:C(y), 1/(1+x**6)),
                ("n=4",lambda y:C(y,True), x**4/(1+x**6))):
            deriv=(F(x+h)-F(x-h))/(2*h)
            close(f"10.2.4 original primitive {name} at {x}",
                  deriv,target,tol=5e-9)
    print("PASS §10.2.4 six real integrands, five absolute convergence values,")
    print("      28 independently differentiated primitive/source probes")

    print("PASS 10.6 exercises 2-18 numerical/residue regression")
    print("NOT VERIFIED: full mathematical proof, source fidelity, figures, PDF rendering")


if __name__=="__main__":
    run()
