import numpy as np
from scipy.stats import norm
rng=np.random.default_rng(291135)
# Exact sensitivity witness for a bounded score and its unnormalized cluster square.
N=8; B=1.; maxrat=0.
for n in range(N):
    s=rng.uniform(-1,1,(10000,n)).sum(axis=1)
    x=rng.uniform(-1,1,10000)
    d=(s+x)**2-s*s
    maxrat=max(maxrat,np.max(np.sqrt(x*x+(d/(2*N-1))**2)/np.sqrt(2)))
    assert np.max(np.abs(d))<=2*n+1+1e-12
assert np.isclose(np.sqrt(1+((N**2-(N-1)**2)/(2*N-1))**2),np.sqrt(2))
print('score/meat random adjacencies',N*10000,'max ratio',maxrat)
# Fixed null: independent Gaussian groups, within-group covariance, candidate-centered odd clipping.
# Fixed public covariates, deterministic unequal occupancy; score cap 1 per person.
# Test uses private score and meat, no count disclosure.
for G in [32,256]:
    ns=np.resize(np.arange(4,9),G); group=np.repeat(np.arange(G),ns)
    for rho in [.1,1,10]:
        trials=10000; reject=0; oracle=0; bad=0; widths=[]
        sigU=1/np.sqrt(rho);sigV=(2*N-1)/np.sqrt(rho)
        for _ in range(0,trials,200):
            shared=rng.normal(size=(200,G))*1.5
            e=rng.normal(size=(200,len(group)))
            v=np.clip(shared[:,group]+e,-1,1)
            S=np.add.reduceat(v,np.r_[0,np.cumsum(ns)[:-1]],axis=1)
            U=S.sum(axis=1);V=np.sum(S*S,axis=1)
            un=U+rng.normal(0,sigU,200); vn=V+rng.normal(0,sigV,200)
            upper=np.maximum(0,vn+norm.ppf(.99)*sigV)
            t=np.sqrt(2*(upper+sigU**2)*np.log(2/.04))
            reject+=np.sum(np.abs(un)>t)
            oracle+=np.sum(np.abs(un)>np.sqrt(2*(V+sigU**2)*np.log(2/.04)))
            bad+=np.sum(np.abs(un)>np.sqrt(2*(np.sum(v*v,axis=1)+sigU**2)*np.log(2/.04)))
            widths.extend(t)
        print(G,rho,'private',reject/trials,'oracle meat',oracle/trials,'wrong iid meat',bad/trials,'median threshold',np.median(widths))
