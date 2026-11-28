"""Fixed-public-pilot experiment, ideal Gaussian addition/removal."""
import json
import numpy as np
from scipy.special import ndtr, ndtri


def strategies(L):
    tau = np.arange(1, L)/L
    C = tau[:, None] - (np.arange(L)[None, :] < np.arange(1, L)[:, None])
    H = []
    for width in [2**j for j in range(1, int(np.log2(L))+1)]:
        for i in range(0, L, width):
            h = np.zeros(L); h[i:i+width//2] = 1; h[i+width//2:i+width] = -1
            H.append(h)
    H = np.array(H)
    J = int(np.log2(L))
    R = (C @ H.T)/np.sum(H*H, axis=1)
    assert np.allclose(R@H, C)
    assert np.allclose(np.sum(H*H, axis=0), J)
    return H, R, {"direct": np.max(np.sum(C*C, axis=0))*np.eye(L-1),
                  "cells": C@C.T, "haar": J*R@R.T}


def run(reps=20):
    rng = np.random.default_rng(20261128)
    rows = []
    for L in (8, 32, 128):
        H, R, cov = strategies(L)
        tau = np.arange(1,L)/L; z = ndtri(tau)
        fac = {k: np.linalg.cholesky(v) for k,v in cov.items()}
        for n in (1000, 4000):
            for d in (4, 16):
                for hetero in (False, True):
                    h = .2
                    minscale = .7 if hetero else 1.
                    q = max(np.sum((z>=v-1e-12)&(z<=v+2*h/minscale+1e-12)) for v in z)
                    D = max(np.max(np.sum((H[:,j:]-H[:,:L-j])**2,axis=0)) for j in range(1,min(q,L-1)+1))
                    B = D*R@R.T
                    BF = np.linalg.cholesky(B)
                    out = {k: [] for k in (*cov,"haar_bands")}; oracle = []; piloterr=[]; breaderr=[]; jointbread=[]
                    for _ in range(reps):
                        x = rng.normal(size=(n,d-1)); x /= np.linalg.norm(x,axis=1)[:,None]
                        x = np.column_stack([np.ones(n),x])/np.sqrt(2)
                        scale = 1+.3*np.sqrt(2)*x[:,1] if hetero else np.ones(n)
                        true = np.zeros((L-1,d)); true[:,0] = np.sqrt(2)*z
                        if hetero: true[:,1] = .3*np.sqrt(2)*z
                        pilot = true.copy(); pilot[:,1] += .25
                        y = scale*rng.normal(size=n)
                        pred = x@pilot.T; r = y[:,None]-pred
                        S = (tau-(r<0)).T@x
                        G = np.stack([v.T@v for v in (x[np.abs(r[:,j])<=h] for j in range(L-1))])/(2*h)
                        Z = rng.normal(size=G.shape); Z = (Z+Z.transpose(0,2,1))/np.sqrt(2)
                        ix=np.arange(d); Z[:,ix,ix]/=np.sqrt(2)
                        noisy = G+np.sqrt(q)/(2*h)*Z
                        joint = G+np.einsum("kl,lij->kij",BF,Z)/(2*h)
                        floor=.03*n/(2*(d-1))
                        def inverse(matrix):
                            eig,V=np.linalg.eigh(matrix)
                            return (V/np.maximum(eig,floor)[:,None,:])@V.transpose(0,2,1)
                        inv, jinv = inverse(noisy), inverse(joint)
                        f=np.exp(-.5*(pred/scale[:,None])**2)/(np.sqrt(2*np.pi)*scale[:,None])
                        exact=np.stack([(x.T*w)@x for w in f.T])
                        breaderr.append(np.sum((noisy-exact)**2)/np.sum(exact**2))
                        jointbread.append(np.sum((joint-exact)**2)/np.sum(exact**2))
                        def metrics(b):
                            return [np.mean((b-true)**2), np.mean((ndtr((x@b.T)/scale[:,None])-tau)**2)]
                        piloterr.append(metrics(pilot))
                        oracle.append(metrics(pilot+np.linalg.solve(exact,S[:,:,None])[:,:,0]))
                        for k,F in fac.items():
                            sn=S+F@rng.normal(size=S.shape)
                            def fit(V):
                                step=np.einsum('kij,kj->ki',V,sn)
                                step*=np.minimum(1.,.8/np.maximum(np.linalg.norm(step,axis=1),1e-30))[:,None]
                                return metrics(pilot+step)
                            out[k].append(fit(inv))
                            if k=="haar": out["haar_bands"].append(fit(jinv))
                    rows.append(dict(L=L,n=n,d=d,hetero=hetero,q=int(q),
                        pilot=np.mean(piloterr,axis=0).tolist(),oracle=np.mean(oracle,axis=0).tolist(),
                        relative_bread_mse=float(np.mean(breaderr)),joint_bread_mse=float(np.mean(jointbread)),band_noise_ratio=float(np.mean(np.diag(B))/q),
                        metrics={k:np.mean(v,axis=0).tolist() for k,v in out.items()}))
    return {"noise": {L:{k:float(np.mean(np.diag(v))) for k,v in strategies(L)[2].items()} for L in (8,32,128,512)},"rows":rows}


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
