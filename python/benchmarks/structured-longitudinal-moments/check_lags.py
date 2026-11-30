"""Check occupancy majorization and pooled lag sensitivity (ideal arithmetic)."""
import itertools
import numpy as np

checks=0
for T in range(1,12):
    for s in range(1,T+1):
        for ix in itertools.combinations(range(T),s):
            n=np.bincount([b-a for a,b in itertools.combinations(ix,2)],minlength=T)[1:]
            assert np.all(np.cumsum(np.sort(n)[::-1])<=np.cumsum(np.maximum(s-np.arange(1,T),0)))
            checks+=1
print("support checks",checks)

rng=np.random.default_rng(87)
for _ in range(500):
    T=int(rng.integers(1,25)); S=int(rng.integers(1,T+1))
    L0=int(rng.integers(1,6)); L1=int(rng.integers(0,L0*S+1))
    p=int(rng.integers(0,T))
    w=np.r_[rng.uniform(.1,3),np.sort(rng.uniform(.1,3,p))[::-1]]
    s=np.zeros(L0,dtype=int)
    for __ in range(L1):
        j=rng.choice(np.flatnonzero(s<S)); s[j]+=1
    C=np.zeros((p+1,3,3)); e=0
    for a in s:
        z=np.zeros((T,3)); ix=rng.choice(T,a,replace=False)
        x=rng.normal(size=(a,3)); x/=np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True))
        z[ix]=x
        for h in range(p+1):
            C[h]+=z[h:].T@z[:T-h]
        e+=np.sum(z*z)
    q,r=divmod(L1,S); h=np.arange(p+1)
    v=q*np.maximum(S-h,0)+np.maximum(r-h,0)
    D=w@(v*v); Q=w@np.sum(C*C,axis=(1,2))
    assert Q+w[0]*(L1-e)**2<=D+1e-9
print("packed weighted + energy deficit checks",500)
