"""Replay both newly saved {4,5} certificates using the project's independent checker."""
from pathlib import Path
import sys,json
here=Path(__file__).resolve().parent
old=here.parent/'{4,5}密铺'/'计算资料'
sys.path[:0]=[str(old/'src'),str(old/'tools')]
import verify_certificates as ver
import h45_certified as h
for n in (8,9):
    model=json.loads((here/f'model_n{n}.json').read_text(encoding='utf-8'))
    result=json.loads((here/f'certificate_n{n}.json').read_text(encoding='utf-8'))
    cert=result['certificate']
    assert h.digest({k:v for k,v in model.items() if k!='digest'})==model['digest']
    ver.verify_map(model,cert['cover_coeff_projective'])
    assert ver.verify(cert,model,result['shape'])
    print(f'{n} cells, shape {cert["legacy_index"]}, {cert["num_faces"]} quotient cells: PASS')
