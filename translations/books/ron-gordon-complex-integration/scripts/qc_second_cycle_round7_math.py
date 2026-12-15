#!/usr/bin/env python3
"""Independent second-cycle QC7 verification, original PDF pp.189–220.
Reproduce: python scripts/qc_second_cycle_round7_math.py
Requirements: mpmath. Selected integrals, not a proof of all 134 formulas.
"""
import mpmath as mp
mp.mp.dps=42
tested=0
def check(tag,actual,expected,tol="1e-29"):
    global tested
    err=abs(actual-expected)
    print(tag,mp.nstr(err,7))
    assert err<mp.mpf(tol),(tag,actual,expected)
    tested+=1

# Correction of original branch jump in (5.245),(5.247),(5.251),(5.253).
# The chosen arg z in [0,2pi) implies arg z -> pi on BOTH sides
# of the negative cut; only log(1+z) has the +i*pi/-i*pi jump.
def mellin_log(s,power):
    return mp.quad(lambda t:mp.exp(s*t)*mp.log1p(mp.exp(t))**power,
                   [-280,-20,0,20,280])
def J(s):
    return mp.quad(lambda t:mp.exp(t)*(1+mp.exp(t))**(s-1)*t,
                   [-280,-20,0,20,280])
for s in (-mp.mpf(".5"),-mp.mpf(".7"),mp.mpc("-.5",".25")):
    I1=mellin_log(s,1);I2=mellin_log(s,2)
    c=1-mp.exp(2j*mp.pi*s); phase=mp.exp(1j*mp.pi*s)
    check("(5.248)",I1,mp.pi/(s*mp.sin(mp.pi*s)))
    check("(5.258)",I2,-2*mp.pi*(mp.digamma(-s)+mp.euler)/(s*mp.sin(mp.pi*s)))
    check("correct (5.247) contour sum",c*I1-2j*mp.pi*phase*(-1/s),0)
    check("correct (5.253) contour sum",c*I2-4j*mp.pi*phase*J(s),0)
    wrong=c*I1+2j*mp.pi*phase*(-1/s)
    assert abs(wrong)>1, "old inconsistent branch formula should fail"

# (5.190) corrected heat-kernel convolution.
for a,b in ((mp.mpf(1),mp.mpf(1)),(mp.mpf(".7"),mp.mpf("1.3"))):
    value=mp.quad(lambda t:t**(-mp.mpf("1.5"))*(1-t)**(-mp.mpf("1.5"))
       *mp.exp(-a*a/t-b*b/(1-t)),[0,mp.mpf(".5"),1])
    check("(5.190)",value,mp.sqrt(mp.pi)*(1/a+1/b)*mp.exp(-(a+b)**2))

# (5.208) independent Laplace-transform check.
for s in (mp.mpf(1),mp.mpf(3)):
    u=lambda t:2/mp.sqrt(mp.pi)*mp.sqrt(t)*mp.exp(-1/(4*t)) \
                 -mp.erfc(1/(2*mp.sqrt(t)))
    check("(5.208)",mp.quad(lambda t:mp.exp(-s*t)*u(t),
                            [0,mp.mpf(".05"),mp.mpf(".5"),2,10,mp.inf]),
          mp.exp(-mp.sqrt(s))/s**mp.mpf("1.5"))

# (5.225) branch-cut integral and modified Bessel identity.
for t in (mp.mpf("1.2"),mp.mpf(3)):
    value=mp.quad(lambda x:mp.sin(mp.sqrt(x*(1-x)))*mp.exp(-t*x),
                  [0,mp.mpf(".5"),1])
    check("(5.225)",value,mp.pi/2*mp.exp(-t/2)
          *mp.besseli(1,mp.sqrt(t*t-1)/2)/mp.sqrt(t*t-1))

# (5.226): the delta of weight exp(-1/2) at t=1 is ESSENTIAL.
# (5.227) without the delta fails every one of these Laplace checks.
for s in (mp.mpf(1),mp.mpf(2),mp.mpf(4)):
    continuous=lambda t:mp.exp(-t/2)/(2*mp.sqrt(t*t-1)) \
                     *mp.besseli(1,mp.sqrt(t*t-1)/2)
    val=mp.quad(lambda t:mp.exp(-s*t)*continuous(t),
                [1,2,10,mp.inf])
    check("(5.226) delta + continuous",mp.exp(-s-mp.mpf(".5"))+val,
          mp.exp(-mp.sqrt(s*s+s)))
    assert abs(val-mp.exp(-mp.sqrt(s*s+s)))>mp.mpf("1e-4")

print("PASS:",tested,"independent high-precision sample comparisons")
