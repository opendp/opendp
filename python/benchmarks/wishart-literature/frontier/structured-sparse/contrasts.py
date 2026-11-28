import itertools
import json
import numpy as np
from scipy.linalg import eigh, helmert
from scipy.optimize import minimize


def constraints(k, d):
    h = 1 - 1/d
    return np.array([[2*l, 2*(l*(k-l)*h+l*(l-1)/2*(1-2/d)),
                      2*(1-sign), 2*(k*h-sign*(k*h-l))]
                     for l in range(k+1) for sign in (1,-1)])


def designs(k, d):
    h = 1-1/d
    # Weights are normalized to squared sensitivity 4*k.
    raw = np.array([1/d, 1/(k-1), k/d, 1.])
    cost = np.array([k*(d-1)*(3-2/d), k*(k-1)*(d-1)**2, 1., k*(d-1)])
    q = (k-1)*h
    u = np.sqrt(cost[0])/(np.sqrt(cost[0])+np.sqrt(cost[1]*q))
    fixed = np.array([u,(1-u)/q,k/d,1.])
    A = constraints(k,d)/(4*k)
    # Optimize relative weights to avoid badly scaled coordinates.
    obj = cost/raw; obj /= obj.sum()
    res = minimize(lambda x: np.sum(obj/x), np.ones(4),
                   jac=lambda x: -obj/x**2, bounds=[(1e-9,None)]*4,
                   constraints=[dict(type='ineq',fun=lambda x: 1-A@(x*raw),jac=lambda x: -A*raw)],
                   method='SLSQP',options=dict(ftol=1e-12,maxiter=500))
    if not res.success:
        raise RuntimeError(res.message)
    opt = res.x*raw
    opt /= max(1., np.max(A@opt))
    assert np.max(A@fixed) <= 1+1e-10
    return dict(raw=raw,fixed=fixed,optimized=opt),cost


def experiment(k,d,n,rho,corr,rng,reps=12):
    q = helmert(d,full=False).T
    m = d-1; pairs=list(itertools.combinations(range(k),2))
    idx=[slice(1+i*m,1+(i+1)*m) for i in range(k)]
    weights,cost=designs(k,d)
    loss={name:[] for name in (*weights,'nonprivate','zero')}
    def data(n):
        j=rng.integers(d,size=(n,k)); shared=rng.random(n)<corr
        j[shared]=j[shared,0,None]
        x=np.column_stack((np.ones(n),*(q[j[:,i]] for i in range(k))))
        return x,j
    for _ in range(reps):
        effects=rng.uniform(-.6/k,.6/k,(k,d)); effects-=effects.mean(axis=1,keepdims=True)
        x,j=data(n); xt,jt=data(512)
        mu=lambda j: .15+sum(effects[i,j[:,i]] for i in range(k))
        y=np.clip(mu(j)+rng.normal(0,.2,n),-1,1); target=mu(jt)
        G=x.T@x; b=x.T@y
        c_noise=rng.normal(size=(k,m)); pair_noise=rng.normal(size=(len(pairs),m,m)); b_noise=rng.normal(size=x.shape[1]);
        for name,w in [*weights.items(),('nonprivate',None)]:
            H=G.copy(); v=b.copy()
            if w is not None:
                sd=np.sqrt(2*k/(rho*w))
                for i,sl in enumerate(idx):
                    z=sd[0]*c_noise[i]
                    H[0,sl]+=z; H[sl,0]+=z
                    H[sl,sl]+=q.T@((q@z)[:,None]*q)
                    v[sl]+=sd[3]*b_noise[sl]
                for t,(i,jj) in enumerate(pairs):
                    z=sd[1]*pair_noise[t]
                    H[idx[i],idx[jj]]+=z; H[idx[jj],idx[i]]+=z.T
                v[0]+=sd[2]*b_noise[0]
            l,U=eigh(H); beta=U@((U.T@v)/np.maximum(l,.25*n/d))
            loss[name].append(np.mean((np.clip(xt@beta,-1,1)-target)**2))
        loss['zero'].append(np.mean(target**2))
    return dict(k=k,d=d,n=n,rho=rho,corr=corr,
                weights={a:w.tolist() for a,w in weights.items()},
                moment_ratio={a:float(sum(cost/w)/sum(cost/weights['raw'])) for a,w in weights.items()},
                loss={a:float(np.mean(v)) for a,v in loss.items()})


def test_constraints():
    for k,d in [(2,2),(2,3),(3,3)]:
        q=helmert(d,full=False).T
        for w in designs(k,d)[0].values():
            rows=[]
            for j in itertools.product(range(d),repeat=k):
                z=[q[a] for a in j]
                for y in (-1.,0.,1.):
                    rows.append(np.concatenate([np.sqrt(w[0])*np.concatenate(z),np.sqrt(w[1])*np.concatenate([np.outer(a,b).ravel() for a,b in itertools.combinations(z,2)]),[np.sqrt(w[2])*y],np.sqrt(w[3])*y*np.concatenate(z)]))
            r=np.array(rows); actual=np.max(np.sum((r[:,None]-r[None,:])**2,axis=2))
            assert np.isclose(actual,max(constraints(k,d)@w))
            assert actual<=4*k+1e-8


if __name__=='__main__':
    test_constraints()
    rng=np.random.default_rng(4421)
    print(json.dumps([experiment(k,d,n,rho,corr,rng) for k in (3,5) for d in (4,16,64) for n in (1024,8192) for rho in (.05,.5) for corr in (0.,.5)],indent=2))
