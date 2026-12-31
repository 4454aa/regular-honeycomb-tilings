"""Index and compact geometric data; create static, reproducible previews."""
from pathlib import Path
import json,math,html,itertools
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
PAL=['#df3e43','#2aaac5','#f7c62f','#6158ba','#a2397d','#13805c','#f18019']
def col(i,n):return PAL[i%len(PAL)] if n<=7 else f'hsl({i*137.50776%360:.2f},67%,55%)'
def roundall(x):
    if isinstance(x,float):return round(x,7)
    if isinstance(x,list):return [roundall(v) for v in x]
    if isinstance(x,dict):return {k:roundall(v) for k,v in x.items()}
    return x
def read(p):
    d=json.loads(p.read_text(encoding='utf-8').strip().removeprefix('window.__PARTITION__=').removesuffix(';'))
    return d
def sample_faces(c):
    if 'seed_vertices' not in c:return [(x['region'],f) for x in c.get('seed_cells',[]) for f in x['polys']]
    V=c['seed_vertices'];return [(x['region'],[V[i] for i in f]) for x in c.get('seed_cells',[]) for f in x['f']]
def disk_preview(c):
    from build_hyperbolic2 import classify_window,k2p
    from shapely.geometry import Polygon,Point
    rt=c['runtime'];initial=[complex(*z) for z in rt['initial']];polys=[Polygon(x).buffer(0) for x in rt['regions']]
    result=classify_window(initial,polys,R=min(.9,c.get('radius',.94)))
    # Draw smooth, full ideal-sector color fills, and an exact finite edge sample over them.
    outer=Point(0,0).buffer(.999999999,resolution=128)
    result['region_polygons']=[]
    for i,P in enumerate(polys):
        P=P.intersection(outer)
        if P.is_empty:continue
        for g in (P.geoms if P.geom_type=='MultiPolygon' else [P]):
            if g.geom_type!='Polygon':continue
            pts=[k2p(complex(*v)) for v in g.exterior.coords]
            result['region_polygons'].append((i,[(z.real,z.imag) for z in pts]))
    for k in ('edges','boundaries'):result[k]=[[e[0],e[-1]] for e in result[k]]
    result['radius']=1.;return result
def geo(a,b):
    a,b=complex(*a),complex(*b);a=2*a/(1+abs(a)**2);b=2*b/(1+abs(b)**2)
    return [(lambda z:(z.real,z.imag))(w/(1+math.sqrt(max(0,1-abs(w)**2)))) for w in (a+(b-a)*i/8 for i in range(9))]
