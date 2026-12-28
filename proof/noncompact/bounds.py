"""Exact thresholds for finite-rank spherical prefixes. Field arithmetic from the audited package."""
from fractions import Fraction as Q
from typing import NamedTuple
assert __debug__
class K(NamedTuple):
    r: Q
    s: Q=Q(0)
    def __neg__(self):return K(-self.r,-self.s)
    def __add__(self,b):
        b=lift(b);return K(self.r+b.r,self.s+b.s)
    __radd__=__add__
    def __sub__(self,b):return self+(-lift(b))
    def __rsub__(self,b):return lift(b)-self
    def __mul__(self,b):
        b=lift(b);return K(self.r*b.r+5*self.s*b.s,self.r*b.s+self.s*b.r)
    __rmul__=__mul__
    def __truediv__(self,b):
        b=lift(b);d=b.r*b.r-5*b.s*b.s;return self*K(b.r/d,-b.s/d)
    def positive(self):
        a,b=self
        if a*b>=0:return a+b>0
        return (a*a>5*b*b)==(a>0)
def lift(x):return x if isinstance(x,K) else K(Q(x))
r=K(Q(0),Q(1));phi=(1+r)/2
cos2={3:Q(1,4),4:Q(1,2),5:phi*phi/4}
dihedral={3:Q(-1,2),4:Q(0),5:(r-1)/4}
def c_of(symbol):
    # leading principal minors from size 0,1
    a=b=lift(1)
    for m in symbol:
        a,b=b,b-cos2[m]*a
        assert b.positive()
    return 1-2*b/a
dihedral[6]=Q(1,2)
# Exceptional direction polytopes. Entries list the spherical CELL, c,
# and first hyperbolic final label.
for cell,c,s in [((3,5),r/3,3),((5,3),r/5,4),((3,4,3),lift(Q(1,2)),4),
                 ((5,3,3),phi/2,3),((3,3,5),(1+3*r)/8,3)]:
    assert c==c_of(cell)
    assert (c+dihedral[s]).positive()
    if s>3:assert not (c+dihedral[s-1]).positive()
    C=1+2*(c+dihedral[s])/(1-c)
    assert (C*C*(1-c)-2).positive()
    print('PASS exceptional',cell,'c=',c,'first label',s)
for d in range(3,13):
    c=lift(Q(-1,d))
    assert c==c_of([3]*(d-1))
    s=6 if d<5 else 5
    C=1+2*(c+dihedral[s])/(1-c)
    assert (C-1).positive()
    assert ((C*C-1)*(d*d)-(d-1-C)*(d-1-C)).positive()
    if d==12:assert (C*C-2).positive()
    if d==4:
        U=1+2*(c+dihedral[5])/(1-c)
        assert ((d-1-U)*(d-1-U)-(U*U-1)*(d*d)).positive()
    print('PASS simplex d=',d,'label >=',s)
for d in range(3,8):
    c=lift(1-Q(2,d))
    assert c==c_of([3]*(d-2)+[4])
    s=4 if d<5 else 3
    C=1+2*(c+dihedral[s])/(1-c)
    assert C==lift(d*Q(1,2)-1 if s==3 else d-1)
    # C+S/sqrt(d) >= sqrt(d-1), tested via positive differences
    z=d-1-C*C-(C*C-1)/d
    gap=4*C*C*(C*C-1)/d-z*z
    if d==5:assert z.positive() and gap==lift(0)
    else:assert not z.positive() or gap.positive()
    print('PASS orthoplex d=',d,'label >=',s,'equality' if d==5 else 'strict')
assert (Q(7,2)-1)**2>=6
print('PASS exact separation thresholds')
