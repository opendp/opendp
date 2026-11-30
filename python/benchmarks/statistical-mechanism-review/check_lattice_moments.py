"""Exact-arithmetic reference for weighted PCA sum, Gram and mass deficit."""
from math import isqrt, sqrt
from random import Random

B = 1 << 16  # row and weight denominator
Q = 1 << 20  # output grid denominator
F = 1 << 24  # rational approximation denominator
S = isqrt(2 * F * F)  # S/F <= sqrt(2)
D = 2
M = D + D * (D + 1) // 2 + 1


def ceil_sqrt(n):
    x = isqrt(n)
    return x + (x*x != n)


def nearest(n, d):
    # Exact nearest, ties away from zero. d is strictly positive.
    return (1 if n >= 0 else -1) * ((2*abs(n) + d) // (2*d))


def row(k, a):
    assert len(k) == D and sum(x*x for x in k) <= B*B
    assert 0 <= a <= B
    return [a*x*B for x in k] + [a*k[i]*k[j] for i in range(D) for j in range(i, D)] + [a*(B*B-sum(x*x for x in k))]


def state(rows):
    out = [0]*M
    for k, a in rows:
        out = [x+y for x,y in zip(out,row(k,a))]
    return out


def encode(raw):
    factors = [F]*D + [F if i == j else S for i in range(D) for j in range(i,D)] + [F]
    return [nearest(Q*x*f, B**3*F) for x,f in zip(raw,factors)]


def distance2(x,y):
    return sum((a-b)**2 for a,b in zip(x,y))


def main():
    rng = Random(20261129)
    def sample():
        while True:
            k = tuple(rng.randint(-B,B) for _ in range(D))
            if sum(x*x for x in k) <= B*B:
                return k,rng.randint(0,B)
    add = ceil_sqrt(2*Q*Q) + ceil_sqrt(M)
    replace = ceil_sqrt(9*Q*Q//2) + ceil_sqrt(M)
    maxima = [0,0]
    for _ in range(3000):
        rows = [sample() for _ in range(rng.randrange(12))]
        u,v = sample(),sample()
        base = state(rows)
        assert base == state(reversed(rows))
        left = encode([x+y for x,y in zip(base,row(*u))])
        right = encode([x+y for x,y in zip(base,row(*v))])
        maxima[0] = max(maxima[0],distance2(left,encode(base)))
        maxima[1] = max(maxima[1],distance2(left,right))
        assert maxima[0] <= add*add and maxima[1] <= replace*replace
        # Rational mass identity holds before the final encoding.
        diag = [D, D+2]
        assert sum(base[i] for i in diag) + base[-1] == sum(a for _,a in rows)*B*B
    # Large exact state, no allocating a huge dataset; near floating-point count discontinuity.
    old = [x * (2**53+1) for x in row((B,0),B)]
    new = [x+y for x,y in zip(old,row((B,0),B))]
    assert distance2(encode(old),encode(new)) <= add*add
    assert float(2**53+2)-float(2**53+1) == 2.
    print('dimension',M,'add map integer',add,'replace map integer',replace)
    print('relative squared bounds',add**2/(2*Q**2),replace**2/(4.5*Q**2))
    print('sample max ratios',sqrt(maxima[0])/add,sqrt(maxima[1])/replace)
    print('offdiagonal factor',S/F,'variance inflation',(2*F*F)/(S*S))
    print('3000 exact checks passed; large-state check passed (before i64 saturation)')


if __name__ == '__main__':
    main()
