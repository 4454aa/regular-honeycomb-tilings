"""Exact T-equivariant graph-distance fill for a finite {3,4,4} adjacency ball.

The seed orbit certificate (verify_paracompact.py) is unchanged.  We explore
the *entire* quotient graph in increasing distance, stopping only after
every target orbit has been reached.  Thus target colors are the restriction
of one legal global equivariant fill, not a locally guessed assignment.
Numerical matrices are used solely for presentation of exact cell words.
"""
from pathlib import Path
from collections import deque, Counter
import json
from build_hyperbolic3 import Mirrors, examples, Coxeter, sign, sub

ROOT=Path(__file__).resolve().parents[1]
def build(depth=3):
    sym,n,start,walk=examples[0]
    assert sym=='344' and n==3
    m=Mirrors(sym); assert m.verify(n,start,walk)>0
    T,Ti=m.T,m.T[::-1]
    def prefix(w,j):return (T*j if j>=0 else Ti*(-j))+w

    # Unique canonical orbit representative: maximize <v0,T^j v> (i.e.
    # minimize distance to the fixed base center), resolving a tie toward
    # positive j. Along a hyperbolic translation this is strictly concave
    # in j: c-Ae^(jL)-Be^(-jL), A,B>0. All comparisons below are exact.
    def canon(v):
        j=0;score=m.dot(m.v,v)
        while True:
            w=m.act(Ti,v);s=m.dot(m.v,w)
            if sign(sub(s,score))<=0:break
            j-=1;v,score=w,s
        while True:
            w=m.act(T,v);s=m.dot(m.v,w)
            if sign(sub(s,score))<0:break
            j+=1;v,score=w,s
        return v,j

    # The finite cell stabilizer produces all eight octahedral neighbors.
    base=m.act('3',m.v);Q=deque([('',base)]);seen={base};steps=[]
    while Q:
        w,v=Q.popleft();steps.append(w+'3')
        for i in '012':
            u=m.act(i,v)
            if u not in seen:seen.add(u);Q.append((i+w,u))
    assert len(steps)==8

    words=[start];w=start
    for i in walk:
        w+=i
        if i=='3':words.append(w)
    seed={}
    for w in words:
        v,j=canon(m.act(w,m.v))
        assert v not in seed or seed[v][0]==j%n
        seed[v]=(j%n,prefix(w,j),0,None)

    # Target is a complete adjacency ball (all cells, no selected paths).
    targets={m.v:('',0)};Q=deque([('',m.v,0)])
    while Q:
        w,v,d=Q.popleft()
        if d==depth:continue
        for st in steps:
            z=w+st;u=m.act(z,m.v)
            if u not in targets:targets[u]=(z,d+1);Q.append((z,u,d+1))
    wanted={canon(v)[0] for v in targets}
    got=dict(seed);Q=deque(seed)
    while wanted-got.keys():
        v=Q.popleft();col,w,d,_=got[v]
        for st in steps:
            z=w+st;u,j=canon(m.act(z,m.v))
            if u not in got:
                # r=T^j u; apply this same shift to the color and parent.
                got[u]=((col+j)%n,prefix(z,j),d+1,(v,j,st))
                Q.append(u)
    # First discovery in a multi-source quotient BFS is true graph distance.
    for u,(cc,w,d,parent) in got.items():
        assert m.act(w,m.v)==u
        if parent is None:
            assert d==0 and u in seed
        else:
            v,j,st=parent;pc,pw,pd,_=got[v]
            assert d==pd+1 and cc==(pc+j)%n
            assert m.act(prefix(pw+st,j),m.v)==u
    rows=[]
    def label(v):
        r,j=canon(v);cc,w,d,parent=got[r]
        return (cc-j)%n,d
    for v,(w,local_depth) in targets.items():
        cc,d=label(v);r,j=canon(v);r2,j2=canon(m.act(T,v))
        assert r2==r and j2==j-1 and label(m.act(T,v))==((cc+1)%n,d)
        rows.append([cc,w,d,local_depth])
    c=Coxeter((3,4,4))
    payload=dict(kind='exact_orbit_bfs',depth=depth,T=T,steps=steps,
      reflections=[r.tolist() for r in c.R],
      vertices=[v.tolist() for v in c.vertices],faces=c.faces,cells=rows,
      orbit_seed_count=len(seed),visited_quotient_orbits=len(got),
      color_counts=dict(Counter(row[0] for row in rows)),
      max_seed_distance=max(row[2] for row in rows))
    return payload

def main():
    f=ROOT/'hyperbolic/3d/h-3-4-4/geometry.js'
    data=json.loads(f.read_text('utf-8-sig').split('=',1)[1].strip().rstrip(';'))
    case=data['cases'][0];case['patch_runtime']=build()
    case['sample']='Exact T-equivariant graph-distance coloring of a complete finite 3D adjacency ball. Three infinite connected regions extend beyond the ball; the displayed cell-word colors come from the full seed-orbit quotient graph.'
    f.write_text('window.__PARTITION__='+json.dumps(data,separators=(',',':'),ensure_ascii=False,allow_nan=False)+';\n',encoding='utf-8')
    p=case['patch_runtime']
    print('Exact local ball:',len(p['cells']),'cells; colors',p['color_counts'],'quotient orbits',p['visited_quotient_orbits'])

if __name__=='__main__':main()
