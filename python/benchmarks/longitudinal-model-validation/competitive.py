"""TASK-012: ideal Gaussian moment comparisons; no native mechanism."""
import itertools, math, json, time, argparse
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from numpy.polynomial import Chebyshev, Polynomial
from sklearn.datasets import load_diabetes, load_breast_cancer
from comparator_preflight import clip, spectral_floor, symnoise, ridge_equation
D=4; R=4.; REPS=24
LOG_NAMES=['source10','source4','coupled4','quartic','quadratic']
def ball(t):return t/max(1,np.linalg.norm(t)/R)
def logistic(X,y,alpha):
    def f(b):
        z=X@b;return np.sum(np.logaddexp(0,z)-y*z)+alpha*(b@b)/2,X.T@(expit(z)-y)+alpha*b
    return f

def solve(f,starts=(np.zeros(D),)):
    # Normalize objective for solver tolerance, but all methods use summed penalty.
    scale=max(1.,np.linalg.norm(f(np.zeros(D))[1]));fun=lambda b:(f(b)[0]/scale,f(b)[1]/scale)
    fits=[minimize(fun,b,jac=True,method='SLSQP',constraints=[{'type':'ineq','fun':lambda t:R*R-t@t,'jac':lambda t:-2*t}],options={'maxiter':150,'ftol':1e-12}) for b in starts]
    a=min(fits,key=lambda a:a.fun);b=ball(a.x);res=np.linalg.norm(b-ball(b-f(b)[1]/scale));return b,bool(a.success),res

def basis(j):
    ex=np.array([np.bincount(i,minlength=D) for i in itertools.combinations_with_replacement(range(D),j)]);c=np.sqrt([math.factorial(j)/math.prod(math.factorial(int(k)) for k in e) for e in ex]);return ex,c

def feat(x,e,c):return np.prod(np.asarray(x)[...,None,:]**e,axis=-1)*c

def deriv(x,e,c):
    out=[]
    for k in range(D):
        a=e.copy();a[:,k]=np.maximum(a[:,k]-1,0);out.append(np.prod(x[None,:]**a,axis=-1)*c*e[:,k])
    return np.array(out).T

def poly_model(J):
    p=Chebyshev.interpolate(lambda t:np.logaddexp(t/2,-t/2)-np.log(2),J,domain=[-R,R]).convert(kind=Polynomial);js=np.r_[1,np.arange(2,J+1,2)];a=np.r_[-.5,p.coef[2:J+1:2]];c=abs(a)*js*R**(js-1);return a,np.sqrt(c/c.sum()),[basis(int(j)) for j in js]
MODELS={J:poly_model(J) for J in (2,4)}
def poly_fit(X,y,alpha,rho,rng,J):
    t=time.perf_counter();a,w,bs=MODELS[J];U=(2*y-1)[:,None]*X;M=[feat(U,e,c).sum(0) for e,c in bs];Q=[m+(rng.normal(size=len(m))/(np.sqrt(2*rho)*v) if rho else 0) for m,v in zip(M,w)];release=time.perf_counter()-t
    def objective(b):
        val=alpha*b@b/2;g=alpha*b.copy()
        for aj,q,(e,c) in zip(a,Q,bs):val+=aj*(q@feat(b,e,c));g+=aj*(q@deriv(b,e,c))
        return val,g
    # Public multistart on already private polynomial only; fixed starts.
    b,ok,res=solve(objective,(np.zeros(D),np.array([R/2,0,0,0]),np.array([-R/2,0,0,0])));return b,ok,res,release,time.perf_counter()-t

def adaptive(X,y,alpha,rho,rng,steps,coupled):
    t=time.perf_counter();b=np.zeros(D);sd=np.sqrt((1.29 if coupled else 2)*steps/(2*rho)) if rho else 0.;floor=max(np.finfo(float).eps,spectral_floor(D,.25*sd));release=0.
    for _ in range(steps):
        start=time.perf_counter();p=expit(X@b);H=X.T@((p*(1-p))[:,None]*X)+.25*sd*symnoise(rng,D);g=X.T@(y-p)-alpha*b+sd*rng.normal(size=D);release+=time.perf_counter()-start;ev,V=np.linalg.eigh(H);H=(V*np.maximum(ev,floor))@V.T+alpha*np.eye(D);s=np.linalg.solve(H,g);b+=s/max(1,np.linalg.norm(s))
    return ball(b),b,release,time.perf_counter()-t

