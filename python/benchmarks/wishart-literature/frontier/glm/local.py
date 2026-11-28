"""Ideal arithmetic, add/remove, public normalizer. No production DP numerics."""
import itertools as it
import json
import math
from pathlib import Path
import sys
import numpy as np
from numpy.polynomial import Chebyshev, Polynomial
from scipy.optimize import minimize, minimize_scalar
from scipy.special import expit


def clip(x, radius=1.):
    return x / np.maximum(1., np.linalg.norm(x, axis=-1, keepdims=True)/radius)


def local_diameter(w, R):
    # Precision on raw gradient, raw Frobenius-isometric Hessian.
    p = Polynomial([0,1]); f = w[0]*p**2+w[1]*p**2*(1-p)**2
    hi=expit(R)
    points=[.5,hi]+[z.real for z in f.deriv().roots() if abs(z.imag)<1e-10 and .5<=z.real<=hi]
    return max(f(z) for z in points)


def local_weights(R, h, d):
    # Minimize expected squared noise of g+H v at any fixed ||v||=h.
    A=d; B=(d+1)*h*h/2
    def obj(t):
        w=np.array([1.,np.exp(t)]);return local_diameter(w,R)*(A+B/w[1])
    res=minimize_scalar(obj,bounds=(-12,16),method='bounded',options={'xatol':1e-9})
    w=np.array([1.,np.exp(res.x)]);return w/local_diameter(w,R)


def basis(d,k):
    idx=np.array(list(it.combinations_with_replacement(range(d),k)))
    scale=np.sqrt([math.factorial(k)/math.prod(math.factorial(int(c)) for c in np.bincount(row,minlength=d)) for row in idx])
    return idx,scale


def moment(X,B):
    idx,scale=B;return (np.prod(X[:,idx],axis=-1)*scale).sum(axis=0)


def eval_moment(t,m,B):
    idx,scale=B;v=t[idx];a=m*scale;g=np.zeros(len(t))
    for j in range(idx.shape[1]): np.add.at(g,idx[:,j],a*np.prod(np.delete(v,j,axis=1),axis=1))
    return a@np.prod(v,axis=1),g


def sym_noise(d,rng):
    idx,scale=basis(d,2);H=np.zeros((d,d));v=rng.normal(size=len(idx))/scale
    H[idx[:,0],idx[:,1]]=v;H[idx[:,1],idx[:,0]]=v
    return H


def fit(fun,d,R,starts=None,center=None,h=None):
    constraints=[dict(type='ineq',fun=lambda t:R*R-t@t,jac=lambda t:-2*t)]
    if center is not None:
        constraints.append(dict(type='ineq',fun=lambda t:h*h-(t-center)@(t-center),jac=lambda t:-2*(t-center)))
    out=[minimize(fun,t,jac=True,method='SLSQP',constraints=constraints,options=dict(maxiter=200,ftol=1e-10)) for t in ([np.zeros(d)] if starts is None else starts)]
    ok=[o for o in out if np.isfinite(o.fun) and np.linalg.norm(o.x)<=R+1e-6 and (center is None or np.linalg.norm(o.x-center)<=h+1e-6)]
    if not ok: raise RuntimeError('no feasible fit')
    return min(ok,key=lambda o:o.fun).x


