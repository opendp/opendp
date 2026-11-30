"""Exact rational rank-one codecs for two scoped staging workloads."""
from fractions import Fraction as F
from math import isqrt, sqrt
from random import Random
import numpy as np

B=1<<16
Q=1<<20
P=1<<24
S=isqrt(2*P*P)
I64_MAX=(1<<63)-1


def ceil_sqrt(x):
    r=isqrt(x)
    return r+(r*r!=x)


def nearest(x):
    n,d=x.numerator,x.denominator
    return (-1 if n<0 else 1)*((2*abs(n)+d)//(2*d))


def row(rng,d,weighted):
    c=rng.randint(0,B) if weighted else B
    v=[rng.randint(-B,B) for _ in range(d)]
    r=max(B,ceil_sqrt(sum(x*x for x in v)))
    k=[(-1 if x<0 else 1)*(abs(x)*c//r) for x in v]
    return k,c,rng.randint(-B,B)


def state(rows,d,weighted):
    # Upper triangle, followed by sum and mass (PCA) or rectangular cross.
    out=[0]*(d*(d+1)//2+d+int(weighted))
    for k,c,y in rows:
        assert 0<=c<=B and sum(x*x for x in k)<=c*c
        assert weighted or c==B
        a=[k[i]*k[j] for i in range(d) for j in range(i,d)]
        a += [x*(c if weighted else y) for x in k]
        if weighted: a += [c*c]
        out=[x+y for x,y in zip(out,a)]
    return out


def encode(raw,d,weighted):
    L=d+int(weighted)
    a=F(isqrt(P*P*(1+2*L))-P,P*L)
    pairs=[(i,j) for i in range(d) for j in range(i,d)]
    trace=sum(raw[l] for l,(i,j) in enumerate(pairs) if i==j)
    deficit=trace-(raw[-1] if weighted else 0)
    v=[F(x)+a*deficit if i==j else F(S*x,P)
       for x,(i,j) in zip(raw,pairs)]
    v.extend(map(F,raw[len(pairs):]))
    if weighted: v[-1]-=a*deficit
    return [max(-I64_MAX-1,min(I64_MAX,nearest(x*F(Q,B*B)))) for x in v]


def dist2(a,b): return sum((x-y)**2 for x,y in zip(a,b))


def radius(d,weighted):
    m=d*(d+1)//2+d+int(weighted)
    return ceil_sqrt(3*Q*Q if weighted else 9*Q*Q//2)+ceil_sqrt(m)


def main():
    rng=Random(137); checks=0
    for d in (2,8,32):
        for weighted in (True,False):
            L=d+int(weighted); a=F(isqrt(P*P*(1+2*L))-P,P*L)
            assert 1<=1+a*L and (1+a*L)**2<=1+2*L
            assert S*S<=2*P*P
            R=radius(d,weighted); peak=0
            # Full ideal precision for trace/mass coordinate subspace.
            v=np.array([sqrt(d),-1.] if weighted else [sqrt(d)])
            H=np.eye(len(v))+2*np.outer(v,v)
            C=np.linalg.cholesky(H).T
            T=np.eye(len(v))+((sqrt(1+2*L)-1)/L)*np.outer(v,v)
            assert np.allclose(T.T@T,C.T@C,rtol=1e-12,atol=1e-12)
            infl=max((1+2*L)/float((1+a*L)**2),2*P*P/(S*S))
            for _ in range(100):
                rows=[row(rng,d,weighted) for _ in range(rng.randrange(6))]
                u,w=row(rng,d,weighted),row(rng,d,weighted)
                x=encode(state(rows+[u],d,weighted),d,weighted)
                y=encode(state(rows if weighted else rows+[w],d,weighted),d,weighted)
                peak=max(peak,dist2(x,y)); assert peak<=R*R
                # exact state and encode invariant to permutation
                assert x==encode(state(list(reversed(rows+[u])),d,weighted),d,weighted)
                checks+=1
            # Synthetic huge state: saturation is part of the query.
            raw=state([row(rng,d,weighted)],d,weighted)
            huge=[x*(1<<70) for x in raw]
            ru=state([row(rng,d,weighted)],d,weighted)
            rv=[0]*len(ru) if weighted else state([row(rng,d,weighted)],d,weighted)
            assert dist2(encode([a+b for a,b in zip(huge,ru)],d,weighted),encode([a+b for a,b in zip(huge,rv)],d,weighted))<=R*R
            ratio=R*R/(Q*Q*(3 if weighted else 4.5))
            print(d,'PCA' if weighted else 'regression','radius',R,'squared_bound_ratio',f'{ratio:.9f}','variance_inflation',f'{infl:.12f}','max_sample_ratio',f'{sqrt(peak)/R:.6f}')
    print('checks',checks,'all passed')


if __name__=='__main__': main()
