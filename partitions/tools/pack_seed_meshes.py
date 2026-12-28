from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
def main():
    before=after=0
    for p in (ROOT/'hyperbolic/3d').glob('*/geometry.js'):
        b=p.read_text('utf-8');before+=len(b.encode());d=json.loads(b.strip().removeprefix('window.__PARTITION__=').removesuffix(';'))
        for c in d['cases']:
            if not c.get('seed_cells') or 'seed_vertices' in c:continue
            V=[];ids={}
            def index(v):
                k=tuple(round(float(x),14) for x in v)
                if k not in ids:ids[k]=len(V);V.append(k)
                return ids[k]
            for a in c['seed_cells']:
                a['f']=[[index(v) for v in f] for f in a.pop('polys')]
                assert all(len(set(f))>=3 for f in a['f'])
            c['seed_vertices']=V
        raw='window.__PARTITION__='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';'
        p.write_text(raw,encoding='utf-8');after+=len(raw.encode())
    print('Packed partition seed geometry',before,after)
if __name__=='__main__':main()
