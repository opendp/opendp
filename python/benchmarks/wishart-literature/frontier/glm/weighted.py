"""Ideal arithmetic; fixed-size row replacement, bounded unit features."""
import itertools as it
import json
import math
from pathlib import Path
import sys
import numpy as np
from numpy.polynomial import Chebyshev, Polynomial
from scipy.optimize import minimize
from scipy.special import expit


def clip(x):
    return x / np.maximum(1., np.linalg.norm(x, axis=-1, keepdims=True))


def rows(c, ks, endpoints):
    c = np.asarray(c)
    return np.concatenate([np.stack([a*a+b*b-2*a*b*c, *[2*(1-c**k) for k in ks]], axis=-1) for a,b in it.product(endpoints, repeat=2)])


def diameter(w, ks, endpoints):
    p = sum((2*v*(Polynomial([1])-Polynomial([0,1])**k) for k,v in zip(ks,w[1:])), Polynomial([0]))
    ans = 0.
    for a,b in it.product(endpoints, repeat=2):
        q = p + w[0]*Polynomial([a*a+b*b,-2*a*b])
        c = [-1.,1.] + [z.real for z in q.deriv().roots() if abs(z.imag)<1e-8 and -1<=z.real<=1]
        ans = max(ans, max(q(z) for z in c))
    return ans


def designs(coeff, ks, endpoints, L, d, R):
    A = np.array([L*L*d, *[coeff[k]**2*k*(d+k-1)*R**(2*k-2) for k in ks]])
    iso = np.ones(len(A)); iso /= diameter(iso,ks,endpoints)
    C = rows(np.linspace(-1,1,257),ks,endpoints)
    a = A/A.sum()
    result = minimize(lambda w: np.sum(a/w), iso, jac=lambda w:-a/w**2,
                      bounds=[(1e-10,None)]*len(A), method='SLSQP',
                      constraints=[dict(type='ineq',fun=lambda w:1-C@w,jac=lambda w:-C)],
                      options=dict(ftol=1e-10,maxiter=300))
    if not result.success: raise RuntimeError(result.message)
    opt = result.x / diameter(result.x,ks,endpoints)
    dual = np.max(np.sum(np.sqrt(C*A),axis=1)**2)
    out = {'iso':iso,'opt':opt}
    if all(k%2==0 for k in ks):
        v=np.sqrt(A[1:]/np.array(ks)); v/=np.dot(ks,v)
        w=np.r_[1.,v]; out['free']=w/diameter(w,ks,endpoints)
    return out, dict(ratio=float(np.sum(A/opt)/np.sum(A/iso)), lower=float(dual), upper=float(np.sum(A/opt)))


def basis(d,k):
    idx=np.array(list(it.combinations_with_replacement(range(d),k)))
    scale=np.sqrt([math.factorial(k)/math.prod(math.factorial(int(c)) for c in np.bincount(row,minlength=d)) for row in idx])
    return idx,scale


def fit(fun,d,R,starts):
    con=dict(type='ineq',fun=lambda t:R*R-t@t,jac=lambda t:-2*t)
    res=[minimize(fun,t,jac=True,method='SLSQP',constraints=[con],options=dict(maxiter=180,ftol=1e-9)) for t in starts]
    good=[o for o in res if np.isfinite(o.fun) and np.linalg.norm(o.x)<=R+1e-6]
    if not good: raise RuntimeError('no feasible fit')
    return min(good,key=lambda o:o.fun).x


