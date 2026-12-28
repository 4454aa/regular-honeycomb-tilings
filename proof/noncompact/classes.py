"""Exact classification of finite-volume string orthoschemes."""
from fractions import Fraction as Q
from itertools import product
assert __debug__
# a+b sqrt(5)
def sub(x,y):return x[0]-y[0],x[1]-y[1]
def mul(x,y):return x[0]*y[0]+5*x[1]*y[1],x[0]*y[1]+x[1]*y[0]
cos2={3:(Q(1,4),0),4:(Q(1,2),0),5:(Q(3,8),Q(1,8)),6:(Q(3,4),0)}
def det(word):
    x=y=(Q(1),0)
    for i in word:
        x,y=y,sub(y,mul(x,cos2[i]))
    a,b=y
    if a*b>=0:return int(a+b>0)-int(a+b<0)
    return (1 if a>0 else -1)*(1 if a*a>5*b*b else -1)
def show(w):return ''.join(map(str,w))
prev={(x,) for x in cos2}
for d in range(2,9):
    valid=set();kind=[[],[],[],[]]
    for pre in sorted(prev):
        for j in cos2:
            w=pre+(j,);suf=w[1:]
            if suf not in prev:continue
            if det(w)>=0:valid.add(w);continue
            if d>2:kind[2*(det(pre)==0)+(det(suf)==0)].append(show(w))
    if d>2:print('d',d,'compact / finite-faced ideal / infinite-faced ordinary vertices / infinite-faced ideal vertices',kind)
    if d>=5:
        assert {show(w) for w in valid}=={'3'*d,'4'+'3'*(d-1),'3'*(d-1)+'4','4'+'3'*(d-2)+'4'}
    if d>=6:assert not any(kind)
    prev=valid
