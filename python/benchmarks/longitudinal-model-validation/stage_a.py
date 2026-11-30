"""TASK-001 Stage A fixture; ideal Gaussian, person add/remove."""
import itertools, json, argparse
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize
T=8; N=8; D=4; R=4*np.sqrt(T); BETA=np.array([.2,.6,-.4]); REGIMES={'A0':(0,0,0),'A1':(.65,.5,.5),'A2':(.85,.1,0),'A3':(.52,.03,.02)}
GRID=list(itertools.product([-.4,0,.35,.65,.85],[0,.1,.5,1],[0,.1,.5,1]))
def generate(seed,g,theta):
    rng=np.random.Generator(np.random.PCG64(seed)); sizes=rng.integers(4,9,g); ids=np.repeat(np.arange(g),sizes); m=len(ids)
    x=rng.normal(size=(m,1))+rng.normal(size=(m,T)); mean=np.broadcast_to(x.mean(1,keepdims=True),x.shape); X=np.stack([np.ones_like(x),x-mean,mean],-1)
    phi,vi,vg=theta; a=rng.normal(size=g); b=rng.normal(size=(m,1)); e=rng.normal(size=(m,T)); V=phi**np.abs(np.arange(T)[:,None]-np.arange(T)); y=X@BETA+np.sqrt(vg)*a[ids,None]+np.sqrt(vi)*b+e@np.linalg.cholesky(V).T
    return np.concatenate([X,y[...,None]],-1),sizes
def clip(Z):
    Z=Z.copy(); f=np.minimum(1,np.sqrt(R**2-T)/np.maximum(np.linalg.norm(Z[:,:,1:],axis=(1,2)),1e-100)); Z[:,:,1:]*=f[:,None,None];return Z,np.mean(f<1)
def sums(Z,sizes):return np.add.reduceat(Z,np.r_[0,np.cumsum(sizes)[:-1]],axis=0)
def stats(Z,sizes):
    raw=np.einsum('ita,iub->tuab',Z,Z,optimize=True); S=sums(Z,sizes); H=np.zeros((N,T,T,D,D));np.add.at(H,sizes-1,np.einsum('gta,gub->gtuab',S,S));return raw,H,np.bincount(sizes,minlength=N+1)[1:]
def quad(st,theta):
    raw,H,h=st;phi,vi,vg=theta; A=phi**np.abs(np.arange(T)[:,None]-np.arange(T))+vi; P=np.linalg.inv(A);v=P.sum(1);n=np.arange(1,N+1);w=vg/(1+n*vg*v.sum());ld=n*np.linalg.slogdet(A)[1]+np.log1p(n*vg*v.sum());return np.einsum('tu,tuab->ab',P,raw)-np.einsum('n,t,u,ntuab->ab',w,v,v,H,optimize=True),ld@h
def dense(Z,sizes,theta):
    phi,vi,vg=theta; A=phi**np.abs(np.arange(T)[:,None]-np.arange(T))+vi;Q=np.zeros((D,D));ld=0;j=0
    for n in sizes:
        V=np.kron(np.eye(n),A)+vg*np.ones((n*T,n*T));cf=cho_factor(V,lower=True);z=Z[j:j+n].reshape(-1,D);j+=n;Q+=z.T@cho_solve(cf,z);ld+=2*np.log(np.diag(cf[0])).sum()
    return Q,ld
def profile(Q,ld,n,reml):
    G=Q[:-1,:-1];b=np.linalg.solve(G,Q[:-1,-1]);df=n*T-(D-1 if reml else 0);s=(Q[-1,-1]-b@Q[:-1,-1])/df;return df*(1+np.log(s))+ld+(np.linalg.slogdet(G)[1] if reml else 0),b,s
def reference(st,reml=False,grid=False,restricted=False):
    n=st[2]@np.arange(1,N+1)
    def fun(th):return profile(*quad(st,th),n,reml)[0]
    if grid:th=min(GRID,key=fun);ok=True;pg=0.
    else:
        bounds=[(-.95,.95),(0,0),(0,0)] if restricted else [(-.95,.95),(0,20),(0,20)];lo,hi=np.array(bounds).T
        fits=[minimize(fun,np.clip(x,lo,hi),bounds=bounds,method='L-BFGS-B',options={'ftol':1e-12,'gtol':1e-6}) for x in [(0,.1,.1),(.6,1,1),(-.3,0,0)]];fit=min(fits,key=lambda f:f.fun);th=fit.x;ok=bool(fit.success);pg=float(np.max(abs(th-np.clip(th-np.nan_to_num(fit.jac),lo,hi))))
    _,b,s=profile(*quad(st,th),n,reml);return np.r_[b,th[0],s,s*th[1],s*th[2]],ok,pg