def run(reps):
    rng=np.random.default_rng(62192); output=[]
    for family,n,d,R,rho in it.product(['logistic','poisson'],[256,2048],[3,6],[1.,3.],[.2,1.]):
        Y=1 if family=='logistic' else 6
        b=(lambda t:np.logaddexp(0,t)) if family=='logistic' else np.exp
        bp=expit if family=='logistic' else np.exp
        ridge=.02; methods={}; diagnostics={}
        for degree in [2,4]:
            grid=R*np.cos(np.pi*(np.arange(128)+.5)/128)
            c=Chebyshev.fit(grid,b(grid),degree,domain=[-R,R]).convert(kind=Polynomial).coef
            if family=='logistic': c[1]=.5; c[3:4]=0
            ks=[k for k in range(2,degree+1) if abs(c[k])>1e-12]
            L=max(abs(c[1]),abs(c[1]-Y)); endpoints=[c[1]/L,(c[1]-Y)/L]
            w,diag=designs(c,ks,endpoints,L,d,R); diagnostics[str(degree)]=diag
            methods[degree]=(c,ks,L,w,{k:basis(d,k) for k in ks})
        losses={}
        def record(key,t,ref,V,z):
            a=V@t; losses.setdefault(key,[]).append([float(np.sum((t-ref)**2)),float(np.mean(b(a)-z*a))])
        for _ in range(reps):
            beta=rng.normal(size=d); beta*=.8*R/np.linalg.norm(beta)
            X=clip(rng.normal(size=(n+512,d))/np.sqrt(d))
            y=rng.binomial(1,bp(X@beta)) if family=='logistic' else rng.poisson(bp(X@beta))
            X,V=X[:n],X[n:]; y,z=np.minimum(y[:n],Y),y[n:]
            def loss(t):
                a=X@t; return np.mean(b(a)-y*a)+ridge*t@t/2, X.T@(bp(a)-y)/n+ridge*t
            ref=fit(loss,d,R,[np.zeros(d)]); record('exact',ref,ref,V,z)
            G=1. if family=='logistic' else max(Y,np.exp(R)); smooth=ridge+(.25 if family=='logistic' else np.exp(R))
            for steps in [10,100]:
                t=np.zeros(d)
                for _ in range(steps):
                    g=loss(t)[1]+rng.normal(size=d)*2*G/n*np.sqrt(steps/(2*rho))
                    t=R*clip((t-g/smooth)/R)
                record(f'gd{steps}',t,ref,V,z)
            for degree,(c,ks,L,weights,Bs) in methods.items():
                moments=[(c[1]-y)@X/L,*[(np.prod(X[:,idx],axis=-1)*scale).sum(axis=0) for idx,scale in Bs.values()]]
                noises=[rng.normal(size=len(m)) for m in moments]
                def solve(ms):
                    def f(t):
                        val=L*ms[0]@t/n+ridge*t@t/2; grad=L*ms[0]/n+ridge*t
                        for k,m in zip(ks,ms[1:]):
                            idx,scale=Bs[k]; v=t[idx]; a=c[k]*m*scale/n
                            val+=a@np.prod(v,axis=1)
                            for j in range(k): np.add.at(grad,idx[:,j],a*np.prod(np.delete(v,j,axis=1),axis=1))
                        return val,grad
                    return fit(f,d,R,[np.zeros(d),R*clip(-L*ms[0]/(n*R))])
                record(f'p{degree}-oracle',solve(moments),ref,V,z)
                for key,w in weights.items():
                    ms=[m+e/np.sqrt(2*rho*v) for m,e,v in zip(moments,noises,w)]
                    record(f'p{degree}-{key}',solve(ms),ref,V,z)
        output.append(dict(family=family,n=n,d=d,R=R,rho=rho,reps=reps,design=diagnostics,metrics={k:np.mean(v,axis=0).tolist() for k,v in losses.items()}))
    return output


if __name__=='__main__':
    data=run(int(sys.argv[1]) if len(sys.argv)>1 else 4)
    Path(__file__).with_name('weighted-results.json').write_text(json.dumps(data,indent=2)+'\n')
    for family in ['logistic','poisson']:
        rr=[r for r in data if r['family']==family]
        print(family)
        for k in rr[0]['metrics']:
            print(k,*(round(float(np.median([r['metrics'][k][0] for r in rr if r['R']==R])),5) for R in [1.,3.]))
        for degree in ['2','4']:
            print('ratio',degree, np.median([r['design'][degree]['ratio'] for r in rr]),'max gap',max(r['design'][degree]['upper']/r['design'][degree]['lower'] for r in rr))