def trial(X,y,V,z,R,rho,N,beta,rng):
    n,d=X.shape;ridge=.02
    def loss(t):
        a=X@t
        return np.sum(np.logaddexp(0,a)-y*a)/N+ridge*t@t/2,X.T@(expit(a)-y)/N+ridge*t
    ref=fit(loss,d,R);out={}
    def record(k,t):
        a=V@t;out[k]=[float(np.sum((t-ref)**2)),float(np.mean(np.logaddexp(0,a)-z*a)),float(np.sum((t-beta)**2))]
    record('exact',ref)
    S=(2*y-1)@X;Bs={k:basis(d,k) for k in [2,4]};M={k:moment(X,B) for k,B in Bs.items()}
    noises=[rng.normal(size=d),*[rng.normal(size=len(M[k])) for k in [2,4]]]
    def poly(degree,budget,taylor=False):
        g=R*np.cos(np.pi*(np.arange(128)+.5)/128)
        c=Chebyshev.fit(g,np.logaddexp(g/2,-g/2),degree,domain=[-R,R]).convert(kind=Polynomial).coef
        if taylor:c=np.array([np.log(2),0,1/8])
        ks=list(range(2,degree+1,2));A=np.array([d/4,*[c[k]**2*k*(d+k-1)*R**(2*k-2) for k in ks]])
        # Exact add/remove D=sum(w); optimal independent weights sqrt(A)/sum sqrt(A).
        w=np.sqrt(A);w/=w.sum();s=S+noises[0]/np.sqrt(2*budget*w[0]);ms={k:M[k]+noises[i+1]/np.sqrt(2*budget*w[i+1]) for i,k in enumerate(ks)}
        def f(t):
            v=-s@t/(2*N)+ridge*t@t/2;grad=-s/(2*N)+ridge*t
            for k in ks:
                p,q=eval_moment(t,ms[k],Bs[k]);v+=c[k]*p/N;grad+=c[k]*q/N
            return v,grad
        return fit(f,d,R,[np.zeros(d),clip(4*s/N,R)])
    for degree in [2,4]:record(f'global{degree}',poly(degree,rho))
    # Public schedules; normalizer fixed, step size valid at n<=N (true in sim).
    def gd(budget,steps,mode):
        t=np.zeros(d);L=.25+ridge;eta=1/L;contraction=1-ridge/L
        alloc=contraction**np.arange(steps-1,-1,-1) if mode=='geometric' else np.ones(steps)
        alloc=alloc/alloc.sum()*budget;tail=[]
        for i,b in enumerate(alloc):
            grad=loss(t)[1]+rng.normal(size=d)*expit(np.linalg.norm(t))/N/np.sqrt(2*b)
            t=clip(t-eta*grad,R);tail.append(t.copy())
        return np.mean(tail[steps//2:],axis=0) if mode=='average' else t
    for steps in [10,40]:
        for mode in ['geometric','average']:record(f'gd{steps}-{mode}',gd(rho,steps,mode))
    # Same pilot noise across local splits, conditional on output. No private data used to select h.
    e=rng.normal(size=d);E=sym_noise(d,rng)
    for fraction in [.25,.5]:
        pilot=poly(2,rho*fraction,taylor=True);p=expit(X@pilot);G=X.T@(p-y);H=(X.T*(p*(1-p)))@X
        for hf in [.5,1.]:
            h=R*hf;budget=rho*(1-fraction);w=local_weights(np.linalg.norm(pilot),h,d)
            g=(G+e/np.sqrt(2*budget*w[0]))/N+ridge*pilot
            Hn=(H+E/np.sqrt(2*budget*w[1]))/N
            eig,U=np.linalg.eigh(Hn);Hn=(U*(np.maximum(eig,0)+ridge))@U.T
            def f(t):
                v=t-pilot;return g@v+v@Hn@v/2,g+Hn@v
            t=fit(f,d,R,[pilot],center=pilot,h=h)
            record(f'local-{fraction}-{hf}',t)
        # direct gradient-only correction with remainder of same budget (same pilot)
        b=rho*(1-fraction);g=(G+e*expit(np.linalg.norm(pilot))/np.sqrt(2*b))/N+ridge*pilot
        record(f'pilot-grad-{fraction}',clip(pilot-g/(.25+ridge),R))
    return out


def run(reps):
    rng=np.random.default_rng(392021);results=[]
    for n,d,R,rho in it.product([256,2048],[3,8],[1.,4.],[.1,1.]):
        agg={}
        for _ in range(reps):
            beta=rng.normal(size=d);beta*=.8*R/np.linalg.norm(beta)
            X=clip(rng.normal(size=(n+512,d))/np.sqrt(d));y=rng.binomial(1,expit(X@beta))
            res=trial(X[:n],y[:n],X[n:],y[n:],R,rho,n,beta,rng)
            for k,v in res.items():agg.setdefault(k,[]).append(v)
        results.append(dict(n=n,d=d,R=R,rho=rho,reps=reps,metrics={k:np.mean(v,axis=0).tolist() for k,v in agg.items()}))
    return results


def checks():
    rng=np.random.default_rng(142);worst=0.;maxgap=0.
    for R,d,h in it.product([0.,.2,1.,2.,4.],[2,8,30],[.25,1.,3.]):
        w=local_weights(R,h,d);p=rng.uniform(.5,expit(R),10000);q=w[0]*p*p+w[1]*(p*(1-p))**2
        assert q.max()<=1+1e-10;worst=max(worst,q.max())
        A=d;B=(d+1)*h*h/2;lower=np.max((np.sqrt(A*p*p)+np.sqrt(B*(p*(1-p))**2))**2)
        maxgap=max(maxgap,(A/w[0]+B/w[1])/lower)
    print('45 designs, 450000 random angle checks; max sensitivity',worst,'max upper/lower (sampled witness)',maxgap)

if __name__=='__main__':
    checks();result=run(int(sys.argv[1]) if len(sys.argv)>1 else 8)
    Path(__file__).with_name('local-results.json').write_text(json.dumps(result,indent=2)+'\n')
    for k in result[0]['metrics']:
        print(k,*[round(float(np.median([r['metrics'][k][0] for r in result if r['R']==R])),6) for R in [1.,4.]])
