"""Export certified partitions of all eleven ordinary regular polytopes.
Geometry is for visualization only; exact permutations/coverage are checked separately.
"""
from pathlib import Path
import sys, json, math, itertools, collections
import numpy as np
from scipy.spatial import ConvexHull
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'certificates'))
import verify_spherical_spectrum as exact
NAMES={'33':'Tetrahedron','43':'Cube','34':'Octahedron','53':'Dodecahedron','35':'Icosahedron','333':'5-cell','433':'Tesseract','334':'16-cell','343':'24-cell','533':'120-cell','335':'600-cell'}
def coords(sym,R):
    d=len(R);G=np.eye(d)
    for i,k in enumerate(sym): G[i,i+1]=G[i+1,i]=-math.cos(math.pi/int(k))
    normals=np.linalg.cholesky(G)
    x=np.linalg.solve(normals,np.eye(d)[-1]); x/=np.linalg.norm(x)
    out={0:x}; q=[0]
    for i in q:
        for j,r in enumerate(R):
            k=r[i];y=out[i]-2*np.dot(out[i],normals[j])*normals[j]
            if k not in out:out[k]=y;q.append(k)
            else:assert np.linalg.norm(out[k]-y)<1e-7
    return np.array([out[i] for i in range(len(R[0]))])
def partitions(sym,R,E,C):
    N=len(R[0]);adj=[set() for _ in range(N)]
    for a,b in E:adj[a].add(b);adj[b].add(a)
    ident=tuple(range(N));ans={}
    def record(n,B,maps):
        groups=[sorted(g[v] for v in B) for g in maps]
        assert sorted(sum(groups,[]))==list(range(N))
        for A in groups:
            seen={A[0]};Q=[A[0]]
            for v in Q:
                for u in adj[v]&set(A):
                    if u not in seen:seen.add(u);Q.append(u)
            assert len(seen)==len(A)
        ans[n]={'parts':n,'prototype':list(B),'groups':groups,'correspondence':[[g[v] for v in B] for g in maps],'motions':[np.linalg.lstsq(C,C[list(g)],rcond=None)[0].round(10).tolist() for g in maps]}
    moves=[exact.mul(R[0],r) for r in R[1:]]
    trans={0:ident};Q=[0]
    for v in Q:
        for a in moves:
            if a[v] not in trans:trans[a[v]]=exact.mul(a,trans[v]);Q.append(a[v])
    record(1,list(range(N)),[ident]);record(N,[0],list(trans.values()))
    if sym in exact.DATA:
        for size,line in exact.DATA[sym][2].items():
            gens=[exact.rotation(R,w) for w in line.split()]
            H=exact.closure(gens,size)
            for n in range(2,size+1):
                if n!=size and (len(gens)!=1 or size%n):continue
                K=H[::size//n];record(n,exact.reps(K,adj),K)
            if sym=='335' and size==25:
                for n,(B,words) in exact.EXTRA.items():
                    maps=[exact.mul(h,exact.rotation(R,w)) for w in words for h in H]
                    record(n,B,maps)
                    if n==150:
                        z=exact.rotation(R,'23');record(300,B[:2],maps+[exact.mul(g,exact.mul(z,z)) for g in maps])
    else:
        H=exact.closure(moves,3000)
        for n in range(2,N):
            if N%n:continue
            k=N//n
            for B in itertools.combinations(range(N),k):
                if B[0]!=0:break
                Bset=set(B); seen={0}; Q=[0]
                for v in Q:
                    for u in adj[v]&Bset:
                        if u not in seen:seen.add(u);Q.append(u)
                if len(seen)!=k:continue
                orbit={}
                for g in H:
                    A=frozenset(g[v] for v in B);orbit.setdefault(A,g)
                by=[[] for _ in range(N)]
                for A in orbit:
                    for v in A:by[v].append(A)
                def cover(rem):
                    if not rem:return []
                    v=min(rem,key=lambda x:sum(A<=rem for A in by[x]))
                    for A in by[v]:
                        if A<=rem:
                            tail=cover(rem-A)
                            if tail is not None:return [A]+tail
                    return None
                rest=cover(set(range(N))-Bset)
                if rest is not None:
                    record(n,B,[ident]+[orbit[A] for A in rest]);break
            assert n in ans,(sym,n)
    assert set(ans)=={n for n in range(1,N+1) if N%n==0}
    return [ans[n] for n in sorted(ans)]
def surface(C):
    hull=ConvexHull(C);V=[]
    for e in hull.equations:
        y=-e[:-1]/e[-1]
        if not any(np.linalg.norm(y-x)<1e-7 for x in V):V.append(y)
    faces=[]
    for c in C:
        ix=[i for i,v in enumerate(V) if abs(v@c-1)<1e-6]
        vv=np.array([V[i] for i in ix]);a=vv.mean(axis=0);u=vv[0]-a;u/=np.linalg.norm(u);w=np.cross(c,u)
        ix=[ix[i] for i in np.argsort(np.arctan2((vv-a)@w,(vv-a)@u))]
        faces.append(ix)
    V=np.array(V);V/=max(np.linalg.norm(v) for v in V)
    return V.tolist(),faces
def run():
    items=[]
    for sym,name in NAMES.items():
        R,E=exact.poly(sym);C=coords(sym,R);cases=partitions(sym,R,E,C)
        d=len(sym);slug='spherical/'+str(d)+'d/s-'+ '-'.join(sym)
        dest=ROOT/slug;dest.mkdir(parents=True,exist_ok=True)
        data=dict(curvature='spherical',kind='surface' if d==2 else 'graph4',name=name,schlafli='{'+','.join(sym)+'}',dimension=d,ambient_dimension=d+1,N=len(C),nodes=C.tolist(),edges=sorted(E),cases=cases,orientation='preserving',certificate='certificates/verify_spherical_spectrum.py')
        if d==2:data['vertices'],data['faces']=surface(C)
        (dest/'geometry.js').write_text('window.__PARTITION__='+json.dumps(data,separators=(',',':'))+';',encoding='utf-8')
        items.append(dict(slug=slug,name=name,schlafli=data['schlafli'],curvature='spherical',dimension=d,parts=[x['parts'] for x in cases],cells=len(C),mode=data['kind'],note='Complete finite partition; 4D view shows exact facet adjacency projected into 3D.'))
        print(name,len(C),len(cases),flush=True)
    return items
if __name__=='__main__': print(json.dumps(run()))
