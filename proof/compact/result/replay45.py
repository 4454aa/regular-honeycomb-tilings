"""Generate or check exact {4,5} bar covers. Python 3, no dependencies."""
import sys,json
from pathlib import Path
assert __debug__
# Lorentz first column (t, beta*x, beta*y), t,x,y in Z[phi], beta^2=phi.
# Each entry represents a pair. In the first row the spatial entries carry
# an implicit beta; in the spatial rows the time entry carries it instead.
Z=(0,0); I=(1,0); E=((I,Z,Z),(Z,I,Z),(Z,Z,I))
def add(p,q):return p[0]+q[0],p[1]+q[1]
def neg(p):return -p[0],-p[1]
def phi(p):return p[1],p[0]+p[1]
def positive(p):
    # sign of 2a+b + b sqrt(5)
    a,b=p; a=2*a+b
    if a*b>=0:return a+b>0
    return (a*a>5*b*b)==(a>0)
def greater(x,y):
    for p,q in zip(x,y):
        if p!=q:return positive(add(p,neg(q)))
    return False
def cross(M,i):
    # boost along signed coordinate direction, transports both axes
    j=1+i%2; s=(lambda x:x) if i<2 else neg
    out=[]
    for k,row in enumerate(M):
        a,b=row[0],row[j]; w=list(row)
        w[0]=add(phi(a),s(phi(b) if k==0 else b))
        w[j]=add(phi(b),s(a if k==0 else phi(a)))
        out.append(tuple(w))
    return tuple(out)
def key(M):return tuple(row[0] for row in M)
def walk(word):
    M=E
    for i in word:M=cross(M,int(i))
    return M
def ball(R):
    words={key(E):''}; level=[('',E)]
    for _ in range(R):
        nxt=[]
        for w,M in level:
            for i in range(4):
                N=cross(M,i); y=key(N)
                if y not in words:
                    words[y]=w+str(i);nxt.append((words[y],N))
        level=nxt
    return words
def extreme(M,maximum=True):
    ix=0; best=key(cross(M,0))
    for j in (1,2,3):
        q=key(cross(M,j))
        if greater(q,best)==maximum:best=q;ix=j
    return ix
def generate(R,n):
    words=ball(R); bars=set()
    for w in words.values():
        M=walk(w); i=extreme(M); dep=0
        while True:
            N=cross(M,i^2)
            if extreme(N)!=i:break
            assert greater(key(M),key(N))
            M=N;dep+=1
        # use a word returning to block start in initially transported frame
        bars.add(w+str(i^2)*(dep%n)+str(i))
    # same block can have different encodings, retain just one
    keep={}
    for b in sorted(bars,key=lambda t:(len(t),t)):
        keep.setdefault(key(walk(b[:-1])),b)
    return dict(radius=R,n=n,core=len(words),bars=sorted(keep.values()))
def verify(c):
    core=ball(c['radius']);seen=set()
    assert len(core)==c['core'] and c['n']>0
    for b in c['bars']:
        assert set(b)<=set("0123")
        M=walk(b[:-1]);i=int(b[-1]);hits=False
        for _ in range(c['n']):
            x=key(M);assert x not in seen;seen.add(x)
            hits|=x in core
            M=cross(M,i)
        assert hits
    assert set(core)<=seen
    print('PASS n=%d R=%d core=%d bars=%d covered=%d'%(c['n'],c['radius'],len(core),len(c['bars']),len(seen)))
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='make':
        c=generate(int(sys.argv[2]),int(sys.argv[3]));verify(c)
        Path(sys.argv[4]).write_text(json.dumps(c,indent=1)+'\n')
    else:
        for path in sys.argv[1:] or sorted(Path(__file__).parent.glob('bar*.json')):verify(json.loads(Path(path).read_text()))
