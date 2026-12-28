"""Generate and verify compact q-bar gluings for odd q >= 5."""
from itertools import product,combinations
from collections import defaultdict, Counter
import json,sys
assert __debug__
V=list(product((-1,1),repeat=3))
def tile(axis,value):return int(axis==2 or (axis==1 and value<0))
def faces(v):return [tile(i,x) for i,x in enumerate(v)]
def weight(v,t):return faces(v).count(t)
def edge(a,b):return tuple(sorted([a,b]))
def generate(q):
    assert q>=5 and q%2
    k=(q-3)//2
    # The cube edges on the boundary of each 3-bar
    edges=[(a,b) for a,b in combinations(V,2) if sum(x!=y for x,y in zip(a,b))==1
           and len({tile(i,a[i]) for i in range(3) if a[i]==b[i]})==2]
    assert len(edges)==8
    M=next(c for c in combinations(edges,4) if len(set(sum(c,())))==8)
    path=[V[0]]
    while len(path)<8:
        path.append(next(x for x in V if x not in path and edge(x,path[-1]) in edges))
    assert edge(path[-1],path[0]) in edges
    weights=[];old={};new={}
    for t in (0,1):
        row=[]
        for a,b in zip(path,path[1:]+path[:1]):
            u,v=weight(a,t),weight(b,t)
            # Replace an old edge between an end and a bend by k+1 segments
            if (u,v)==(1,2):
                for i in range(k):
                    new[t,a,i]=len(row);row.append(1 if i==0 else 2)
            old[t,edge(a,b)]=len(row)
            row.append(2 if (u,v)==(1,2) else u)
            if (u,v)==(2,1):
                for i in range(k):
                    new[t,b,i]=len(row);row.append(2)
        weights.append(row)
    pairs=[]
    for e in edges:
        for s in (0,1):
            pairs.append(((0,s,old[0,e]),(1,s^int(k%2 and e in M),old[1,e]),0))
    for (t,a,i),j in new.items():
        pairs.append(((t,0,j),(t,1,j),1))
    return dict(q=q,weights=weights,pairs=pairs)
def check(data):
    q=data['q'];m=2*q+2
    W=data['weights'];pattern=([1,1]+[2]*(q-1))*2
    assert len(W)==2 and all(any(r[i:]+r[:i]==pattern for i in range(m)) for r in W)
    E=set(product(range(2),range(2),range(m)))
    links=defaultdict(list);used=Counter()
    def corner(e,a):return (e[0],e[1],(e[2]+a)%m)
    for a,b,rev in data['pairs']:
        used[tuple(a)]+=1;used[tuple(b)]+=1
        for d in (0,1):
            x,y=corner(a,d),corner(b,d^rev)
            links[x].append(y);links[y].append(x)
    assert used==Counter(E)
    assert set(links)==E and all(len(r)==2 for r in links.values())
    left=E.copy();cycles=[]
    while left:
        todo=[left.pop()];count=0
        while todo:
            x=todo.pop();count+=W[x[0]][x[2]]
            for y in links[x]:
                if y in left:left.remove(y);todo.append(y)
        cycles.append(count)
    assert cycles==[q]*16
    return q
if __name__=='__main__':
    if len(sys.argv)>1:
        if sys.argv[1]=='make':
            data=generate(int(sys.argv[2]));check(data);print(json.dumps(data))
        else:
            for fn in sys.argv[1:]:
                with open(fn) as f:print('PASS q =',check(json.load(f)))
    else:
        for q in range(5,102,2):check(generate(q))
        print('PASS q=5,7,...,101: four bars, 16 vertex links of weight q each')
