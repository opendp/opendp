"""Reusable scalar logistic confidence sets, ideal add/remove Gaussian release."""
import itertools
import json
from pathlib import Path
import sys

import numpy as np
from numpy.polynomial import Chebyshev, Polynomial
from scipy.special import expit, logsumexp


def quotient(t):
    t = np.asarray(t, dtype=float)
    return np.divide(np.tanh(t / 2), 2*t, out=np.full_like(t, .25), where=t != 0)


def approx(R, degree):
    # fit even divided-difference polynomial, not the likelihood itself
    t = R*np.cos(np.pi*(np.arange(256)+.5)/256)
    a = Chebyshev.fit(t, quotient(t), degree-2, domain=[-R,R]).convert(kind=Polynomial).coef[::2]
    s = np.linspace(0, R, 32769)
    err = np.max(np.abs(quotient(s)-np.polynomial.polynomial.polyval(s*s,a)))
    # quotient'(t)=integral_0^1 u*sigmoid''(ut)du; abs <= 1/(12 sqrt(3)).
    # Derivative polynomial bound by triangle inequality. Grid spacing/2 covers domain.
    k = 2*np.arange(1,len(a))
    lip = 1/(12*np.sqrt(3)) + np.sum(k*np.abs(a[1:])*R**(k-1))
    return a, float(err+lip*R/(2*(len(s)-1)))


def loge(theta, Z, a, eta, sd, bets, mode):
    # rows theta; release coordinates (signed sum/2, count, x^2, x^4,...)
    theta=np.atleast_1d(theta); bet=np.r_[bets,-bets]
    coeff=np.zeros((len(theta),len(bet),len(sd)))
    coeff[:,:,0]=bet
    powers=theta[:,None]**(2*np.arange(len(a))+1)
    coeff[:,:,2:]=-bet[None,:,None]*powers[:,None,:]*a[None,None,:]
    # bias bounds and conditional Hoeffding range penalty
    penalty=bet[None,:]**2/8+np.abs(bet[None,:])*eta*np.abs(theta[:,None])
    if mode=='energy':coeff[:,:,2]-=penalty
    elif mode=='count':coeff[:,:,1]-=penalty
    elif mode=='ignore':coeff[:,:,2]-=bet[None,:]**2/8
    else:raise ValueError(mode)
    v=coeff@Z-.5*np.sum((coeff*sd)**2,axis=-1)
    return logsumexp(v,axis=-1)-np.log(len(bet))


def run(reps=1000):
    rng=np.random.default_rng(141283); rows=[]; alpha=.05
    for R,degree,N,rho,scale in itertools.product([1.,4.],[2,4,8],[128,1024],[.1,1.],[.35,1.]):
        a,eta=approx(R,degree); truth=.8*R; grid=np.linspace(-R,R,201); theta=np.r_[truth,grid]
        bets=2/np.sqrt(N)*np.array([.25,.5,1,2,4,8]); modes=['count','energy','ignore']
        # Each row contribution (x(y-.5),1,x^2,...), max at |x|=1.
        # Release all blocks with equal noise, identical for each test.
        sd=np.full(2+len(a),np.sqrt((1.25+len(a))/(2*rho)))
        stats={k:[] for k in modes}
        # Precompute linear functionals; one matrix multiplication for all trials.
        bet=np.r_[bets,-bets]; B={}; offsets={}
        for mode in modes:
            co=np.zeros((len(theta),len(bet),len(sd)));co[:,:,0]=bet
            co[:,:,2:]=-bet[None,:,None]*(theta[:,None]**(2*np.arange(len(a))+1))[:,None,:]*a[None,None,:]
            pen=bet[None,:]**2/8+np.abs(bet[None,:])*eta*np.abs(theta[:,None])
            if mode=='energy':co[:,:,2]-=pen
            elif mode=='count':co[:,:,1]-=pen
            else:co[:,:,2]-=bet[None,:]**2/8
            B[mode]=co.reshape(-1,len(sd));offsets[mode]=.5*np.sum((co*sd)**2,axis=-1)
        Z=[]
        for _ in range(reps):
            n=rng.poisson(N);x=rng.uniform(-scale,scale,n);y=rng.binomial(1,expit(x*truth))
            z=np.r_[np.sum(x*(y-.5)),n,[np.sum(x**k) for k in range(2,degree+1,2)]]
            Z.append(z+rng.normal(size=len(z))*sd)
        Z=np.array(Z)
        for mode in modes:
            values=(Z@B[mode].T).reshape(reps,len(theta),len(bet))-offsets[mode]
            accept=logsumexp(values,axis=-1)-np.log(len(bet))<np.log(1/alpha)
            stats[mode]=dict(coverage=float(accept[:,0].mean()),width=float(2*R*np.mean(np.trapezoid(accept[:,1:].astype(float),dx=1/(len(grid)-1),axis=-1))),full=float(accept[:,1:].all(axis=-1).mean()),empty=float((~accept[:,1:].any(axis=-1)).mean()))
        rows.append(dict(R=R,degree=degree,N=N,rho=rho,scale=scale,reps=reps,eta=eta,stats=stats))
    return rows


def checks():
    for R,degree in itertools.product([1.,4.],[2,4,8]):
        a,eta=approx(R,degree); t=np.linspace(-R,R,100001)
        assert np.max(np.abs(quotient(t)-np.polynomial.polynomial.polyval(t*t,a))) <= eta
        print('approx',R,degree,eta)
    a,eta=approx(4.,4);z=np.array([10.,100.,30.,12.]);sd=np.ones(4)*2
    for mode in ['energy','count','ignore']:
        val=loge(np.array([0.,2.]),z,a,eta,sd,np.array([.1,.2]),mode)
        assert np.isfinite(val).all()


def stress():
    rng=np.random.default_rng(93001);R=4.;degree=2;a,eta=approx(R,degree);theta=.8*R;N=16384;rho=1.
    sd=np.full(2+len(a),np.sqrt((1.25+len(a))/(2*rho)))
    bets=2/np.sqrt(N)*np.array([.25,.5,1,2,4,8])
    rates={m:0 for m in ['count','energy','ignore']}
    for _ in range(500):
        n=rng.poisson(N);x=rng.uniform(-.35,.35,n);y=rng.binomial(1,expit(x*theta))
        Z=np.r_[np.sum(x*(y-.5)),n,np.sum(x*x)]+rng.normal(size=3)*sd
        for m in rates:rates[m]+=bool(loge(theta,Z,a,eta,sd,bets,m)[0]<np.log(20))
    return {m:v/500 for m,v in rates.items()}


if __name__=='__main__':
    checks(); rows=run(int(sys.argv[1]) if len(sys.argv)>1 else 500)
    Path(__file__).with_name('inference-results.json').write_text(json.dumps(rows,indent=2)+'\n')
    for R,degree,scale in itertools.product([1.,4.],[2,4,8],[.35,1.]):
        rr=[r for r in rows if (r['R'],r['degree'],r['scale'])==(R,degree,scale)]
        print(R,degree,scale,*[(m,round(float(np.mean([r['stats'][m]['coverage'] for r in rr])),4),round(float(np.mean([r['stats'][m]['width']/(2*R) for r in rr])),4),round(float(np.mean([r['stats'][m]['full'] for r in rr])),4)) for m in ['count','energy','ignore']])
    for m in ['count','energy','ignore']:
        r=min(rows,key=lambda r:r['stats'][m]['coverage']);print('min',m,r)
    print('large-N approximation-bias stress',stress())
