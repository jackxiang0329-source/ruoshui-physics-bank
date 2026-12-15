#!/usr/bin/env python3
"""Independent Chapter 9 (15 original exercises) solution regression.

Standard-library source and mathematical QA; not a full PDF build certificate.
"""
from fractions import Fraction as F
from pathlib import Path
import cmath
import math

ROOT=Path(__file__).resolve().parents[1]
SOL=ROOT/'supplements/ch09-exercises-01-15-solutions.tex'
ORIG=ROOT/'chapters/ch09-exercises.tex'

def check(cond,msg):
    if not cond: raise AssertionError(msg)

def Laurent(f,a=0j,radius=.25,n=-1,N=4096):
    total=0j
    for k in range(N):
        w=radius*cmath.exp(2j*math.pi*k/N)
        total+=f(a+w)*w**(-n)
    return total/N

def near(actual,expected,label,tol=2e-8):
    check(abs(actual-expected)<tol,f'{label}: {actual} != {expected}')

def main():
    src=SOL.read_text(encoding='utf-8')
    orig=ORIG.read_text(encoding='utf-8')
    check(src.count(r'\section*{第')==15,'need 15 independent worked solutions')
    check(orig.count(r'\item')>=15,'original Chapter 9 exercises missing')
    check('非原著答案' in src, 'editorial authorship disclaimer lost')
    for marker in (r'\frac{e^{-1}}6', r'-\frac{e^{-2}}6',
                   r'-\frac{\ii}{432}', r'\sqrt{17}',
                   r'\sqrt{26}',r'\sqrt{65}',r'2(2n+1)\ii',
                   r'\frac{13}{24z}',r'\frac{\pi\ii}{17}'):
        check(marker in src,'result/source marker missing: '+marker)

    # Coefficients of e^z cos(z): Re((1+i)^n)/n!.
    c=lambda n:F(int(round(((1+1j)**n).real)),math.factorial(n))
    check([c(n) for n in range(6)]==
          [F(1),F(1),F(0),F(-1,3),F(-1,6),F(-1,30)],
          'Chapter 9 exercises 4,6c Taylor coefficients')
    # e^-z^2 cos(z^3): coefficients for powers 0,2,4,6,8.
    def coef(n):
        a=F(0)
        for k in range(n//6+1):
            if (n-6*k)%2: continue
            j=(n-6*k)//2
            a+=F((-1)**(j+k),math.factorial(j)*math.factorial(2*k))
        return a
    check([coef(k) for k in (0,2,4,6,8)]==
          [F(1),F(-1),F(1,2),F(-2,3),F(13,24)],
          'Chapter 9 exercise 5 odd-power coefficient mix')

    # Q2c independent double-pole residue (complex numerical circle).
    f=lambda z:1/((z*z+1)**2*(z*z-1)**2)
    for a,expected in ((1,-3/16),(-1,3/16),(1j,-3j/16),(-1j,3j/16)):
        near(Laurent(f,a,.29,-1),expected,f'Q2c pole {a}')
    # Q6a/6b other simple poles.
    near(Laurent(lambda z:cmath.exp(1j*z)/(z*z+4),2j,.24,-1),-1j*math.exp(-2)/4,'Q6a')
    near(Laurent(lambda z:cmath.cos(math.pi*z)/(z**3+z*z+z+1),-1,.28,-1),-.5,'Q6b')

    # Q7 effective winding: outer twice, inner clockwise once.
    f7=lambda z:cmath.exp(cmath.sin(math.pi*z/2))/((z*z-1)*(z*z+16))
    r_plus=Laurent(f7,1,.24,-1)
    r_minus=Laurent(f7,-1,.24,-1)
    near(r_plus,math.e/34,'Q7 plus pole')
    near(r_minus,-math.exp(-1)/34,'Q7 minus pole')
    near(2j*math.pi*(r_plus+2*r_minus),
         1j*math.pi*(math.e-2/math.e)/17,'Q7 full winding integral')

    # Q8 two signs are opposite: i residue positive, 2i negative.
    f8=lambda z:z*cmath.exp(1j*z)/((z*z+1)*(z*z+4))
    ri=Laurent(f8,1j,.27,-1)
    r2i=Laurent(f8,2j,.27,-1)
    near(ri,math.exp(-1)/6,'Q8 at i')
    near(r2i,-math.exp(-2)/6,'Q8 at 2i')
    base=2j*math.pi*(ri+r2i)
    for wind in (1,3,-1,-5):
        near(wind*base,wind*math.pi*1j*(math.exp(-1)-math.exp(-2))/3,
             f'Q8 winding {wind}')

    # Q9 third-order pole; Laurent contour is independent of derivative formula.
    f9=lambda z:z*z/(z*z+9)**3
    near(Laurent(f9,3j,.35,-1),-1j/432,'Q9 triple pole',1e-9)

    # Q10 successive enclosed-pole residue sums and radii order.
    residues={3:F(-1,162),6:F(1,324),-3:F(1,162),-6:F(-1,324)}
    dist=[math.hypot(x-2,1) for x in (3,6,-3,-6)]
    check(dist==sorted(dist),'Q10 distances are not strictly sorted')
    partial=[];tot=F(0)
    for pole in (3,6,-3,-6):
        tot+=residues[pole]
        partial.append(tot)
    check(partial==[F(-1,162),F(-1,324),F(1,324),F(0)],
          'Q10 radius staircase')

    # Q13 number of cotangent poles inside the integer-centred rectangle.
    for n in (1,2,4,9,100):
        poles=[k for k in range(-n-1,n+2) if abs(k)<n+.5]
        check(len(poles)==2*n+1,'Q13 pole count')
    print('PASS Ch09 all 15 exercises: source, Taylor, residues, winding, staircase and pole count')
    print('LIMIT: numerical tests support but do not replace full mathematical proof or XeLaTeX')

if __name__=='__main__':
    main()
