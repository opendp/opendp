"""Ideal arithmetic only; fixed-size row replacement, unit feature bound."""
import itertools
import json
import math
import sys

import numpy as np
from numpy.polynomial import Chebyshev, Polynomial
from scipy.optimize import minimize
from scipy.special import expit


def clip(X):
    return X / np.maximum(1, np.linalg.norm(X, axis=-1, keepdims=True))


def basis(d, k):
    idx = np.array(list(itertools.combinations_with_replacement(range(d), k)))
    scale = np.sqrt([math.factorial(k) / math.prod(math.factorial(int(c)) for c in np.bincount(row, minlength=d)) for row in idx])
    return idx, scale


def features(X, B):
    idx, scale = B
    return np.prod(X[..., idx], axis=-1) * scale


def contract(t, B, m):
    idx, scale = B
    v, a = t[idx], m*scale
    g = np.zeros(len(t))
    for j in range(idx.shape[1]):
        np.add.at(g, idx[:, j], a*np.prod(np.delete(v, j, axis=1), axis=1))
    return a @ np.prod(v, axis=1), g


def delta2(w):
    p = sum((2*v*(Polynomial([1])-Polynomial([0,1])**k) for k,v in w.items()), Polynomial([0]))
    c = [-1.,1.] + [z.real for z in p.deriv().roots() if abs(z.imag)<1e-9 and -1<=z.real<=1]
    return max(p(z) for z in c)


def fit(fun, d, R, starts=None):
    opts = dict(maxiter=200, ftol=1e-10)
    con = dict(type='ineq', fun=lambda t:R*R-t@t, jac=lambda t:-2*t)
    out = [minimize(fun,t,jac=True,method='SLSQP',constraints=[con],options=opts) for t in ([np.zeros(d)] if starts is None else starts)]
    good = [o for o in out if np.isfinite(o.fun) and np.linalg.norm(o.x)<=R+1e-6]
    if not good:
        raise RuntimeError('no feasible fit')
    return min(good,key=lambda o:o.fun).x


def trial(X,y,V,z,R,rho,rng):
    n,d=X.shape
    ridge=.02
    def loss(t):
        a=X@t
        return np.mean(np.logaddexp(0,a)-y*a)+ridge*(t@t)/2, X.T@(expit(a)-y)/n+ridge*t
    exact=fit(loss,d,R)
    out={}
    def record(name,t):
        a=V@t
        out[name]=[float(np.mean(np.logaddexp(0,a)-z*a)),float(np.sum((t-exact)**2))]
    record('nonprivate',exact)
    S=(2*y-1)@X
    for degree in [2,4]:
        grid=R*np.cos(np.pi*(np.arange(128)+.5)/128)
        coeff=Chebyshev.fit(grid,np.logaddexp(grid/2,-grid/2),degree,domain=[-R,R]).convert(kind=Polynomial).coef
        ks=list(range(2,degree+1,2))
        Bs={k:basis(d,k) for k in ks}
        M={k:features(X,Bs[k]).sum(axis=0) for k in ks}
        def solve(m,s):
            def f(t):
                v,g=-s@t/(2*n)+ridge*(t@t)/2,-s/(2*n)+ridge*t
                for k in ks:
                    a,b=contract(t,Bs[k],m[k]); v+=coeff[k]*a/n; g+=coeff[k]*b/n
                return v,g
            return fit(f,d,R,[np.zeros(d),R*clip(4*s/(n*R))])
        record(f'poly{degree}-oracle',solve(M,S))
        a={k:abs(coeff[k])*R**(k-1)*math.sqrt(k*(d+k-1)) for k in ks}
        total=sum(math.sqrt(k)*a[k] for k in ks)
        free={1:1.,**{k:a[k]/math.sqrt(k)/total for k in ks}}
        for name,w in [('iso',{k:1. for k in [1,*ks]}),('free',free)]:
            sd=math.sqrt(delta2(w)/(2*rho))
            s=S+rng.normal(size=d)*sd/math.sqrt(w[1])
            m={k:M[k]+rng.normal(size=len(M[k]))*sd/math.sqrt(w[k]) for k in ks}
            record(f'poly{degree}-{name}',solve(m,s))
    def gd(budget,steps):
        t=np.zeros(d)
        for i in range(steps):
            g=loss(t)[1]+rng.normal(size=d)*2/n*math.sqrt(steps/(2*budget))
            t=R*clip((t-min(1/(.25+ridge),2/(ridge*(i+2)))*g)/R)
        return t
    for steps in [10,100]:
        record(f'gradient{steps}',gd(rho,steps))
    t=gd(rho/2,10)
    g=loss(t)[1]+rng.normal(size=d)*2/n/math.sqrt(rho/2)
    p=expit(X@t); H=(X.T*(p*(1-p)))@X/n
    idx,scale=basis(d,2)
    for (i,j),v in zip(idx,rng.normal(size=len(idx))*math.sqrt(2)/4/n/math.sqrt(rho/2)/scale):
        H[i,j]+=v
        if i!=j: H[j,i]+=v
    eig,U=np.linalg.eigh(H); H=(U*(np.maximum(eig,0)+ridge))@U.T
    def local(u):
        v=u-t
        return g@v+v@H@v/2,g+H@v
    record('local',fit(local,d,R,[t]))
    record('output',R*clip((exact+rng.normal(size=d)*2/(n*ridge*math.sqrt(2*rho)))/R))
    eps=math.sqrt(2*rho)/2
    lam=max(n*ridge,.25/math.expm1(.45*eps)); repair_eps=.05*eps
    noise_eps=eps-math.log1p(.25/lam)-repair_eps
    def spherical(scale):
        v=rng.normal(size=d)
        return v/np.linalg.norm(v)*rng.gamma(d,scale)
    b=spherical(1/noise_eps)
    def op(t):
        v,g=loss(t)
        return v+(lam/n-ridge)*(t@t)/2+b@t/n,g+(lam/n-ridge)*t+b/n
    opt=minimize(op,np.zeros(d),jac=True,method='BFGS',options={'gtol':1e-10,'maxiter':500})
    tol=1e-4
    if np.linalg.norm(op(opt.x)[1])*n>tol:
        raise RuntimeError('OP residual exceeds public tolerance')
    record('op-pure-converted',R*clip((opt.x+spherical(2*tol/(lam*repair_eps)))/R))
    return out


