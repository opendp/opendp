"""Ideal Gaussian add/remove simulation; public nominal n and fixed budgets."""
import json
import numpy as np
from scipy.special import ndtr
from scipy.optimize import minimize

C=1.345
GAMMA=(1-2*(C*np.exp(-C*C/2)/np.sqrt(2*np.pi)+1-ndtr(C))+2*C*C*(1-ndtr(C)))/C**2
KAPPA=1/np.sqrt(2)
LAM=.25; NU=.25/(1-GAMMA)**2; P=.125


def symvec(a):
    i,j=np.triu_indices(a.shape[-1]);return a[i,j]*np.where(i==j,1,np.sqrt(2))


def unsym(v,d):
    i,j=np.triu_indices(d);a=np.zeros((d,d));a[i,j]=v/np.where(i==j,1,np.sqrt(2));a[j,i]=a[i,j];return a


def exact(x,y,theta):
    r=y-x@theta[:-1];a=np.clip(r/theta[-1],-1,1);b=np.abs(r)<theta[-1]
    v=np.column_stack((x,a));H=(v.T*b)@v
    return np.r_[x.T@a,np.sum(a*a-GAMMA)],H,np.r_[x.T@(a*(~b)),np.sum(~b)]


def release_design(d,rho):
    m=(d+1)*(d+2)//2
    var=np.r_[np.full(d,1/LAM),1/NU,np.full(m,1/P)]/(2*rho)
    # L maps original target to tail score and tail count exactly.
    L=np.zeros((d+1,d+1+m));L[:d,:d]=np.eye(d)
    for j in range(m):
        a=unsym(np.eye(m)[j],d+1)
        L[:d,d+1+j]=-a[:-1,-1]
        L[d,d+1+j]=(-a[-1,-1]+GAMMA*a[0,0]/KAPPA**2)/(1-GAMMA)
    L[d,d]=1/(1-GAMMA)
    tailvar=1/(2*rho*2*P)
    gain=var[:,None]*L.T@np.linalg.inv((L*var)@L.T+tailvar*np.eye(d+1))
    newvar=var-np.sum(gain*(L*var).T,axis=1)
    return var,L,tailvar,gain,newvar


def project(theta,d):
    theta=theta.copy();theta[:-1]*=min(1,4*np.sqrt(d)/max(np.linalg.norm(theta[:-1]),1e-30));theta[-1]=np.clip(theta[-1],C*.2,C*6);return theta


def grad(x,y,start,rho,steps,rng):
    n,d=x.shape;t=start.copy()
    # score and v precisions .5 and .5/max_abs_v^2: exact upper bound.
    for _ in range(steps):
        s,_,_=exact(x,y,t)
        s+=rng.normal(size=d+1)*np.r_[np.ones(d),1-GAMMA]*np.sqrt(steps/rho)
        delta=t[-1]/n*np.r_[.8*(d-1)*s[:-1],1.4*s[-1]]
        delta*=min(1,1/max(np.linalg.norm(delta),1e-30));t=project(t+delta,d)
    return t


def newton(x,y,start,rho,steps,rng,fuse):
    n,d=x.shape;t=start.copy();var,L,tv,gain,_=release_design(d,rho/steps)
    for _ in range(steps):
        s,H,tail=exact(x,y,t);z=np.r_[s,symvec(H)];assert np.allclose(L@z,tail)
        z+=rng.normal(size=len(z))*np.sqrt(var)
        # Always draw tail noise for paired experiments; discard if direct.
        tail=tail+rng.normal(size=d+1)*np.sqrt(tv)
        if fuse:z+=gain@(tail-L@z)
        H=unsym(z[d+1:],d+1);e,V=np.linalg.eigh(H);score=z[:d+1].copy();score[-1]*=.5
        delta=t[-1]*V@((V.T@score)/np.maximum(e,.05*n/d))
        delta*=min(1,1/max(np.linalg.norm(delta),1e-30));t=project(t+delta,d)
    return t