def ridge_ref(X,y,alpha):return np.linalg.solve(X.T@X+alpha*np.eye(D),X.T@y) if alpha else np.linalg.lstsq(X,y,rcond=None)[0]
def synthetic(seed,condition,family,n=512):
    rng=np.random.default_rng(seed);scale=np.ones(D) if condition=='isotropic' else np.array([1,1,.25,.08]);X=rng.normal(size=(n+1024,D))*.6*scale;theta=np.array([1.5,1.,1.,2.]) if family=='logistic' else np.array([.4,.35,.3,.25]);truth=expit(X@theta) if family=='logistic' else X@theta;y=rng.binomial(1,truth) if family=='logistic' else truth+rng.normal(size=len(X))*.2
    return X[:n],y[:n],X[n:],truth[n:],theta,n

def public_data(family):
    # Predeclared four-feature subspace; independent public calibration rows.
    data=load_breast_cancer() if family=='logistic' else load_diabetes(scaled=False);cols=[0,1,4,6] if family=='logistic' else [2,3,8,0];X=data.data[:,cols];y=data.target.astype(float);idx=np.random.default_rng(20261130).permutation(len(X));cal,train,test=idx[:100],idx[100:400] if family=='logistic' else idx[100:340],idx[400:] if family=='logistic' else idx[340:];X=(X-X[cal].mean(0))/(2*np.maximum(X[cal].std(0),1e-12));
    if family=='ridge':y=(y-y[cal].mean())/(2*y[cal].std())
    return X[train],y[train],X[test],y[test],None,len(train)

