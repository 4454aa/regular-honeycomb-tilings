"""Rebuild 3D gallery geometry only; no changes to mathematical certificates.
Infinite cells are sampled by complete external faces, not flag triangles.
"""
from pathlib import Path
import math, json, collections, itertools
import numpy as np
from build_visualizations import Coxeter, key, norm, tile_colors, svg, boost

ROOT = Path(__file__).resolve().parents[1]
def labels(s):
    return tuple(map(int,s.split('-')[1:]))
def cell_polygon(c):
    vs=c.orbit(c.V[:,0],c.R[:2])
    xyz=np.array([v[1:]/v[0] for v in vs])
    center=xyz.mean(axis=0);u=norm(xyz[0]-center)
    v=norm(np.cross(xyz[1]-center,u))
    return [vs[i] for i in np.argsort(np.arctan2((xyz-center)@v,(xyz-center)@u))]
def project(v):
    return list(v[1:]/v[0])
def identity(c,depth):
    I=np.eye(4); orbit=[I]; queue=collections.deque([(I,0)]); seen={tuple(np.round(I.flatten(),7))}
    while queue:
        T,level=queue.popleft()
        if level>=depth:continue
        for s in c.R[:3]:
            U=T@s; k=tuple(np.round(U.flatten(),7))
            if k not in seen:seen.add(k);orbit.append(U);queue.append((U,level+1))
    return orbit
def infinite_cells(c,n):
    # Same seed & placement recipe as the original partial(); independently
    # expand complete external faces via the finite {p} face subgroup.
    I=np.eye(4); orbit=identity(c,3)
    seed=[I];keys={c.centerkey(I)}
    for U in orbit:
        T=U@c.R[3];k=c.centerkey(T)
        if k not in keys:seed.append(T);keys.add(k)
        if len(seed)==n:break
    assert len(seed)==n
    transforms=[I];occupied=set(keys);q=collections.deque([(I,0)]);seen={tuple(np.round(I.flatten(),7))}
    while q and len(transforms)<4:
        T,lev=q.popleft()
        if lev>=12:continue
        for s in c.R:
            U=T@s;k=tuple(np.round(U.flatten(),7))
            if k in seen:continue
            seen.add(k);q.append((U,lev+1))
            ks={c.centerkey(U@v) for v in seed}
            if len(ks)==n and ks.isdisjoint(occupied):
                transforms.append(U);occupied.update(ks)
                if len(transforms)==4:break
    assert len(transforms)==4
    vertices=cell_polygon(c);assert len(vertices)==c.labels[0]
    faces={}
    for A in identity(c,10):
        fv=[A@v for v in vertices]
        k=tuple(sorted(key(v) for v in fv))
        if k not in faces:faces[k]=fv
    # Prefer those faces whose center is nearest the origin; bounded samples,
    # not a fake closing polygon. Keep identical canonical subset for every brick.
    face_list=sorted(faces.values(),key=lambda vs:np.linalg.norm(np.mean([project(v) for v in vs],axis=0)))[:24]
    data=[]
    for i,T in enumerate(transforms):
        for j,U in enumerate(seed):
            ps=[[project(T@U@v) for v in f] for f in face_list]
            cs=[[project(U@v) for v in f] for f in face_list]
            data.append(dict(tile=i,cell=j,core=False,center=list(c.centerkey(T@U)),canonical_center=list(c.centerkey(U)),polys=ps,canonical_polys=cs))
    return data,len(transforms),len(face_list)

def display_center(faces):
    return list(np.mean(np.unique(np.round(np.array([v for p in faces for v in p]),9),axis=0),axis=0))
def name_for(a):
    p,q,r=a
    return {(3,3):'tetrahedron',(3,4):'octahedron',(3,5):'icosahedron',(4,3):'cube',(5,3):'dodecahedron',(3,6):'triangular apeirohedral cell',(4,4):'square apeirohedral cell',(6,3):'hexagonal apeirohedral cell'}[p,q]

