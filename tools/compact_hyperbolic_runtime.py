"""Compact 2D seeds plus runtime recurrence; keep exact source certificates unchanged."""
from pathlib import Path
import math,json,collections
import numpy as np
from build_visualizations import Coxeter,out
import build_h45_catalog as hp
ROOT=Path(__file__).resolve().parents[1]
def vec(z):return np.array([1+abs(z)**2,2*z.real,2*z.imag])/(1-abs(z)**2)
def lorentz(G):
    pts=[0,.2,.2j]
    return (np.column_stack([vec(hp.mob(G,z)) for z in pts])@np.linalg.inv(np.column_stack([vec(z) for z in pts]))).tolist()
def periodic_runtime(cert,model):
    p=model['prime']; table=model['frame_next_base']
    vol=[sum(a*b[e] for a,b in zip(cert['cover_coeff_projective'],model['edge_basis']))%p for e in range(model['num_edges'])]
    def walk(w,f=0,s=0):
        for side in w:
            f,e,sg=table[f][side];s=(s+sg*vol[e])%p
        return f,s
    words=cert['shape_words']; mats=[hp.Tword(w) for w in words]; ks=set(map(hp.ckey,mats))
    flags=[[hp.ckey(hp.mmul(T,G)) in ks for G in hp.g] for T in mats]
    edges=set()
    for row in cert['selected_placements']:
        for w,inside in zip(words,flags):
            f,s=walk(w,row['start_frame'],row['sheet'])
            for side,x in enumerate(inside):
                if x:
                    _,e,sg=table[f][side];edges.add((e,s if sg==1 else (s-vol[e])%p))
    return dict(kind='periodic',steps=[lorentz(G) for G in hp.g],vertices=[vec(z).tolist() for z in hp.verts],center=[1,0,0],table=table,vol=vol,edge_keys=sorted(edges),prime=p)
def radial_runtime(c):
    return dict(kind='radial',steps=[s.tolist() for s in c.steps],vertices=[c.vertices[i].tolist() for i in c.polygon],center=c.center.tolist(),ref=c.ref.tolist())
def main():
    cat=ROOT/'catalog.json'; idx=json.loads(cat.read_text('utf-8')); certs=[json.loads(l) for f in ('certificates_n_le6.jsonl','certificates_n7.jsonl') for l in (hp.CERT/f).read_text('utf-8').splitlines() if l.strip()]
    mapping=json.loads((hp.CERT/'verification_n_le6.json').read_text('utf-8'))['models'];mapping[json.loads((hp.CERT/'verification_n7.json').read_text('utf-8'))['model_digest']]='N6_model.json'
    models={k:json.loads((hp.CERT/f).read_text('utf-8')) for k,f in mapping.items()}
    base,nbs=hp.build_patch(9)
    for r in idx:
        slug=r['slug']
        if not slug.startswith('2d/h-') or r['partial']: continue
        n=r['n']
        if '/periodic-' in slug:
            cert=next(c for c in certs if c['legacy_index']==r['certificate_index'] and c['n']==n);m=models[cert['model_digest']]
            d=hp.groups(cert,m,base,nbs,core_depth=3)
            d['runtime']=periodic_runtime(cert,m)
        else:
            labels=tuple(math.inf if k=='inf' else int(k) for k in slug.split('/')[1].split('-')[1:]); c=Coxeter(labels)
            for depth in ((2,1,0) if labels[0]>=5 else (3,2,1,0)):
                try:
                    cells,tiles,core=c.make(n,depth);break
                except AssertionError:
                    if depth==0:raise
            d=dict(name=r['name'],dimension=2,hyperbolic=True,partial=False,n=n,tiles=tiles,core=core,cells=cells,method=r.get('method','Radial construction'),runtime=radial_runtime(c))
        assert len(d['cells'])==n*d['tiles']
        q=ROOT/slug; row=out(slug,d); r.update(row);r['core']=d['core'];r['runtime']=d['runtime']['kind'];r.pop('display_depth',None)
        f=q/'geometry.json';f.with_suffix('.js').write_text('window.__GEOMETRY__='+f.read_text('utf8')+';\n',encoding='utf8')
    cat.write_text(json.dumps(idx,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()
