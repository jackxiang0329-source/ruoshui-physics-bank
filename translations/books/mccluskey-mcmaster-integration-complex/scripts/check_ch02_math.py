#!/usr/bin/env python3
"""Small independent Chapter 2 exercise regression and source-erratum guard."""
import cmath
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def close(name,a,b,tol=2e-11):
    if abs(a-b)>tol:
        raise AssertionError(f"{name}: {a} != {b}")


def main():
    x=(2+2*math.sqrt(3)*1j)**4/(2-2j)**3
    close("2.5(4d)",x,4+4*math.sqrt(3)+1j*(4*math.sqrt(3)-4))
    close("2.5(5b) attained max",abs((5*cmath.exp(1j*math.pi/6))**2+
                    1+1j*math.sqrt(3)),27)
    close("2.5(6) sharp upper",abs(1-(-8)+(-8)**2),73)
    for r in (7.,7.5,8.):
        for k in range(97):
            z=r*cmath.exp(2j*math.pi*k/97)
            if abs(1-z+z*z)<40-1e-9:
                raise AssertionError("2.5(6) annulus lower bound")
    if math.sqrt(74)/9>=1:
        raise AssertionError("2.5(11c) geometric modulus")
    for n in range(1,6):
        for z in (.2,-.4,.25+.1j):
            t=0j
            for k in range(100):
                t+=(k+1)*(k+2)*(k+3)/6*z**k
            close(f"2.5(12b) z={z}",t,1/(1-z)**4)
    sine=sum(math.sin(math.pi*k/17) for k in range(1,17))
    cosine=sum(math.cos(math.pi*k/17) for k in range(1,17))
    close("2.5(15c) correct sine sum",sine,1/math.tan(math.pi/34))
    if sine<10 or sine>11:
        raise AssertionError("2.5(15c) original nonzero")
    close("2.5(15d) cosine sum",cosine,0)
    # Keep the source's erroneous printed claim traceable instead of silently
    # replacing the original exercise by a different statement.
    exercises=(ROOT/"chapters/ch02-exercises.tex").read_text(encoding="utf-8")
    errata=(ROOT/"errata.md").read_text(encoding="utf-8")
    if "此处严格照录原书命题" not in exercises or "cot" not in errata:
        raise AssertionError("Chapter 2 printed error or exact correction missing")
    print("PASS Chapter 2 exercise numerical checks and source erratum guard")


if __name__=="__main__":
    main()