def two_stage(x,y,start,rho,rng):
    n,d=x.shape;t=start.copy();r=np.abs(y-x@t[:-1]);grid=np.r_[0,np.geomspace(.025,8,100)]
    idx=np.searchsorted(grid[1:],r,side='right');cnt=np.bincount(idx,minlength=len(grid))+rng.normal(size=len(grid))/np.sqrt(2*rho*.2)
    # Approximate SAME scale equation, not Gaussian MAD. Overflow midpoint
    # chosen >= max allowed threshold; all scale scores there saturate.
    mid=np.r_[(grid[:-1]+grid[1:])/2,8.];scales=C*np.geomspace(.2,6,150)
    eq=(np.minimum(mid[None,:]/scales[:,None],1)**2-GAMMA)@cnt
    t[-1]=scales[np.argmin(abs(eq))]
    for _ in range(3):
        r=y-x@t[:-1];a=np.clip(r/t[-1],-1,1);w=1/np.maximum(1,np.abs(r/t[-1]));s=x.T@a;H=(x.T*w)@x
        sd=np.sqrt(3/(rho*.8));s+=rng.normal(size=d)*sd;H+=unsym(rng.normal(size=d*(d+1)//2)*sd,d)
        e,V=np.linalg.eigh(H);delta=t[-1]*V@((V.T@s)/np.maximum(e,.05*n/d));delta*=min(1,1/max(np.linalg.norm(delta),1e-30));t[:-1]+=delta;t=project(t,d)
    return t


def loss(x,y,t):
    a=np.abs((y-x@t[:-1])/t[-1]);return np.mean(t[-1]*(np.where(a<1,.5*a*a,a-.5)+GAMMA/2))


def oracle(x,y,start):
    def f(t):
        r=y-x@t[:-1];a=np.clip(r/t[-1],-1,1);g=-np.r_[x.T@a,np.sum(a*a-GAMMA)/2]/len(x)
        return loss(x,y,t),g
    return minimize(f,start,jac=True,method='L-BFGS-B',bounds=[(None,None)]*(len(start)-1)+[(C*.2,C*6)],options={'ftol':1e-12,'gtol':1e-8,'maxiter':300})


def data(n,d,kind,rng):
    x=rng.normal(size=(n,d-1));x/=np.linalg.norm(x,axis=1)[:,None];x=np.column_stack((np.ones(n),x))/np.sqrt(2);truth=np.ones(d);truth[0]=.5
    if kind=='heavy':e=rng.standard_t(2,size=n)
    elif kind=='asym':e=rng.exponential(size=n)-1
    else:e=rng.normal(size=n)
    if kind=='hetero':e*=.5+np.abs(x[:,1])*np.sqrt(2*(d-1))
    if kind=='contam':e+=12*(rng.random(n)<.1)
    return x,x@truth+e,truth


def run(reps=40):
    rng=np.random.default_rng(20261128);rows=[];ratios={}
    for d in (4,16):
        var,L,tv,gain,nv=release_design(d,1);ratios[d]=dict(score=(nv[:d]/var[:d]).tolist(),scale=nv[d]/var[d],bread_mean=np.mean(nv[d+1:]/var[d+1:]))
        # Certified analytic bound tested against grid and random features.
        for z in np.linspace(0,1,1001):
            assert LAM*z+NU*(z-GAMMA)**2+P*(1+z)**2<=1+1e-12
        assert LAM+NU*(1-GAMMA)**2+4*P<=1+1e-12
        for n in (400,2000):
            for kind in ('normal','heavy','hetero','contam','asym'):
                out={k:[] for k in ('pilot','gradient','newton','fused','two_stage','oracle')};fail=0
                for _ in range(reps):
                    x,y,truth=data(n,d,kind,rng);xt,yt,_=data(1000,d,kind,rng);start=np.r_[np.zeros(d),C*1.5];pilot=grad(x,y,start,.25,8,rng);opt=oracle(x,y,pilot);fail+=not opt.success
                    seed=int(rng.integers(2**63));fits=dict(pilot=pilot,gradient=grad(x,y,pilot,.75,16,rng),newton=newton(x,y,pilot,.75,3,np.random.default_rng(seed),False),fused=newton(x,y,pilot,.75,3,np.random.default_rng(seed),True),two_stage=two_stage(x,y,pilot,.75,rng),oracle=opt.x)
                    for k,t in fits.items():out[k].append([np.mean((t[:-1]-truth)**2),((t[-1]-opt.x[-1])/C)**2,loss(x,y,t)-opt.fun,loss(xt,yt,t),t[-1]/C])
                rows.append(dict(n=n,d=d,design=kind,oracle_fail=int(fail),metrics={k:np.mean(v,axis=0).tolist() for k,v in out.items()}))
    return dict(gamma=GAMMA,ratios=ratios,rows=rows)


if __name__=='__main__': print(json.dumps(run(),indent=2))
