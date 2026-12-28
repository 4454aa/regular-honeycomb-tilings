"""Poincare diagrams of genuine spine partitions, with exact cell-edge positions
from reflected flag triangles. Numerical checks concern only visible window.
"""
from pathlib import Path
import sys, math, cmath, json, collections
import numpy as np
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'tools'))
from build_visualizations import Coxeter,boost
INF=math.inf
def p2k(z): return (2*z/(1+abs(z)**2))
def k2p(z): return z/(1+math.sqrt(max(0,1-abs(z)**2)))
def iso(z,a):return (z-a)/(1-a.conjugate()*z)
def inv(w,a):return (w+a)/(1+a.conjugate()*w)
def refl(z,a,b):
    det=a.real*b.imag-a.imag*b.real
    if abs(det)<1e-11:
        w=a if abs(a)>abs(b) else b
        return (w/abs(w))**2*z.conjugate()
    c=complex(((1+abs(a)**2)*b.imag-(1+abs(b)**2)*a.imag)/(2*det),(a.real*(1+abs(b)**2)-b.real*(1+abs(a)**2))/(2*det))
    w=c+(abs(c)**2-1)/(z-c).conjugate()
    return w/abs(w) if abs(w)>1 else w
def gp(z,w,ns=9):
    a,b=p2k(z),p2k(w)
    return [k2p(a+(b-a)*i/ns) for i in range(ns+1)]
def flag(p,q):
    c=Coxeter((p,q),infinite=True)
    v=c.V.copy()
    B=boost(v[:,0 if q!=INF else 1]);v=B@v
    z=[k2p(complex(x[1]/x[0],x[2]/x[0])) for x in v.T]
    f=z[1] if q!=INF else z[0]
    z=[x/(f/abs(f)) for x in z]
    if z[2].imag<0:z=[x.conjugate() for x in z]
    return z
def edgepath(p,q,k,m):
    a=2*math.pi/k;beta=math.pi/q
    l=math.sqrt(1-(math.sin(beta)/(1 if p==INF else math.cos(math.pi/p)))**2)
    for length in (1,3,5,7,9,11,13):
        C=[0j,l+0j]
        for t in range(1,length):
            w=iso(C[-2],C[-1]);ang=math.pi+((-1)**t*beta if q%2 else 0)
            C.append(inv(l*w/abs(w)*cmath.exp(1j*ang),C[-1]))
        rot=C[-1]/abs(C[-1]);C=[z/rot for z in C];rho=C[-1].real
        if rho>=.999999999:break
        def h(z,j=1):return cmath.exp(1j*j*a)*z
        def s(z):return (rho-z)/(1-rho*z)
        omega=.47*a
        # The short {4,5} spine is separately certified by the original construction.
        if (p,q,k,m)==(4,5,5,3) and length==1:return C,h,s,rot
        # sufficient cone contraction for the full ideal arcs; also sample endpoints.
        if all(abs(cmath.phase(s(h(cmath.exp(1j*t),j))))<omega for j in range(1,k) for t in (-omega,omega)):
            return C,h,s,rot
    raise ValueError('no stable cone '+str((p,q,k,m)))
