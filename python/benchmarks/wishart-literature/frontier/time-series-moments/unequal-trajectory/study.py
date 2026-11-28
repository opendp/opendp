"""Unequal-length trajectory addition/removal: ideal Gaussian Gram inference."""
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.special import logsumexp


def basis(d):
    D = 2*d  # VAR(1); calibration proof applies to any number of blocks.
    E = []
    for i,j in itertools.combinations_with_replacement(range(D),2):
        e = np.zeros((D,D))
        e[i,j] = e[j,i] = 1 if i == j else 1/np.sqrt(2)
        E.append(e)
    return np.array(E)


def information(E, a):
    """Raw coordinates: Gram, count, optional signed length-contrast Gram."""
    q = len(E)
    H = np.diag([a]*q+[1.]+([1-a]*q if a < 1 else []))
    deficit = np.r_[-np.trace(E,axis1=1,axis2=2),2.,np.zeros(q if a < 1 else 0)]
    return H+np.outer(deficit,deficit)


def length_contrast(L, bounds):
    lo,hi = bounds
    return 2*(1/L-1/hi)/(1/lo-1/hi)-1


def contribution(x,E,bounds,a):
    L = x.shape[-2]-1
    z = np.concatenate([x[...,1:,:],x[...,:-1,:]],axis=-1)
    G = np.einsum('...ti,kij,...tj->...k',z,E,z,optimize=True)/L
    return np.concatenate([G,np.ones(G.shape[:-1]+(1,))]+([length_contrast(L,bounds)*G] if a<1 else []),axis=-1)


def directions(d):
    u = list(np.eye(d))
    for i,j in itertools.combinations(range(d),2):
        for sign in (-1,1):
            v = np.zeros(d); v[i]=1/np.sqrt(2); v[j]=sign/np.sqrt(2)
            u.append(v)
    return np.array(u)


def coefficients(E,beta,bounds,a):
    d = E.shape[-1]//2
    u = directions(d)
    g = np.einsum('ui,kij,uj->uk',u,E[:,d:,d:],u)
    c = np.einsum('ui,kij,uj->uk',u,E[:,d:,:d],u)
    s = c[None,:,:]-np.atleast_1d(beta)[:,None,None]*g[None,:,:]
    s = np.concatenate([s,np.zeros(s.shape[:-1]+(1,))]+([np.zeros_like(s)] if a<1 else []),axis=-1)
    lo,hi = bounds
    if a==1:
        v = np.column_stack([g/lo,np.zeros(len(g))])
    else:
        v = np.column_stack([g*(1/lo+1/hi)/2,np.zeros(len(g)),g*(1/lo-1/hi)/2])
    return s,v


def log_test(noisy,cov,E,beta,bounds,a):
    s,v = coefficients(E,beta,bounds,a)
    vs = np.einsum('buk,kl,bul->bu',s,cov,s)
    # Fixed public scale hypotheses: never condition bets on the private count.
    h = 2.**np.arange(-3,12,2)/bounds[0]
    lam = np.sqrt(2*np.log(20)/(h+vs[...,None]))
    lam = (lam[:,:,None,:]*np.array([-1.,1.])[None,None,:,None]).reshape(len(s),len(v),-1)
    A = lam[...,None]*s[:,:,None,:]-(lam**2/2)[...,None]*v[None,:,None,:]
    correction = .5*np.einsum('bujk,kl,bujl->buj',A,cov,A,optimize=True)
    return logsumexp(np.einsum('rk,bujk->rbuj',noisy,A,optimize=True)-correction,axis=(-1,-2))-np.log(lam.shape[1]*lam.shape[2])


def simulate(rng,n,L,d,beta,hetero):
    x = np.zeros((n,L+1,d))
    for t in range(L+1):
        u = rng.normal(size=(n,d)); u /= np.linalg.norm(u,axis=-1,keepdims=True)
        amp = .9*(1-abs(beta))
        if t:
            if hetero:
                amp = amp*(.25+.75*np.linalg.norm(x[:,t-1],axis=-1,keepdims=True))
            x[:,t] = beta*x[:,t-1]+amp*u
        else:
            x[:,t] = amp*u
    return x


def summary(accept,truth,grid):
    widths = [np.ptp(grid[row]) if row.any() else 0. for row in accept]
    return dict(coverage=float(truth.mean()),whole=float(accept.all(axis=1).mean()),
                empty=float((~accept.any(axis=1)).mean()),width=float(np.median(widths)))


def run(reps=96):
    rng = np.random.default_rng(67121); E=basis(2); q=len(E)
    bounds=(4,64); grid=np.linspace(-.95,.95,191); rows=[]
    for n,beta,hetero,mix in itertools.product((32,128,512),(.2,.65,.85),(False,True),('short','long')):
        # Length is part of the protected trajectory. Synthetic count is not an inference input.
        probs = (.7,.2,.1) if mix=='short' else (.1,.2,.7)
        lengths = rng.multinomial(n,probs,size=reps)
        raw=np.zeros((reps,2*q+1))
        for r in range(reps):
            for L,k in zip((4,16,64),lengths[r]):
                if k:
                    raw[r]+=contribution(simulate(rng,k,L,2,beta,hetero),E,bounds,.75).sum(axis=0)
        z=rng.normal(size=raw.shape)
        for rho in (.25,2.):
            row=dict(n=n,beta=beta,hetero=hetero,mix=mix,rho=rho)
            for a in (1.,.75,.5):
                H=information(E,a); cov=5/(2*rho)*np.linalg.inv(H)
                truth=raw[:,:len(H)]
                noisy=truth+z[:,:len(H)]@np.linalg.cholesky(cov).T
                logs=log_test(noisy,cov,E,grid,bounds,a)
                exact=log_test(noisy,cov,E,[beta],bounds,a)[:,0]
                row[str(a)]=dict(**summary(logs<=np.log(20),exact<=np.log(20),grid),
                                 gram_mse=float(np.mean((noisy[:,:q]-raw[:,:q])**2)),
                                 count_mse=float(np.mean((noisy[:,q]-n)**2)),
                                 direct_count_variance=5/(2*rho),
                                 fused_count_variance=float(cov[q,q]))
            rows.append(row)
    return dict(reps=reps,rows=rows)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument('--reps',type=int,default=96)
    result=run(parser.parse_args().reps)
    Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2)+'\n')
    for mix,n in itertools.product(('short','long'),(32,128,512)):
        rows=[r for r in result['rows'] if r['mix']==mix and r['n']==n]
        print(mix,n,[(a,round(np.median([r[a]['width'] for r in rows]),4),round(np.mean([r[a]['whole'] for r in rows]),4),round(min(r[a]['coverage'] for r in rows),4)) for a in ('1.0','0.75','0.5')])
    for a in ('1.0','0.75','0.5'):
        rows=result['rows']; print(a,'mean/min coverage',np.mean([r[a]['coverage'] for r in rows]),min(r[a]['coverage'] for r in rows),'count variance ratio',np.median([r[a]['fused_count_variance']/r[a]['direct_count_variance'] for r in rows]))
