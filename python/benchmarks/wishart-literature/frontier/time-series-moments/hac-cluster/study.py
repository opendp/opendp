"""Idealized trajectory-private long-run score covariance experiment."""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np


def bartlett(scores, b):
    """Unnormalized Bartlett HAC, using zero-padded window sums."""
    if not 1 <= b <= scores.shape[-2]:
        raise ValueError('require 1 <= bandwidth <= length')
    pads = [(0, 0)] * scores.ndim
    pads[-2] = (b-1, b-1)
    x = np.pad(scores, pads)
    prefix = np.concatenate([np.zeros_like(x[..., :1, :]), x.cumsum(axis=-2)], axis=-2)
    w = prefix[..., b:, :] - prefix[..., :-b, :]
    return np.einsum('...ti,...tj->...ij', w, w) / b


def contributions(scores, b):
    L = scores.shape[-2]
    return bartlett(scores, b)/(L*b)


def trace_bound(L, b):
    return 1-(b*b-1)/(3*L*b)


def basis(d):
    out = [np.eye(d)/np.sqrt(d)]
    for k in range(1,d):
        v = np.zeros(d); v[:k] = 1/np.sqrt(k*(k+1)); v[k] = -k/np.sqrt(k*(k+1))
        out.append(np.diag(v))
    for i,j in itertools.combinations(range(d),2):
        E = np.zeros((d,d)); E[i,j] = E[j,i] = 1/np.sqrt(2)
        out.append(E)
    return np.array(out)


def noise(d, rho, enhanced, standard):
    E = basis(d)
    w = np.ones(len(E))
    if enhanced:
        w[0] += d
    # Squared replacement sensitivity 2 for both releases.
    return np.einsum('...k,kij->...ij', standard/np.sqrt(rho*w), E)


def joint_cluster_noise(d, rho, zm, z):
    """Query (u, svec(uu^T)/sqrt(2), sqrt(3/2)*||u||^2)."""
    w = np.ones(len(basis(d)))
    w[0] += 3*d
    mean = np.sqrt(2/rho)*zm
    cov = np.einsum('...k,kij->...ij', 2*z/np.sqrt(rho*w), basis(d))
    return mean,cov


def markov_scores(rng, n, L, d, phi):
    # Independent stationary two-state Markov coordinates, each scaled by 1/sqrt(d).
    init = rng.choice([-1.,1.], size=(n,1,d))
    flip = np.where(rng.random((n,L-1,d)) < (1-phi)/2, -1.,1.)
    return np.concatenate([init, init*np.cumprod(flip,axis=1)],axis=1)/np.sqrt(d)


def exact_variance(L,d,phi):
    h = np.arange(1,L)
    return (L+2*np.sum((L-h)*phi**h))/(L*L*d)


def cluster_contribution(scores):
    u = scores.mean(axis=-2)
    return np.einsum('...i,...j->...ij',u,u)


def psd(A):
    val,V = np.linalg.eigh(A)
    return (V*np.maximum(val,0)[...,None,:])@np.swapaxes(V,-1,-2)


def run(reps=64):
    rng=np.random.default_rng(281996); rows=[]
    for n,L,d,phi in itertools.product((64,256,1024),(32,128),(2,4),(0.,.5,.9)):
        bands=(1,4,16)
        labels=[f'b{b}' for b in bands]+['cluster']
        mean_cov=exact_variance(L,d,phi)*np.eye(d)
        raw=np.empty((reps,len(labels),d,d)); means=np.empty((reps,d))
        for i in range(reps):
            x=markov_scores(rng,n,L,d,phi)
            means[i]=x.mean(axis=(0,1))
            for j,b in enumerate(bands):
                raw[i,j]=contributions(x,b).mean(axis=0)
            raw[i,-1]=cluster_contribution(x).mean(axis=0)
        z=rng.normal(size=(reps,len(basis(d))))
        zm=rng.normal(size=(reps,d))
        for rho in (.25,2.):
            # Split total rho equally between mean and covariance. Mean sensitivity 2/n.
            r=rho/2
            mean_noise_var=2/(r*n*n)
            noisy_mean=means+np.sqrt(mean_noise_var)*zm
            row=dict(n=n,L=L,d=d,phi=phi,rho=rho,methods={})
            for j,label in enumerate(labels):
                factor=bands[j]/L if j<len(bands) else 1.
                oracle=factor*raw[:,j]
                for enhanced in (False,True):
                    bound=trace_bound(L,bands[j]) if j<len(bands) else 1.
                    noisy=oracle+factor*bound*noise(d,r,enhanced,z)/n
                    estimate=psd(noisy)
                    # Variance of released mean, including independent privacy noise.
                    se=np.sqrt(estimate[:,0,0]/n+mean_noise_var)
                    row['methods'][label+('_trace' if enhanced else '_plain')]=dict(
                        oracle_mse=float(np.mean((oracle-mean_cov)**2)),
                        covariance_mse=float(np.mean((noisy-mean_cov)**2)),
                        trace_mse=float(np.mean((np.trace(noisy,axis1=-2,axis2=-1)-np.trace(mean_cov))**2)),
                        psd_mse=float(np.mean((estimate-mean_cov)**2)),
                        coverage=float(np.mean(abs(noisy_mean[:,0])<=1.95996398454*se)),
                        width=float(np.mean(2*1.95996398454*se)))
            jmean,jcov=joint_cluster_noise(d,rho,zm,z)
            noisy=raw[:,-1]+jcov/n
            estimate=psd(noisy)
            se=np.sqrt(estimate[:,0,0]/n+2/(rho*n*n))
            row['methods']['cluster_joint']=dict(
                oracle_mse=float(np.mean((raw[:,-1]-mean_cov)**2)),
                covariance_mse=float(np.mean((noisy-mean_cov)**2)),
                trace_mse=float(np.mean((np.trace(noisy,axis1=-2,axis2=-1)-np.trace(mean_cov))**2)),
                psd_mse=float(np.mean((estimate-mean_cov)**2)),
                coverage=float(np.mean(abs(means[:,0]+jmean[:,0]/n)<=1.95996398454*se)),
                width=float(np.mean(2*1.95996398454*se)))
            rows.append(row)
    return dict(reps=reps,rows=rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--reps',type=int,default=64)
    result=run(parser.parse_args().reps)
    Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2)+'\n')
    for phi in (0.,.5,.9):
        rows=[r for r in result['rows'] if r['phi']==phi]
        for k in ('b1','b4','b16','cluster'):
            print(phi,k,'MSE vs cluster plain',round(np.median([r['methods'][k+'_trace']['covariance_mse']/r['methods']['cluster_plain']['covariance_mse'] for r in rows]),3), 'trace ratio',round(np.median([r['methods'][k+'_trace']['trace_mse']/r['methods'][k+'_plain']['trace_mse'] for r in rows]),3),'coverage',round(np.mean([r['methods'][k+'_trace']['coverage'] for r in rows]),3))

    for phi in (0.,.5,.9):
        rows=[r for r in result['rows'] if r['phi']==phi]
        print(phi,'joint vs split trace',[(metric,round(np.median([r['methods']['cluster_joint'][metric]/r['methods']['cluster_trace'][metric] for r in rows]),3)) for metric in ('covariance_mse','trace_mse','width')],'coverage',round(np.mean([r['methods']['cluster_joint']['coverage'] for r in rows]),3))
