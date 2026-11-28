import json
import time
import numpy as np
from scipy.linalg import eigh
from sklearn.datasets import load_diabetes


def category(rng,d,n,rho,reps=24):
    out={k:[] for k in ('dense-projected','structured','nonprivate')}
    for _ in range(reps):
        mu=rng.uniform(-.8,.8,d); j=rng.integers(d,size=n)
        y=2*(rng.random(n)<(1+mu[j])/2)-1
        c=np.bincount(j,minlength=d); b=np.bincount(j,weights=y,minlength=d)
        z=rng.normal(size=d); z-=z.mean(); w=rng.normal(size=d)
        for name,sd in [('dense-projected',np.sqrt(4.5/(2*rho))),('structured',np.sqrt(2/rho)),('nonprivate',0.)]:
            pred=np.clip((b+sd*w)/np.maximum(c+sd*z,max(1.,n/d*.2)),-1,1)
            out[name].append(np.mean((pred-mu)**2))
    return {k:float(np.mean(v)) for k,v in out.items()}


def fit(g,b,floor):
    l,v=eigh(g)
    return v@((v.T@b)/np.maximum(l,floor))


def methods(x,y,rng,rho,a,k,radius,dense=True):
    n,d=x.shape; sd=np.sqrt(4.5/(2*rho)); result={}
    def ssp(u,sd):
        m=u.shape[1]; z=rng.normal(size=(m,m)); z=(z+z.T)/2
        return fit(u.T@u+sd*z,u.T@y+sd*rng.normal(size=m),max(n/d*.2,sd*np.sqrt(m)))
    start=time.perf_counter()
    if dense:
        result['dense-ssp']=(ssp(x,sd),time.perf_counter()-start)
    start=time.perf_counter()
    b=x.T@y+2/np.sqrt(rho)*rng.normal(size=d)
    ix=np.argsort(np.abs(b))[-k:]; beta=np.zeros(d)
    beta[ix]=ssp(x[:,ix],np.sqrt(4.5/rho))
    result['screen-ssp']=(beta,time.perf_counter()-start)
    start=time.perf_counter(); rounds=24; eps=np.sqrt(2*rho/rounds)
    delta=2*(1+radius/np.sqrt(a))/np.sqrt(a); beta=np.zeros(d)
    for t in range(rounds):
        g=x.T@(y-x@beta)
        q=np.argmax(np.r_[g,-g]+rng.gumbel(scale=2*delta/eps,size=2*d))
        rate=2/(t+2); beta*=1-rate
        beta[q%d]+=rate*radius*(1 if q<d else -1)
    result['private-fw']=(beta,time.perf_counter()-start)
    return result


def synthetic(rng,n,d,a,s,corr):
    def design(m):
        x=np.zeros((m,d))
        for i in range(m):
            ix=rng.choice(d,a,replace=False)
            sign=rng.choice([-1.,1.]) if rng.random()<corr else rng.choice([-1.,1.],a)
            x[i,ix]=sign/np.sqrt(a)
        return x
    beta=np.zeros(d); beta[:s]=rng.choice([-1.,1.],s)*2/s
    x=design(n); xt=design(512)
    return x,np.clip(x@beta+rng.normal(scale=.15,size=n),-1,1),xt,xt@beta


def run():
    rng=np.random.default_rng(271828); cats=[]; sparse=[]
    for d in (16,256,65536):
        for n in (1024,16384):
            for rho in (.05,.5):
                cats.append(dict(d=d,n=n,rho=rho,loss=category(rng,d,n,rho),dense_coordinates=d*(d+1)//2+d,structured_coordinates=2*d-1))
    for d in (32,256,2048):
        for n in (512,2048):
            for a in (4,16):
                for rho in (.05,.5):
                    corr=.8 if a==16 else 0.; s=4 if a==4 else 8
                    loss={"zero":[]}; times={}
                    for _ in range(3):
                        x,y,xt,target=synthetic(rng,n,d,a,s,corr)
                        loss["zero"].append(np.mean(target**2))
                        for k,(b,t) in methods(x,y,rng,rho,a,8,2,d<=256).items():
                            loss.setdefault(k,[]).append(np.mean((xt@b-target)**2)); times.setdefault(k,[]).append(t)
                    sparse.append(dict(d=d,n=n,active=a,corr=corr,s=s,rho=rho,loss={k:float(np.mean(v)) for k,v in loss.items()},seconds={k:float(np.mean(v)) for k,v in times.items()}))
    x,y=load_diabetes(return_X_y=True,scaled=False)
    x=np.clip((x-np.array([50,1.5,25,90,180,100,50,4,0,90]))/np.array([40,.5,25,100,200,150,100,8,10,200]),-1,1)/np.sqrt(x.shape[1]); y=np.clip((y-150)/200,-1,1)
    obs=[]
    for rho in (.05,.5,5.):
        loss={"zero":[]}
        for _ in range(24):
            ix=rng.permutation(len(y)); tr,te=ix[:350],ix[350:]
            loss["zero"].append(np.mean(y[te]**2))
            for k,(b,_) in methods(x[tr],y[tr],rng,rho,x.shape[1],4,2).items():
                loss.setdefault(k,[]).append(np.mean((x[te]@b-y[te])**2))
        obs.append(dict(rho=rho,loss={k:float(np.mean(v)) for k,v in loss.items()}))
    return dict(category=cats,sparse=sparse,diabetes=obs)


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
