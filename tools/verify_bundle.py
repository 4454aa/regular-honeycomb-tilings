from pathlib import Path
import json, hashlib, subprocess, sys
import xml.etree.ElementTree as ET
from collections import defaultdict
import numpy as np
root=Path(__file__).resolve().parents[1]
proof=root/'proof'; compact=proof/'compact'
assert __debug__
def run(path,*args,cwd=None):
    subprocess.run([sys.executable,'-B',str(path),*args],cwd=cwd or path.parent,check=True)
missing=[]
for line in (compact/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
    h,p=line.split('  ',1); f=compact/p
    if not f.exists():
        assert p.startswith('input/{4,5}密铺/'),p
        missing.append(p);continue
    assert hashlib.sha256(f.read_bytes()).hexdigest()==h,p
print('All present original proof files match hashes; optional historical cache absent:',len(missing),flush=True)
if '--legacy' in sys.argv:
    assert not missing,'Restore the original nested compact archive, then rerun --legacy'
    run(compact/'verify.py','--legacy',cwd=compact)
else:
    run(compact/'input/正堆砌块数谱研究/verify_euclidean16.py')
    for s in ('check_angles','check_simplex','replay45','check_period'):
        run(compact/'result'/f'{s}.py',cwd=compact)
    run(compact/'result/check_period.py','result/period7.json',cwd=compact)
run(proof/'review/review.py')
for s in ('classes','bounds','realize'):run(proof/'noncompact'/f'{s}.py')
idx=json.loads((root/'catalog.json').read_text(encoding='utf-8')); assert len(idx)>=151 and len({x['slug'] for x in idx})==len(idx)
for x in idx:
    p=root/x['slug']; d=json.loads((p/'geometry.json').read_text(encoding='utf-8')); ET.parse(p/'preview.svg'); assert (p/'geometry.js').read_text(encoding='utf-8') == 'window.__GEOMETRY__='+(p/'geometry.json').read_text(encoding='utf-8')+';'; assert (p/'demo.html').exists()
    if d.get('geometry_format')=='indexed-faces-v1':
        V=d['vertex_pool']
        for c in d['cells']:
            c['polys']=[[V[i] for i in f] for f in c['f']]
            if 'cf' in c:c['canonical_polys']=[[V[i] for i in f] for f in c['cf']]
    by=defaultdict(list)
    for c in d['cells']:
        by[c['tile']].append(c)
        for f in c['polys']: assert np.isfinite(np.array(f)).all() and len(f)>=3,(x['slug'],f)
    assert len(d['colors'])==d['tiles']; assert len(by)==d['tiles']; assert all(sorted(v['cell'] for v in group)==list(range(d['n'])) for group in by.values()); assert sum(c['core'] for c in d['cells'])==d['core']
    if d['hyperbolic']:assert len({tuple(c['center']) for c in d['cells']})==len(d['cells']),x['slug']
    if not d['partial']:
        def fs(c):
            polys=c.get('canonical_polys',c['polys']);p=polys[0]
            if d['dimension']==2:polys=[[p[i],p[(i+1)%len(p)]] for i in range(len(p))]
            return {frozenset(tuple(np.round(v,6)) for v in f) for f in polys}
        for group in by.values():
            sets=[fs(c) for c in group]; seen={0}
            while True:
                old=len(seen);seen|={j for i in seen for j in range(len(sets)) if sets[i]&sets[j]}
                if len(seen)==old:break
            assert len(seen)==d['n'],('not connected',x['slug'],len(seen))
    print('PASS',x['slug'],len(d['cells']), 'FLAG SAMPLES' if d['partial'] else 'FULL BRICKS')
certdir=root/'2d/h-4-5/certificates'
for n in range(1,8):ET.parse(root/f'2d/h-4-5/shapes-n{n:02d}.svg')
for name in ('n_le6','n7'):
    rep=json.loads((certdir/f'verification_{name}.json').read_text(encoding='utf-8'))
    f=certdir/f'certificates_{name}.jsonl'
    assert hashlib.sha256(f.read_bytes()).hexdigest()==rep['certificates_sha256']
print('ALL CURRENT PROOF CHECKS AND DISPLAY DATA PASSED')

