"""Exact inertia of the Gram matrix of a string Coxeter diagram.
Python 3 and SymPy. Use 'inf' for tangent walls and 'inf:3/2' for
ultraparallel walls with cosh(distance)=3/2. No bit-size bound promised.
"""
from math import lcm
import sympy as s
import sys
assert __debug__
def inertia(words):
    edges=[str(m).lower().split(':') for m in words]
    assert edges
    for e in edges:
        if e[0]=='inf':
            assert len(e) in (1,2)
            if len(e)==2:assert s.Rational(e[1])>=1
        else:assert len(e)==1 and int(e[0])>=3
    L=lcm(3,*(int(e[0]) for e in edges if e[0]!='inf'))
    x=s.symbols('x')
    # x=2*cos(pi/L) is the largest real root of its minimal polynomial
    M=s.Poly(s.minimal_polynomial(2*s.cos(s.pi/L),x),x,domain=s.QQ)
    bounds=M.intervals()[-1][0]
    def poly(v):return s.Poly(v,x,domain=s.QQ)
    one=poly(1)
    def times(a,b):return (a*b).rem(M)
    def two_cos(k):
        if k==0:return poly(2)
        if k==1:return poly(x).rem(M)
        h=k//2;t=two_cos(h)
        if k%2==0:return times(t,t)-poly(2)
        return times(t,two_cos(h+1))-poly(x).rem(M)
    def sign(f):
        nonlocal bounds
        if f.is_zero:return 0
        while True:
            a,b=bounds;lo=hi=s.S.Zero
            for c in f.all_coeffs():
                v=(lo*a,lo*b,hi*a,hi*b);lo=min(v)+c;hi=max(v)+c
            if lo>0:return 1
            if hi<0:return -1
            assert a!=b
            bounds=M.refine_root(a,b,steps=4)
    a=b=one; seq=[1,1]
    for e in edges:
        t=poly(s.Rational(e[1] if len(e)>1 else 1)) if e[0]=='inf' else two_cos(L//int(e[0])).mul_ground(s.Rational(1,2))
        a,b=b,b-times(a,times(t,t))
        seq.append(sign(b))
    nz=[j for j in seq if j];negative=sum(i!=j for i,j in zip(nz,nz[1:]))
    zero=int(seq[-1]==0)
    return (len(edges)+1-negative-zero,negative,zero)
def classify(word):
    d=len(word);G=inertia(word)
    if G==(d,1,0):
        P=inertia(word[:-1]);V=inertia(word[1:])
        mode='finite-volume' if P[1]==V[1]==0 else 'infinite-volume'
        return G,mode,('finite' if P==(d,0,0) else 'infinite')+' facets'
    if G[1]>=2:return G,'impossible in a Lorentz space'
    return G,'outside full-rank hyperbolic case'
if __name__=='__main__':
    if len(sys.argv)>1:
        assert len(sys.argv)>=3
        print(classify(sys.argv[1:]))
    else:
        for w in [[4,5],[3,3,3,4,3],[3,4,3,3,3],[3,3,7],[7,3,3],['inf',3],[3,'inf'],['inf','inf'],[3,3,3,3,3,'inf'],['inf:3/2',3,3],['inf']*6,[4,3,4]]:
            print(w,classify(w))
        for d in range(3,14):
            assert classify([3]*(d-1)+['inf'])==((d,1,0),'infinite-volume','finite facets')
            assert classify(['inf']+[3]*(d-1))==((d,1,0),'infinite-volume','infinite facets')
        assert inertia(['inf']*6)==(5,2,0)
        print('PASS exact inertia examples')