def noise(rng,d,sd):
    a=rng.normal(size=(d,d))*sd;return (a+a.T)/2
def solve(Q,sd):
    w,U=np.linalg.eigh(Q[:-1,:-1]);return (U/np.maximum(w,max(2*sd,1e-10)))@U.T@Q[:-1,-1]
def regression(Z,rho,rng,split):
    sd=R**2/np.sqrt(2*rho) if rho else 0
    def f(A):
        A=A.reshape(-1,A.shape[-1]);Q=A.T@A;return solve(Q+noise(rng,len(Q),sd),sd)
    if not split:return f(Z)
    x=Z[:,:,[1,3]];a=f(x-x.mean(1,keepdims=True));b=f(Z[:,:,[0,2,3]].sum(1)/np.sqrt(T));return np.array([b[0],a[0],b[1]])
H=np.array([np.eye(T),(np.eye(T,k=1)+np.eye(T,k=-1))/2,(np.eye(T,k=2)+np.eye(T,k=-2))/2]);HN=np.linalg.norm(H,axis=(1,2));H/=HN[:,None,None];PHIS=np.linspace(-.9,.95,38);F=PHIS[:,None]**np.arange(3);A=np.stack([F,np.ones_like(F)],-1);PINV=np.linalg.pinv(A)
def covfit(c,shared):
    p=np.einsum('kij,j->ki',PINV,c);p1=np.stack([np.maximum(0,F@c/np.sum(F*F,axis=1)),np.zeros(len(F))],1);p2=np.broadcast_to([0,max(0,c.mean())],p.shape);P=np.stack([p,p1,p2]);err=np.sum((np.einsum('kij,akj->aki',A,P)-c)**2,-1);err[0,np.any(p<0,axis=1)]=np.inf;a,k=np.unravel_index(np.argmin(err),err.shape);s,total=P[a,k];g=np.clip(shared,0,total);return np.array([PHIS[k],s,total-g,g])
def compact(Z,sizes,rho,rng,b=None):
    d=Z.shape[-1];M=np.einsum('ita,htu,iub->hab',Z,H,Z,optimize=True);u=Z.sum(1)/np.sqrt(T);S=sums(u,sizes);selfG=sums(np.einsum('ia,ib->iab',u,u),sizes);cross=np.sum((np.einsum('ga,gb->gab',S,S)-selfG)/sizes[:,None,None],0)
    sm=R**2/np.sqrt(.8*rho) if rho else 0;sc=3*R**2/np.sqrt(.8*rho) if rho else 0;sn=1/np.sqrt(.2*rho) if rho else 0;M+=np.array([noise(rng,d,sm) for _ in H]);cross+=noise(rng,d,sc);n,g=np.array([len(Z),len(sizes)])+sn*rng.normal(size=2)
    if b is None:b=solve(M[0]*HN[0],sm*HN[0]);v=np.r_[-b,1.]
    else:v=np.ones(1)
    c=np.einsum('a,hab,b->h',v,M,v)*HN/(np.arange(T,T-3,-1)*max(1,n));shared=v@cross@v/(T*max(1,n-g));return np.r_[b,covfit(c,shared)]
def pilot(Z,sizes,rho,rng,b=None):
    if b is None:b=regression(Z,rho/2,rng,True)
    e=Z[:,:,-1]-Z[:,:,:-1]@b;f=np.minimum(1,R/np.maximum(np.linalg.norm(e,axis=1),1e-100));return compact((e*f[:,None])[...,None],sizes,rho/2,rng,b),float(np.mean(f<1))
