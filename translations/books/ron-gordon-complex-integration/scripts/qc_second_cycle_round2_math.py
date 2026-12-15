#!/usr/bin/env python3
"""Independent 35-digit finite-contour tests for Chapter 2, second QC cycle.
Run: python scripts/qc_second_cycle_round2_math.py
The tests use the EXACT truncated contours, not just limiting formulas.
"""
from __future__ import annotations
import mpmath as mp

mp.mp.dps = 35

def contour(a: int, b: int, *, outer=9, width="0.08", radius="0.24") -> complex:
    a, b, R = map(mp.mpf, (a,b,outer))
    e, rho = mp.mpf(width),mp.mpf(radius)
    alpha,delta = mp.asin(e/rho),mp.asin(e/R)
    L,d=mp.sqrt(R*R-e*e),mp.sqrt(rho*rho-e*e)
    assert 0 < e < rho < a < R and b < R
    f=lambda z:mp.log(a*a+z*z)/(b*b+z*z)
    def integral(z,dz,lo,hi):
        return mp.quad(lambda t:f(z(t))*dz(t),[lo,hi])
    def vertical(sign,lo,hi):
        return integral(lambda y:sign*e+1j*y,lambda _:1j,lo,hi)
    def arc(center,lo,hi):
        return integral(lambda q:1j*center+rho*mp.exp(1j*q),
                        lambda q:1j*rho*mp.exp(1j*q),lo,hi)
    def big(lo,hi):
        return integral(lambda q:R*mp.exp(1j*q),
                        lambda q:1j*R*mp.exp(1j*q),lo,hi)
    pieces=[integral(lambda t:t,lambda _:1,-R,R),
            big(0,mp.pi/2-delta)]
    if a>=b:
        # For a>b, ib is INSIDE the contour; for a=b, ib=ia is excluded.
        pieces.extend((vertical(1,L,a+d),
                       arc(a,mp.pi/2-alpha,-3*mp.pi/2+alpha),
                       vertical(-1,a+d,L)))
    else:
        # For a<b, ia and ib are excluded with their respective detours.
        pieces.extend((vertical(1,L,b+d),
                       arc(b,mp.pi/2-alpha,-mp.pi/2+alpha),
                       vertical(1,b-d,a+d),
                       arc(a,mp.pi/2-alpha,-3*mp.pi/2+alpha),
                       vertical(-1,a+d,b-d),
                       arc(b,-mp.pi/2-alpha,-3*mp.pi/2+alpha),
                       vertical(-1,b+d,L)))
    pieces.append(big(mp.pi/2+delta,mp.pi))
    return sum(pieces)

def main():
    for a,b in ((2,1),(1,2),(1,1)):
        actual=contour(a,b)
        expected=mp.pi*mp.log(a*a-b*b)/b if a>b else mp.mpc(0)
        error=abs(actual-expected)
        print(f"a={a}, b={b}: contour={mp.nstr(actual,22)} "
              f"expected={mp.nstr(expected,22)} error={mp.nstr(error,6)}")
        assert error<mp.mpf("1e-26")
    print("PASS: all finite six/ten-segment contour tests")

if __name__=="__main__":
    main()
