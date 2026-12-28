"""Gram determinants and separation estimates over Q(sqrt(5))."""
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
for cell,c,last in [((3,5),r/3,[3]),((5,3),r/5,[4,5]),((5,3,3),phi/2,[3,4,5])]:
    assert c==c_of(cell) and (Q('.82')-c).positive()
    if cell==(3,5):assert 1-phi*phi*(1-c)==lift(Q(1,3))
    for s in last:
        C=1+2*(c+dihedral[s])/(1-c)
        assert (C-Q('2.6')).positive()
        print('PASS',cell+(s,),'C =',C)
assert 1-Q('2.6')**(-2)>Q('.92')**2
assert (Q('.5')+Q('.92'))/(1+Q('.5')*Q('.92'))>Q('.96')
assert Q('.96')**2>(1+Q('.82'))/2
c=c_of((3,3,3))
assert c==lift(Q(-1,4))
assert 1+2*(c+dihedral[5])/(1-c)==(1+2*r)/5
print('PASS simplex C, direction and contraction bounds')
