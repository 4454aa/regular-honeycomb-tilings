from pathlib import Path
import math, json, itertools, collections
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT; ASSETS=ROOT/'assets'
COLORS=['#BFE1DB','#ABD1BB','#B4C0E0','#A4C9D0','#E5D6B9','#D6BFD9','#C4D5E8','#D0DDB9','#E6B8AC','#E4C0A2','#B8C5D8','#D9C6E5','#B3D9D3','#B6C8A2','#D9D2AA','#D7AFC3']
def key(v):
    v=np.asarray(v); v=v/v[0]
    return tuple(np.round(v[1:],8))
def norm(x): return x/np.linalg.norm(x)
def boost(x):
    x=x/np.sqrt(x[0]**2-np.dot(x[1:],x[1:]))
    B=np.eye(len(x)); B[0,0]=x[0];B[0,1:]=x[1:];B[1:,0]=x[1:]
    B[1:,1:]+=np.outer(x[1:],x[1:])/(1+x[0])
    return np.linalg.inv(B)
class Coxeter:
    def __init__(self, labels, infinite=False):
        self.labels=labels; self.d=d=len(labels); self.J=J=np.diag([-1]+[1]*d)
        G=np.eye(d+1)
        for i,k in enumerate(labels): G[i,i+1]=G[i+1,i]=-math.cos(math.pi/k) if k!=math.inf else -1
        w,Q=np.linalg.eigh(G)
        assert w[0]<-1e-8 and min(w[1:])>1e-8,(labels,w)
        N=np.diag(np.sqrt(abs(w)))@Q.T
        V=np.linalg.inv(N.T@J)
        for i in range(d+1):
            if V[0,i]<0:V[:,i]*=-1
            V[:,i]/=V[0,i]
        self.infinite=infinite
        ref=V[:,-1] if not infinite else np.sum(V,axis=1)
        B=boost(ref);N=B@N;V=B@V
        self.V=V;self.center=V[:,-1]
        self.ref=np.r_[1,np.linspace(.037,.129,d)]
        self.ref/=math.sqrt(-self.ref@J@self.ref)
        self.R=[np.eye(d+1)-2*np.outer(N[:,i],J@N[:,i]) for i in range(d+1)]
        if not infinite:
            self.vertices=self.orbit(V[:,0],self.R[:d])
            self.normals=self.orbit(N[:,-1],self.R[:d],normal=True)
            self.faces=[]
            for n in self.normals:
                idx=[i for i,v in enumerate(self.vertices) if abs(n@J@v)<2e-6]
                if d==2: assert len(idx)==2,(labels,len(idx))
                else: assert len(idx)>=3
                if d==3:
                    xyz=np.array([self.vertices[i][1:]/self.vertices[i][0] for i in idx])
                    c=xyz.mean(axis=0);u=norm(xyz[0]-c)
                    v=norm(np.cross(xyz[1]-c,u))
                    order=np.argsort(np.arctan2((xyz-c)@v,(xyz-c)@u));idx=[idx[i] for i in order]
                self.faces.append(idx)
            self.steps=[np.eye(d+1)-2*np.outer(n,J@n) for n in self.normals]
            if d==2:
                self.polygon=list(np.argsort([math.atan2(v[2],v[1]) for v in self.vertices]))
    def orbit(self,v,reflections,normal=False):
        seen={};q=collections.deque([v])
        while q:
            x=q.popleft()
            k=tuple(np.round(x,7)) if normal else key(x)
            if k in seen:continue
            seen[k]=x
            assert len(seen)<250,('orbit',self.labels,len(seen))
            for s in reflections:q.append(s@x)
        return list(seen.values())
    def centerkey(self,T):return key(T@self.center)
    def distance(self,T):return -self.ref@self.J@(T@self.center)
    def next(self,T):return max((T@s for s in self.steps),key=self.distance)
    def prev(self,T):
        k=self.centerkey(T)
        cand=[T@s for s in self.steps]
        pred=[U for U in cand if self.distance(U)<self.distance(T)-1e-9 and self.centerkey(self.next(U))==k]
        assert len(pred)<=1,('predecessor collision',self.labels,len(pred))
        return pred[0] if pred else None
    def polygons(self,T):
        def project(v):
            x=T@v;return list(x[1:]/x[0])
        verts=[project(v) for v in self.vertices]
        return [[verts[i] for i in self.polygon]] if self.d==2 else [[verts[i] for i in f] for f in self.faces]
    def make(self,n,depth):
        I=np.eye(self.d+1); core={self.centerkey(I):I}; frontier=[I]
        for _ in range(depth):
            new=[]
            for T in frontier:
                for s in self.steps:
                    U=T@s;k=self.centerkey(U)
                    if k not in core:core[k]=U;new.append(U)
            frontier=new
        bricks={}; used={}
        for k,T in core.items():
            U=T; back=0
            while (P:=self.prev(U)) is not None:
                U=P;back+=1
                assert back<60
            for _ in range(back//n*n): U=self.next(U)
            start=self.centerkey(U)
            if start in bricks:continue
            cells=[]
            for _ in range(n):
                ck=self.centerkey(U)
                assert ck not in used,('overlap',self.labels,ck)
                used[ck]=start;cells.append(U);U=self.next(U)
            bricks[start]=cells
        assert set(core)<=set(used)
        # Exact argument is in proof; check the numerical displayed patch for whole groups.
        result=[]
        for i,group in enumerate(bricks.values()):
            relative=[np.eye(self.d+1)]
            for j,T in enumerate(group[:-1]):
                S=min(self.steps,key=lambda s: np.linalg.norm(T@s-group[j+1]))
                relative.append(relative[-1]@S)
            center=sum((T@self.center for T in relative))
            B=boost(center)
            for j,T in enumerate(group):
                result.append({'tile':i,'cell':j,'core':self.centerkey(T) in core,'center':self.centerkey(T),'polys':self.polygons(T),'canonical_polys':self.polygons(B@relative[j])})
        return result,len(bricks),len(core)
    def partial(self,n=3):
        # Infinite-face cells: a finite flag-chamber sample, not a fully bounded cell.
        d=self.d; I=np.eye(d+1)
        orbit=[I];q=collections.deque([(I,0)]);seen={tuple(np.round(I.flatten(),7))}
        while q:
            T,lev=q.popleft()
            if lev>=3:continue
            for s in self.R[:d]:
                U=T@s;k=tuple(np.round(U.flatten(),7))
                if k not in seen:seen.add(k);orbit.append(U);q.append((U,lev+1))
        seed=[I];keys={self.centerkey(I)}
        for U in orbit:
            T=U@self.R[d]; k=self.centerkey(T)
            if k not in keys: seed.append(T);keys.add(k)
            if len(seed)==n:break
        assert len(seed)==n
        transforms=[I];occupied=set(keys);q=collections.deque([(I,0)]);seen={tuple(np.round(I.flatten(),7))}
        while q and len(transforms)<4:
            T,lev=q.popleft()
            if lev>=12:continue
            for s in self.R:
                U=T@s;k=tuple(np.round(U.flatten(),7))
                if k in seen:continue
                seen.add(k);q.append((U,lev+1))
                ks={self.centerkey(U@v) for v in seed}
                if len(ks)==n and ks.isdisjoint(occupied):
                    transforms.append(U);occupied.update(ks)
                    if len(transforms)==4:break
        assert len(transforms)>=2
        cells=[]
        for i,T in enumerate(transforms):
            for j,U in enumerate(seed):
                polygons=[]; canonical=[]
                for A in orbit:
                    W=T@U@A
                    vs=[W@v for v in self.V.T];v=[list(x[1:]/x[0]) for x in vs]
                    cv=[list(x[1:]/x[0]) for x in (U@A@self.V).T]
                    if d==2:polygons.append(v);canonical.append(cv)
                    else:
                        # Only actual outer flag face (opposite cell centre), no false closure.
                        polygons.append(v[:3]);canonical.append(cv[:3])
                cells.append({'tile':i,'cell':j,'core':False,'center':self.centerkey(T@U),'polys':polygons,'canonical_polys':canonical})
        return cells,len(transforms),0

def euc(kind,n):
    cells=[];tile_ids={}
    def add(key,cell,polys):
        if key not in tile_ids:tile_ids[key]=len(tile_ids)
        cells.append(dict(tile=tile_ids[key],cell=cell,core=True,polys=polys))
    if kind=='cube':
        faces=[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]
        for k,j,i0 in itertools.product(range(-1,2),range(-1,2),range(-1,2)):
            for t in range(n):
                x=i0*n+t
                v=[[x+a,j+b,k+c] for a,b,c in itertools.product((0,1),repeat=3)]
                add((i0,j,k),t,[[v[l] for l in f] for f in faces])
    else:
        for j,i0 in itertools.product(range(-3,4),range(-2,3)):
            for t in range(n):
                i=i0*n+t
                if kind=='square':v=[[i,j],[i+1,j],[i+1,j+1],[i,j+1]]
                elif kind=='hex':
                    c=np.array([1.5*i,math.sqrt(3)*(j+i/2)])
                    v=[list(c+np.array([math.cos(k*math.pi/3),math.sin(k*math.pi/3)])) for k in range(6)]
                else:
                    a=np.array([1,0]);b=np.array([.5,math.sqrt(3)/2]);p=(i//2)*a+j*b
                    v=[list(p),list(p+a),list(p+b)] if i%2==0 else [list(p+a),list(p+a+b),list(p+b)]
                add((i0,j),t,[v])
    return cells,len(tile_ids),len(cells)

def model(name,labels,n=3,depth=1,infinite=False):
    d=len(labels)
    c=Coxeter(labels,infinite); cells,tiles,core=c.partial(n) if infinite else c.make(n,depth)
    return dict(name=name,dimension=d,hyperbolic=True,partial=infinite,n=n,tiles=tiles,core=core,cells=cells)
def e_model(name,kind,n=3):
    cells,tiles,core=euc(kind,n)
    return dict(name=name,dimension=3 if kind=='cube' else 2,hyperbolic=False,partial=False,n=n,tiles=tiles,core=core,cells=cells)

def tile_colors(data):
    edges=collections.defaultdict(set)
    for c in data['cells']:
        for p in c['polys']:
            if data['dimension']==2:
                for i in range(len(p)):
                    e=tuple(sorted((tuple(np.round(p[i],7)),tuple(np.round(p[(i+1)%len(p)],7)))))
                    edges[e].add(c['tile'])
            else:
                edges[tuple(sorted(tuple(np.round(v,7)) for v in p))].add(c['tile'])
    adj=collections.defaultdict(set)
    for ts in edges.values():
        for i in ts:adj[i].update(ts-{i})
    color={}
    for i in sorted(range(data['tiles']),key=lambda t:(-len(adj[t]),t)):
        used={color[j] for j in adj[i] if j in color}
        color[i]=next(k for k in range(len(COLORS)) if k not in used)
    return [color[i] for i in range(data['tiles'])]

def disk(p):
    p=np.asarray(p);return p/(1+np.sqrt(np.maximum(0,1-np.sum(p*p,axis=-1,keepdims=True))))
def curve(p,hyper):
    if not hyper:return np.asarray(p)
    a=np.asarray(p); z=np.concatenate([np.linspace(a[i],a[(i+1)%len(a)],17)[:-1] for i in range(len(a))]);return disk(z)

def polygons_for(d,which=None):
    rows=[]
    for c in d['cells']:
        if which is not None and c['tile']!=which:continue
        for p in (c.get('canonical_polys',c['polys']) if which is not None else c['polys']):
            a=np.asarray(p,dtype=float)
            if d['dimension']==2: flat=curve(a,d['hyperbolic']);depth=0
            else:
                th=.64;ph=.44;R=np.array([[math.cos(th),0,math.sin(th)],[0,1,0],[-math.sin(th),0,math.cos(th)]])
                Q=np.array([[1,0,0],[0,math.cos(ph),-math.sin(ph)],[0,math.sin(ph),math.cos(ph)]])
                a=a@R.T@Q.T;flat=a[:,:2];depth=float(a[:,2].mean())
            rows.append((depth,flat,c['tile'],c['cell']))
    return sorted(rows,key=lambda x:x[0])

def svg(data):
    W,H=1000,510
    left=(28,54,575,418);right=(646,54,326,418)
    def panel(rows,bounds,all_):
        x,y,w,h=bounds;pts=np.concatenate([p for _,p,_,_ in rows]);mn=pts.min(axis=0);mx=pts.max(axis=0)
        if all_ and data['hyperbolic']:mn=np.array([-1,-1]);mx=np.array([1,1])
        mid=(mn+mx)/2;scale=min(w/(max(mx[0]-mn[0],.0001)),h/(max(mx[1]-mn[1],.0001)))*.97
        ox=x+w/2;oy=y+h/2;out=[]
        if all_ and data['hyperbolic']:out.append(f'<circle cx="{ox:.2f}" cy="{oy:.2f}" r="{scale:.2f}" fill="#f8faf9" stroke="#4D5256" stroke-width=".8"/>')
        def xy(v):return f'{ox+(v[0]-mid[0])*scale:.2f},{oy-(v[1]-mid[1])*scale:.2f}'
        edgecount={}
        if data['dimension']==2:
            def seg(a,b):
                if not data['hyperbolic']:return 'L '+xy(b)
                a,b=disk(np.asarray([a,b]));det=np.linalg.det(np.array([a,b]))
                if abs(det)<1e-10:return 'L '+xy(b)
                c=np.linalg.solve(np.array([a,b]),(1+np.sum(np.array([a,b])**2,axis=1))/2)
                r=math.sqrt(max(0,float(c@c)-1))*scale
                sign=np.linalg.det(np.array([a-c,b-c]))
                return f'A {r:.2f},{r:.2f} 0 0,{0 if sign>0 else 1} '+xy(b) if r<1e6 else 'L '+xy(b)
            src=[c for c in data['cells'] if all_ or c['tile']==0]
            for c in src:
                for p in c['polys'] if all_ else c.get('canonical_polys',c['polys']):
                    a=np.asarray(p);first=disk(a[0]) if data['hyperbolic'] else a[0]
                    path='M '+xy(first)+' '+' '.join(seg(a[i],a[(i+1)%len(a)]) for i in range(len(a)))+' Z'
                    color=COLORS[data['colors'][c['tile']]] if all_ else COLORS[0]
                    out.append(f'<path d="{path}" fill="{color}" stroke="none"/>')
                    for i in range(len(a)):
                        e=np.array([a[i],a[(i+1)%len(a)]])
                        k=tuple(sorted(tuple(np.round(v,7)) for v in e))
                        if k not in edgecount:edgecount[k]=[e,[]]
                        edgecount[k][1].append(c['tile'])
            for e,ts in edgecount.values():
                inner=len(ts)==2 and len(set(ts))==1
                first=disk(e[0]) if data['hyperbolic'] else e[0]
                out.append(f'<path d="M {xy(first)} {seg(*e)}" fill="none" stroke="{"#E4EAEC" if inner else "#4D5256"}" stroke-width="{.48 if inner else .95}" stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            for _,p,t,c in rows:
                color=COLORS[data['colors'][t]] if all_ else COLORS[0]
                xystr=' '.join(xy(v) for v in p)
                out.append(f'<polygon points="{xystr}" fill="{color}" stroke="#4D5256" stroke-width=".5" stroke-linejoin="round" opacity="1"/>')
        return ''.join(out)
    lab='Finite flag-chamber samples; not a bounded cell' if data['partial'] else 'Finite patch with complete congruent bricks'
    method=data.get('method','Radial construction')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><title>{data["name"]} {data["n"]}-cell brick</title><rect width="100%" height="100%" fill="#fff"/><text x="28" y="30" font-family="Arial" font-size="21" font-weight="bold" fill="#1E3550">{data["name"]} · n = {data["n"]}</text><text x="646" y="30" font-family="Arial" font-size="18" fill="#1E3550">Isolated brick</text>'+panel(polygons_for(data),left,True)+panel(polygons_for(data,0),right,False)+f'<text x="28" y="495" font-family="Arial" font-size="13" fill="#4D5256">{lab} · {data["tiles"]} bricks · {method}</text></svg>'

def out(slug,data):
    name=slug.split('/')[0]
    q=ROOT/slug;q.mkdir(parents=True,exist_ok=True)
    data['colors']=tile_colors(data)
    (q/'geometry.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8')
    (q/'preview.svg').write_text(svg(data),encoding='utf-8')
    (q/'demo.html').write_text('<!doctype html><meta charset="utf-8"><script>location.replace("'+('../'*len(slug.split('/')))+'index.html#'+slug+'")</script><a href="'+('../'*len(slug.split('/')))+'index.html#'+slug+'">Open interactive figure</a>',encoding='utf-8')
    print(slug,data['tiles'],len(data['cells']),data['core'],flush=True)
    return dict(slug=slug,name=data['name'],dimension=data['dimension'],n=data['n'],tiles=data['tiles'],partial=data['partial'],method=data.get('method','Radial construction'))

def run():
    index=[]
    for name,kind,slug in [('{3,6}','triangle','e-3-6'),('{4,4}','square','e-4-4'),('{6,3}','hex','e-6-3'),('{4,3,4}','cube','e-4-3-4')]:
        for n in (2,3,4,5,6):
            index.append(out(('3d' if kind=='cube' else '2d')+'/'+slug+'/n%02d'%n,e_model(name,kind,n)))
    p2=[(3,7),(4,5),(5,4),(6,4),(7,3),(3,math.inf),(4,math.inf),(5,math.inf)]
    p3=[(3,5,3),(4,3,5),(5,3,4),(5,3,5),(3,3,6),(3,4,4),(4,3,6),(5,3,6)]
    for lab in p2+p3:
        s='-'.join('inf' if x==math.inf else str(x) for x in lab);name='{'+','.join('∞' if x==math.inf else str(x) for x in lab)+'}'
        ns=(2,3,4,5,6,7,8) if lab==(4,5) else (2,3,4,5,6)
        c=Coxeter(lab)
        for n in ns:
            depth=4 if lab==(4,5) else 3 if len(lab)==2 else 1
            for level in range(depth,-1,-1):
                try:
                    cells,tiles,core=c.make(n,level)
                    break
                except AssertionError:
                    if level==0:raise
            d=dict(name=name,dimension=len(lab),hyperbolic=True,partial=False,n=n,tiles=tiles,core=core,cells=cells)
            index.append(out(str(len(lab))+'d/h-'+s+'/n%02d'%n,d))
    for lab in [(math.inf,3),(math.inf,4),(math.inf,math.inf),(4,4,3),(6,3,3),(6,3,4),(6,3,5),(3,6,3),(4,4,4),(6,3,6)]:
        s='-'.join('inf' if x==math.inf else str(x) for x in lab);name='{'+','.join('∞' if x==math.inf else str(x) for x in lab)+'}'
        for n in (2,3,4):
            index.append(out(str(len(lab))+'d/h-'+s+'/n%02d'%n,model(name,lab,n,infinite=True)))
    (ROOT/'catalog.json').write_text(json.dumps(index,ensure_ascii=False,indent=2),encoding='utf-8')
    print('TOTAL',len(index))
if __name__=='__main__':run()



