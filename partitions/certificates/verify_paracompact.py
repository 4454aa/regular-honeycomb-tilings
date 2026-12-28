"""Exact checks for the supplement. Python 3.10+, standard library only.
Run without -O. Words are zero-based strings, entered in product order.
This script does not prove the infinite-family theorem by sampling.
"""
from itertools import product
from collections import deque
import argparse
import json
if not __debug__:
    raise RuntimeError("Run without -O")

# (a,b) represents a+b phi, phi^2=phi+1. All arithmetic is integral.
Z=(0,0)
I=(1,0)
def add(x,y):
    return x[0]+y[0],x[1]+y[1]
def sub(x,y):
    return x[0]-y[0],x[1]-y[1]
def mul(x,y):
    a,b=x
    c,d=y
    return a*c+b*d,a*d+b*c+b*d
def sign(x):
    a,b=x
    t=2*a+b
    if b==0:
        return (t>0)-(t<0)
    if b<0:
        return -sign((-a,-b))
    return 1 if t>=0 or 5*b*b>t*t else -1

# 4 cos^2(pi/p)
cs={'3':I,'4':(2,0),'5':(1,1),'6':(3,0)}
def dets(word):
    ds=[I,(2,0)]
    for letter in word:
        ds.append(sub(add(ds[-1],ds[-1]),mul(cs[letter],ds[-2])))
    return ds

def classify():
    # In dimensions >=3 each adjacent pair gives a proper 3-node minor.
    # The minor bound implies all labels are at most 6.
    rows={}
    for d in (3,4,5):
        for labels in product("3456", repeat=d):
            word=''.join(labels)
            if sign(dets(word)[-1])>=0:
                continue
            if any(sign(dets(word[i:j])[-1])<0
                   for i in range(d) for j in range(i+1,d+1)
                   if i or j<d):
                continue
            # Delete node 0 (ordinary/ideal vertex), or d (cell centre).
            cusp=[i for i in range(d+1)
                  if dets(word[:max(i-1,0)])[-1]==Z or dets(word[i+1:])[-1]==Z]
            assert set(cusp)<={0,d}
            cat={(): "compact",(0,):"vertex",(d,):"centre",(0,d):"both"}[tuple(cusp)]
            rows.setdefault((d,cat),[]).append(word)
    expected={
      (3,'vertex'):'336 344 436 536', (3,'centre'):'443 633 634 635',
      (3,'both'):'363 444 636', (4,'vertex'):'3434', (4,'centre'):'4343',
      (5,'vertex'):'33343', (5,'centre'):'34333', (5,'both'):'33433 34334 43343'}
    assert {k:' '.join(v) for k,v in rows.items() if k[1]!='compact'}==expected
    return rows


