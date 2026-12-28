"""Finite, exact regression tests accompanying the proof. Python 3.10+, no dependencies.
Run with python verify_fixed_tessellation_spectrum.py, without -O.
No part of the universal exclusion proof depends on the tested bounds.
"""
from itertools import groupby, product
from fractions import Fraction as Q

if not __debug__:
    raise RuntimeError("Run without -O")


def check_ribbon(k, m, r):
    """Recover all complementary paths only from cyclic orders, not the claimed list."""
    d = k - m
    assert 1 <= m < k and (r == 1 or 2*m > k)
    # At an i-th vertex, spine directions 0,d lead to i+1,i-1 respectively.
    arms = [{j: None for j in range(1, m+1)}]
    arms += [{j: None for j in range(d+1, m+1)} for _ in range(r-1)]
    arms += [{j % k: None for j in range(d+1, k+1)}]
    for i in range(r):
        arms[i][0] = (i+1, d)
        arms[i+1][d] = (i, 0)
    tails = {(i, j) for i, row in enumerate(arms) for j in row if row[j] is None}
    assert len(tails) == k + r*(2*m-k)
    visited, end = set(), set()
    for start in tails:
        i, j = start
        turns = []
        while True:
            assert (i, j) not in visited
            visited.add((i, j))
            step = next(s for s in range(1, k) if (j-s) % k in arms[i])
            turns.append(step)
            j = (j-step) % k
            nxt = arms[i][j]
            if nxt is None:
                end.add((i, j))
                break
            i, j = nxt
        # Stronger version: the incoming ray begins the template precisely
        # at its own node. Compare with the three alternatives of section 7.
        u, v = start
        first = (v-1) % k
        if u == 0 and first == 0:
            assert (i,j) == (r,0) and turns == [1] + [d]*r
        elif u > 0 and first == d:
            assert (i,j) == (u-1,m) and turns == [1,d]
        else:
            assert (i,j) == (u,first) and turns == [1]
    assert end == tails
    assert len(visited) == sum(map(len, arms))
    return len(tails)


def inverse(w):
    return w[::-1].swapcase()


def freely_reduce(w):
    s = []
    for x in w:
        if s and s[-1] == x.swapcase():
            s.pop()
        else:
            s.append(x)
    return ''.join(s)


def normal_form(w, a, b):
    """Free product C_a * C_b. The two generators here are called x and s."""
    stack = []
    for c in w:
        letter = c.lower()
        mod = {'x':a, 's':b}[letter]
        coeff = 1 if c.islower() else -1
        if stack and stack[-1][0] == letter:
            coeff += stack.pop()[1]
        if coeff % mod:
            stack.append((letter, coeff % mod))
    return tuple(stack)


def check_mixed():
    # v=<x>, w=x<s>. Number of crossed edges between vertices of type
    # <x> is twice the number of s syllables, and conversely for <s>.
    def nf(z): return normal_form(z,3,2)
    def coset(z, gen):
        t = nf(z)
        return t[:-1] if t and t[-1][0]==gen else t
    def distance(z, gen):
        return 2*sum(letter != gen for letter,e in nf(z))
    y = 'sxsxsX'
    g = 'x'+y
    assert distance(y, 'x') == distance(g,'x') == 6
    assert coset(inverse(y),'x') == coset(inverse(g),'x')
    assert coset(g,'x') != coset(inverse(y),'x')
    assert coset(g,'x')[:1] == coset(inverse(y),'x')[:1] == (('x',1),)
    assert distance('X'+g+'x','s') == 4
    conjugator = 'xsx'
    assert nf(inverse(conjugator)+g+conjugator) == nf('sxx')
    # The latter is cyclically reduced, so g is still hyperbolic.
    print("Mixed branch counterexample: 6 -> 4, cyclic reduction s x^2.")