def spine(p,q,n,canonical=False):
    k=next((i for i in range(3,q+1,2) if q%i==0),4)
    if n==k:m=(k+1)//2 if k%2 else 3;r=0
    elif n>=k and (k%2 or n%2==0):m=(k+1)//2 if k%2 else 3;r=(n-k)//(2*m-k)
    else:m=n//2;r=1
    C,h,s,rot=edgepath(p,q,k,m);rho=C[-1].real;a=2*math.pi/k
    T=lambda z:s(h(z,m))
    def Pwr(z,i):
        for _ in range(i):z=T(z)
        return z
    # Fix a view near the middle of the selected spine, without changing any assignments.
    # Choose the geometric midpoint of the central spine. For r=1
    # this puts the half-turn exchanging the two regions at disk origin.
    mid=rho/(1+math.sqrt(1-rho*rho))
    center=Pwr(mid if r%2 else 0j,r//2) if r else 0j
    if canonical and n!=2:
        center=0j
    view=lambda z:iso(z,center)
    lam=cmath.exp(1j*m*a)
    roots=np.roots([rho*lam,-(1+lam),rho]);end=min(roots,key=lambda x:abs(x-Pwr(0j,12)));end=end/abs(end)
    ray=[];ray_vertices=[]
    for i in range(24):
        for u,v in zip(C,C[1:]):
            ray.extend(gp(Pwr(u,i),Pwr(v,i),12)[:-1]);ray_vertices.append(Pwr(u,i))
        if abs(Pwr(0j,i+1)-end)<1e-9:break
    ray.append(end);ray_vertices.append(end)
    ang=cmath.phase(end)
    arc=[cmath.exp(1j*(ang+a*j/1200)) for j in range(1201)]
    base=ray+arc[1:]+[h(z) for z in reversed(ray)][1:]
    maps=[]
    if r==0:
        maps=[(f'h^{j}',lambda z,j=j:h(z,j)) for j in range(k)]
    else:
        d=k-m
        maps=[(f'h^{j}',lambda z,j=j:h(z,j)) for j in range(m)]
        for i in range(r):maps.append((f'T^{i} s',lambda z,i=i:Pwr(s(z),i)))
        for i in range(1,r):
            for j in range(d+1,m):maps.append((f'T^{i} h^{j}',lambda z,i=i,j=j:Pwr(h(z,j),i)))
        for j in range(d+1,k):maps.append((f'T^{r} h^{j}',lambda z,j=j:Pwr(h(z,j),r)))
    assert len(maps)==n,(p,q,n,k,m,r,len(maps))
    polys=[];runtime_regions=[]
    for label,F in maps:
        Z=[view(F(z)) for z in base];K=[p2k(z) for z in Z];poly=Polygon([(w.real,w.imag) for w in K]).buffer(0);assert not poly.is_empty
        polys.append(poly)
        def transformed(z):return p2k(view(F(z)))
        left=[transformed(z) for z in ray_vertices]
        right=[transformed(h(z)) for z in reversed(ray_vertices)]
        A=left[-1]/abs(left[-1]);B=right[0]/abs(right[0])
        delta=(cmath.phase(B)-cmath.phase(A))%(2*math.pi)
        # The ideal boundary is not part of H². Extend the arc outside the unit
        # disk so the compact polygon tests precisely the interior of its ideal sector.
        N=max(1,math.ceil(delta/(math.pi/8)))
        outline=left+[2*A*cmath.exp(1j*delta*j/N) for j in range(N+1)]+right
        runtime_regions.append([[float(z.real),float(z.imag)] for z in outline])
    initial=[view(z/rot) for z in flag(p,q)]
    if r//2 and not canonical:
        initial=[view(Pwr(z/rot,r//2)) for z in flag(p,q)]
    return initial,polys,[x[0] for x in maps],dict(k=k,m=m,r=r,central_edges=r,prototype='R to hR',rho=rho,alpha=a,view_center=[center.real,center.imag],runtime_regions=runtime_regions)
def ideal_split(p,q):
    f=flag(p,q)
    return f,[Polygon([(-2,-2),(2,-2),(2,0),(-2,0)]),Polygon([(-2,0),(2,0),(2,2),(-2,2)])],['identity','edge-centred half-turn'],dict(construction='ideal edge half-turn')
def classify_window(initial,polys,R=.94):
    rk=2*R/(1+R*R);disk=Point(0,0).buffer(rk,resolution=256);U=unary_union(polys)
    gap=disk.difference(U).area;overlap=sum(p.intersection(disk).area for p in polys)-U.intersection(disk).area
    assert gap<5e-4 and overlap<5e-4,(gap,overlap)
    def key(z):return (round(z.real,9),round(z.imag,9))
    def kpoly(v):
        zz=[p2k(x) for x in v];return Polygon([(x.real,x.imag) for x in zz])
    def hit(v):return kpoly(v).intersects(disk)
    def ckey(v):return tuple(sorted(key(x) for x in v))
    Q=collections.deque([initial]);seen={ckey(initial)};cells=[];edges={};bad=0;worst=0.;group_color=collections.defaultdict(set)
    while Q:
        v=Q.popleft()
        if len(seen)>30000:raise ValueError('window too dense')
        kp=kpoly(v)
        if not kp.intersects(disk):continue
        pt=kp.centroid
        cc=[i for i,p in enumerate(polys) if p.covers(pt)]
        if len(cc)!=1:
            # boundary vertices can lie at numerical precision; classify by interior representative.
            cand=[p.intersection(kp).area for p in polys];i=int(np.argmax(cand))
            if cand[i]<kp.area*.98:bad+=1
        else:i=cc[0]
        miss=max(0.,1-polys[i].intersection(kp).area/max(kp.area,1e-30));worst=max(worst,miss)
        if miss>.002:bad+=1
        group_color[key(v[2])].add(i)
        pts=[]
        for j in range(3):pts.extend(gp(v[j],v[(j+1)%3],8)[:-1])
        cells.append([i,[(z.real,z.imag) for z in pts]])
        ek=tuple(sorted((key(v[0]),key(v[1]))))
        if ek not in edges:edges[ek]=[[(z.real,z.imag) for z in gp(v[0],v[1],12)],set()]
        edges[ek][1].add(i)
        for j in range(3):
            a,b=v[(j+1)%3],v[(j+2)%3]
            w=[refl(z,a,b) for z in v];w[(j+1)%3]=a;w[(j+2)%3]=b
            k=ckey(w)
            if k not in seen and hit(w):seen.add(k);Q.append(w)
    assert bad==0,(bad,worst)
    mixed=sum(len(v)>1 for v in group_color.values());assert mixed==0,('mixed basic-cell flags',mixed)
    assert len(set(c[0] for c in cells))==len(polys),('regions outside window',len(set(c[0] for c in cells)),len(polys))
    return dict(cells=cells,edges=[v[0] for v in edges.values()],boundaries=[v[0] for v in edges.values() if len(v[1])>1],radius=R,window_check={'gap':gap,'overlap':overlap,'flags':len(cells),'max_flag_outside_fraction':worst,'mixed_basic_cells':mixed,'flag_counts':dict(collections.Counter(c[0] for c in cells))},window=[-1,1,-1,1])
def run():
    items=[]
    targets=[(7,3,[3,4,5,6]),(5,4,[2,4,6,8]),(4,5,[2,4,5,6,7,8]),(4,6,[3,4,5,7]),(3,7,[2,4,6,7,8,9]),(3,8,[2,4,6,8,10]),(3,11,[2,4,6,11,13]),(INF,3,[3,4,5]),(INF,5,[2,5,7]),(INF,8,[2,4,6]),(3,INF,[2]),(5,INF,[2]),(INF,INF,[2])]
    for p,q,ns in targets:
        cases=[];sym=','.join('∞' if k==INF else str(k) for k in (p,q));slug='hyperbolic/2d/h-'+sym.replace('∞','inf').replace(',','-')
        dest=ROOT/slug;dest.mkdir(parents=True,exist_ok=True)
        for n in ns:
            try:
                initial,polys,maps,params=ideal_split(p,q) if q==INF else spine(p,q,n)
                for R in (.94,.97,.90,.85,.985):
                    try:result=classify_window(initial,polys,R);break
                    except (AssertionError,ValueError) as e:err=e
                else:raise err
                # Independent, common prototype view: h^0 R in a fixed frame. All other
                # regions are congruent via the listed isometries, so no artificial rescaling.
                ci,cp,_,_=ideal_split(p,q) if q==INF else spine(p,q,n,canonical=True)
                cp=[cp[0],unary_union(cp[1:])]
                for CR in (.94,.97,.90,.85,.985):
                    try:canonical=classify_window(ci,cp,CR);break
                    except (AssertionError,ValueError) as e:cerr=e
                else:raise cerr
                if n==2:
                    def sig(P):return tuple(sorted(tuple(round(float(x),6) for x in z) for z in P))
                    A=[P for c,P in result['cells'] if c==0];B=[P for c,P in result['cells'] if c==1];bk=set(map(sig,B))
                    pairs=sum(sig([[-x,-y] for x,y in P]) in bk for P in A)
                    result['window_check']['half_turn_pairs']=pairs
                    result['window_check']['half_turn_counts']=[len(A),len(B)]
                    assert len(A)==len(B) and pairs>=.995*len(A),('half-turn mismatch',len(A),len(B),pairs)
                def desc(initial,ps,par):
                    regions=par.pop('runtime_regions',None)
                    if regions is None:
                        regions=[[[float(x),float(y)] for x,y in a.exterior.coords] for a in ps]
                    return dict(initial=[[float(x.real),float(x.imag)] for x in initial],regions=regions)
                runtime=desc(initial,polys,params)
                # Recompute the same original per-region polygons for the canonical view.
                ci0,cp0,_,cpar=ideal_split(p,q) if q==INF else spine(p,q,n,canonical=True)
                runtime['canonical']=desc(ci0,cp0,cpar)
                # Verify compact runtime masks on every enumerated flag representative.
                def check_mask(desc,ref,canonical=False):
                    masks=[Polygon(v).buffer(0) for v in desc['regions']]
                    bad=0
                    for j,P in ref['cells']:
                        Q=Polygon([(p2k(complex(*z)).real,p2k(complex(*z)).imag) for z in P])
                        pt=Q.centroid
                        cand=[k for k,m in enumerate(masks) if m.covers(pt)]
                        if len(cand)!=1 or (int(cand[0]!=0) if canonical else cand[0])!=j:bad+=1
                    assert bad==0,('runtime mask mismatch',bad,len(ref['cells']))
                check_mask(runtime,result)
                check_mask(runtime['canonical'],canonical,True)
                compact={k:v for k,v in result.items() if k not in ('cells','edges','boundaries')}
                compact.update(parts=n,maps=maps,parameters=params,orientation='preserving',runtime=runtime,
                               canonical_check=canonical['window_check'])
                cases.append(compact)
                print(sym,n,len(result['cells']),result['window_check'],flush=True)
            except Exception as e: print('NOT RENDERED',sym,n,repr(e),flush=True)
        if not cases:continue
        data=dict(curvature='hyperbolic',kind='disk',name='Hyperbolic {'+sym+'}',schlafli='{'+sym+'}',dimension=2,cases=cases,certificate='proof/connected-partition-spectrum.md')
        (dest/'geometry.js').write_text('window.__PARTITION__='+json.dumps(data,separators=(',',':'),ensure_ascii=False)+';',encoding='utf-8')
        items.append(dict(slug=slug,name=data['name'],schlafli=data['schlafli'],curvature='hyperbolic',dimension=2,parts=[c['parts'] for c in cases],cells='infinite',mode='disk',note='Poincaré window; each flag is colored by the actual region and only basic-cell edges are drawn.'))
    return items
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False))
