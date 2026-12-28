
"""Reproduce the certified compact-quotient {4,5} gallery from exact archived data."""
from pathlib import Path
import math,json,collections,shutil,sys
import numpy as np
from build_visualizations import out,COLORS,curve
ROOT=Path(__file__).resolve().parents[1]
DST=ROOT/'2d/h-4-5'
LEG=ROOT/'proof/compact/input/{4,5}密铺/计算资料'
CERT=DST/'certificates'
CERT.mkdir(exist_ok=True,parents=True)
files=['certificates_n_le6.jsonl','certificates_n7.jsonl','verification_n_le6.json','verification_n7.json','N6_model.json','N6_model_F2.json','N6_model_F3.json','N6_model_F5.json','straight4_boundary_model.json','cross5_boundary_model.json','straight5_boundary_model.json']
for f in files:
    if not (CERT/f).exists():shutil.copyfile(LEG/'results/certified_v1'/f,CERT/f)
if not (CERT/'h45_disk.py').exists():shutil.copyfile(LEG/'src/h45_disk.py',CERT/'h45_disk.py')
sys.path.insert(0,str(CERT))
from h45_disk import I,verts,g,mob,mmul,phi_m,minv,center_key
def Tword(w):
    T=I
    for v in w:T=mmul(T,g[v])
    return T
def ckey(T):return center_key(T,9)
def klein(z):return [float(2*z.real/(1+abs(z)**2)),float(2*z.imag/(1+abs(z)**2))]
def poly(T):return [klein(mob(T,v)) for v in verts]
def normalized(transforms):
    cs=[mob(T,0) for T in transforms]
    L=sum((np.array([(1+abs(z)**2),2*z.real,2*z.imag])/(1-abs(z)**2) for z in cs))
    L/=math.sqrt(L[0]**2-np.dot(L[1:],L[1:]))
    B=phi_m((L[1]+1j*L[2])/(L[0]+1))
    return [poly(mmul(B,T)) for T in transforms]
def build_patch(depth=11):
    cells=[(I,(),0)];lookup={ckey(I):0}
    for T,w,d in cells:
        if d==depth:continue
        for i,G in enumerate(g):
            S=mmul(T,G);k=ckey(S)
            if k not in lookup:lookup[k]=len(cells);cells.append((S,w+(i,),d+1))
    nbs=[[lookup.get(ckey(mmul(T,G))) for G in g] for T,_,_ in cells]
    return cells,nbs
