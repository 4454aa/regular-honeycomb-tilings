"""Read-only replay of the archived proof data, using its original functions."""
from pathlib import Path
import sys,json
assert __debug__
here=Path(__file__).resolve().parent
src=here.parent/'input'/'{4,5}密铺'/'计算资料'
sys.path[:0]=[str(src/'tools'),str(src/'src')]
import verify_certificates as ver
import h45_certified as h
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
models={}
for p in h.OUT.glob('*model*.json'):
    d=read(p)
    assert h.digest({k:v for k,v in d.items() if k!='digest'})==d['digest']
    models[d['digest']]=d
levels=read(h.OUT/'shapes_upto9.json')['levels']
shapes={}
for p in ('certificates_n_le6.jsonl','certificates_n7.jsonl'):
    for row in (h.OUT/p).read_text(encoding='utf-8-sig').splitlines():
        c=json.loads(row);m=models[c['model_digest']];n=c['n']
        ver.verify_map(m,c['cover_coeff_projective'])
        s=levels[str(n)][c['legacy_index']-1]
        assert ver.verify(c,m,s)
        a=shapes.setdefault(n,set());assert c['shape_id'] not in a;a.add(c['shape_id'])
for n in [8,9]:
    base=here.parent/'input'/'正堆砌块数谱研究'
    m=read(base/f'model_n{n}.json')
    data=read(base/f'certificate_n{n}.json')
    assert h.digest({k:v for k,v in m.items() if k!='digest'})==m['digest']
    c=data['certificate']
    assert data['shape']==levels[str(n)][c['legacy_index']-1]
    ver.verify_map(m,c['cover_coeff_projective'])
    assert ver.verify(c,m,data['shape'])
    shapes[n]={c['shape_id']}
    print('n',n,'old shape',c['legacy_index'],'faces',c['num_faces'],'PASS')
for n in range(1,10):
    words=[[2*(j%2) for j in range(k)] for k in range(n)]
    signature=ver.exact_signature(words)
    identity='h45w1:'+h.digest(signature)
    old,=[s for s in levels[str(n)] if s['shape_id']==identity]
    assert ver.exact_signature(old['words'])==signature
    print('n',n,'replayed',len(shapes[n]),'bar ID',old['legacy_index'],'lower bound incl. bar',len(shapes[n]|{identity}))
