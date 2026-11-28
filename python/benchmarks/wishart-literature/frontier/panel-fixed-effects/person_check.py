"""Ideal Gaussian research checks; no production privacy certification."""
import itertools
import numpy as np


def center(r):
    return np.eye(r) - np.ones((r, r)) / r


def moments(groups, t):
    d = groups[0][1].shape[1]
    G = np.zeros((d+t, d+t))
    for idx, z in groups:
        X = np.column_stack([z, np.eye(t)[idx]])
        X = X - X.mean(axis=0)
        G += X.T @ X
    return G


def profile(G, d):
    return G[:d,:d] - G[:d,d:] @ np.linalg.pinv(G[d:,d:]) @ G[d:,:d]


def scalar_bound(t, r):
    if r <= 1:
        return 0.
    # All surplus gaps at one location, including before/after subset.
    best = 0.
    for gap in range(r+1):
        j = np.arange(r) + (np.arange(r) >= gap)*(t-r)
        for k in range(r+1):
            q = 2*j + np.where(np.arange(r)<k, -1, 1)
            best = max(best, np.sum((q-q.mean())**2))
    return best


def chain(t, k):
    return [(np.array([j,j+1]), np.array([[-1.],[1.]]))
            for j in range(t-1) for _ in range(k)]


def main():
    rng=np.random.default_rng(7021)
    for t in range(2,10):
        for r in range(1,t+1):
            # Exhaustive subsets verify the vertex reduction.
            brute=0.
            for idx in itertools.combinations(range(t),r):
                for k in range(r+1):
                    q=2*np.array(idx)+np.where(np.arange(r)<k,-1,1)
                    brute=max(brute,np.sum((q-q.mean())**2))
            assert np.isclose(brute,scalar_bound(t,r))
    print('44 scalar subset cases passed')
    maxratio=0.
    for _ in range(500):
        t=int(rng.integers(2,9)); d=int(rng.integers(1,5)); r=int(rng.integers(1,t+1))
        groups=[]
        for _ in range(int(rng.integers(1,15))):
            idx=rng.choice(t,int(rng.integers(1,t+1)),replace=False)
            z=rng.normal(size=(len(idx),d)); z/=np.maximum(1,np.linalg.norm(z,axis=1,keepdims=True))
            groups.append((idx,z))
        G=moments(groups,t)
        idx=rng.choice(t,r,replace=False)
        z=rng.normal(size=(r,d)); z/=np.maximum(1,np.linalg.norm(z,axis=1,keepdims=True))
        D=profile(G+moments([(idx,z)],t),d)-profile(G,d)
        ev=np.linalg.eigvalsh(D)
        assert ev[0]>=-1e-8
        assert ev[-1]<=scalar_bound(t,r)+1e-8
        assert np.linalg.norm(D)<=2*(r-1)*t*t+1e-8
        if r>1: maxratio=max(maxratio,ev[-1]/scalar_bound(t,r))
    print('500 random blocks passed; max spectral ratio',maxratio)
    for t in [2,4,8,16]:
        # Sufficient statistics of k copies of the chain, avoiding giant arrays.
        G=moments(chain(t,1),t)*10000
        old=profile(G,1)
        for r in [2,t]:
            best=0.
            for gap in range(r+1):
                idx=np.arange(r)+(np.arange(r)>=gap)*(t-r)
                for k in range(r+1):
                    z=-np.where(np.arange(r)<k,-1.,1.)[:,None]
                    D=profile(G+moments([(idx,z)],t),1)-old
                    best=max(best,D.item())
            assert best/scalar_bound(t,r)>.99
            print('chain',t,r,round(best,5),round(scalar_bound(t,r),5))
    for t in [2,4,8,16]:
        m=17; idx=np.arange(t); signs=np.where(idx<t//2,-1.,1.)[:,None]
        G=m*moments([(idx,-signs)],t)
        for r in [2,t]:
            sidx=np.r_[np.arange(r//2),np.arange(t-r//2,t)]
            D=profile(G+moments([(sidx,signs[sidx])],t),1)-profile(G,1)
            assert np.allclose(D,4*r*m/(m+1))
    print('8 balanced witnesses passed')


if __name__=='__main__':
    main()
