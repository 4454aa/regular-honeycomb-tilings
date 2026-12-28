'''Compact display mesh as a global indexed vertex pool; every actual face is retained.
Floating display coordinates are rounded to 9 decimal places. Proof data is untouched.'''
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
def main():
    before=after=0
    for f in (ROOT/'3d').glob('*/*/geometry.json'):
        d=json.loads(f.read_text('utf-8'));before+=f.stat().st_size
        if d.get('geometry_format')=='indexed-faces-v1':
            after+=f.stat().st_size
            continue
        pool=[];mapping={}
        def idx(v):
            k=tuple(round(float(x),9) for x in v)
            if k not in mapping: mapping[k]=len(pool);pool.append(k)
            return mapping[k]
        for c in d['cells']:
            c['f']=[[idx(v) for v in face] for face in c.pop('polys')]
            if 'canonical_polys' in c:c['cf']=[[idx(v) for v in face] for face in c.pop('canonical_polys')]
        if 'reference_cell' in d:d['rf']=[[idx(v) for v in face] for face in d.pop('reference_cell')]
        d['vertex_pool']=pool;d['geometry_format']='indexed-faces-v1'
        for c in d['cells']:
            for face in c['f']+c.get('cf',[]):assert len(set(face))>=3
        raw=json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False)
        f.write_text(raw,encoding='utf-8')
        f.with_suffix('.js').write_text('window.__GEOMETRY__='+raw+';',encoding='utf-8')
        after+=f.stat().st_size
    print('Packed 3D JSON',before,after)
if __name__=='__main__':main()
