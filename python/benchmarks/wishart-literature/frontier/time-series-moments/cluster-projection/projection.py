"""Continuous outer confidence bounds for coordinate score e-tests.
Ideal arithmetic; no additional private queries or certified floating point.
"""
import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.special import logsumexp

# Reuse the preceding study rather than copy its encoder.
PARENT = Path(__file__).resolve().parent.parent / 'multivariate-cluster'
if not PARENT.exists():
    PARENT = Path(__file__).resolve().parent.parent / 'multivariate-cluster-study'
sys.path.insert(0, str(PARENT))
from study import simulate, svec
import projected

ALPHA = .05


def decode(mean, second, d):
    """Gram and noisy quadratic score forms, in raw matrix coordinates."""
    k = d + 1
    pairs = list(itertools.combinations_with_replacement(range(k), 2))
    scale = np.array([1 if a == b else np.sqrt(2) for a, b in pairs])
    G = np.zeros((k, k))
    for (a, b), v in zip(pairs, mean / scale):
        G[a, b] = G[b, a] = v
    i, j, _ = projected.layout(d)
    values = second / np.where(i == j, 1., np.sqrt(2)) / scale[i] / scale[j]
    lookup = dict(zip(zip(i, j), values))
    idx = {pair: a for a, pair in enumerate(pairs)}
    Q = np.empty((d, k, k))
    for r in range(d):
        row = [idx[tuple(sorted((r, a)))] for a in range(k)]
        for a, b in itertools.combinations_with_replacement(range(k), 2):
            Q[r, a, b] = Q[r, b, a] = lookup[tuple(sorted((row[a], row[b])))]
    return G, Q


def bets(n, vm, radius):
    R = (np.sqrt(1 + radius**2) + radius) / 2
    # Candidate-independent bets; public variance upper bound for choosing locations.
    l = np.minimum(.8/R, np.sqrt(2*np.log(20)/(n*10.**np.arange(-5,1)+n*n*vm*(.5+radius**2))))
    k = (-np.log1p(-l*R)-l*R)/R**2
    return l, k


def log_test(G, Q, vm, vq, beta, n, radius=1.):
    beta = np.atleast_2d(beta)
    d = beta.shape[1]; m = (d+1)*(d+2)//2
    l, k = bets(n, vm, radius)
    v = np.column_stack([-beta, np.ones(len(beta))])
    S = v@G[:d].T
    q = np.einsum('bi,dij,bj->bd', v,Q,v)
    norm = (np.sum(v*v,axis=1)[:,None]+beta**2)/2
    penalty = n*k*q[...,None] + .5*n*n*(vm*norm[...,None]*l*l + vq*m/(1+m)*norm[...,None]**2*k*k)
    a = n*S[...,None]*l
    logs = np.stack([a-penalty,-a-penalty],axis=-1)
    return logsumexp(logs,axis=(1,2,3))-np.log(2*d*len(l))


def penalty_bound(Q, lo, hi, radius):
    """Upper bound on the noisy Q(v) and squared score coefficient norm."""
    d=len(lo)
    mid=(lo+hi)/2; r=(hi-lo)/2; v=np.r_[-mid,1.]
    q0=np.einsum('i,dij,j->d',v,Q,v)
    grad=2*np.einsum('dij,j->di',Q[:,:d,:],v)
    H=Q[:,:d,:d]
    local=q0+np.abs(grad)@r+np.einsum('i,dij,j->d',r,np.abs(H),r)
    # Independent global upper bound over the public ball.
    global_=Q[:,d,d]+2*radius*np.linalg.norm(Q[:,:d,d],axis=1)+radius**2*np.maximum(0,np.linalg.eigvalsh(H)[:,-1])
    maxabs=np.maximum(abs(lo),abs(hi))
    norm=(1+min(radius**2,maxabs@maxabs)+np.minimum(radius**2,maxabs**2))/2
    return np.minimum(local,global_),norm


def score_bound(Q,lo,hi,vm,vq,n,radius):
    d=len(lo); m=(d+1)*(d+2)//2; l,k=bets(n,vm,radius)
    q,norm=penalty_bound(Q,lo,hi,radius)
    pen=n*k*q[:,None]+.5*n*n*(vm*norm[:,None]*l*l+vq*m/(1+m)*norm[:,None]**2*k*k)
    # Every individual term of the mixture is <= the total budget.
    # A monotone one-sign sum gives a tighter necessary score bound.
    threshold=np.log(2*d*len(l)/ALPHA)
    upper=np.min((threshold+pen)/(n*l),axis=1)
    lower=np.min((threshold-np.log(len(l))+pen)/(n*l),axis=1)
    # lower is feasible for the one-sign sum; upper is a valid upper bracket.
    for _ in range(24):
        mid=(lower+upper)/2
        over=logsumexp(n*mid[:,None]*l-pen,axis=1)>threshold
        upper=np.where(over,mid,upper)
        lower=np.where(over,lower,mid)
    return upper