def main(reps=4):
    rng=np.random.default_rng(23191); rows=[]
    def collect(name,R,rho,data):
        trials=[trial(*item,R,rho,rng) for item in data]
        means={k:np.mean([t[k] for t in trials],axis=0).tolist() for k in trials[0]}
        rows.append(dict(config=name,R=R,rho=rho,reps=len(trials),metrics=means))
    for n,d,R,cond,rho in itertools.product([128,1024,4096],[3,8],[1.,4.],[1.,10.],[.1,1.]):
        data=[]
        for _ in range(reps):
            beta=rng.normal(size=d); beta*=.8*R/np.linalg.norm(beta)
            X=clip(rng.normal(size=(n+512,d))/np.sqrt(d)*np.geomspace(1,1/cond,d))
            y=rng.binomial(1,expit(X@beta))
            data.append((X[:n],y[:n],X[n:],y[n:]))
        collect(f'synthetic-n{n}-d{d}-cond{cond}',R,rho,data)
    from sklearn.datasets import load_breast_cancer, load_digits, load_iris
    for name,X,y in [('cancer',load_breast_cancer().data[:,:4]/[20,30,150,1000],load_breast_cancer().target),('digits',load_digits().data[:,[18,19,20,21,26,27,28,29]]/16,load_digits().target%2),('iris',load_iris().data/[8,5,7,3],load_iris().target==2)]:
        X=clip(2*X-1)
        for R,rho in itertools.product([1.,4.],[.1,1.]):
            data=[]
            for _ in range(reps):
                idx=rng.permutation(len(y)); n=int(.7*len(y)); a,b=idx[:n],idx[n:]
                data.append((X[a],y[a].astype(int),X[b],y[b].astype(int)))
            collect(name,R,rho,data)
    with open('results.json','w') as f: json.dump(rows,f,indent=2)
    for k in rows[0]['metrics']:
        a=np.array([r['metrics'][k] for r in rows]); b=np.array([r['metrics']['nonprivate'] for r in rows])
        print(k,round(float(np.median(a[:,0]-b[:,0])),6),round(float(np.median(a[:,1])),6))


if __name__=='__main__':
    main(int(sys.argv[1]) if len(sys.argv)>1 else 4)
