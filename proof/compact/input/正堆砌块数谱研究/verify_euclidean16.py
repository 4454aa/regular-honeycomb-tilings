"""Exact rational checks for the D4 triality construction."""
from fractions import Fraction as Q
from itertools import product
A=tuple(tuple(Q(a,2) for a in row) for row in
    ((1,1,1,-1),(1,1,-1,1),(1,-1,1,1),(1,-1,-1,-1)))
E=tuple(tuple(int(i==j) for j in range(4)) for i in range(4))
def mv(A,x): return tuple(sum(a*b for a,b in zip(row,x)) for row in A)
def transpose(A): return tuple(zip(*A))
def mm(A,B): return tuple(tuple(sum(a*b for a,b in zip(row,col)) for col in transpose(B)) for row in A)
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def norm2(x): return sum(t*t for t in x)
def d4(x): return all(Q(t).denominator==1 for t in x) and sum(x)%2==0
assert mm(transpose(A),A)==E
assert mm(mm(A,A),A)==E
basis=((1,-1,0,0),(0,1,-1,0),(0,0,1,-1),(0,0,1,1))
assert all(d4(mv(A,x)) and d4(mv(transpose(A),x)) for x in basis)
c0=(1,0,0,0); c1=(Q(1,2),)*4; c2=(Q(1,2),Q(1,2),Q(1,2),-Q(1,2))
assert mv(A,c0)==c1 and mv(A,c1)==c2 and mv(A,c2)==c0
assert all(not d4(sub(a,b)) for a,b in ((c0,c1),(c1,c2),(c0,c2)))
b=(1,-1,0,0); c=add(mv(A,c0),b)
P={add(c0,tuple(s*t for t in u)) for u in E for s in (-1,1)}
gP={add(mv(A,x),b) for x in P}
assert all(d4(x) for x in P|gP)
C=P&gP
assert C=={(2,0,0,0),(1,-1,0,0),(1,0,1,0),(1,0,0,1)}
assert all(norm2(sub(a,b))==2 for a in C for b in C if a!=b)
assert all(norm2(sub(x,c))==1 for x in gP)
assert add(add(b,mv(A,b)),mv(A,mv(A,b)))==(1,-1,2,0)
print("D4 triality, three center classes, common facet and infinite-order shift: PASS")
