"""Independent exact tests in Q(sqrt5) and its ordered quadratic extension.
No interval arithmetic, no inspection of the previous Python checkers."""
from fractions import Fraction as F
from itertools import product
assert __debug__
def sign(a):return (a>0)-(a<0)
class Quad:
 def __init__(self,a,b=0):self.a,self.b=self.cast(a),self.cast(b)
 cast=F
 rad=5
 def co(self,x):return x if type(x)==type(self) else type(self)(x)
 def __add__(self,x):
    x=self.co(x);return type(self)(self.a+x.a,self.b+x.b)
 __radd__=__add__
 def __neg__(self):return type(self)(-self.a,-self.b)
 def __sub__(self,x):return self+(-self.co(x))
 def __rsub__(self,x):return -self+x
 def __mul__(self,x):
    x=self.co(x);return type(self)(self.a*x.a+self.rad*self.b*x.b,self.a*x.b+self.b*x.a)
 __rmul__=__mul__
 def sg(self):
    a,b=self.a,self.b
    sa,sb=map(lambda t:t.sg() if isinstance(t,Quad) else sign(t),(a,b))
    if sa*sb>=0:return sign(sa+sb)
    d=a*a-self.rad*b*b
    return sa*(d.sg() if isinstance(d,Quad) else sign(d))
C=Quad(F(1,5),F(2,5))
class Ext(Quad):
 cast=staticmethod(lambda x:x if isinstance(x,Quad) else Quad(x))
 rad=C*C-1
S=Ext(0,1);c=Ext(C)
def diagram():
 cos2={3:Quad('1/4'),4:Quad('1/2'),5:Quad('3/8','1/8')}
 def sig(w):
    a=b=Quad(1)
    for k in w:a,b=b,b-cos2[k]*a
    return b.sg()
 expected={3:['353','435','534','535'],4:['3335','4335','5333','5334','5335']}
 for d in range(3,8):
    W=[w for w in product((3,4,5),repeat=d) if all(sig(w[i:j])>0 for i in range(d) for j in range(i+1,d+1) if j-i<d)]
    show=lambda s:[''.join(map(str,w)) for w in W if sig(w)==s]
    print('d',d,'compact hyperbolic',show(-1),'Euclidean',show(0))
    assert show(-1)==expected.get(d,[])
    assert set(show(0))=={'4'+'3'*(d-2)+'4'}|({'3343','3433'} if d==4 else set())
    if d>=5:assert set(show(1))=={'3'*d,'4'+'3'*(d-1),'3'*(d-1)+'4'}
diagram()
# Dual linear functional propagation. Instead of advancing corner values,
# pull each required inequality back, then minimize on the entire box.
def test(word,terms,box):
    v=[Ext(terms.get(i,0)) for i in range(6)]
    for i in reversed(word):
        z=sum((v[k] for k in range(5) if k!=i),Ext(0))*F(1,4)
        v[i],v[5]=(1+c)*z-c*v[i]+S*v[5],S*(z-v[i])+c*v[5]
    minimum=v[5]
    for k in range(5):
        if not v[k].sg():continue
        l,h=box[k]
        minimum+=v[k]*F(l if v[k].sg()>0 else h,1000)
    assert minimum.sg()>0,(word,terms)
def lower(w,i,x,b):test(w,{i:1000,5:-x},b)
def upper(w,i,x,b):test(w,{i:-1000,5:x},b)
def before(w,i,j,b):test(w,{i:1,j:-1},b)
def positive(w,b):test(w,{5:1},b)
assert (5*(c*F(275,1000)+S)+F(275,1000)-4).sg()>0
assert (c*F(21,100)+S-(c+S*F(21,100))*F(56,100)).sg()>0
for h in [250,995]:assert 4*(h*h+3*275**2+(h-825)**2)<5000000
assert 15*(1000**2-989**2)<min(989-400,1600-1000)**2
B=[(-1000,-989),(210,400)]+[(100,400)]*3
Z=[(-1000,-989)]+[(100,400)]*4
positive([0],Z)
for j in range(5):lower([0],j,-500,Z)
R=[(-1000,-995),(240,275),(240,275)]
w=[]
for i in [1,2,1,2,1]:
 positive(w,R);upper(w,0,-989,R)
 for j in [1,2]:lower(w,j,210,R)
 w=w+[0,i,0]
w=[]
for k in [1,2,3,4,0]:
 w=w+[k];positive(w,B)
 for i in range(5):lower(w,i,-950,B)
 if k==1:
    for i in (0,1):upper(w,i,-510,B)
    for i in (2,3,4):lower(w,i,0,B)
 if k in (2,3):
    for i in range(k+1,5):
        for j in range(k+1):before(w,i,j,B)
 if k==4:
    lower(w,0,300,B)
    for i in [0,1]:
        for j in [2,3,4]:before(w,i,j,B)
 if k==0:
    upper(w,0,-560,B);lower(w,4,-500,B)
    for i in range(1,5):before(w,i,(i+1)%5,B)
print('PASS exact dual inequalities')