NAMES=['raw ML','raw REML','clipped ML','clipped REML','clipped grid ML','raw AR-only ML','OLS','split OLS','compact','pilot']
def verify():
    rng=np.random.default_rng(123);Z,sizes=generate(42,8,REGIMES['A1']);Zc,_=clip(Z);assert np.max(np.linalg.norm(Zc,axis=(1,2)))<=R+1e-12;assert np.all(Zc[:,:,0]==1)
    for z in [Z,Zc]:
        st=stats(z,sizes)
        for th in [REGIMES['A0'],REGIMES['A1'],REGIMES['A3'],(-.4,.1,1)]:
            q,l=quad(st,th);qd,ld=dense(z,sizes,th);np.testing.assert_allclose(q,qd,rtol=1e-10,atol=1e-10);np.testing.assert_allclose(l,ld,rtol=1e-10,atol=1e-10)
            for rem in [False,True]:np.testing.assert_allclose(profile(q,l,len(z),rem)[0],profile(qd,ld,len(z),rem)[0])
    a=np.array([noise(rng,2,1) for _ in range(30000)]);cov=np.cov(np.stack([a[:,0,0],a[:,1,1],np.sqrt(2)*a[:,0,1]]));np.testing.assert_allclose(cov,np.eye(3),atol=.03);print('dense, clipping and svec checks passed',cov.diagonal(),flush=True)
def run(reps,regimes):
    rows=[]
    for reg,g in itertools.product(regimes,[32,256]):
        theta=REGIMES[reg];truth=np.r_[BETA,theta[0],1,theta[1:]];err=np.full((reps,2,len(NAMES),7),np.nan);pred=np.zeros((reps,2,len(NAMES)));shifts=[];diag=[];clips=[];rc=np.zeros((reps,2));ps=np.zeros((reps,2,3,4))
        for j in range(reps):
            raw,sizes=generate(200000+j,g,theta);z,f=clip(raw);clips.append(f);test,_=generate(300000+j,64,theta);st=stats(raw,sizes);sc=stats(z,sizes);refs=[reference(st),reference(st,True),reference(sc),reference(sc,True),reference(sc,grid=True),reference(st,restricted=True)];base=[x[0] for x in refs];diag.append([[x[1],x[2]] for x in refs]);shifts.append([base[2]-base[0],base[4]-base[2]])
            rng0=np.random.default_rng(0);oracle,_=pilot(z,sizes,0,rng0,BETA);nonpriv=regression(z,0,rng0,True);npilot,_=pilot(z,sizes,0,rng0,nonpriv)
            for k,rho in enumerate([.1,1.]):
                rng=np.random.default_rng(400000+j);ols=regression(z,rho,rng,False);split=regression(z,rho,rng,True);mom=compact(z,sizes,rho,rng);est,rc[j,k]=pilot(z,sizes,rho,rng);cp,_=pilot(z,sizes,0,rng0,est[:3]);ps[j,k]=[npilot[3:]-oracle[3:],cp[3:]-npilot[3:],est[3:]-cp[3:]];fits=np.array(base+[np.r_[ols,[np.nan]*4],np.r_[split,[np.nan]*4],mom,est]);err[j,k]=(fits-truth)**2;pred[j,k]=np.mean((test[:,:,:-1]@(fits[:,:3]-BETA).T)**2,axis=(0,1))
        for k,rho in enumerate([.1,1.]):
            E=err[:,k];slope=E[:,:,1:3].sum(2);delta=slope-slope[:,[7]];row=dict(regime=reg,groups=g,rho=rho,clip=float(np.mean(clips)),residual_clip=float(rc[:,k].mean()),rmse=np.sqrt(np.mean(E,axis=0)).tolist(),prediction_rmse=np.sqrt(pred[:,k].mean(0)).tolist(),slope_rmse=np.sqrt(slope.mean(0)).tolist(),paired_mse_delta=delta.mean(0).tolist(),paired_se=(delta.std(0,ddof=1)/np.sqrt(reps)).tolist(),ref_shift_rms=np.sqrt(np.mean(np.array(shifts)**2,axis=0)).tolist(),pilot_shift_rms=np.sqrt(np.mean(ps[:,k]**2,axis=0)).tolist(),optimizer_success=np.sum(np.array(diag)[:,:,0],axis=0).tolist(),max_projected_gradient=np.max(np.array(diag)[:,:,1],axis=0).tolist());rows.append(row);print(reg,g,rho,'slope',np.round(row['slope_rmse'],4),'cov',np.round(np.array(row['rmse'])[-2:,3:],3),flush=True)
    return rows
def clean(x):
    if isinstance(x,float) and not np.isfinite(x):return None
    if isinstance(x,list):return [clean(v) for v in x]
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    return x
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reps',type=int,default=24);p.add_argument('--regimes',nargs='+',default=['A0','A1']);p.add_argument('--output',default='stage_a_results.json');args=p.parse_args();verify();rows=run(args.reps,args.regimes)
    with open(args.output,'w') as f:json.dump(clean(dict(names=NAMES,reps=args.reps,rows=rows)),f,indent=2,allow_nan=False)