def pathpoly(ps):return sum([geo(ps[i],ps[(i+1)%len(ps)])[:-1] for i in range(len(ps))],[])
def svg(d,c):
    W=380;O=[];n=c['parts'];kind=d['kind']
    def stroke(ps,fill='none',line='none',lw=.8,closed=False):
        if len(ps)<2:return
        el='polygon' if closed else 'polyline';pts=' '.join(f'{x:.2f},{y:.2f}' for x,y in ps)
        O.append(f'<{el} points="{pts}" fill="{fill}" stroke="{line}" stroke-width="{lw}" stroke-linejoin="round"/>')
    if kind in ('disk','plane'):
        v=disk_preview(c) if kind=='disk' and 'runtime' in c else c
        r=v.get('radius',max(map(abs,v.get('window',[-1,1]))));sc=174/r
        proj=lambda ps:[(190+sc*x,190-sc*y) for x,y in ps]
        isdisk=kind=='disk';O.append('<g clip-path="url(#clip)">')
        if 'region_polygons' in v:
            for i,ps in v['region_polygons']:stroke(proj(pathpoly(ps)),col(i,n),'none',.45,True)
        else:
            for i,ps in v['cells']:stroke(proj(pathpoly(ps) if isdisk else ps),col(i,n),'none' if isdisk else '#41525a',.45,True)
        if isdisk:
            for e in v['edges']:stroke(proj(geo(*e)),'none','#405057',.45)
            for e in v['boundaries']:stroke(proj(geo(*e)),'none','#253746',2.1);stroke(proj(geo(*e)),'none','white',1.2)
        O.append('</g>')
        clip='<circle cx="190" cy="190" r="174"/>' if isdisk else '<rect x="16" y="16" width="348" height="348"/>'
    else:
        clip='<rect x="8" y="8" width="364" height="364"/>'
        def project(points):
            P=np.array(points,dtype=float)
            if P.shape[1]==4:P=P[:,:3]*np.array([math.cos(.35),1,1])+np.c_[math.sin(.35)*P[:,3],np.zeros((len(P),2))]
            u=.8*P[:,0]-.6*P[:,2];z=.6*P[:,0]+.8*P[:,2];v=.94*P[:,1]-.342*z;z=.342*P[:,1]+.94*z
            k=340/max(np.ptp(u),np.ptp(v),.1);return np.c_[190+k*(u-(u.max()+u.min())/2),190-k*(v-(v.max()+v.min())/2),z]
        if kind=='surface':
            pp=project(d['vertices']);ids={v:i for i,g in enumerate(c['groups']) for v in g}
            for i,f in sorted(enumerate(d['faces']),key=lambda x:np.mean(pp[x[1],2])):stroke(pp[f,:2],col(ids[i],n),'#263746',1.5,True)
        elif kind=='graph4':
            # Real 3D cells of the 4D convex polytope, recovered as supporting
            # hyperplane intersections from its exact dual adjacency data.
            N=np.array(d['nodes'],dtype=float);adj=[set() for _ in N]
            for a,b in d['edges']:adj[a].add(b);adj[b].add(a)
            verts=[];inc=[set() for _ in N];seen=set()
            for i,neighbors in enumerate(adj):
                for abc in itertools.combinations(neighbors,3):
                    try:v=np.linalg.solve(N[[i,*abc]],np.ones(4))
                    except np.linalg.LinAlgError:continue
                    support=N@v
                    if support.max()>1+2e-6:continue
                    key=tuple(np.where(np.abs(support-1)<2e-6)[0])
                    if len(key)<4 or key in seen:continue
                    seen.add(key);z=len(verts);verts.append(v)
                    for j in key:inc[j].add(z)
            V=np.array(verts);pp=project(V);ids={v:i for i,g in enumerate(c['groups']) for v in g};rows=[]
            for a,b in d['edges']:
                q=list(inc[a]&inc[b])
                if len(q)<3:continue
                P=V[q];D=P-P.mean(axis=0);_,_,B=np.linalg.svd(D,full_matrices=False)
                q=[q[k] for k in np.argsort(np.arctan2(D@B[1],D@B[0]))]
                rows.append((float(pp[q,2].mean()),ids[a],pp[q,:2]))
            O.append('<g fill-opacity=".29" stroke-opacity=".62">')
            for _,i,pts in sorted(rows,key=lambda a:a[0]):stroke(pts,col(i,n),'#41525a',.48,True)
            O.append('</g>')
        elif kind=='paths' and c.get('seed_cells'):
            faces=sample_faces(c);poincare=d['schlafli'] in ('{3,5,3}','{4,3,5}','{5,3,4}','{5,3,5}')
            if poincare:
                def curve(f):
                    a=np.asarray(f);b=np.roll(a,-1,axis=0)
                    k=(a[:,None,:]+(b-a)[:,None,:]*np.arange(5)[None,:,None]/5).reshape(-1,3)
                    return k/(1+np.sqrt(np.maximum(0,1-(k*k).sum(axis=1))))[:,None]
                faces=[(i,curve(f)) for i,f in faces]
                P=np.array([p for _,f in faces for p in f])
                u=.8*P[:,0]-.6*P[:,2];z=.6*P[:,0]+.8*P[:,2];v=.94*P[:,1]-.342*z;z=.342*P[:,1]+.94*z
                pp=np.c_[190+174*u,190-174*v,z]
                O.append('<circle cx="190" cy="190" r="174" fill="#eef3f5" stroke="#526b78" stroke-width="1.2"/>')
            else:
                P=[p for _,f in faces for p in f];pp=project(P)
            j=0;rows=[]
            for i,f in faces:rows.append((float(pp[j:j+len(f),2].mean()),i,pp[j:j+len(f),:2]));j+=len(f)
            O.append('<g fill-opacity=".45" stroke-opacity=".65">')
            for _,i,pts in sorted(rows,key=lambda a:a[0]):stroke(pts,col(i,n),'#41525a',.46,True)
            O.append('</g>')
        elif kind=='paths':
            P=sum([p for i,p in c['paths']],[]);M=[p for i,p in c['markers']];pp=project(P+M);j=0
            for i,ps in c['paths']:stroke(pp[j:j+len(ps),:2],'none',col(i,n),2);j+=len(ps)
            for i,p in c['markers']:x,y,_=pp[j];O.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.6" fill="{col(i,n)}"/>');j+=1
        else:
            P=[];ids=[]
            for i,x,y,z in c['voxels']:
                if z==0:
                    P.extend([[x,y,z],[x+1,y,z],[x+1,y+1,z],[x,y+1,z]]);ids.append(i)
            pp=project(P)
            for j,i in enumerate(ids):stroke(pp[4*j:4*j+4,:2],col(i,n),'#465862',.55,True)
    title=html.escape(d['name'])+' · '+str(n)+' parts'
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 408"><title>'+title+'</title><defs><clipPath id="clip">'+clip+'</clipPath></defs><rect width="380" height="408" fill="white"/>'+''.join(O)+f'<text x="190" y="398" text-anchor="middle" font-family="system-ui, sans-serif" font-size="12" fill="#263746">{title}</text></svg>'
def run():
    rows=[];old={x['slug']:x for x in json.loads((ROOT/'catalog.json').read_text('utf-8'))}
    for p in sorted(ROOT.rglob('geometry.js')):
        d=read(p);slug=p.parent.relative_to(ROOT).as_posix()
        if d['kind']=='disk':
            for c in d['cases']:
                if 'runtime' in c:continue
                # Store only mathematical endpoints. Browser reconstructs circular geodesics.
                c['cells']=[[i,[ps[0],ps[8],ps[16]] if len(ps)==24 else ps] for i,ps in c['cells']]
                for k in ('edges','boundaries'):c[k]=[[e[0],e[-1]] for e in c[k]]
        d=d if any('runtime' in c or 'seed_vertices' in c or 'seed_cells' in c for c in d['cases']) else roundall(d);p.write_text('window.__PARTITION__='+json.dumps(d,separators=(',',':'),ensure_ascii=False)+';',encoding='utf-8')
        parts=[c['parts'] for c in d['cases']]
        pick=d['cases'][0]
        best=7 if d['schlafli']=='{4,5}' else 75 if d['name']=='600-cell' else 3
        pick=next((c for c in d['cases'] if c['parts']==best),next((c for c in d['cases'] if c['parts']>1),pick))
        (p.parent/'preview.svg').write_text(svg(d,pick),encoding='utf-8')
        note={'surface':'Complete finite surface, all divisors','graph4':'Complete partition; exact facet adjacency projected from 4D','plane':'Finite window of the exact integer-coordinate construction','disk':'Poincaré window, fine full-cell grid and thick region boundaries','voxels':'Equivariant voxel coloring; interactive layer cutaway','paths':pick.get('sample','Construction spine')}[d['kind']]
        rows.append(dict(slug=slug,name=d['name'],schlafli=d['schlafli'],curvature=d['curvature'],dimension=d['dimension'],parts=parts,cells=d.get('N','infinite'),mode=d['kind'],note=old.get(slug,{}).get('note',note),preview=slug+'/preview.svg'))
    rows.sort(key=lambda x:({'spherical':0,'euclidean':1,'hyperbolic':2}[x['curvature']],x['dimension'],x['schlafli']))
    (ROOT/'catalog.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf-8')
    (ROOT/'catalog.js').write_text('window.__CATALOG__='+json.dumps(rows,separators=(',',':'),ensure_ascii=False)+';',encoding='utf-8')
    print('catalog:',len(rows),'types,',sum(len(x['parts']) for x in rows),'views')
if __name__=='__main__':run()
