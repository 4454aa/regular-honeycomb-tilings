"""Find one certified {4,5} tile for each missing small size; do not write into old project."""
from pathlib import Path
import sys,json,itertools,math,random,time
from functools import reduce
from sympy import Matrix, ilcm
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'{4,5}密铺'/'计算资料'
sys.path[:0]=[str(OLD/'src'),str(OLD/'tools')]
import h45_certified as h
import verify_certificates as ver

base=json.loads((OLD/'results/certified_v1/N6_model.json').read_text(encoding='utf-8'))
shapes=h.load_shapes(9)['levels']
def integral_basis(model):
    edges=model['edge_list']; eid={tuple(e):i for i,e in enumerate(edges)}
    rows=[]
    for cyc in model['vertex_cycles']:
        row=[0]*len(edges)
        for u,w in zip(cyc,cyc[1:]+cyc[:1]):
            row[eid[tuple(sorted((u,w)))]]+=1 if u<w else -1
        rows.append(row)
    for u,v in enumerate(model['tree_parent']):
        if v is not None and v>=0 and u!=v:
            row=[0]*len(edges)
            row[eid[tuple(sorted((u,v)))]]=1
            rows.append(row)
    mat=Matrix(rows)
    out=[]
    for v in mat.nullspace():
        den=reduce(ilcm,(x.q for x in v),1)
        w=[int(x*den) for x in v]
        gcd=reduce(math.gcd,w,0)
        w=[x//gcd for x in w]
        assert mat*Matrix(w)==Matrix.zeros(len(rows),1)
        out.append(w)
    return out

basis=integral_basis(base)
print("integral basis",len(basis),flush=True)
rng=random.Random(20261228)
for n in (8,9):
    p=n//math.gcd(n,base['num_faces'])
    model=dict(base)
    model.pop('digest')
    model['prime']=p
    model['name']=f'N6-integral-cyclic-{p}'
    model['edge_basis']=basis
    model['digest']=h.digest(model)
    (HERE/f'model_n{n}.json').write_text(json.dumps(model,separators=(',',':')),encoding='utf-8')
    dim=len(basis)
    cs=[]
    for i in range(dim):
        cs.append(tuple(int(i==j) for j in range(dim)))
    for i in range(dim):
        for j in range(i+1,dim):
            cs.append(tuple(int(k in (i,j)) for k in range(dim)))
    valid=[]
    for c in cs:
        try:
            h.validate_cover(model,c)
            ver.verify_map(model,list(c))
            valid.append(c)
        except AssertionError:
            continue
    pool=list(shapes[str(n)])
    rng.shuffle(pool)
    print(f'n={n} p={p} cover candidates={len(valid)} shapes={len(pool)}',flush=True)
    found=False
    tries=0
    start=time.monotonic()
    for shape in pool:
        prep=h.prepare_shape(model,shape)
        for c in valid:
            items=h.placements(model,prep,c)
            status,rows,nodes=h.solve(items,model['num_faces']*p,node_limit=3000)
            tries+=1
            if status=='yes':
                cert=h.certificate(model,shape,c,items,rows,nodes,'spectrum_small_order')
                assert ver.verify(cert,model,shape)
                result={'certificate':cert,'shape':shape,'independent_verification':True,
                        'attempts':tries,'elapsed_seconds':round(time.monotonic()-start,3)}
                (HERE/f'certificate_n{n}.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
                print(f'YES n={n} index={shape["legacy_index"]}, nodes={nodes}, attempts={tries}, elapsed={result["elapsed_seconds"]}',flush=True)
                found=True
                break
        if found: break
        if time.monotonic()-start>90:
            break
    if not found: print(f'not found n={n}, tries={tries}',flush=True)