def run_row(family,condition,lam,rho,reps):
    errors=[];shifts=[];times=[];flags=[];clips=[];rawsrc=[];loss=[];curv=[];objgap=[]
    for j in range(reps):
        X,y,xt,yt,theta,n0=public_data(family) if condition=='public' else synthetic(610000+j,condition,family);xc=clip(X,1.);yc=y if family=='logistic' else np.clip(y,-1,1);alpha=n0*lam;clips.append([np.mean(np.linalg.norm(X,axis=1)>1),np.mean(y!=yc)]);curv.append(np.linalg.eigvalsh(xc.T@xc/n0)[[0,-1]]);rng=lambda k:np.random.default_rng(np.random.SeedSequence([620000+j,k]));
        if family=='logistic':
            fun=logistic(xc,yc,alpha);ref,ok,rr=solve(fun);assert ok;raw,ok,_=solve(logistic(X,y,alpha));assert ok;unpen,ok,_=solve(logistic(xc,yc,0));assert ok
            b=[];clean=[];tm=[];fl=[];raws=[]
            for k,(steps,coupled) in enumerate([(10,False),(4,False),(4,True)]):
                v,vr,a,t=adaptive(xc,yc,alpha,rho,rng(1 if k==0 else 2),steps,coupled);v0,_,_,_=adaptive(xc,yc,alpha,0,rng(0),steps,coupled);b.append(v);clean.append(v0);tm.append([a,t]);fl.append([0,0]);raws.append([np.linalg.norm(vr)>R,np.mean((expit(xt@vr)-yt)**2)])
            for J in (4,2):
                v,ok,res,a,t=poly_fit(xc,yc,alpha,rho,rng(J),J);v0,ok0,r0,_,_=poly_fit(xc,yc,alpha,0,rng(0),J);b.append(v);clean.append(v0);tm.append([a,t]);fl.append([not(ok and ok0),max(res,r0)])
            pred=lambda z:expit(xt@z);risk=lambda z:np.mean((pred(z)-yt)**2);ll=lambda z:np.mean(np.logaddexp(0,xt@z)-yt*(xt@z));rawsrc.append(raws);flags.append(fl);objgap.append([max(0,fun(z)[0]-fun(ref)[0])/n0 for z in b]);loss.append([ll(z) for z in [ref,*b]])
        else:
            ref=ridge_ref(xc,yc,alpha);raw=ridge_ref(X,y,alpha);unpen=ridge_ref(xc,yc,0);t=time.perf_counter();v=ridge_equation(xc,yc,alpha,1.,1.,rho,rng(1));tm=[[None,time.perf_counter()-t]];b=[v];clean=[ref];risk=lambda z:np.mean((xt@z-yt)**2)
        b=np.array(b);clean=np.array(clean);errors.append([[np.sum((z-ref)**2),risk(z),np.sum((z-theta)**2) if theta is not None else None] for z in [ref,*b]]);shifts.append([np.sum((raw-ref)**2),np.sum((unpen-ref)**2),*[np.sum((z-ref)**2) for z in clean],*[np.sum((z-w)**2) for z,w in zip(b,clean)]]);times.append(tm)
    E=np.array(errors,dtype=float);diff=E[:,1:]-E[:,1:2];S=np.mean(shifts,0);out=dict(family=family,condition=condition,lam=lam,rho=rho,n=n0,clip=np.mean(clips,0).tolist(),design_eigs=np.mean(curv,0).tolist(),risk=np.nanmean(E,0).tolist() if theta is not None else np.mean(E[:,:,:2],0).tolist(),delta=np.mean(diff[:,:,:2],0).tolist(),se=(np.std(diff[:,:,:2],0,ddof=1)/np.sqrt(reps)).tolist(),shifts=S.tolist(),timing_ms=(1000*np.mean(np.array(times,dtype=float),0)).tolist())
    if family=='logistic':
        dd=E[:,1:,:2]-E[:,3:4,:2];out.update(coupled_delta=dd.mean(0).tolist(),coupled_se=(dd.std(0,ddof=1)/np.sqrt(reps)).tolist(),logloss=np.mean(loss,0).tolist(),flags=np.sum(np.array(flags)[:,:,0],0).tolist(),max_residual=np.max(np.array(flags)[:,:,1],0).tolist(),rawsource=np.mean(rawsrc,0).tolist(),objective_gap=np.mean(objgap,0).tolist())
    else:out['timing_ms']=[[None,out['timing_ms'][0][1]]]
    print(family,condition,lam,rho,'risk',np.round(out['risk'],5),'time',out['timing_ms'],flush=True);return out

def verify():
    # The exact normalized score+curvature atom squared norm is bounded by
    # 16p^2(1-p)^2+p^2 for p=max(p,1-p); evaluate cubic stationary contacts.
    p=np.r_[.5,1.,[r.real for r in np.roots([64,-96,34,0]) if abs(r.imag)<1e-12 and .5<=r.real<=1]];mx=np.max(16*p*p*(1-p)**2+p*p);assert mx<1.29;print('coupled atom max',mx)
    rng=np.random.default_rng(12);x=clip(rng.normal(size=(32,D)),1.);b=rng.normal(size=D)
    for J in (2,4):
        a,w,bs=MODELS[J];assert abs(w@w-1)<1e-12;assert np.max(sum(wj**2*np.sum(feat(x,e,c)**2,1) for wj,(e,c) in zip(w,bs)))<=1+1e-12
        for e,c in bs:np.testing.assert_allclose(deriv(b,e,c).T@deriv(b,e,c),len(e[0])*0+ (e[0].sum()*np.linalg.norm(b)**(2*e[0].sum()-2)*np.eye(D)+(e[0].sum()*(e[0].sum()-1)*np.linalg.norm(b)**(2*e[0].sum()-4)*np.outer(b,b) if e[0].sum()>1 else 0)),rtol=1e-10,atol=1e-10)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reps',type=int,default=24);p.add_argument('--output',default='competitive_results.json');args=p.parse_args();verify();rows=[run_row(f,c,l,r,args.reps) for f,c,l,r in itertools.product(['ridge','logistic'],['isotropic','anisotropic','public'],[.002,.05],[.1,1.])];json.dump(dict(reps=args.reps,logistic_names=LOG_NAMES,rows=rows),open(args.output,'w'),indent=2,allow_nan=False)
