"""Direct polynomial upper envelopes for conditional logistic log-MGFs."""
import itertools, json, sys
from pathlib import Path
import numpy as np
from numpy.polynomial import Chebyshev, Polynomial
from scipy.special import expit, logsumexp
from scipy.stats import norm


def f(t):
    t=np.asarray(t,dtype=float)
    return np.divide(np.tanh(t/2),2*t,out=np.full_like(t,.25),where=t!=0)


def approx(R,m):
    t=R*np.cos(np.pi*(np.arange(256)+.5)/256)
    p=Chebyshev.fit(t,f(t),2*m-2,domain=[-R,R]).convert(kind=Polynomial).coef[::2]
    s=np.linspace(0,R,32769); k=2*np.arange(1,m)
    lip=1/(12*np.sqrt(3))+np.sum(k*np.abs(p[1:])*R**(k-1))
    return p, np.max(np.abs(f(s)-np.polynomial.polynomial.polyval(s*s,p)))+lip*R/(2*(len(s)-1))


def tilt_coeff(theta,a,m):
    # [log cosh((theta+a)x/2)-log cosh(theta*x/2)]/x^2.
    x=np.cos(np.pi*(np.arange(128)+.5)/128)
    def b(v,x): return np.logaddexp(v*x/2,-v*x/2)-np.log(2)
    def delta(x): return (b(theta+a,x)-b(theta,x))/x**2
    p=Chebyshev.fit(x,delta(x),2*m-2,domain=[-1,1]).convert(kind=Polynomial).coef[::2]
    s=np.linspace(0,1,4097); actual=np.r_[((theta+a)**2-theta**2)/8,delta(s[1:])]
    # derivative bound from integral of v*f(v*x) between theta and theta+a.
    lip=abs((theta+a)**3-theta**3)/(36*np.sqrt(3))+np.sum(2*np.arange(1,m)*np.abs(p[1:]))
    err=max(0.,np.max(actual-np.polynomial.polynomial.polyval(s*s,p))+lip/(2*(len(s)-1)))+1e-10
    p[0]+=err
    return p


def build(theta,bets,R,m):
    p,eta=approx(R,m); t=theta[:,None]; a=bets[None,:]; k=2*np.arange(m)+1
    co=np.zeros((len(theta),len(bets),m+1)); co[:,:,0]=a
    co[:,:,1:]=-a[:,:,None]*t[:,:,None]**k*p
    co[:,:,1]-=np.abs(a)*eta*np.abs(t)+a*a/8
    tilt=np.zeros_like(co);tilt[:,:,0]=a
    for i,v in enumerate(theta):
        for j,b in enumerate(bets):tilt[i,j,1:]=-tilt_coeff(v,b,m)
    return co,tilt


def direct(theta,Z,sd,R,m,mode,alpha=.05,delta=.01):
    # Fixed candidate two-sided tail bound. Union bound: noisy upper envelope
    # need not be independent of the approximate score.
    p,eta=approx(R,m); power=theta[:,None]**(2*np.arange(m)+1)
    coeff=np.column_stack([np.ones(len(theta)),-power*p])
    score=Z@coeff.T; noisevar=sd**2*np.sum(coeff**2,axis=1)
    G=np.maximum(0,Z[:,1]+sd*norm.ppf(1-delta/(2 if mode=='bernstein' else 1)))[:,None]
    bias=eta*np.abs(theta)*G; t=np.log(2/(alpha-delta))
    if mode=='hoeffding':
        threshold=bias+np.sqrt(2*(G/4+noisevar)*t)
    else:
        # Upper polynomial envelope for logistic variance, multiplied by x^2.
        x=R*np.cos(np.pi*(np.arange(256)+.5)/256)
        v=lambda x: expit(x)*expit(-x)
        b=Chebyshev.fit(x,v(x),2*m-2,domain=[-R,R]).convert(kind=Polynomial).coef[::2]
        grid=np.linspace(0,R,32769); k=2*np.arange(1,m)
        lip=1/(6*np.sqrt(3))+np.sum(k*np.abs(b[1:])*R**(k-1))
        err=max(0,np.max(v(grid)-np.polynomial.polynomial.polyval(grid**2,b))+lip*R/(2*(len(grid)-1)))
        vc=theta[:,None]**(2*np.arange(m))*b;vc[:,0]+=err
        V=np.maximum(0,Z[:,1:]@vc.T+norm.ppf(1-delta/2)*sd*np.linalg.norm(vc,axis=1))
        threshold=bias+np.sqrt(2*(V+noisevar)*t)+t/3
    return np.abs(score)<=threshold


def main(reps=300):
    rng=np.random.default_rng(209); rows=[]
    for R,m,N in itertools.product([1.,4.],[1,2,4],[128,1024]):
        truth=.8*R; theta=np.r_[truth,np.linspace(-R,R,101)]; bets=2/np.sqrt(N)*np.r_[.25,.5,1,2,4,8,-.25,-.5,-1,-2,-4,-8]
        co,tilt=build(theta,bets,R,m)
        for rho,scale in itertools.product([.1,1.],[.35,1.]):
            sd=np.sqrt((.25+m)/(2*rho)); Z=[]
            for _ in range(reps):
                n=rng.poisson(N);x=rng.uniform(-scale,scale,n);y=rng.binomial(1,expit(truth*x))
                Z.append(np.r_[x@(y-.5),[np.sum(x**(2*k)) for k in range(1,m+1)]]+rng.normal(size=m+1)*sd)
            Z=np.array(Z);metrics={}
            for key,C in [('gram',co),('tilt',tilt)]:
                val=np.einsum('rk,ijk->rij',Z,C)-.5*sd**2*np.sum(C*C,axis=-1)
                accept=logsumexp(val,axis=-1)-np.log(len(bets))<np.log(20)
                metrics[key]=dict(coverage=float(accept[:,0].mean()),width=float(np.mean(np.trapezoid(accept[:,1:].astype(float),dx=1/100,axis=1))),full=float(accept[:,1:].all(axis=1).mean()))
            for mode in ['hoeffding','bernstein']:
                accept=direct(theta,Z,sd,R,m,mode)
                metrics[mode]=dict(coverage=float(accept[:,0].mean()),width=float(np.mean(np.trapezoid(accept[:,1:].astype(float),dx=1/100,axis=1))),full=float(accept[:,1:].all(axis=1).mean()))
            rows.append(dict(R=R,m=m,N=N,rho=rho,scale=scale,reps=reps,metrics=metrics))
        print('done',R,m,N,flush=True)
    return rows


if __name__=='__main__':
    rows=main(int(sys.argv[1]) if len(sys.argv)>1 else 300)
    Path(__file__).with_name('tilt-results.json').write_text(json.dumps(rows,indent=2)+'\n')
    for key in ['gram','tilt','hoeffding','bernstein']:
        print(key,{k:np.mean([r['metrics'][key][k] for r in rows]) for k in ['coverage','width','full']},'min coverage',min(r['metrics'][key]['coverage'] for r in rows))
    print('width wins',sum(r['metrics']['tilt']['width']<r['metrics']['gram']['width'] for r in rows))
    for R in [1.,4.]:
        for m in [1,2,4]:
            print(R,m,[(k,np.mean([r['metrics'][k]['width'] for r in rows if r['R']==R and r['m']==m])) for k in ['gram','tilt','hoeffding','bernstein']])
