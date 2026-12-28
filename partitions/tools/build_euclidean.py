"""Certified Euclidean finite-window pictures. Colors are whole-cell assignments."""
from pathlib import Path
import math,json,itertools,collections
ROOT=Path(__file__).resolve().parents[1]
R=8
def xy(a,b): return (a+b/2,math.sqrt(3)*b/2)
def polar(x,y,m):return int(math.floor((math.atan2(y,x)%(2*math.pi))/(2*math.pi/m)+1e-9))%m
def square_color(a,b,n):
    if n==1:return 0
    if n==2:return int(a<0)
    q=0 if a>=0 and b>=0 else 1 if a<0<=b else 2 if a<0 and b<0 else 3
    if n==4:return q
    A,B=[(a,b),(b,-a-1),(-a-1,-b-1),(-b-1,a)][q]
    return 2*q+int(B>A)
def tri_color(a,b,t,n):
    x,y=xy(a+t,b+t)
    if n==1:return 0
    if n==4:
        X=2*a+b+3*t;Y=b+t
        return 0 if X>.5 and Y>0 else 1 if X<.5 and Y>1 else 2 if X<.5 and Y<1 else 3
    k=polar(x,y,6)
    if n==2:return k//3
    if n==3:return k//2
    if n==6:return k
    th=-k*math.pi/3;u=x*math.cos(th)-y*math.sin(th);v=x*math.sin(th)+y*math.cos(th)
    B=math.floor(2*v/math.sqrt(3)+1e-8);A=math.floor(u-v/math.sqrt(3)+1e-8)
    return 2*k+int(B>A)
def hex_color(a,b,n):
    if n==1:return 0
    if n==2:return int(b<=0)
    X=2*a+b;Y=b
    if n==4:return 0 if X>=1 and Y>=1 else 1 if X<=0 and Y>=2 else 2 if X<=-1 and Y<=1 else 3
    A,B=a,b
    for k in range(3):
        if B>=1 and A+B>=1:break
        A,B=B,1-A-B
    assert B>=1 and A+B>=1
    if n==3:return k
    s,t=A+B-1,B-1
    half=int(t>s)
    if half:s,t=t-1,s
    if n==6:return 2*k+half
    return 4*k+2*half+int(t>s-t)
def grid(kind,n):
    cells=[]
    for a,b in itertools.product(range(-2*R,2*R+1),repeat=2):
        if kind=='square':
            x,y=a+.5,b+.5
            if abs(x)>R or abs(y)>R:continue
            cells.append([square_color(a,b,n),[[a,b],[a+1,b],[a+1,b+1],[a,b+1]]])
        elif kind=='triangular':
            for t in (1/3,2/3):
                x,y=xy(a+t,b+t)
                if abs(x)>R or abs(y)>R:continue
                ps=[xy(a,b),xy(a+1,b),xy(a,b+1)] if t<.5 else [xy(a+1,b+1),xy(a,b+1),xy(a+1,b)]
                cells.append([tri_color(a,b,t,n),ps])
        else:
            x,y=xy(a,b)
            if abs(x)>R or abs(y)>R:continue
            cells.append([hex_color(a,b,n),[(x+math.cos(math.pi/6+j*math.pi/3)/math.sqrt(3),y+math.sin(math.pi/6+j*math.pi/3)/math.sqrt(3)) for j in range(6)]])
    assert set(c[0] for c in cells)==set(range(n)),(kind,n)
    return {'parts':n,'cells':cells,'window':[-R,R,-R,R],'orientation':'reflections' if n in (8,12) or kind!='square' and n==4 else 'preserving'}
def cubic(n):
    # seed walk on quotient by x -> x+2, then exact equivariant BFS.
    path=[(0,0,0)]
    for j in range(2*n):
        x,y,z=path[-1];path.extend([(x+1,y,z),(x+1,y+1,z)])
    path.append((2*n,2*n,1))
    for j in range(2*n-1,-1,-1):path.append((2*n,j,1))
    path.append((2*n,0,0))
    colors={};Q=collections.deque()
    for x,y,z in path:
        v=(x%2,y,z);c=(-x//2)%n
        # correct representative translate exponent
        c=(-(x//2))%n
        if v in colors: assert colors[v]==c
        else:colors[v]=c;Q.append(v)
    target={(x%2,y,z) for x in range(2*n) for y in range(-2,2*n+3) for z in range(-2,4)}
    missing=target-set(colors)
    while missing:
        x,y,z=Q.popleft()
        for dx,dy,dz in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            w=((x+dx)%2,y+dy,z+dz);j=(x+dx)//2
            if w not in colors:colors[w]=(colors[x,y,z]-j)%n;Q.append(w);missing.discard(w)
    cells=[]
    for x,y,z in itertools.product(range(2*n),range(-2,2*n+3),range(-2,4)):
        c=(colors[x%2,y,z]+x//2)%n
        cells.append([c,x,y,z])
    seeds=[ [ (i+j*n)%n, x+2*(i+j*n),y,z] for i in range(n) for j in range(-1,2) for x,y,z in path if 0<=x+2*(i+j*n)<2*n]
    return {'parts':n,'voxels':cells,'seeds':seeds,'axis':'x','period':2*n,'orientation':'preserving'}
def run():
    items=[]
    for kind,sym,ns in [('square','4,4',(1,2,4,8)),('triangular','3,6',(1,2,3,4,6,12)),('hexagonal','6,3',(1,2,3,4,6,12)),('cubic','4,3,4',(3,5,7,12))]:
        d=3 if kind=='cubic' else 2;slug='euclidean/'+str(d)+'d/e-'+sym.replace(',','-');dest=ROOT/slug;dest.mkdir(parents=True,exist_ok=True)
        cases=[cubic(n) if d==3 else grid(kind,n) for n in ns]
        data=dict(curvature='euclidean',kind='voxels' if d==3 else 'plane',name=kind.title()+' tessellation',schlafli='{'+sym+'}',dimension=d,cases=cases,certificate='proof/connected-partition-spectrum.md')
        (dest/'geometry.js').write_text('window.__PARTITION__='+json.dumps(data,separators=(',',':'))+';',encoding='utf-8')
        items.append(dict(slug=slug,name=data['name'],schlafli=data['schlafli'],curvature='euclidean',dimension=d,parts=list(ns),cells='infinite',mode=data['kind'],note='Exact finite window of the integer-coordinate construction.'))
        print(kind,[len(c.get('cells',c.get('voxels',[]))) for c in cases],flush=True)
    return items
if __name__=='__main__': print(json.dumps(run()))