def order_face(f):
    a=np.asarray(f)
    if len(a)<=3:return a.tolist()
    m=a.mean(axis=0);q=a-m;u=q[0]/np.linalg.norm(q[0])
    # Choose the most noncollinear centered vertex; opposite vertices of
    # square/dodecahedral faces do not define a plane basis.
    normal=max((np.cross(v,u) for v in q),key=np.linalg.norm)
    normal=normal/np.linalg.norm(normal)
    v=np.cross(normal,u)
    return a[np.argsort(np.arctan2(q@v,q@u))].tolist()

def shaded_svg(d):
    from build_visualizations import COLORS
    # Three views, same geometry: finite patch, selected brick and fundamental cell.
    w,h=1200,480
    th=.64;ph=.44
    R=np.array([[math.cos(th),0,math.sin(th)],[0,1,0],[-math.sin(th),0,math.cos(th)]])
    Q=np.array([[1,0,0],[0,math.cos(ph),-math.sin(ph)],[0,math.sin(ph),math.cos(ph)]])
    M=Q@R
    poincare=d['hyperbolic'] and d['name'] in ('{3,5,3}','{4,3,5}','{5,3,4}','{5,3,5}')
    def curve(f):
        if not poincare:return np.asarray(f)
        a=np.asarray(f);b=np.roll(a,-1,axis=0)
        k=(a[:,None,:]+(b-a)[:,None,:]*np.arange(6)[None,:,None]/6).reshape(-1,3)
        return k/(1+np.sqrt(np.maximum(0,1-(k*k).sum(axis=1))))[:,None]
    def panel(cells,box,whole):
        x,y,bw,bh=box; rows=[]
        for i,col,faces in cells:
            for f in faces:
                a=curve(f)@M.T
                step=6 if poincare else 1; norm_=np.cross(a[step]-a[0],a[2*step]-a[0]); nrm=np.linalg.norm(norm_)
                if nrm<1e-13:continue
                fac=.79+.26*abs(float(norm_[2]/nrm))
                colr=[int(col[k:k+2],16) for k in (1,3,5)]
                shade='#'+''.join(f'{min(255,round(v*fac)):02x}' for v in colr)
                rows.append((a[:,2].mean(),a[:,:2],shade,i))
        points=np.concatenate([p for _,p,_,_ in rows]); lo=points.min(axis=0); hi=points.max(axis=0)
        mid=(lo+hi)/2; scale=.93*min(bw/max(hi[0]-lo[0],1e-6),bh/max(hi[1]-lo[1],1e-6))
        def xy(p):
            return f'{x+bw/2+(p[0]-mid[0])*scale:.2f},{y+bh/2-(p[1]-mid[1])*scale:.2f}'
        result=[]
        if whole and poincare:
            mid=np.zeros(2);scale=.46*min(bw,bh)
            result.append(f'<circle cx="{x+bw/2:.2f}" cy="{y+bh/2:.2f}" r="{scale:.2f}" fill="#eef3f5" stroke="#526b78" stroke-width="1.2"/>')
        for z,pts,col,i in sorted(rows,key=lambda a:a[0]):
            alpha=.58 if whole else .78
            result.append(f'<polygon points="{" ".join(xy(v) for v in pts)}" fill="{col}" fill-opacity="{alpha}" stroke="#384c5c" stroke-opacity=".82" stroke-width=".8" stroke-linejoin="round"/>')
        return ''.join(result)
    allcells=[(c['cell'],COLORS[d['colors'][c['tile']]],c['polys']) for c in d['cells']]
    brick=[(c['cell'],COLORS[(c['cell']*3)%len(COLORS)],c['canonical_polys']) for c in d['cells'] if c['tile']==0]
    ref=[(0,'#b4d7e5',d['reference_cell'])]
    caption=('Complete exterior faces sampled; unbounded cell continues beyond window.' if d['partial'] else 'All cell faces included. Ideal vertices lie on the sphere at infinity.' if d['ideal_vertices'] else 'All faces of each complete cell shown.')
    if poincare:caption='Poincare ball: curved geodesic faces of complete cells; finite certified sample.'
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="480" viewBox="0 0 1200 480">'
      '<rect width="100%" height="100%" fill="white"/>'
      f'<text x="20" y="30" font-family="Arial" font-size="21" font-weight="bold" fill="#1e3550">{d["name"]} · n={d["n"]} · {d["cell_type"]}</text>'
      '<g fill="#4a6674" font-family="Arial" font-size="14"><text x="20" y="58">Finite patch</text><text x="520" y="58">Isolated brick</text><text x="880" y="58">Fundamental cell</text></g>'
      '<path d="M500 55 V432 M860 55 V432" stroke="#dee6e8"/>'
      +panel(allcells,(10,65,480,365),True)+panel(brick,(510,65,340,365),False)+panel(ref,(870,65,320,365),False)
      +f'<text x="20" y="461" font-family="Arial" font-size="14" fill="#4a6674">{caption}</text></svg>')