def groups(cert,model,cells,nbs,core_depth=5):
    p=model['prime']; table=model['frame_next_base']
    vol=[sum(a*b[e] for a,b in zip(cert['cover_coeff_projective'],model['edge_basis']))%p for e in range(model['num_edges'])]
    def walk(w,f=0,s=0):
        for side in w:
            f,e,sg=table[f][side];s=(s+sg*vol[e])%p
        return f,s
    words=cert['shape_words']; mats=[Tword(w) for w in words]; ks=set(map(ckey,mats))
    flags=[[ckey(mmul(T,G)) in ks for G in g] for T in mats]
    edges=set()
    for row in cert['selected_placements']:
        for w,inside in zip(words,flags):
            f,s=walk(w,row['start_frame'],row['sheet'])
            for side,x in enumerate(inside):
                if x:
                    _,e,sg=table[f][side];edges.add((e,s if sg==1 else (s-vol[e])%p))
    parent=list(range(len(cells)))
    def find(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for i,(_,w,_) in enumerate(cells):
        f,s=walk(w)
        for side,j in enumerate(nbs[i]):
            if j is None:continue
            _,e,sg=table[f][side]
            if (e,s if sg==1 else (s-vol[e])%p) in edges:parent[find(i)]=find(j)
    comps=collections.defaultdict(list)
    for i in range(len(cells)):comps[find(i)].append(i)
    core={i for i,(_,_,d) in enumerate(cells) if d<=core_depth}
    keep=[v for v in comps.values() if core.intersection(v)]
    assert all(len(v)==cert['n'] for v in keep),(cert['legacy_index'],[len(v) for v in keep])
    assert core<=set(sum(keep,[]))
    result=[]
    # Stable canonical orientation of the same original shape for the first group
    for ti,group in enumerate(keep):
        can=normalized([cells[j][0] for j in group])
        for ci,j in enumerate(group):
            T=cells[j][0]
            result.append(dict(tile=ti,cell=ci,core=j in core,center=klein(mob(T,0)),polys=[poly(T)],canonical_polys=[can[ci]]))
    return dict(name='{4,5}',dimension=2,hyperbolic=True,partial=False,n=cert['n'],tiles=len(keep),core=len(core),cells=result,method='Compact quotient #'+str(cert['legacy_index']))

def shape_sheet(n,certs):
    cols=6; w=160;h=150; rows=math.ceil(len(certs)/cols); W=cols*w; H=rows*h+42
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="white"/><text x="15" y="27" font-family="Arial" font-size="21" fill="#1E3550">{{4,5}} · {n} cells · {len(certs)} certified compact-quotient shapes</text>']
    for i,c in enumerate(certs):
        ps=[curve(p,True) for p in normalized([Tword(w) for w in c['shape_words']])]
        a=np.concatenate(ps);mn=a.min(0);mx=a.max(0);mid=(mn+mx)/2;scale=min(133/max(mx[0]-mn[0],.001),106/max(mx[1]-mn[1],.001));ox=(i%cols+.5)*w;oy=42+(i//cols)*h+61
        for p in ps:
            pts=' '.join(f'{ox+(v[0]-mid[0])*scale:.2f},{oy-(v[1]-mid[1])*scale:.2f}' for v in p)
            parts.append(f'<polygon points="{pts}" fill="{COLORS[i%8]}" stroke="#4D5256" stroke-width=".85" stroke-linejoin="round"/>')
        parts.append(f'<text x="{ox}" y="{oy+67}" font-family="Arial" font-size="13" text-anchor="middle" fill="#4D5256">#{c["legacy_index"]}</text>')
    parts.append('</svg>');(DST/f'shapes-n{n:02d}.svg').write_text(''.join(parts),encoding='utf-8')
def main():
    idx=json.loads((ROOT/'catalog.json').read_text(encoding='utf-8'))
    idx=[x for x in idx if '/periodic-' not in x['slug']]
    certs=[json.loads(l) for f in ('certificates_n_le6.jsonl','certificates_n7.jsonl') for l in (CERT/f).read_text(encoding='utf-8').splitlines() if l.strip()]
    mapping=json.loads((CERT/'verification_n_le6.json').read_text(encoding='utf-8'))['models']
    mapping[json.loads((CERT/'verification_n7.json').read_text(encoding='utf-8'))['model_digest']]='N6_model.json'
    models={k:json.loads((CERT/f).read_text(encoding='utf-8')) for k,f in mapping.items()}
    cells,nbs=build_patch();print('periodic base cells',len(cells),flush=True)
    for n in range(1,8):
        cc=sorted([c for c in certs if c['n']==n],key=lambda c:c['legacy_index'])
        shape_sheet(n,cc)
        # Multiple examples for each size, including branched and bent animals.
        if n<2:continue
        wanted=min(4,len(cc))
        selected=[cc[int(i)] for i in np.linspace(0,len(cc)-1,wanted)]
        for c in selected:
            for level in (5,4,3):
                try:
                    d=groups(c,models[c['model_digest']],cells,nbs,core_depth=level)
                    break
                except AssertionError:
                    if level==3:raise
                    print('retry periodic', c['legacy_index'], level,flush=True)
            slug=f'2d/h-4-5/periodic-n{n:02d}-{c["legacy_index"]:03d}'
            row=out(slug,d)
            row['core']=d['core']
            row['display_depth']=level
            f=ROOT/slug/'geometry.json'
            f.with_suffix('.js').write_text('window.__GEOMETRY__='+f.read_text('utf-8')+';\n',encoding='utf-8')
            row['certificate_index']=c['legacy_index'];idx.append(row)
    (ROOT/'catalog.json').write_text(json.dumps(idx,ensure_ascii=False,indent=2),encoding='utf-8')
    print('periodic count',sum('/periodic-' in x['slug'] for x in idx),'shape count',len(certs),flush=True)
if __name__=='__main__':main()