def check_shortening():
    count = 0
    for a in range(3,18,2):
        for b in range(3,12,2):
            for r in range(a-1,2*a+2):
                u = 'x'*r+'s'
                if r == a-1:
                    old = (u,'x'+u)
                    new = ('Xs','s')
                else:
                    old = ('x',u)
                    new = ('x','x'*(r-a)+'s')
                assert all(normal_form(p,a,b)==normal_form(q,a,b) for p,q in zip(old,new))
                count += 1
    return count


def check_words():
    """Test both children at each multiplication, prefix and negative power cases."""
    count = 0
    for a in range(3, 16, 2):
        for r in range(1, a):
            z = 'x'*r + 'y'
            pairs = [('x', z)]
            if r+1 < a:
                level = [(z, 'x'+z)]
                for _ in range(5):
                    pairs += level
                    level = [(w, u+v) for u,v in level for w in (u,v)]
            for h, t in pairs:
                if t.endswith(h) and not t.startswith(h):
                    t = h + t[:-len(h)]
                assert t.startswith(h)
                D = t[len(h):]
                assert D and abs(h.count('x')*t.count('y') - h.count('y')*t.count('x')) == 1
                for power in range(-3, 4):
                    w = freely_reduce((t*power if power >= 0 else inverse(t)*(-power)) + h)
                    if power < 0:
                        assert w == inverse(t)*(-power-1) + inverse(D)
                    assert w
                    for letter, run in groupby(w):
                        length = len(list(run))
                        assert 1 <= length < (a if letter.lower() == 'x' else 2)
                    count += 1
    return count


def multiply(p, q):
    a,b,c,d = p
    e,f,g,h = q
    return (a*e-b*f-c*g-d*h, a*f+b*e+c*h-d*g,
            a*g-b*h+c*e+d*f, a*h+b*g-c*f+d*e)


def J_squared(p, q):
    return sum((x-y)**2 for x,y in zip(multiply(p,q),multiply(q,p)))/4


def check_quaternions():
    p = tuple(map(Q,(0,1,0,0)))
    q = (Q(3,5),Q(0),Q(4,5),Q(0))
    target = Q(16,25)
    level = [(p,q)]
    total = 0
    for _ in range(7):
        new = []
        for u,v in level:
            assert J_squared(u,v) == target
            new.extend([(v,u), ((u[0],)+tuple(-i for i in u[1:]),v),
                        (multiply(u,v),v),(multiply(v,u),v)])
            total += 1
        level = new
    return total


def check_euclidean():
    count = 0
    for a,b in product(range(-40,41),repeat=2):
        x,y = 2*a+b, b
        # Hexagonal cells. Count preimages inside A.
        assert sum(i>=1 and j>=1 for i,j in
                   [(x,y),(1-x,y-1),(-x,2-y),(x+1,1-y)]) == 1
        c,d = a,b
        members = 0
        for _ in range(3):
            members += int(d>=1 and c+d>=1)
            c,d = 1-c-d,c
        assert (c,d) == (a,b) and members == 1
        # Triangular cells, all scalar coordinates multiplied by three.
        for j in (1,2):
            X,Y = 3*x+3*j, 3*y+j
            assert sum(2*i>3 and t>0 for i,t in
                       [(X,Y),(3-X,Y-3),(3-X,3-Y),(X,-Y)]) == 1
            assert (2*X>3 and Y>0) == (b>=0 and 2*a+b>=1-j)
        count += 1
    return count


if __name__ == "__main__":
    check_mixed()
    print("Initial run shortenings checked:",check_shortening())
    cases = sum(check_ribbon(k,m,r)
                for k in range(3,41) for m in range(1,k)
                for r in range(1,17) if r == 1 or 2*m>k)
    print("Complementary paths checked:",cases)
    print("Power segments checked:",check_words())
    print("Rational quaternion pairs checked:",check_quaternions())
    print("Euclidean index pairs checked:",check_euclidean())
    print("All finite checks passed.")
