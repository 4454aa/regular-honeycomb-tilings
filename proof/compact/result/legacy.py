"""Cross-check new boost words with the unmodified half-turn checker."""
from pathlib import Path
import tempfile,json,sys
here=Path(__file__).resolve().parent
src=here.parent/'input'/'{4,5}密铺'/'计算资料'
sys.path[:0]=[str(src/'tools'),str(src/'src')]
from verify_straight_local import verify
def convert(w):
    # rotate entire picture by pi/2; half-turn frame differs by (-1)^j
    return [(int(a)+2*j)%4 for j,a in enumerate(w)]
for f in sorted(here.glob('bar*.json')):
    d=json.loads(f.read_text()); n=d['n']
    tiles=[[convert(b[:-1]+b[-1]*k) for k in range(n)] for b in d['bars']]
    p={'n':n,'results':[dict(status='integer_witness_verified',radius=d['radius'],selected_tile_words=tiles)]}
    print('n =',n,flush=True)
    with tempfile.TemporaryDirectory() as root:
        path=Path(root)/f'witness{n}.json'
        path.write_text(json.dumps(p))
        report=verify(path)
        assert len(report['checks'])==1 and report['checks'][0]['verified']
