"""Scalar through-origin regression, independent clusters with dependent scores.
Research only: ideal Gaussian noise and fixed public cluster count.
"""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.special import logsumexp

ALPHA = .05
GRID = np.linspace(-.95, .95, 191)


def encode(a, c):
    return np.stack([2*a-1, 2*c], axis=-1)


def stats(w):
    # Upper triangle in Frobenius-isometric coordinates.
    q = np.stack([w[..., 0]**2, np.sqrt(2)*w[..., 0]*w[..., 1], w[..., 1]**2], axis=-1)
    return np.concatenate([w, q], axis=-1).mean(axis=-2)


def covariance(n, rho):
    # Joint release: (w, svec(ww^T)/sqrt(2), sqrt(3/2)*||w||^2).
    h = np.eye(3) + 3*np.outer([1., 0., 1.], [1., 0., 1.])
    cov = np.zeros((5, 5))
    cov[:2, :2] = 2*np.eye(2)/(rho*n*n)
    cov[2:, 2:] = 4*np.linalg.inv(h)/(rho*n*n)
    return cov


def score_coordinates(beta):
    b = np.atleast_1d(beta)
    # Score r = C - beta*A = (w1-beta*w0-beta)/2.
    s = np.stack([-b/2, np.full_like(b, .5), np.zeros_like(b), np.zeros_like(b), np.zeros_like(b)], axis=-1)
    q = np.stack([b*b/2, -b/2, b*b/4, -b/(2*np.sqrt(2)), np.full_like(b, .25)], axis=-1)
    return s, -b/2, q, b*b/4


def e_log(noisy, cov, beta, n):
    """Fixed-horizon self-normalized e-value, with exact Gaussian correction."""
    s, so, q, qo = score_coordinates(beta)
    b = np.atleast_1d(beta)
    signs = np.array([-1., 1.])
    R = (np.sqrt(1+b*b)[:, None] + b[:, None]*signs)/2
    vs = n*n*np.einsum('bi,ij,bj->b', s, cov, s)
    scales = 10.**np.arange(-5, 1)
    lam = np.minimum(.8/R[..., None], np.sqrt(2*np.log(1/ALPHA)/(n*scales+vs[:, None,None])))
    z = lam*R[..., None]
    k = (-np.log1p(-z)-z)/R[..., None]**2
    lam = lam*signs[None,:,None]
    a = n*(lam[...,None]*s[:,None,None,:]-k[...,None]*q[:,None,None,:])
    offset = n*(lam*so[:,None,None]-k*qo[:,None,None])
    loge = np.einsum('ri,bski->rbsk', noisy, a, optimize=True)+offset-.5*np.einsum('bski,ij,bskj->bsk', a,cov,a,optimize=True)
    return logsumexp(loge,axis=(-1,-2))-np.log(2*len(scales))


def fit(noisy):
    A = np.maximum((noisy[:,0]+1)/2, .01)
    beta = np.clip(noisy[:,1]/(2*A), -.95, .95)
    return A,beta


def simulate(rng, reps, n, L, strength, phi):
    # x is constant within a cluster; residual signs are stationary Markov.
    # E[x*y]=beta*E[x^2], but scores can be serially dependent.
    a = np.empty((reps,n)); c = np.empty_like(a)
    for start in range(0,reps,8):
        k=min(8,reps-start)
        x = strength*rng.uniform(.5,1.,(k,n))*rng.choice([-1.,1.],(k,n))
        sign = rng.choice([-1.,1.],(k,n))
        total = sign.copy()
        for _ in range(1,L):
            sign=sign*np.where(rng.random((k,n))<(1-phi)/2,-1.,1.)
            total+=sign
        a[start:start+k]=x*x
        c[start:start+k]=.5*x*x+.4*x*total/L
    return a,c


def wald(beta,A,q,n,noise_var,truth):
    # Plug-in asymptotic variance; floors/projection are heuristic.
    se=np.sqrt(np.maximum(q,0)/(n-1)+noise_var*(1+beta*beta))/A
    width=2*1.95996398454*se
    return dict(coverage=float(np.mean(abs(beta-truth)<=width/2)),width=float(np.median(width)),mse=float(np.mean((beta-truth)**2)))


def run(reps=128):
    rng=np.random.default_rng(319842); rows=[]; truth=.5
    for n,L,strength,phi in itertools.product((64,256,1024),(16,64),(.25,.6),(0.,.5,.9)):
        a,c=simulate(rng,reps,n,L,strength,phi)
        raw=stats(encode(a,c)); z=rng.normal(size=raw.shape); zq=rng.normal(size=reps)
        A0,b0=fit(raw)
        row0=wald(b0,A0,np.mean((c-b0[:,None]*a)**2,axis=1),n,0.,truth)
        for rho in (.25,2.):
            cov=covariance(n,rho)
            noisy=raw+z@np.linalg.cholesky(cov).T
            A,b=fit(noisy)
            s,so,q,qo=score_coordinates(b)
            Q=np.sum(noisy*q,axis=1)+qo
            v=cov[0,0]/4
            corrected=wald(b,A,Q,n,v,truth)
            naive=wald(b,A,Q,n,0.,truth)
            # Two-stage: half rho for bounded mean, half for scalar score square.
            split=raw.copy(); split[:,:2]+=z[:,:2]*np.sqrt(4/(rho*n*n))
            As,bs=fit(split)
            radius=(np.sqrt(1+bs*bs)+abs(bs))/2
            Qs=np.mean((c-bs[:,None]*a)**2,axis=1)+radius**2*zq/(n*np.sqrt(rho))
            two=wald(bs,As,Qs,n,1/(rho*n*n),truth)
            acc=e_log(noisy,cov,GRID,n)<=np.log(1/ALPHA)
            e_truth=e_log(noisy,cov,[truth],n)[:,0]<=np.log(1/ALPHA)
            widths=[np.ptp(GRID[x]) if x.any() else 0. for x in acc]
            e=dict(coverage=float(e_truth.mean()),width=float(np.median(widths)),whole=float(acc.all(axis=1).mean()),empty=float((~acc.any(axis=1)).mean()))
            rows.append(dict(n=n,L=L,strength=strength,phi=phi,rho=rho,nonprivate=row0,joint_naive=naive,joint_wald=corrected,split_wald=two,joint_e=e))
    return dict(reps=reps,rows=rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--reps',type=int,default=128)
    result=run(parser.parse_args().reps)
    Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2)+'\n')
    for n in (64,256,1024):
        rows=[r for r in result['rows'] if r['n']==n]
        print(n,[(k,round(np.mean([r[k]['coverage'] for r in rows]),4),round(np.median([r[k]['width'] for r in rows]),4),round(min(r[k]['coverage'] for r in rows),4)) for k in ('nonprivate','joint_naive','joint_wald','split_wald','joint_e')])
    print('MSE ratio',np.median([r['joint_wald']['mse']/r['split_wald']['mse'] for r in result['rows']]))
