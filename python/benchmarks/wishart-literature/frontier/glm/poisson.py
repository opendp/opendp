"""Capped Poisson quasi-score and local release, ideal add/remove zCDP."""
import itertools
import json
from pathlib import Path
import sys
import numpy as np
from scipy.special import pdtr
from scipy.optimize import minimize
from numpy.polynomial.legendre import leggauss

nodes, weights = leggauss(24)


def mean_curv(t, C):
    mu = np.exp(t)
    if C is None:
        return mu, mu
    F = pdtr(C-1, mu)
    H = mu * F
    M = mu * (pdtr(C-2, mu) if C >= 2 else 0.) + C * (1-F)
    return M, H


def primitive(t, C):
    if C is None:
        return np.exp(t)
    return t/2 * (mean_curv(t[..., None]*(nodes+1)/2, C)[0] @ weights)


def score_bound(R, C, corrected):
    lo, hi = mean_curv(np.array([-R, R]), C if corrected else None)[0]
    return max(float(hi), C-float(lo))


def curvature_bound(R, C, corrected):
    if not corrected:
        return np.exp(R)
    # mu Pr(Y<C)=E[Y 1(Y<=C)] <= min(C,mu).
    return min(C, np.exp(R))


def clip(t,R):
    return t/max(1., np.linalg.norm(t)/R)


def solve(fun, d, R, start=None, h=None):
    constraints=[dict(type='ineq',fun=lambda t:R*R-t@t,jac=lambda t:-2*t)]
    if h is not None:
        constraints.append(dict(type='ineq',fun=lambda t:h*h-(t-start)@(t-start),jac=lambda t:-2*(t-start)))
    opt=minimize(fun,np.zeros(d) if start is None else start,jac=True,method='SLSQP',constraints=constraints,options={'ftol':1e-10,'maxiter':100})
    if not np.isfinite(opt.fun) or np.linalg.norm(opt.x)>R+1e-6 or (h is not None and np.linalg.norm(opt.x-start)>h+1e-6):
        raise RuntimeError(opt.message)
    return opt.x


def sym_standard(d,rng):
    a=rng.normal(size=(d,d)); b=(a+a.T)/2**.5
    # diagonal variance 2, offdiagonal variance 1; divide by sqrt(2).
    return b/2**.5


def trial(X,y,V,z,beta,C,R,rho,N,ridge,rng):
    d=X.shape[1]; yc=np.minimum(y,C); out={}
    def obj(t,resp,c):
        a=X@t;m,_=mean_curv(a,c)
        return (np.sum(primitive(a,c)-resp*a)/N+ridge*t@t/2, X.T@(m-resp)/N+ridge*t)
    refs={k:solve(lambda t:obj(t,resp,c),d,R) for k,resp,c in [('unclipped',y,None),('naive',yc,None),('corrected',yc,C)]}
    def rec(k,t):
        a=V@t;out[k]=[float(np.sum((t-beta)**2)),float(np.sum((t-refs['unclipped'])**2)),float(np.mean(np.exp(a)-z*a)),float(np.linalg.norm(t-refs['corrected'])**2)]
    for k,t in refs.items():rec('oracle-'+k,t)
    e0,e1=rng.normal(size=(2,d)); E0,E1=sym_standard(d,rng),sym_standard(d,rng)
    for corrected in (False,True):
        c=C if corrected else None; key='corrected' if corrected else 'naive'
        def local(t,budget,h,e,E):
            a=X@t;m,k=mean_curv(a,c); G=X.T@(m-yc); H=(X.T*k)@X
            B=score_bound(np.linalg.norm(t),C,corrected); K=curvature_bound(np.linalg.norm(t),C,corrected)
            # Separate sensitivity bounds, optimize privacy split for pointwise score at h.
            s1=np.sqrt(d)*B;s2=np.sqrt((d+1)/2)*h*K; frac=s1/(s1+s2)
            g=(G+e*B/np.sqrt(2*budget*frac))/N+ridge*t
            H=(H+E*K/np.sqrt(2*budget*(1-frac)))/N
            eig,U=np.linalg.eigh(H); H=(U*(np.maximum(eig,0)+ridge))@U.T
            def f(u):
                v=u-t; return g@v+v@H@v/2,g+H@v
            return solve(f,d,R,t,h)
        for frac in (.25,.5):
            pilot=local(np.zeros(d),rho*frac,R,e0,E0)
            for hf in (.5,1.):rec(f'{key}-local-{frac}-{hf}',local(pilot,rho*(1-frac),R*hf,e1,E1))
        # Pilot-free direct gradient, with bounded curvature and tail averaging.
        for steps in (20,60):
            t=np.zeros(d);tail=[]; L=ridge+curvature_bound(R,C,corrected)
            for _ in range(steps):
                B=score_bound(np.linalg.norm(t),C,corrected)
                g=X.T@(mean_curv(X@t,c)[0]-yc)/N+ridge*t+rng.normal(size=d)*B/N*np.sqrt(steps/(2*rho))
                t=clip(t-g/L,R);tail.append(t.copy())
            rec(f'{key}-gd{steps}',np.mean(tail[steps//2:],axis=0))
    return out, float(np.mean(y>C))


def run(reps):
    rng=np.random.default_rng(51920);rows=[]
    for N,R,C,ridge in itertools.product([256,2048],[1.,3.],[2,5,10],[.005,.05]):
        agg={};caps=[]
        for _ in range(reps):
            d=3;beta=rng.normal(size=d); beta*=.9*R/np.linalg.norm(beta)
            X=rng.normal(size=(N+512,d))/np.sqrt(d);X/=np.maximum(1,np.linalg.norm(X,axis=1,keepdims=True))
            y=rng.poisson(np.exp(X@beta));out,cap=trial(X[:N],y[:N],X[N:],y[N:],beta,C,R,.5,N,ridge,rng);caps.append(cap)
            for k,v in out.items():agg.setdefault(k,[]).append(v)
        rows.append(dict(N=N,R=R,C=C,ridge=ridge,rho=.5,reps=reps,clip_rate=float(np.mean(caps)),metrics={k:np.mean(v,axis=0).tolist() for k,v in agg.items()}))
    return rows


def checks():
    for C in (1,2,5,10):
        t=np.linspace(-4,4,401);m,h=mean_curv(t,C);eps=1e-5
        np.testing.assert_allclose((mean_curv(t+eps,C)[0]-mean_curv(t-eps,C)[0])/(2*eps),h,atol=1e-8)
        np.testing.assert_allclose((primitive(t+eps,C)-primitive(t-eps,C))/(2*eps),m,atol=2e-7)
        assert np.all(h<=np.minimum(C,np.exp(t))+1e-12)
    print('mean, curvature and quadrature derivative checks passed')

if __name__=='__main__':
    checks(); rows=run(int(sys.argv[1]) if len(sys.argv)>1 else 6)
    Path(__file__).with_name('poisson-results.json').write_text(json.dumps(rows,indent=2)+'\n')
    for R,C in itertools.product([1.,3.],[2,5,10]):
        a=[r for r in rows if r['R']==R and r['C']==C];print(R,C,'clip',np.mean([r['clip_rate'] for r in a]))
        for k in ['oracle-unclipped','oracle-naive','oracle-corrected','naive-local-0.25-0.5','corrected-local-0.25-0.5','corrected-local-0.5-1.0','naive-gd60','corrected-gd60']:
            print(k,np.round(np.median([r['metrics'][k][:3] for r in a],axis=0),6))
