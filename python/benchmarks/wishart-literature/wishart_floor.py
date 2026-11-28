"""Paired utility benchmark for alternative Wishart spectral floors (public synthetic data)."""
import itertools
import json
import math
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits


def old_floor(p, delta):
    m = p + 2
    t = math.sqrt(2 * (math.log(4) - math.log(delta)))
    return (math.sqrt(m) + math.sqrt(p) + t)**2 - max(0, math.sqrt(m) - math.sqrt(p) - t)**2


def gordon_floor(p, delta):
    m = p + 2
    t = math.sqrt(2 * (math.log(2) - math.log(delta)))
    a, b, c = math.sqrt(p) + t, math.sqrt(m), math.sqrt(m - 1)
    r = c / (b + 2 * a)
    return (a * math.hypot(1, r) + b - r * c)**2 / (1 - r*r)


def fourth_floor(p, delta):
    m = p + 2
    moment = 2*m*p*(p**3 + 6*p*p + 21*p + 20 + 2*m*(2*p*p + 5*p + 5))
    return (moment / delta)**0.25


def noise(rng, p):
    u, v = rng.normal(size=(2, p, p+2))
    w = u @ v.T
    return w + w.T


def rotation(rng, d):
    q, r = np.linalg.qr(rng.normal(size=(d,d)))
    return q * np.sign(np.diag(r))


def main():
    rng = np.random.default_rng(20261129)
    dims = [1, 2, 4, 8, 16, 32, 64]
    ps = sorted({d+i for d in dims for i in (0,1)})
    delta = .05
    floors = {}
    tails = []
    for p in ps:
        ns = np.empty((2, 4096))
        for j in range(ns.shape[1]):
            z = noise(rng, p)
            ns[0,j] = np.max(np.abs(np.linalg.eigvalsh(z)))
            z[-1,-1] = 0
            ns[1,j] = np.max(np.abs(np.linalg.eigvalsh(z)))
        for restored in (False, True):
            correction = 2 / np.sqrt(3) if restored else 1
            bounds = dict(old=old_floor(p,delta)*correction,
                          gordon=gordon_floor(p,delta)*correction,
                          fourth=min(gordon_floor(p,delta),fourth_floor(p,delta))*correction,
                          empirical=float(np.quantile(ns[int(restored)],.95)))
            floors[p,restored] = bounds
            tails.append(dict(p=p, restored=restored, **bounds))
    losses = []
    # Identical datasets and exact same noise per method; only the floor differs.
    for d,n,budget,spike,fixed,intercept,trial in itertools.product(
        dims,(256,2048),(.25,1.,4.),(False,True),(False,True),(False,True),range(32)):
        w = np.geomspace(1,.03,d) if spike else np.ones(d)
        x = (rng.normal(size=(n,d))*np.sqrt(w/w.sum())*.65+.25*np.eye(d)[0]) @ rotation(rng,d).T
        x /= np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True))
        beta = rng.normal(size=d); beta /= np.linalg.norm(beta)
        y = np.clip(x@beta+.2+rng.normal(scale=.1,size=n),-1,1)
        X = np.column_stack((x,np.ones(n))) if intercept else x
        Z = np.column_stack((x,np.full(n,.5),.75*y)) if intercept else np.column_stack((x,.75*y))
        p = X.shape[1]
        q = (2 if fixed else 1)*(1+.75**2+.25*intercept)/(2*budget)
        u,v = rng.normal(size=(2,p+1,p+2))
        w = u@v.T
        a = Z.T@Z+q*(w+w.T)
        g,c = a[:p,:p].copy(),a[:p,p]/.75
        if fixed and intercept: g[-1,-1] = n*.25
        l,u = np.linalg.eigh(g)
        cross = u.T@c
        oracle = np.linalg.lstsq(X,y,rcond=None)[0]
        loss = {}
        for method,floor in floors[p,fixed and intercept].items():
            theta = u@(cross/np.maximum(l,q*floor))
            if intercept: theta[-1] *= .5
            loss[method] = float(np.mean((X@(theta-oracle))**2))
        losses.append([d,n,budget,spike,fixed,intercept,trial,loss])
    from collections import defaultdict
    grouped = defaultdict(list)
    for *config,trial,loss in losses:
        grouped[tuple(config)].append(list(loss.values()))
    ratios = np.array([np.mean(v,axis=0)[1:]/np.mean(v,axis=0)[0] for v in grouped.values()])
    result = dict(seed=20261129,configurations=len(grouped),trials=32,evaluations=4*len(losses),
                  tails=tails, summary={m:dict(median=float(np.median(v)),wins=int(np.sum(v<1)),
                    p10=float(np.quantile(v,.1)),p90=float(np.quantile(v,.9))) for m,v in zip(('gordon','fourth','empirical'),ratios.T)},
                  by_dimension={d:{m:float(np.median(v)) for m,v in zip(('gordon','fourth','empirical'),ratios[[k[0]==d for k in grouped]].T)} for d in dims})
    Path('floor-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='tails'},indent=2))


if __name__ == '__main__':
    with threadpool_limits(limits=1): main()
