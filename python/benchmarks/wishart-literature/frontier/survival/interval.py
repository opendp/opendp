"""Ideal Gaussian interval mechanisms; all bounds are subject addition/removal."""
import argparse
import json
from functools import lru_cache
from itertools import product
from pathlib import Path

import numpy as np
from scipy.linalg import block_diag, cholesky, solve_triangular
from scipy.optimize import brentq, nnls


def tree(n):
    size = 1 << (n-1).bit_length()
    return np.vstack([np.repeat(np.eye(size//k), k, axis=1)[:, :n]
                      for k in (2**j for j in range(size.bit_length()))])


def packed_tree_bound(t, m):
    return sum((m//k)*k*k+(m%k)**2 for k in
               (2**j for j in range(t.bit_length())))


def difference_bound(t, m):
    size = 1 << t.bit_length()
    return sum(min(2*m, size//k) for k in
               (2**j for j in range(size.bit_length()-1)))


@lru_cache(None)
def tree_states(depth, m, kind):
    """Exact maxima by block boundary occupancy, starts, and exits."""
    if depth == 0:
        out = {}
        for prev, x, nxt in product((0,1),repeat=3):
            a, b = (1-prev)*x, x*(1-nxt)
            val = (x-prev)**2+b*b if kind=='difference' else a*a+b*b
            out[prev,x,x,nxt,a,b] = val
        return out
    child = tree_states(depth-1,m,kind)
    out = {}
    for (p,f,l,n,a,b),v in child.items():
        for (q,g,k,o,c,d),w in child.items():
            if l!=q or n!=g or a+c>m or b+d>m:
                continue
            key = (p,f,k,o,a+c,b+d)
            extra = (k-p)**2+(b+d)**2 if kind=='difference' else (a+c)**2+(b+d)**2
            out[key] = max(out.get(key,-1),v+w+extra)
    return out


def exact_tree_bound(t,m,kind):
    depth = t.bit_length()-1
    return max(v + ((depth+1)*l if kind=='difference' else 0)
               for (p,f,l,n,a,b),v in tree_states(depth,m,kind).items()
               if p==n==0 and a==b and a<=m)


def check_small():
    t=8
    eye=np.eye(t)
    diff=np.diff(np.vstack([np.zeros((1,t)),eye,np.zeros((1,t))]),axis=0)
    for m in (1,2,3):
        maxima = dict(difference=0,marked=0)
        for bits in product((0,1),repeat=t):
            r=np.array(bits)
            starts=r*(1-np.r_[0,r[:-1]])
            ends=r*(1-np.r_[r[1:],0])
            if starts.sum()>m:
                continue
            maxima['difference']=max(maxima['difference'],
                np.sum((tree(t+1)@diff@r)**2)+np.sum((tree(t)@ends)**2))
            maxima['marked']=max(maxima['marked'],
                np.sum((tree(t)@starts)**2)+np.sum((tree(t)@ends)**2))
        for kind,value in maxima.items():
            assert exact_tree_bound(t,m,kind)==value


def covariances(t, m):
    assert t & (t-1) == 0 and 1 <= m <= t
    eye = np.eye(t)
    z = np.zeros_like(eye)
    diff = np.diff(np.vstack([np.zeros((1,t)),eye,np.zeros((1,t))]),axis=0)
    h = tree(t)
    p = np.tril(np.ones((t,t)))
    before = p-eye
    endpoint_map = np.block([[p,-before,-before],[z,z,eye]])
    # Output target is (risk, event), not the full entry/exit histogram.
    atoms = []
    for a in range(t):
        for b in range(a,t):
            for mark in (0,1):
                v = np.zeros(3*t)
                v[a] = v[(1+mark)*t+b] = 1
                atoms.append(v)
    atoms = np.array(atoms).T
    targets = endpoint_map @ atoms
    endpoint_tree = block_diag(h,h,h)
    strategies = {
        'risk-iid': (np.eye(2*t), t+m),
        'difference-iid': (block_diag(diff,eye), 3*m),
        'difference-tree': (block_diag(tree(t+1)@diff,h),
                            exact_tree_bound(t,m,'difference')),
    }
    results = {}
    for name,(a,bound) in strategies.items():
        single = np.max(np.sum((a@targets)**2,axis=0))
        assert single <= bound+1e-9
        if m == 1:
            bound = single
        results[name] = (bound*np.linalg.inv(a.T@a),float(bound))
    for name,a,bound in [('marked-endpoints',np.eye(3*t),2*m),
                         ('marked-tree',endpoint_tree,exact_tree_bound(t,m,'marked'))]:
        single = np.max(np.sum((a@atoms)**2,axis=0))
        assert single <= bound+1e-9
        if m == 1:
            bound = single
        cov = bound*endpoint_map@np.linalg.solve(a.T@a,endpoint_map.T)
        results[name] = (cov,float(bound))
    return results


def estimate(target):
    r,d = target[:,0],target[:,1]
    risk,events = r.sum(axis=0),d.sum(axis=0)
    hazard = np.divide(events,risk,out=np.zeros_like(risk),where=risk>1e-10)
    na = np.cumsum(hazard)
    km = np.cumprod(1-hazard)
    def score(beta):
        den = r[0]+np.exp(beta)*r[1]
        p = np.divide(np.exp(beta)*r[1],den,out=np.zeros_like(den),where=den>1e-10)
        return d[1].sum()-events@p
    b = -4. if score(-4)<=0 else (4. if score(4)>=0 else brentq(score,-4,4))
    return km,na,b


def sample(rng,n,t,m,cr):
    """Independent subjects, delayed entry, disjoint spells, one event/spell.

    An event or censoring ends a spell; a public one-bin gap separates spells.
    These are synthetic recurrent risk episodes, not independent survival rows.
    """
    target = np.zeros((2,2,t))
    for g in rng.integers(0,2,n):
        a = rng.integers(0,t//2)
        for _ in range(m):
            if a>=t:
                break
            event = rng.exponential(1/2.**g)
            censor = rng.exponential(1/cr)
            dur = min(event,censor)
            b = min(t-1,a+int(dur*t/2))
            mark = event<=censor and event*t/2<t-a
            target[g,0,a:b+1] += 1
            target[g,1,b] += mark
            a = b+2
    return target


def run(reps):
    check_small()
    rng = np.random.default_rng(20261128)
    rows = []
    bounds = {}
    for t in (16,32,64):
        eye = np.eye(t)
        transform = np.block([[eye,eye],[np.zeros_like(eye),eye]])
        for m in (1,3):
            covs = covariances(t,m)
            bounds[f'{t}/{m}'] = {k:b for k,(_,b) in covs.items()}
            factors = {k:cholesky(np.linalg.inv(c),lower=False)
                       for k,(c,_) in covs.items()}
            for n in (256,2048):
                for rho in (.05,.5):
                    cr = 1.
                    values = {k:[] for k in factors}
                    for _ in range(reps):
                        target = sample(rng,n,t,m,cr)
                        km0,na0,b0 = estimate(target)
                        noise = rng.normal(size=(2,2*t))/np.sqrt(2*rho)
                        for k,a in factors.items():
                            noisy = target.reshape(2,-1)+solve_triangular(a,noise.T).T
                            fit = np.stack([transform@nnls(a@transform,a@row,maxiter=30*t)[0]
                                            for row in noisy]).reshape(2,2,t)
                            km,na,b = estimate(fit)
                            values[k].append([np.mean((fit[:,0]-target[:,0])**2),
                                np.mean((fit[:,1]-target[:,1])**2),np.mean((km-km0)**2),
                                np.mean((na-na0)**2),(b-b0)**2,b-b0])
                    for k,v in values.items():
                        rows.append(dict(t=t,m=m,n=n,rho=rho,method=k,
                                         metrics=np.mean(v,axis=0).tolist()))
    return dict(seed=20261128,repetitions=reps,bounds=bounds,results=rows,
                metrics=['risk_mse','event_mse','product_limit_mse','na_mse',
                         'cox_score_root_mse','cox_score_root_bias'])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--repetitions',type=int,default=32)
    args=parser.parse_args()
    Path(__file__).with_name('interval-results.json').write_text(
        json.dumps(run(args.repetitions),indent=2)+'\n')
