"""Exact certificates for spherical regular-cell partitions, Python 3.9+.
Run python verify_spherical_spectrum.py. No external dependencies.
All words denote products in the order written; the last reflection acts first.
"""
if not __debug__:
    raise RuntimeError("Do not use -O")

def poly(symbol):
    # dual coordinates x_i = pairing with the i-th simple coroot
    # Z[phi] with phi^2 = 1+phi
    d=len(symbol)+1
    def edge(z,t,back):
        a,b=z
        if t=='5': return b,a+b
        if t=='4' and not back: return 2*a,2*b
        return a,b
    def s(x,i):
        y=list(x)
        a,b=x[i]
        y[i]=(-a,-b)
        for j in (i-1,i+1):
            if 0<=j<d:
                u,v=edge(x[i],symbol[min(i,j)],j<i)
                y[j]=(x[j][0]+u,x[j][1]+v)
        return tuple(y)
    e=((0,0),)*(d-1)+((1,0),)
    V=[e]; D={e:0}
    for v in V:
        for i in range(d):
            u=s(v,i)
            if u not in D:
                D[u]=len(V); V.append(u)
    R=[tuple(D[s(v,i)] for v in V) for i in range(d)]
    E={tuple(sorted((0,R[-1][0])))}
    q=list(E)
    for a,b in q:
        for r in R:
            p=tuple(sorted((r[a],r[b])))
            if p not in E:
                E.add(p);q.append(p)
    return R,E
def mul(a,b):
    return tuple(map(a.__getitem__,b))
def word(R,w):
    v=tuple(range(len(R[0])))
    for i in w:
        v=mul(v,R[int(i)])
    return v
def closure(gens,limit):
    v=tuple(range(len(gens[0])))
    H=[v]; seen={v}
    for a in H:
        for b in gens:
            c=mul(a,b)
            if c not in seen:
                seen.add(c); H.append(c)
                assert len(H)<=limit
    return H

# A single word generates a free cyclic group. Its powers also witness
# every divisor of its order. Other rows specify pairs of generators.
DATA={
 '53':(12,5,{2:'02',3:'12',4:'02 01010210102101',6:'02 10102101'}),
 '35':(20,3,{2:'02',4:'02 01021021021021',5:'12',10:'02 1021'}),
 '343':(24,8,{12:'0123',8:'012123'}),
 '533':(120,12,{
    30:'0123',20:'010123',12:'0101210123',
    8:'010102101021013210102103210123 010102132101021012321010210132',
    24:'21013210102101321010 02101021032101021013',
    40:'010121010321010210123210102132 010121010213210102103210',
    60:'012132101021 1010210102101321'}),
 '335':(600,4,{
    30:'0123',20:'012323',12:'0121321323',
    8:'010210321032132103210321321323 013213210321032132103210321321',
    24:'1021321032103213 121321321032103213210321323210',
    25:'010213210321032103213232 23210321032132103210323210',
    40:'012321032103210321321032103213210321 0102321032',
    50:'13213210321032 1232',
    60:'23210321032103 0102103213210321',
    100:'021323 0102132321',
    120:'2103 102103210321032321'})
}

# (connected prototype in BFS labels, even words giving orbit representatives).
# Each representative is subsequently moved by every element of H_25.
EXTRA={
 75:([0,1,4,13,35,68,109,170], ['0123','10232132','121321032321']),
 150:([0,2,7,4], ['1021','1321','10210321','13213210','10232132103210','121321032321']),
 200:([0,2,7], ['','1023','010213','12103213','3213213210','123210323210',
               '10232132103210','121321032103'])
}

def rotation(R,w):
    assert len(w)%2==0
    return word(R,w)

def reps(H,adj):
    # Lift a spanning tree of the quotient graph.
    orbit=[min(g[v] for g in H) for v in range(len(adj))]
    assert len(set(orbit))*len(H)==len(adj)
    B=[0]; used={orbit[0]}
    for v in B:
        for u in sorted(adj[v]):
            if orbit[u] not in used:
                B.append(u)
                used.add(orbit[u])
    assert len(B)*len(H)==len(adj)
    return B

def verify(sym):
    N,degree,rows=DATA[sym]
    R,E=poly(sym)
    assert len(R[0])==N
    adj=[set() for _ in range(N)]
    for a,b in E:
        adj[a].add(b);adj[b].add(a)
    assert all(len(a)==degree for a in adj)
    done=set()
    identity=tuple(range(N))
    def check(n,B,maps):
        assert len(B)*n==N and len(set(B))==len(B) and len(maps)==n
        count=[0]*N
        for g in maps:
            block={g[x] for x in B}
            assert len(block)==len(B)
            todo=[min(block)]; reached=set(todo)
            for v in todo:
                for u in adj[v]&block:
                    if u not in reached:
                        reached.add(u);todo.append(u)
            assert reached==block
            for x in block: count[x]+=1
        assert count==[1]*N
        done.add(n)
    check(1,list(range(N)),[identity])
    # Even-word transitivity, also needed for the N singleton parts.
    moves=[mul(R[0],r) for r in R[1:]]
    trans={0:identity}
    Q=[0]
    for v in Q:
        for a in moves:
            if a[v] not in trans:
                trans[a[v]]=mul(a,trans[v]);Q.append(a[v])
    assert len(trans)==N
    check(N,[0],list(trans.values()))
    for size,line in rows.items():
        gens=[rotation(R,w) for w in line.split()]
        H=closure(gens,size)
        assert len(H)==size and all(all(i!=j for i,j in enumerate(g)) for g in H[1:])
        for n in range(2,size+1):
            if n!=size and (len(gens)!=1 or size%n):continue
            # For a cyclic group the closure is in power order, starting with identity.
            K=H[::size//n]
            check(n,reps(K,adj),K)
        if sym=='335' and size==25:
            for n,(B,words) in EXTRA.items():
                assert all(v in adj[u] for u,v in zip(B,B[1:]))
                maps=[mul(h,rotation(R,w)) for w in words for h in H]
                check(n,B,maps)
                if n==150:
                    # A four-vertex block splits into two adjacent pairs.
                    # sigma_2 sigma_3 maps 0,2 to 2,7 and 7 to 4.
                    z=rotation(R,'23')
                    assert list(map(z.__getitem__,B[:3]))==B[1:]
                    check(300,B[:2],maps+[mul(g,mul(z,z)) for g in maps])
    assert done=={n for n in range(1,N+1) if N%n==0}, (sym,done)
    print(sym,N,'facets:',sorted(done))
    return len(done)

if __name__=='__main__':
    print('Verified spectra, using orientation-preserving maps only.')
    print('Total (polytope,n) cases:',sum(verify(s) for s in DATA))
