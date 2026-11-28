"""Research-only fixed-marginal logistic Hessian extension; ideal add/remove."""
import itertools as it
import json
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit
from local import clip, fit, sym_noise, local_weights


def envelope(R, gamma, n=2048):
    # u=1+v. Bound numerator/u and denominator/u separately per interval.
    a=expit(-R); p0=expit(R)
    lo=np.arange(n)*2/n; hi=lo+2/n
    pl=expit(R*(1-lo)); ph=expit(R*(1-hi))
    bl=1-pl; bh=1-ph
    def E(u):
        return np.divide(np.expm1(R*u),u,out=np.full_like(u,R),where=u!=0)
    el,eh=E(lo),E(hi)
    dl,dh=a*ph*el,a*pl*eh
    v0,v1=lo-1,hi-1
    v2=np.maximum(v0*v0,v1*v1)
    # D=(p0-p)/u is in [dl,dh]; b=1-p in [bl,bh].
    ab=np.maximum(np.abs(bl-dh),np.abs(bh-dl))
    cross=np.max(np.abs(np.stack([bl*v0+gamma,bl*v1+gamma,bh*v0+gamma,bh*v1+gamma])),axis=0)
    num=v2*hi*ab**2+2*cross**2*(2-lo)+bh**2*hi*(2-lo)**2
    den=a*el*(2+a*np.expm1(R*lo))
    return float(np.max(num/den))


def ratio(R,gamma,u):
    a=expit(-R);p=expit(R*(1-u));b=1-p;v=u-1
    E=np.divide(np.expm1(R*u),u,out=np.full_like(u,R),where=u!=0)
    D=a*p*E
    return (v*v*u*(b-D)**2+2*(b*v+gamma)**2*(2-u)+b*b*u*(2-u)**2)/(a*E*(2+a*np.expm1(R*u)))


def repair_fit(g,H,pilot,R,h,N,ridge):
    eig,U=np.linalg.eigh(H/N);H=(U*(np.maximum(eig,0)+ridge))@U.T
    g=g/N+ridge*pilot
    def fun(t):
        v=t-pilot;return g@v+v@H@v/2,g+H@v
    return fit(fun,len(pilot),R,[pilot],center=pilot,h=h)


def Cmap(g,e,a,gamma):
    s=e@g;w=g-s*e
    return a*s*np.outer(e,e)+gamma*(np.outer(e,w)+np.outer(w,e))


def trial(N,d,R,rho,ridge,rng):
    beta=rng.normal(size=d);beta*=.8*R/np.linalg.norm(beta)
    X=clip(rng.normal(size=(N+512,d))/np.sqrt(d));y=rng.binomial(1,expit(X@beta));X,V=X[:N],X[N:];y,z=y[:N],y[N:]
    def loss(t):
        b=X@t;return np.mean(np.logaddexp(0,b)-y*b)+ridge*t@t/2,X.T@(expit(b)-y)/N+ridge*t
    ref=fit(loss,d,R);out={}
    def rec(k,t):
        b=V@t;out[k]=[float(np.sum((t-ref)**2)),float(np.sum((t-beta)**2)),float(np.mean(np.logaddexp(0,b)-z*b))]
    # At zero, use exact local joint calibration, not a quartic approximation.
    w=local_weights(0,R,d);e0=rng.normal(size=d);E0=sym_noise(d,rng)
    pilot=repair_fit(X.T@(.5-y)+e0/np.sqrt(2*.25*rho*w[0]),X.T@X/4+E0/np.sqrt(2*.25*rho*w[1]),np.zeros(d),R,R,N,ridge)
    rec('pilot',pilot);r=np.linalg.norm(pilot);p=expit(X@pilot);G=X.T@(p-y);H=(X.T*(p*(1-p)))@X
    h=R/2;b=.75*rho;e=rng.normal(size=d);E=sym_noise(d,rng)
    w=local_weights(r,h,d);rec('joint',repair_fit(G+e/np.sqrt(2*b*w[0]),H+E/np.sqrt(2*b*w[1]),pilot,R,h,N,ridge))
    p0=expit(r);ng=e*p0/np.sqrt(2*b)
    rec('gradient',clip(pilot-(G/N+ridge*pilot+ng/N)/(.25+ridge),R))
    for key,factor in [('axial',0.),('cross',1.)]:
        if r<1e-6: # public-output-dependent fallback, no division by zero
            rec(key,repair_fit(G+e/np.sqrt(2*b*w[0]),H+E/np.sqrt(2*b*w[1]),pilot,R,h,N,ridge));continue
        a=expit(-r);gamma=a*factor;M=envelope(r,gamma)
        nh=Cmap(ng,pilot/r,a,gamma)+E*p0*np.sqrt(M/(2*b))
        rec(key,repair_fit(G+ng,H+nh,pilot,R,h,N,ridge))
    return out,r


def checks():
    for R in [.1,.5,1.,2.,4.]:
        a=expit(-R);u=np.linspace(0,2,100001)
        vals=[]
        for gamma in [0.,a]:
            M=envelope(R,gamma);m=ratio(R,gamma,u).max();assert m<=M+1e-10
            vals.extend([m,M])
        print('bound',R,*vals,flush=True)
    rng=np.random.default_rng(19);z=clip(rng.normal(size=(100000,4)));z*=rng.random((len(z),1))**.25
    v=z[:,0];r2=np.sum(z*z,axis=1);w2=r2-v*v
    for R in [.1,.5,1.,2.,4.]:
        a=expit(-R);p=expit(-R*v);b=1-p
        for gamma in [0.,a]:
            n=p*p*(v*v*(b*v+a)**2+2*(b*v+gamma)**2*w2+b*b*w2*w2)
            assert np.all(n<=envelope(R,gamma)*(expit(R)**2-p*p*r2)+1e-12)
    print('one million ball inequalities passed',flush=True)


def run(reps):
    rng=np.random.default_rng(3191);rows=[]
    for N,d,R,rho,ridge in it.product([256,2048],[3,8],[1.,4.],[.1,1.],[.005,.02]):
        agg={};rs=[]
        for _ in range(reps):
            o,r=trial(N,d,R,rho,ridge,rng);rs.append(r)
            for k,v in o.items():agg.setdefault(k,[]).append(v)
        rows.append(dict(N=N,d=d,R=R,rho=rho,ridge=ridge,reps=reps,pilot_norm=float(np.mean(rs)),metrics={k:np.mean(v,axis=0).tolist() for k,v in agg.items()}))
    return rows

if __name__=='__main__':
    checks();rows=run(int(sys.argv[1]) if len(sys.argv)>1 else 12)
    Path(__file__).with_name('extension-fit-results.json').write_text(json.dumps(rows,indent=2)+'\n')
    for R,ridge in it.product([1.,4.],[.005,.02]):
        a=[r for r in rows if r['R']==R and r['ridge']==ridge]
        print('results',R,ridge,[(k,round(float(np.median([r['metrics'][k][0] for r in a])),6)) for k in a[0]['metrics']])
    for k in ['axial','cross','gradient']:
        print(k,'wins vs joint',sum(r['metrics'][k][0]<r['metrics']['joint'][0] for r in rows))
    print('cross wins vs axial',sum(r['metrics']['cross'][0]<r['metrics']['axial'][0] for r in rows))