def rebuild():
    import sys
    for folder in sorted((ROOT/'3d').iterdir()):
        if not folder.is_dir():continue
        a=labels(folder.name);p,q,r=a
        c=Coxeter(a,math.cos(math.pi/p)**2+math.cos(math.pi/q)**2>=1-1e-8) if folder.name.startswith('h-') else None
        for file in sorted(folder.glob('*/geometry.json')):
            d=json.loads(file.read_text('utf-8'));kind=name_for(a);n=d['n']
            ideal=bool(c is not None and abs(float(c.V[:,0]@c.J@c.V[:,0]))<1e-7)
            d['ideal_vertices']=ideal
            d['cell_type']=('ideal '+kind if ideal and not d['partial'] else kind)
            if d['partial']:
                d['cells'],d['tiles'],count=infinite_cells(c,n)
                d['sample_faces_per_cell']=count
                d['display_note']='Noncompact infinite-face cells; each colored cell shows a finite set of complete true boundary faces. No artificial closing faces.'
            else:
                d['display_note']=('Complete ideal geodesic cells, vertices on the ideal sphere.' if ideal else 'Complete bounded cells, with all polygonal faces.')
                # Use canonical coordinates centered on the selected brick.
                if c is None:
                    for cell in d['cells']:
                        t=cell['tile']; origin=np.asarray(next(x['polys'][0][0] for x in d['cells'] if x['tile']==t)); origin=origin+np.array([n/2,.5,.5])
                        cell['canonical_polys']=[(np.asarray(f)-origin).tolist() for f in cell['polys']]
                for cell in d['cells']:
                    cell.setdefault('center',display_center(cell['polys']))
                    cell['canonical_center']=display_center(cell['canonical_polys'])
            # Explicit central reference cell, full geometry when finite.
            if c is not None and not d['partial']:
                d['reference_cell']=c.polygons(np.eye(4))
            elif c is None:
                d['reference_cell']=[(np.asarray(p)-np.asarray(d['cells'][0]['polys'][0][0])-.5).tolist() for p in d['cells'][0]['polys']]
            elif d['partial']:
                d['reference_cell']=d['cells'][0]['canonical_polys']
            d['reference_cell']=[order_face(f) for f in d['reference_cell']]
            for cell in d['cells']:
                cell['polys']=[order_face(f) for f in cell['polys']]
                cell['canonical_polys']=[order_face(f) for f in cell['canonical_polys']]
                for face in cell['polys']+cell['canonical_polys']:
                    assert len(face)==p or c is None,(folder.name,len(face))
                    if c is not None:assert max(np.linalg.norm(v) for v in face)<=1+1e-7
            d['colors']=tile_colors(d)
            payload=json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False)
            file.write_text(payload,encoding='utf-8')
            file.with_suffix('.js').write_text('window.__GEOMETRY__='+payload+';\n',encoding='utf-8')
            file.with_name('preview.svg').write_text(shaded_svg(d),encoding='utf-8')
            print(folder.name,n,len(d['cells']),len(d['cells'][0]['polys']),d['cell_type'],flush=True)
if __name__=='__main__':rebuild()
