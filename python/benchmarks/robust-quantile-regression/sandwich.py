"""Ideal Gaussian Huber one-step sandwich study; fixed nominal fold sizes."""
import json
import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm
from sklearn.datasets import load_diabetes


def sym(z,d):
    i,j=np.triu_indices(d);m=np.zeros((d,d));m[i,j]=z/np.where(i==j,1,np.sqrt(2));m[j,i]=m[i,j];return m


def moments(x,y,b):
    r=y-x@b;a=np.clip(r,-1,1);w=(np.abs(r)<1).astype(float)
    return x.T@a,(x.T*w)@x,(x.T*(a*a))@x


def invfloor(H,n,d):
    e,V=np.linalg.eigh(H);return (V/np.maximum(e,.03*n/d))@V.T


def pilot(x,y,n,rho,rng):
    d=x.shape[1];b=np.zeros(d);steps=8
    for _ in range(steps):
        r=y-x@b;a=np.clip(r,-1,1);w=1/np.maximum(1,np.abs(r));sd=np.sqrt(steps/rho)
        S=x.T@a+sd*rng.normal(size=d);G=(x.T*w)@x+sd*sym(rng.normal(size=d*(d+1)//2),d)
        v=invfloor(G,n,d)@S;v*=min(1,np.sqrt(d)/max(np.linalg.norm(v),1e-20));b+=v;b*=min(1,4*np.sqrt(d)/max(np.linalg.norm(b),1e-20))
    return b


def oracle(x,y):
    def obj(b):
        r=y-x@b;a=np.clip(r,-1,1);return np.mean(np.where(abs(r)<=1,.5*r*r,abs(r)-.5)),-x.T@a/len(x)
    return minimize(obj,np.zeros(x.shape[1]),jac=True,method='BFGS',options={'gtol':1e-9}).x


def methods(x,y,b,n,rho,rng):
    d=len(b);m=d*(d+1)//2;S,H,M=moments(x,y,b)
    z=rng.normal(size=d);h,t,u=[sym(rng.normal(size=m),d) for _ in range(3)];sd=1/np.sqrt(rho)
    # Same score and bread draws in fixed marginal pair.
    yield 'contrast', S+sd*z,H+sd*h,M+sd*(h+t),1/rho
    yield 'complement',S+sd*z,H+sd*h,M+sd*(h+t-u),1/rho
    # Earlier joint precision P=.5 [[1,-.5],[-.5,1]], score lambda=.5.
    yield 'joint',S+sd*z,H+sd*np.sqrt(4/3)*h,M+sd*np.sqrt(4/3)*(.5*h+np.sqrt(.75)*t),1/rho
    sd3=np.sqrt(1.5/rho)
    yield 'independent',S+sd3*z,H+sd3*h,M+sd3*t,1.5/rho
    yield 'nonprivate_local',S,H,M,0.


def fit(S,H,M,sv,b,n,center):
    d=len(b);A=invfloor(H,n,d);est=b+A@S
    if center: M=M-(np.outer(S,S)-sv*np.eye(d))/n
    e,V=np.linalg.eigh(M);M=(V*np.maximum(e,0))@V.T
    cov=A@(M+sv*np.eye(d))@A;rad=norm.ppf(.975)*np.sqrt(np.maximum(np.diag(cov),0))
    return est,rad


def data(n,d,kind,rng):
    z=rng.normal(size=(n,d-1));z/=np.maximum(np.linalg.norm(z,axis=1)[:,None],1e-20)
    x=np.column_stack((np.ones(n),z))/np.sqrt(2);beta=np.ones(d);beta[0]=.5
    e=rng.standard_t(2,n) if kind=='heavy' else rng.normal(size=n)
    if kind=='hetero':e*=.3+2*abs(z[:,0])*np.sqrt(d-1)
    if kind=='contam':e+=rng.choice([-12.,0.,12.],n,p=[.05,.9,.05])
    if kind=='leverage':
        bad=rng.random(n)<.2;x[bad,1:]=0;x[bad,1]=1/np.sqrt(2);e[bad]*=5
    return x,x@beta+e,beta


def synthetic(reps=40):
    rng=np.random.default_rng(20261128);rows=[]
    for n in (400,2000):
        for d in (4,16):
            for kind in ('normal','heavy','hetero','contam','leverage'):
                for rho in (.1,1.):
                    out={};bread=[]
                    for _ in range(reps):
                        x,y,beta=data(n,d,kind,rng);xp,yp,_=data(n//2,d,kind,rng);b=pilot(xp,yp,n//2,rho,rng)
                        for name,S,H,M,sv in methods(x,y,b,n,rho,rng):
                            for cent in (False,True):
                                est,rad=fit(S,H,M,sv,b,n,cent);key=name+('_centered' if cent else '')
                                out.setdefault(key,[]).append([np.mean((est-beta)**2),float(abs(est[1]-beta[1])<=rad[1]),2*rad[1],np.mean(abs(est-beta)<=rad)])
                        ref=oracle(x,y);S,H,M=moments(x,y,ref);est,rad=fit(S,H,M,0.,ref,n,False);out.setdefault('nonprivate_refit',[]).append([np.mean((est-beta)**2),float(abs(est[1]-beta[1])<=rad[1]),2*rad[1],np.mean(abs(est-beta)<=rad)])
                    rows.append(dict(n=n,d=d,design=kind,rho=rho,metrics={k:np.mean(v,axis=0).tolist() for k,v in out.items()}))
    return rows


def gradient(x,y,b,n,rho,rng,steps=24):
    d=len(b);b=b.copy();sd=np.sqrt(steps/(2*rho));pre=np.r_[1.5,np.full(d-1,12.)]
    for _ in range(steps):
        a=np.clip(y-x@b,-1,1);s=x.T@a+sd*rng.normal(size=d)
        b+=pre*(s/n-.01*b);b*=min(1,4*np.sqrt(d)/max(np.linalg.norm(b),1e-20))
    return b


def public(reps=100):
    # Entire source is public. Fixed preprocessing constants are benchmark choices;
    # scaled=True is the published sklearn standardization, not a private preprocessing step.
    X,y=load_diabetes(return_X_y=True);z=8*X;z/=np.maximum(1,np.linalg.norm(z,axis=1))[:,None];X=np.column_stack((np.ones(len(X)),z))/np.sqrt(2);y=(y-150)/100
    rng=np.random.default_rng(42);rows=[]
    for rho in (.1,1.):
        for contam in (False,True):
            out={}
            for _ in range(reps):
                ids=rng.permutation(len(X));p,e,t=ids[:147],ids[147:368],ids[368:];yp=y[p].copy();ye=y[e].copy()
                if contam:
                    yp+=rng.choice([-6.,0.,6.],len(p),p=[.05,.9,.05]);ye+=rng.choice([-6.,0.,6.],len(e),p=[.05,.9,.05])
                b=pilot(X[p],yp,len(p),rho,rng)
                fits={'pilot':b,'nonprivate_refit':oracle(X[np.r_[p,e]],np.r_[yp,ye]),'gradient_full':gradient(X[np.r_[p,e]],np.r_[yp,ye],np.zeros(len(b)),len(p)+len(e),rho,rng),'gradient_split':gradient(X[e],ye,b,len(e),rho,rng)}
                for name,S,H,M,sv in methods(X[e],ye,b,len(e),rho,rng):
                    fits[name]=fit(S,H,M,sv,b,len(e),False)[0]
                    if name=='contrast':
                        delta=fits[name]-b;fits['contrast_trust']=b+delta*min(1,1/max(np.linalg.norm(delta),1e-20))
                for name,est in fits.items():
                    err=100*(X[t]@est-y[t]);out.setdefault(name,[]).append([np.sqrt(np.mean(err**2)),np.mean(abs(err))])
            rows.append(dict(rho=rho,contam=contam,metrics={k:np.mean(v,axis=0).tolist() for k,v in out.items()}))
    return rows


if __name__=='__main__':print(json.dumps(dict(synthetic=synthetic(),public=public()),indent=2))
