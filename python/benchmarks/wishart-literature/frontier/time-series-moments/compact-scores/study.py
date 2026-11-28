"""Compare compact AR coordinate-score encodings; ideal Gaussian noise only."""
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.special import logsumexp


def design(p, compact):
    m = p + 1
    pairs = list(itertools.combinations_with_replacement(range(m), 2))
    off = [(j,k) for j,k in pairs if j != k]
    S = len(off)
    extra = [('h',i,j,k) for i in range(1,m) for j,k in (off if compact else pairs)]
    weights = [8*S/m if j == k else 1. for j,k in pairs]
    weights += [1/(24*p if compact else 24*(m+1))]*len(extra)
    if compact:
        deficits = [('k',0,j,k) for j,k in pairs if k > 0]
        extra += deficits
        weights += [23*S/(32*(S+p))]*len(deficits)
    return pairs, extra, np.array(weights), 16*S


def moments(x, p, compact):
    pairs, extra, _, _ = design(p,compact)
    z = np.lib.stride_tricks.sliding_window_view(x,p+1,axis=-1)[...,::-1]
    out = [(z[...,j]*z[...,k]).sum(axis=-1) for j,k in pairs]
    for typ,i,j,k in extra:
        if typ == 'h':
            value = (z[...,i]**2-1)*z[...,j]*z[...,k]
        else:
            value = (1-z[...,j]**2)*(1-z[...,k]**2)
        out.append(value.sum(axis=-1))
    return np.stack(out,axis=-1)


def coordinates(beta, compact, n):
    beta = np.atleast_2d(beta)
    p = beta.shape[-1]
    pairs, extra, weights, _ = design(p,compact)
    idx = {key:i+len(pairs) for i,key in enumerate(extra)}
    v = np.column_stack([np.ones(len(beta)), -beta])
    S = np.zeros((len(beta),p,len(weights)))
    Q = np.zeros_like(S)
    offset = np.zeros((len(beta),p))
    for i in range(1,p+1):
        for j in range(p+1):
            S[:,i-1,pairs.index(tuple(sorted((i,j))))] = v[:,j]
        for a,(j,k) in enumerate(pairs):
            c = (1 if j==k else 2)*v[:,j]*v[:,k]
            Q[:,i-1,a] += c
            if compact and j==k:
                Q[:,i-1,idx[('k',0,*sorted((i,j)))]] += c
                Q[:,i-1,pairs.index((i,i))] += c
                offset[:,i-1] -= (n-p)*c
            else:
                Q[:,i-1,idx[('h',i,j,k)]] += c
    return S,Q,offset


def accept(noisy, var, beta, n, compact):
    beta = np.atleast_2d(beta)
    p = beta.shape[1]
    result = []
    for b in np.array_split(beta,max(1,(len(beta)+31)//32)):
        s,q,offset = coordinates(b,compact,n)
        R = 1+np.abs(b).sum(axis=1)
        relative = np.array([sign*2.**(-k) for k in range(1,13) for sign in (-1,1)])
        lam = relative[None,:]/R[:,None]
        c = (-np.log1p(-abs(relative))-abs(relative))[None,:]/R[:,None]**2
        a = lam[:,None,:,None]*s[:,:,None,:]-c[:,None,:,None]*q[:,:,None,:]
        loge = np.einsum('rd,bikd->rbik',noisy,a,optimize=True)-.5*np.sum(a*a*var,axis=-1)-c[:,None,:]*offset[:,:,None]
        result.append(logsumexp(loge,axis=(-1,-2))-np.log(p*len(relative)) <= np.log(20))
    return np.concatenate(result,axis=1)


def simulate(rng,n,beta,hetero,reps):
    p = len(beta)
    x = np.empty((reps,n))
    x[:,:p] = rng.uniform(-1,1,(reps,p))
    for t in range(p,n):
        a = x[:,t-p:t][:,::-1]
        amp = .9*(1-np.abs(beta).sum())
        if hetero:
            amp = amp*(.25+.75*np.abs(a[:,0]))
        x[:,t] = a@beta+amp*rng.choice((-1.,1.),reps)
    return x


def summary(acceptance, truth, grid):
    widths = [np.ptp(grid[a,0]) if a.any() else 0. for a in acceptance]
    return dict(coverage=float(truth.mean()),whole=float(acceptance.all(axis=1).mean()),
                empty=float((~acceptance.any(axis=1)).mean()),width=float(np.median(widths)))


def run(reps=96):
    rng = np.random.default_rng(93811)
    grid = np.array([(a,b) for a,b in itertools.product(np.linspace(-.9,.9,19),repeat=2) if abs(a)+abs(b)<=.95+1e-12])
    rows = []
    for n,beta,hetero in itertools.product((256,1024,4096,8192),((.2,.1),(.5,-.2),(.7,.2)),(False,True)):
        beta = np.array(beta)
        x = simulate(rng,n,beta,hetero,reps)
        ms = [moments(x,2,compact) for compact in (False,True)]
        common = rng.normal(size=(reps,6))
        noises = [np.column_stack([common,rng.normal(size=(reps,m.shape[1]-6))]) for m in ms]
        for rho in (.25,2.):
            row = dict(n=n,beta=beta.tolist(),hetero=hetero,rho=rho)
            for compact,m,noise in zip((False,True),ms,noises):
                _,_,w,d2 = design(2,compact)
                var = d2/(2*rho*w)
                noisy = m+noise*np.sqrt(var)
                a = accept(noisy,var,grid,n,compact)
                truth = accept(noisy,var,beta,n,compact)[:,0]
                _,q,_ = coordinates(beta,compact,n)
                row['compact' if compact else 'original'] = dict(**summary(a,truth,grid),q_noise_variance=float(np.mean(np.sum(q*q*var,axis=-1))))
            rows.append(row)
    return dict(reps=reps,grid_size=len(grid),rows=rows)


if __name__=='__main__':
    result=run()
    Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2)+'\n')
    for n in (256,1024,4096,8192):
        rows=[r for r in result['rows'] if r['n']==n]
        print(n,[(k,round(np.mean([r[k]['whole'] for r in rows]),4),round(np.median([r[k]['width'] for r in rows]),4),round(min(r[k]['coverage'] for r in rows),4)) for k in ('original','compact')])
    print('median Q variance ratio',np.median([r['compact']['q_noise_variance']/r['original']['q_noise_variance'] for r in result['rows']]))
