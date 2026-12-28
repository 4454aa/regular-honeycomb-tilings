"""Real periodic path certificates for noncompact H3 and the analytic
spine construction in all four compact H3 honeycombs.
Finite path samples are not depicted as entire regions.
"""
from pathlib import Path
import sys, math, json
from collections import deque
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'certificates'),str(ROOT.parent/'tools')]
from verify_paracompact import Mirrors,examples,I,Z,mul,sub,sign
from build_visualizations import Coxeter
class CompactMirrors(Mirrors):
    def translation(self):
        idx=0;e=tuple(I if i==idx else Z for i in range(self.d+1))
        Q=deque([('',e)]);seen={e};norm=self.dot(e,e)
        while Q:
            w,b=Q.popleft()
            t=self.dot(e,b)
            if sign(sub(mul(t,t),mul(norm,norm)))>0:
                return str(idx)+w+str(idx)+w[::-1]
            for i in self.alphabet:
                z=self.act(i,b)
                if z not in seen:seen.add(z);Q.append((i+w,z))
        raise RuntimeError('no ultraparallel mirrors')
def matrix(c,w):
    V=np.eye(c.d+1)
    for ch in w:V=V@c.R[int(ch)]
    return V
def coord(c,w,ideal=False):
    M=matrix(c,w)
    if not ideal:v=M@c.center
    else:v=M@np.sum(c.V,axis=1)
    return list(v[1:]/v[0])
def seedpaths(sym,n,start,walk):
    m=Mirrors(sym);assert m.verify(n,start,walk)>0
    ideal=sign(m.dot(m.v,m.v))==0
    c=Coxeter(tuple(map(int,sym)),infinite=ideal)
    words=[start];w=start
    for k in walk:
        w+=k
        if int(k)==3:words.append(w)
    data=[];samples=[];seen=set();cell_ids={}
    # Render certified seed paths over three cyclic repetitions. Full-cell polygons
    # are available for finite-faced cells; ideal-centred cells use actual flag markers.
    for j in range(-2,4):
        prefix=m.T*j if j>=0 else m.T[::-1]*(-j)
        path=[]
        for w in words:
            U=prefix+w;v=m.act(U,m.v);p=coord(c,U,ideal)
            if v in cell_ids:
                old=cell_ids[v]
                assert old[0]==j%n
            else:
                cell_ids[v]=(j%n,p);samples.append([j%n,p])
            path.append(p)
        data.append([j%n,path])
    # A genuine extension to nearby cells: orbit representatives from the seed
    # path, then choose parents across a shared cell face. Exact shift tests
    # ensure consistency for all (not just displayed) translates.
    reps=[]
    for w in words:
        v=m.act(w,m.v)
        if all(m.shift(a,v) is None for a,_ in reps):reps.append((v,0))
    extra=[]
    for w in words[:-1]:
        v=m.act(w+'3',m.v)
        found=None
        for a,col in reps:
            k=m.shift(a,v)
            if k is not None:found=(col+k)%n;break
        if found is None:found=0;reps.append((v,found))
        for j in range(0,n):
            prefix=m.T*j;U=prefix+w+'3';vv=m.act(U,m.v)
            if vv in cell_ids:continue
            pp=coord(c,U,ideal);cell_ids[vv]=((found+j)%n,pp);extra.append([(found+j)%n,pp])
    return dict(parts=n,paths=data,markers=samples+extra,parameters=dict(T=m.T,start=start,walk=walk,verified_steps=len(words)-1),orientation='preserving',sample='Certified periodic seed paths and exact one-face extensions; not a rendering of whole regions.')
def compact(sym,n=3):
    m=CompactMirrors(sym);c=Coxeter(tuple(map(int,sym)))
    T=matrix(c,m.T);lam=max(np.linalg.eigvals(T).real);L=math.log(lam);assert L>0
    D=2*max(math.acosh(max(1,-c.center@c.J@v/math.sqrt(-v@c.J@v))) for v in c.vertices)
    # center vector is normalized in the Coxeter frame.
    delta=min(math.cosh(L/2)-1,1-math.cos(math.pi/n))
    r=math.asinh(math.sqrt((math.cosh(2*D)-1)/delta+1))+.05
    # Fermi frame of the actual pure hyperbolic translation. Draw its seed
    # curves in intrinsic, unwrapped cylindrical coordinates, NOT as cells.
    paths=[]
    for i in range(n):
        path=[[math.cos(2*math.pi*t/(n*L)-2*math.pi*i/n),math.sin(2*math.pi*t/(n*L)-2*math.pi*i/n),t/(n*L)*3] for t in np.linspace(-n*L,n*L,301)]
        paths.append([i,path])
    return dict(parts=n,paths=paths,markers=[],parameters=dict(T=m.T,translation_length=L,bound_on_cell_diameter=D,fermi_radius=r),orientation='preserving',sample='Analytic Fermi-coordinate spine from the proof, no individual cells drawn.')
def run():
    items=[]
    for sym,n,start,walk in examples:
        case=seedpaths(sym,n,start,walk)
        slug='hyperbolic/3d/h-'+ '-'.join(sym);dest=ROOT/slug;dest.mkdir(parents=True,exist_ok=True)
        data=dict(curvature='hyperbolic',kind='paths',name='Hyperbolic {'+','.join(sym)+'}',schlafli='{'+','.join(sym)+'}',dimension=3,cases=[case])
        (dest/'geometry.js').write_text('window.__PARTITION__='+json.dumps(data,separators=(',',':'))+';',encoding='utf-8')
        items.append(dict(slug=slug,name=data['name'],schlafli=data['schlafli'],curvature='hyperbolic',dimension=3,parts=[n],cells='infinite',mode='paths',note=case['sample']))
        print(sym,'seed points',len(case['markers']),flush=True)
    for sym in ('353','435','534','535'):
        case=compact(sym)
        slug='hyperbolic/3d/h-'+ '-'.join(sym);dest=ROOT/slug;dest.mkdir(parents=True,exist_ok=True)
        data=dict(curvature='hyperbolic',kind='paths',name='Hyperbolic {'+','.join(sym)+'}',schlafli='{'+','.join(sym)+'}',dimension=3,cases=[case])
        (dest/'geometry.js').write_text('window.__PARTITION__='+json.dumps(data,separators=(',',':'))+';',encoding='utf-8')
        items.append(dict(slug=slug,name=data['name'],schlafli=data['schlafli'],curvature='hyperbolic',dimension=3,parts=[3],cells='infinite',mode='paths',note=case['sample']))
        print(sym,'Fermi',case['parameters'],flush=True)
    return items
if __name__=='__main__':print(json.dumps(run()))
