"""Ideal-arithmetic diagnostics, no private data or DP implementation."""
import math

def knots(N):
    a = [0, 1]
    while a[-1] < N:
        a.append(min(N, 2*a[-1]))
    return a

def ramp(n, a):
    return [min(max(n-l, 0), r-l) for l,r in zip(a,a[1:])]

def study(N, k):
    a = knots(N)
    f = lambda n: math.log1p(n/k)
    g = lambda n: n/(n+k)
    intervals = list(zip(a,a[1:]))
    d = [(f(r)-f(l))/(r-l) for l,r in intervals]
    dg = [(g(r)-g(l))/(r-l) for l,r in intervals]
    err = score = 0.
    old = ramp(0,a)
    for n in range(1,N+1):
        c = ramp(n,a)
        delta = [x-y for x,y in zip(c,old)]
        assert sum(x*x for x in delta)==1 and sum(c)==n and c[0]==1
        old = c
        err = max(err, 1-sum(x*y for x,y in zip(c,d))/f(n))
        score = max(score, 1-sum(x*y for x,y in zip(c,dg))/g(n))
    bound = ((math.sqrt(2)-1)/(math.sqrt(2)+1))**2
    assert err <= bound+1e-12 and score <= bound+1e-12
    hist = (2 if N>1 else 1)*sum(f(n)**2 for n in range(1,N+1))
    exact_ramp = sum((f(n)-f(n-1))**2 for n in range(1,N+1))
    v = sum(x*x for x in d)
    m = len(d)
    count_refined = 2*(v-sum(d)**2/(m+1))
    print(N,k,m,hist,exact_ramp,v,count_refined,v/f(1)**2,err,score)

if __name__ == "__main__":
    print("N k m hist exact_ramp dyadic count_refined direct_gap det_err score_err")
    for N in (32,1000,10000):
        for k in (.01,1,10,100,1000):
            study(N,k)
