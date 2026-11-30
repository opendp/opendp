"""Ideal Gaussian, paired normalized intercept regression; no native DP."""
import itertools
import json
from math import sqrt, log

import numpy as np


def covariance(d, fixed, weighted, strategy):
    private = weighted or not fixed
    a = 1 - 1 / d
    if strategy == "current":
        g, s, b, t = .25, .5, (4/9 if fixed else .5), (4/9 if fixed else .5)
        k = g + s + b
        H = np.array([[.25+k, -k], [-k, g/d+k]]) if private else np.array([[g/d+k]])
        R = max(2*(g*(1-x*x)+s*(1-x)+b*(1-x*z)+t*(1-z))
                for z in (1,-1)
                for x in [np.clip(-(s+b*z)/(2*g),-1,1)]) if fixed else g+s+b+t+.25
        if fixed and private:
            R = max(R, g+s+b+t+.25)
    else:
        if fixed:
            g,s,b,t = .1,.125,.125,.075
            k = a*g+s+b
            c = 1-t-k
        else:
            g = 1/(8*a)
            s = 7/16*sqrt(d+1)/(sqrt(d+1)+1)
            c = 7/16/(sqrt(d+1)+1)
            b = 7/16*sqrt(d)/(sqrt(d)+1)
            t = 7/16/(sqrt(d)+1)
            k = a*g+s+b
        H = np.array([[c+k,-k],[-k,k]]) if private else np.array([[g/d+g+s+b]])
        R = 1.
    V = R*np.linalg.inv(H)
    M = np.diag([1,1/sqrt(d)])
    eig = np.linalg.eigvalsh(M@V@M)[-1] if private else V[0,0]/d
    sigma = sqrt(max(R/g,2*R/s,eig))
    return R/g,R/s,R/b,R/t,V,sigma


def floor(d, scale):
    return scale*min(sqrt(2*d)+sqrt(-2*log(.05)),sqrt((d+1)*log(d/.05)))


def fit(G,C,f,alpha):
    vals,vecs = np.linalg.eigh(G)
    vals = np.maximum(vals,max(f,np.finfo(float).tiny))
    G = (vecs*vals)@vecs.T
    G[:-1,:-1] += alpha*np.eye(G.shape[0]-1)
    return np.linalg.solve(G,C)


def run(seed=87329,reps=24):
    rng = np.random.default_rng(seed)
    records = []
    for d,n,rho,fixed,weighted,shift,slope,alpha in itertools.product(
            (2,8,20),(128,1024),(.25,2.),(False,True),(False,True),(0.,.5),(.25,2.),(0.,1.)):
        cv = [covariance(d,fixed,weighted,k) for k in ('current','robust')]
        sums = np.zeros((2,3))
        for _ in range(reps):
            X = rng.normal(size=(n,d))/sqrt(d)
            X[:,0] += shift
            X /= np.maximum(1,np.linalg.norm(X,axis=1,keepdims=True))
            theta = rng.normal(size=d)
            theta *= slope/np.linalg.norm(theta)
            y = np.clip(X@theta+shift+.15*rng.normal(size=n),-1,1)
            w = rng.uniform(0,1,n) if weighted else np.ones(n)
            Z = np.column_stack((X,np.ones(n)))
            G = Z.T@(w[:,None]*Z)
            C = Z.T@(w*y)
            G0 = G.copy()
            G0[:-1,:-1] += alpha*np.eye(d)
            oracle = np.linalg.solve(G0,C)
            D = rng.normal(size=(d,d))
            D = (D+D.T)/2
            D -= np.trace(D)/d*np.eye(d)
            S = rng.normal(size=d)
            B = rng.normal(size=d)
            Y = rng.normal()
            sc = rng.normal(size=2)
            for i,(vg,vs,vb,vt,V,sigma) in enumerate(cv):
                if weighted or not fixed:
                    dm,de = np.linalg.cholesky(V)@sc
                else:
                    dm,de = 0.,sqrt(V[0,0])*sc[1]
                NG = np.zeros_like(G)
                NG[:-1,:-1] = sqrt(vg)*D+de/d*np.eye(d)
                NG[:-1,-1] = NG[-1,:-1] = sqrt(vs)*S
                NG[-1,-1] = dm
                NC = np.r_[sqrt(vb)*B,sqrt(vt)*Y]
                est = fit(G+NG/sqrt(2*rho),C+NC/sqrt(2*rho),
                          floor(d+1,sigma/sqrt(2*rho)),alpha)
                err = est-oracle
                sums[i] += [np.mean((Z@err)**2),np.sum(err[:-1]**2),err[-1]**2]
        records.append(dict(d=d,n=n,rho=rho,fixed=fixed,weighted=weighted,shift=shift,
                            slope=slope,alpha=alpha,loss=(sums/reps).tolist()))
    return records


if __name__ == '__main__':
    rec = run()
    print('configurations',len(rec))
    for fixed in (False,True):
        for weighted in (False,True):
            loss = np.array([r['loss'] for r in rec if r['fixed']==fixed and r['weighted']==weighted])
            rat = loss[:,1]/loss[:,0]
            print(fixed,weighted,len(rat),'median',np.median(rat,axis=0),
                  'p90',np.quantile(rat,.9,axis=0),'wins',(rat<1).sum(axis=0))
    with open('robust_regression_results.json','w') as f:
        json.dump(rec,f)
