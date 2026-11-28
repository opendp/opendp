"""Fixed public group count: ideal Gaussian moments and balanced ML proxy."""
import itertools
import json
import math
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits
from study import data, moments, noise, perturb, psd, fit


def energy_information(within, total, contrast):
    # Raw energy coordinates (within X, within y, between X, between y).
    T = np.array([[1, 0, 1, 0], [0, 1, 0, 1]])
    D = np.array([[1, -1, 0, 0], [0, 0, 1, -1]])
    return np.diag([within, within, 0, 0]) + total*T.T@T + contrast*D.T@D


def replacement_bound(K):
    E = np.array([(x == 1, y == 1, x == 2, y == 2)
                  for x, y in itertools.product(range(3), repeat=2)], dtype=float)
    norm = E[:, :2].sum(1)**2 + (1+E[:, 2:].sum(1))**2
    diff = E[:, None] - E[None, :]
    return np.max(norm[:, None]+norm[None, :]+np.einsum('abi,ij,abj->ab', diff, K, diff))


def information(d, K):
    L = np.diag([math.sqrt(d), 1, math.sqrt(d), 1])
    H = np.eye(5)
    H[:4, :4] += L@K@L
    return H


def fixed_fit(W, B, m, n, scale):
    # Centered PSD projection preserves public count and noisy first moments.
    B = B.copy()
    mean_outer = np.outer(B[:-1, -1], B[:-1, -1])/n
    B[:-1, :-1] = psd(B[:-1, :-1]-mean_outer)+mean_outer
    B[-1, -1] = n
    return fit(W, B, m, scale)


def validate(K):
    assert replacement_bound(K) <= 18
    rng = np.random.default_rng(99172)
    for m,d in itertools.product((2,4,16),(1,2,8)):
        for _ in range(100):
            X=rng.normal(size=(2,m,d)); y=rng.normal(size=(2,m))
            X *= rng.uniform(0,1,size=(2,1,1))*math.sqrt(m)/np.linalg.norm(X,axis=(1,2),keepdims=True)
            y *= rng.uniform(0,1,size=(2,1))*math.sqrt(m)/np.linalg.norm(y,axis=1,keepdims=True)
            W,B=moments(X[:1],y[:1]); W2,B2=moments(X[1:],y[1:])
            W-=W2; B-=B2
            z=np.array([np.trace(W[:d,:d]),W[d,d],np.trace(B[:d,:d]),B[d,d]])
            assert np.sum(W*W)+np.sum(B*B)+z@K@z <= 18+1e-12
    # Attainment for d>=2: both fully between, orthogonal feature directions,
    # opposite responses, zero augmented inner product.
    X=np.array([[[1.,0.],[1.,0.]],[[0.,1.],[0.,1.]]]); y=np.array([[1.,1.],[-1.,-1.]])
    W,B=moments(X[:1],y[:1]); W2,B2=moments(X[1:],y[1:])
    np.testing.assert_allclose(np.sum((W-W2)**2)+np.sum((B-B2)**2),18)


def run(reps=8):
    rng=np.random.default_rng(729143); rows=[]
    strategies={'generic':energy_information(0,0,0),
                'energies':energy_information(2,4,0),
                'contrasts':energy_information(2,4,.5)}
    for K in strategies.values(): validate(K)
    for g,m,d,rho,share,tau in itertools.product((64,256,1024),(4,16),(2,8,16),(.25,2.),(.2,.8),(.05,.2)):
        H={k:information(d,K) for k,K in strategies.items()}
        scale=3/math.sqrt(rho)
        losses={k:[] for k in H}
        for _ in range(reps):
            x,y=data(rng,g,m,d,share,tau); W,B=moments(x,y); truth=fixed_fit(W,B,m,g,0)
            z=noise(rng,d); z[1][-1,-1]=0
            G=(W+B[:-1,:-1])[:d,:d]/g; mean=B[:d,-1]/g
            for k,h in H.items():
                est=fixed_fit(*perturb(W,B,z,h,scale),m,g,scale)
                db=est[0]-truth[0]; ds=est[1]-truth[1]; dt=est[2]-truth[2]
                pred=db[:-1]@G@db[:-1]+2*db[-1]*(mean@db[:-1])+db[-1]**2
                losses[k].append([pred,np.sum(db[:-1]**2),db[-1]**2,ds**2,dt**2,(ds+dt)**2])
        rows.append(dict(groups=g,size=m,dimension=d,rho=rho,within_share=share,tau=tau,mse={k:np.mean(v,axis=0).tolist() for k,v in losses.items()}))
    return rows


def summarize(rows):
    out={}
    for k in ('energies','contrasts'):
        a=np.array([r['mse'][k] for r in rows]); b=np.array([r['mse']['generic'] for r in rows]); ratio=a/np.maximum(b,1e-20)
        out[k]={'median':np.median(ratio,axis=0).tolist(),'p90':np.quantile(ratio,.9,axis=0).tolist(),'wins':np.sum(ratio<1,axis=0).tolist()}
    return out


if __name__=='__main__':
    with threadpool_limits(limits=1):
        rows=run()
    out=dict(metrics=['prediction','slopes','intercept','within_variance','random_intercept_variance','total_variance'],configurations=len(rows),replicates=8,evaluations=len(rows)*8*3,overall=summarize(rows),by_groups={str(g):summarize([r for r in rows if r['groups']==g]) for g in (64,256,1024)},rows=rows)
    Path(__file__).with_name('replacement-results.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))