def dual_bound(c,A,b,lo,hi):
    """Any nonnegative dual weights give a valid box-support upper bound.

    Solver status/objective is NOT used as a certificate. Floating-point
    evaluation of the bound is still not formally outward rounded.
    """
    res=linprog(-c,A_ub=A,b_ub=b,bounds=list(zip(lo,hi)),method='highs')
    if not res.success:
        return np.maximum(c*lo,c*hi).sum()
    y=np.maximum(-res.ineqlin.marginals,0.)
    residual=c-A.T@y
    return y@b+np.maximum(residual*lo,residual*hi).sum()


def outer_box(G,Q,vm,vq,n,radius=1.,rounds=8):
    d=len(G)-1; lo=np.full(d,-radius); hi=-lo
    A=np.concatenate([G[:d,:d],-G[:d,:d]],axis=0)
    for _ in range(rounds):
        U=score_bound(Q,lo,hi,vm,vq,n,radius)
        b=np.r_[U+G[:d,-1],U-G[:d,-1]]
        eye=np.eye(d)
        newhi=np.minimum(hi,[dual_bound(c,A,b,lo,hi)+1e-10 for c in eye])
        newlo=np.maximum(lo,[-dual_bound(-c,A,b,lo,hi)-1e-10 for c in eye])
        # On numerical inconsistency, return the previous box, never discard it.
        if np.any(newlo>newhi):
            break
        improvement=max(np.max(hi-newhi),np.max(newlo-lo))
        lo,hi=newlo,newhi
        if improvement<1e-5:
            break
    return lo,hi


def run(reps=12):
    rng=np.random.default_rng(518214); rows=[]
    grid2=np.array([(a,b) for a,b in itertools.product(np.linspace(-1,1,81),repeat=2) if a*a+b*b<=1+1e-12])
    for d,n,phi in itertools.product((2,4,8),(512,2048,8192),(0.,.9)):
        records={rho:[] for rho in (.25,2.)}
        for _ in range(reps):
            M,beta=simulate(rng,n,d,.6,phi); mean=svec(M.mean(0)); second=projected.moment(M)
            zm=rng.normal(size=mean.shape); zq=rng.normal(size=second.shape)
            for rho in records:
                vm=1/(.75*rho*n*n); vq=1/(.25*rho*n*n)
                G,Q=decode(mean+np.sqrt(vm)*zm,second+projected.noise(zq,d,vq),d)
                l0,h0=outer_box(G,Q,vm,vq,n,rounds=1); lo,hi=outer_box(G,Q,vm,vq,n)
                accepted=log_test(G,Q,vm,vq,beta,n)[0]<=np.log(20)
                rec=dict(width=float(hi[0]-lo[0]),one_round=float(h0[0]-l0[0]),covered=bool(lo[0]<=beta[0]<=hi[0]),joint_covered=bool(np.all((lo<=beta)&(beta<=hi))),test_accepted=bool(accepted))
                if d==2:
                    g=grid2[log_test(G,Q,vm,vq,grid2,n)<=np.log(20)]
                    rec['grid_width']=float(np.ptp(g[:,0])) if len(g) else 0.
                    assert np.all((g>=lo-1e-8)&(g<=hi+1e-8))
                records[rho].append(rec)
        for rho,r in records.items():
            rows.append(dict(d=d,n=n,phi=phi,rho=rho,reps=reps,**{k:float(np.mean([x[k] for x in r])) if k.endswith('covered') or k=='test_accepted' else float(np.median([x[k] for x in r])) for k in r[0]}))
    return dict(rows=rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--reps',type=int,default=12)
    r=run(parser.parse_args().reps)
    Path(__file__).with_name('results.json').write_text(json.dumps(r,indent=2)+'\n')
    for d,n in itertools.product((2,4,8),(512,2048,8192)):
        a=[x for x in r['rows'] if x['d']==d and x['n']==n]
        print(d,n,{k:round(float(np.median([x[k] for x in a])),4) for k in ('one_round','width','joint_covered','test_accepted')+ (('grid_width',) if d==2 else ())})
