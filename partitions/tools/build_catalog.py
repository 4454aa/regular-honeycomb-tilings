"""Index and compact geometric data; create static, reproducible previews."""
from pathlib import Path
import json,math,html
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
PAL=['#df3e43','#2aaac5','#f7c62f','#6158ba','#a2397d','#13805c','#f18019']
def col(i,n):return PAL[i%len(PAL)] if n<=7 else f'hsl({i*137.50776%360:.2f},67%,55%)'
def roundall(x):
    if isinstance(x,float):return round(x,7)
    if isinstance(x,list):return [roundall(v) for v in x]
    if isinstance(x,dict):return {k:roundall(v) for k,v in x.items()}
    return x
def read(p):return json.loads(p.read_text(encoding='utf-8').strip().removeprefix('window.__PARTITION__=').removesuffix(';'))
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
        r=c.get('radius',max(map(abs,c.get('window',[-1,1]))));sc=174/r
        proj=lambda ps:[(190+sc*x,190-sc*y) for x,y in ps]
        isdisk=kind=='disk';O.append('<g clip-path="url(#clip)">')
        for i,ps in c['cells']:stroke(proj(pathpoly(ps) if isdisk else ps),col(i,n),'none' if isdisk else '#41525a',.45,True)
        if isdisk:
            for e in c['edges']:stroke(proj(geo(*e)),'none','#405057',.45)
            for e in c['boundaries']:stroke(proj(geo(*e)),'none','#253746',2.1);stroke(proj(geo(*e)),'none','white',1.2)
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
            pp=project(d['nodes']);ids={v:i for i,g in enumerate(c['groups']) for v in g}
            for a,b in d['edges']:stroke(pp[[a,b],:2],'none',col(ids[a],n) if ids[a]==ids[b] else '#bbc6cb',.45)
            for i in np.argsort(pp[:,2]):x,y,_=pp[i];O.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{max(1.5,min(6,50/math.sqrt(len(pp)))):.2f}" fill="{col(ids[i],n)}"/>')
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
    rows=[]
    for p in sorted(ROOT.rglob('geometry.js')):
        d=read(p);slug=p.parent.relative_to(ROOT).as_posix()
        if d['kind']=='disk':
            for c in d['cases']:
                # Store only mathematical endpoints. Browser reconstructs circular geodesics.
                c['cells']=[[i,[ps[0],ps[8],ps[16]] if len(ps)==24 else ps] for i,ps in c['cells']]
                for k in ('edges','boundaries'):c[k]=[[e[0],e[-1]] for e in c[k]]
        d=roundall(d);p.write_text('window.__PARTITION__='+json.dumps(d,separators=(',',':'),ensure_ascii=False)+';',encoding='utf-8')
        parts=[c['parts'] for c in d['cases']]
        pick=d['cases'][0]
        best=7 if d['schlafli']=='{4,5}' else 75 if d['name']=='600-cell' else 3
        pick=next((c for c in d['cases'] if c['parts']==best),next((c for c in d['cases'] if c['parts']>1),pick))
        (p.parent/'preview.svg').write_text(svg(d,pick),encoding='utf-8')
        note={'surface':'Complete finite surface, all divisors','graph4':'Complete partition; exact facet adjacency projected from 4D','plane':'Finite window of the exact integer-coordinate construction','disk':'Poincaré window, fine full-cell grid and thick region boundaries','voxels':'Equivariant voxel coloring; interactive layer cutaway','paths':pick.get('sample','Construction spine')}[d['kind']]
        rows.append(dict(slug=slug,name=d['name'],schlafli=d['schlafli'],curvature=d['curvature'],dimension=d['dimension'],parts=parts,cells=d.get('N','infinite'),mode=d['kind'],note=note,preview=slug+'/preview.svg'))
    rows.sort(key=lambda x:({'spherical':0,'euclidean':1,'hyperbolic':2}[x['curvature']],x['dimension'],x['schlafli']))
    (ROOT/'catalog.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf-8')
    (ROOT/'catalog.js').write_text('window.__CATALOG__='+json.dumps(rows,separators=(',',':'),ensure_ascii=False)+';',encoding='utf-8')
    print('catalog:',len(rows),'types,',sum(len(x['parts']) for x in rows),'views')
if __name__=='__main__':run()
