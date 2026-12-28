"""Rigorous interval proof. No packages, no floats. Use Python 3 without -O."""
from fractions import Fraction as Q
from itertools import product
assert __debug__
class B:
    def __init__(self,a,b=None):
        self.l=Q(a);self.h=Q(b if b is not None else a)
        assert self.l<=self.h
    def __add__(self,t):
        t=box(t);return B(self.l+t.l,self.h+t.h)
    __radd__=__add__
    def __neg__(self):return B(-self.h,-self.l)
    def __sub__(self,t):return self+(-box(t))
    def __mul__(self,t):
        t=box(t);r=[x*y for x in [self.l,self.h] for y in [t.l,t.h]]
        return B(min(r),max(r))
    __rmul__=__mul__
    def div(self,t):
        t=box(t); assert t.l>0;return self*B(1/t.h,1/t.l)
def box(t):return t if isinstance(t,B) else B(t)
def gt(x,b=0):assert x.l>Q(b),(x.l,b)
def lt(x,b=0):gt(-x,-Q(b))
def checkroot(x,d):
    assert x.l>0 and x.l**2<d.l<=d.h<x.h**2
u=B('2.23606797749978','2.23606797749980');checkroot(u,B(5))
C=(1+2*u).div(5)
S=B('.4447143762011','.4447143762012');checkroot(S,C*C-1)
def cross(state,i):
    v,h=state; a=v[i]; b=C*a+S*h
    w=[(t+(a+b).div(4) if j!=i else -b) for j,t in enumerate(v)]
    k=C*h+S*a;gt(k)
    return w,k
def move(state,*indices):
    for i in indices:state=cross(state,i)
    return state
def values(state):
    v,h=state
    return [t.div(h) for t in v]
def start(*xs):return [B(t) for t in xs],B(1)
def bound(a):return Q(a)**2+3*Q('.275')**2+(Q(a)-3*Q('.275'))**2
assert max(bound('.25'),bound('.995'))<Q('1.25')
gt(((5*C+1)*Q('.275')+5*S).div(4),1)
# The other 4 entries are within sqrt(15(1-M^2))/4 of M/4.
assert 15*(1-Q('.989')**2)<min(Q('.989')-4*Q('.10'),4*Q('.40')-1)**2
gt((C*Q('.21')+S).div(C+S*Q('.21')),'.56')
for m,t in product(['-.989','-1'],['.10','.40']):
    z=values(cross(start(m,t,0,0,0),0))
    gt(z[0],0);gt(z[1],'-.50')
print('PASS thresholds and absence of a second ancestor')
# Entries 3 and 4 cannot affect entries 0,1,2 during these moves.
for m,a,b in product(['-1','-.995'],['.24','.275'],['.24','.275']):
    state=start(m,a,b,0,0)
    for i in (1,2,1,2,1):
        v=values(state)
        lt(v[0],'-.989');gt(v[1],'.21');gt(v[2],'.21')
        state=move(state,0,i,0)
print('PASS pentagon: 8 corners x 5 sites')
# Indices 2,3,4 are named in descending order; estimates need no ordering.
for args in product(['-1','-.989'],['.21','.40'],*([['.10','.40']]*3)):
    state=start(*args)
    for k,i in enumerate((1,2,3,4,0),1):
        state=cross(state,i);v=values(state)
        for t in v:gt(t,'-.95')
        if k==1:
            for j in (0,1):lt(v[j],'-.51')
            for j in (2,3,4):gt(v[j],0)
        if k in (2,3):
            for j in range(k+1,5):
                for h in range(k+1):gt(v[j]-v[h])
        if k==4:
            gt(v[0],'.30')
            for j in (0,1):
                for h in (2,3,4):gt(v[j]-v[h])
        if k==5:
            lt(v[0],'-.56');gt(v[4],'-.50')
            for j,h in ((1,2),(2,3),(3,4),(4,0)):gt(v[j]-v[h])
print('PASS five-step reset: 32 corners x 5 steps')