class Mirrors:
    def __init__(self,word):
        d=self.d=len(word)
        self.symbol=word
        self.alphabet=''.join(str(i) for i in range(d+1))
        self.c=[I]+[cs[p] for p in word]
        self.diag=[I]
        for p in self.c[1:]:
            self.diag.append(mul(self.diag[-1],p))
        # Cell-centre vector on the common ray normal to mirrors 0,...,d-1.
        p=dets(word)
        suffix=I
        v=[Z]*(d+1)
        for j in range(d,-1,-1):
            v[j]=mul(p[j],suffix)
            suffix=mul(suffix,self.c[j])
        self.v=tuple(v)
        assert all(self.act(i,self.v)==self.v for i in self.alphabet[:-1])
        assert sign(self.dot(self.v,self.v))<=0
        self.T=self.translation()
        assert self.act(self.T,self.v)!=self.v

    def act(self,word,v):
        v=list(v)
        for ch in reversed(word):
            i=int(ch)
            assert 0<=i<=self.d
            z=sub(v[i-1] if i else Z,v[i])
            if i<self.d:
                z=add(z,mul(self.c[i+1],v[i+1]))
            v[i]=z
        return tuple(v)

    def dot(self,a,b):
        s=Z
        for j,v in enumerate(self.diag):
            t=add(mul(a[j],b[j]),mul(a[j],b[j]))
            if j:
                t=sub(t,add(mul(a[j-1],b[j]),mul(a[j],b[j-1])))
            s=add(s,mul(v,t))
        return s

    def translation(self):
        # Conjugate a mirror opposite a cusp by the cusp subgroup.
        idx=0 if dets(self.symbol[1:])[-1]==Z else self.d
        assert idx==0 or dets(self.symbol[:-1])[-1]==Z
        e=tuple(I if i==idx else Z for i in range(self.d+1))
        q=deque([('',e)])
        seen={e}
        norm=self.dot(e,e)
        while q:
            w,b=q.popleft()
            assert self.dot(b,b)==norm
            t=self.dot(e,b)
            if sign(sub(mul(t,t),mul(norm,norm)))>0:
                return str(idx)+w+str(idx)+w[::-1]
            for i in self.alphabet:
                if int(i)==idx:
                    continue
                z=self.act(i,b)
                if z not in seen:
                    q.append((i+w,z))
                    seen.add(z)
        raise AssertionError("Unbounded cusp orbit expected")

    def shift(self,a,b):
        """Unique integer j with T^j a=b, or None. No truncation."""
        if a==b:
            return 0
        target=self.dot(a,b)
        plus=minus=a
        value=self.dot(a,a)
        j=0
        while sign(sub(value,target))>0:
            j+=1
            plus=self.act(self.T,plus)
            minus=self.act(self.T[::-1],minus)
            v=self.dot(a,plus)
            assert sign(sub(v,value))<0
            value=v
            if plus==b:
                return j
            if minus==b:
                return -j
        return None

    def verify(self,n,start,walk):
        """At chamber w, the next chamber is w*i, appended to the right."""
        assert n>=1
        path=[self.act(start,self.v)]
        w=start
        for i in walk:
            assert i in self.alphabet
            w+=i
            if int(i)==self.d:
                path.append(self.act(w,self.v))
        assert self.shift(path[0],path[-1])==n
        for j,b in enumerate(path):
            for a in path[:j]:
                k=self.shift(a,b)
                assert k is None or k % n==0, (j,k)
        return len(path)-1

    def search(self,n):
        """Dovetailed exhaustive search. Only for theoretical reproducibility.
        It may take prohibitively long. A supplied finite witness is far faster."""
        assert n>=1
        size=0
        while True:
            size+=1
            for w in product(self.alphabet, repeat=size):
                full=''.join(w)
                for length in range(size):
                    a=self.act(full[:length],self.v)
                    if self.act(self.T*n,a)!=self.act(full,self.v):
                        continue
                    try:
                        self.verify(n,full[:length],full[length:])
                    except AssertionError:
                        continue
                    return full[:length],full[length:]


# Witnesses in the three noncompact classes of H^3; no search is used to check them.
examples=[
 ('344',3,'01231210121321103210232103',
  '3102102130121030102123121021230213010210321021230102103021231212323121023010210213123010213'),
 ('633',3,'321012010123210102101210210101210132',
  '321030210101210102103010101210101210101310121010210131010121010210102101031010210101210102101030101021010121010213101210123121010123'),
 ('363',3,'0123121012132110212102321213',
  '312102102103010212103010212102121310210212321213121210301210210301212103012102102102121030121213121210302121021301021210301210210302121023'),
]


def selftest():
    rows=classify()
    for (d,cat),syms in sorted(rows.items()):
        if cat=='compact':
            continue
        print(d,cat,syms)
        for sym in syms:
            m=Mirrors(sym)
            for v in (m.v,m.act(m.alphabet,m.v)):
                for j in (-4,-1,0,1,4):
                    w=m.T if j>=0 else m.T[::-1]
                    assert m.shift(v,m.act(w*abs(j),v))==j
            assert m.verify(1,'',m.T)>0
            print('  ',sym,'T =',m.T)
    for sym,n,start,walk in examples:
        steps=Mirrors(sym).verify(n,start,walk)
        print("Verified",sym,"n =",n,"facet steps =",steps)
    print("Exact checks passed.")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument('--verify',nargs=4,metavar=('SYMBOL','N','START','WALK'))
    parser.add_argument('--exhaustive',nargs=2,metavar=('SYMBOL','N'))
    args=parser.parse_args()
    if args.verify or args.exhaustive:
        sym,n,*words=args.verify or args.exhaustive
        assert sym in sum([v for (d,c),v in classify().items() if c!='compact'],[])
        n=int(n)
        m=Mirrors(sym)
        if not words:
            words=m.search(n)
        steps=m.verify(n,*words)
        print(json.dumps(dict(symbol=sym,n=n,T=m.T,start=words[0],walk=words[1],steps=steps)))
    else:
        selftest()
