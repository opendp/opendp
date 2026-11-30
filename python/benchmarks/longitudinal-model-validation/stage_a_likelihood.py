"""TASK-001: matched Stage A grid likelihood and scalar residual pilot."""
import argparse, itertools, json, time
import numpy as np
import stage_a as a
T,N=a.T,a.N
GRID=np.array(a.GRID)
e=np.zeros(T);e[[0,-1]]=1;f=1-e
U=np.stack([e/np.linalg.norm(e),f/np.linalg.norm(f)],1)
K0=np.array([np.eye(T),np.diag(f),np.eye(T,k=1)+np.eye(T,k=-1),np.outer(e,e),np.outer(e,f)+np.outer(f,e),np.outer(f,f)])
K=np.linalg.svd(K0.reshape(6,-1),full_matrices=False)[2].reshape(6,T,T)
ks=np.r_[0,np.geomspace(.03/.97,N/(2*np.sqrt(.03)),11)]
F=np.eye(len(ks))-np.eye(len(ks),k=1);Fi=np.linalg.inv(F)
rad=[np.sum((F@(1/(1+ks)))**2)]
for n in range(1,N):
    p=F@(1/(n+ks+1));q=F@(1/((n+ks)*(n+ks+1)));A,B,C=p@p,q@q,p@q
    ts=[-n,n]
    if A<C and abs((A-n*n*C)/(A-C))<n:ts.append(-(A-n*n*C)/(A-C))
    rad.extend(A*(1+2*n*n)+B*n**4+4*(A-n*n*C)*t+2*(A-C)*t*t for t in ts)
RAD=max(rad)
C=[];W=[];X=[];L=[];J=[]
for phi,vi,vg in GRID:
    A=phi**np.abs(np.arange(T)[:,None]-np.arange(T))+vi;P=np.linalg.inv(A);v=P.sum(1);av=v.sum();z=U.T@v;k=1/(vg*av) if vg else np.inf
    w=np.zeros(len(ks))
    if k>=ks[-1]:w[-1]=ks[-1]/k
    else:
        j=np.searchsorted(ks,k,side='right');w[j]=(k-ks[j-1])/(ks[j]-ks[j-1]);w[j-1]=1-w[j]
    C.append(np.einsum('kij,ij->k',K,P));W.append(-w[:,None,None]*np.outer(z,z)/av);X.append(-np.outer(z,z)[None]/(av*(np.arange(1,N+1)[:,None,None]+k)));L.append(np.linalg.slogdet(A)[1]);J.append(np.log1p(np.arange(1,N+1)/k))
C,W,X,L,J=map(np.array,(C,W,X,L,J));WD=np.einsum('ckij,kl->clij',W,Fi)
knots=np.array([0,1,2,4,8]);width=np.diff(knots);A=np.clip(np.arange(1,N+1)[None,:]-knots[:-1,None],0,width[:,None]);DEC=np.diff(np.c_[np.zeros(len(GRID)),J][:,knots],axis=1)/width

def moments(Z,sizes):
    d=Z.shape[-1];h=np.bincount(sizes,minlength=N+1)[1:];M=np.einsum('nta,ktv,nvb->kab',Z,K,Z,optimize=True);u=np.einsum('ti,ntd->nid',U,Z);s=a.sums(u,sizes);S=np.einsum('gia,gjb->gijab',s,s);H=np.zeros((N,2,2,d,d));np.add.at(H,sizes-1,S);B=np.einsum('gijab,gk->kijab',S,1/(sizes[:,None]+ks),optimize=True);return M,B,H,h

def quad(M,B,H=None):
    return np.einsum('ck,kab->cab',C,M)+(np.einsum('cnij,nijab->cab',X,H,optimize=True) if H is not None else np.einsum('ckij,kijab->cab',W,B,optimize=True))

def decoded(m,rho,rng):
    M,B,H,h=m;d=M.shape[-1];sm=1/np.sqrt(.8*rho);sa=np.sqrt(RAD/(.8*rho));sc=1/np.sqrt(.4*rho)
    nm=np.array([a.noise(rng,d,1) for _ in K]);nb=np.array([[a.noise(rng,d,1) for _ in range(3)] for _ in ks]);noise=np.zeros_like(B);noise[:,0,0]=nb[:,0];noise[:,1,1]=nb[:,1];noise[:,0,1]=noise[:,1,0]=nb[:,2]/np.sqrt(2)
    Q=quad(M+sm*nm,B+sa*np.einsum('kl,lijab->kijab',Fi,noise));sd=np.sqrt(sm**2*np.sum(C*C,axis=1)+sa**2*np.sum(WD*WD,axis=(1,2,3)));c=A@h+sc*rng.normal(size=len(A));n=c.sum();return Q,sd,L*n+DEC@c,n

def fit(Q,sd,ld,n,R,design=False):
    d=Q.shape[-1];floor=np.maximum(1e-12,sd*(np.sqrt(2*d)+np.sqrt(-2*np.log(.05))));df=T*max(1,n)
    if d==1:b=np.empty((len(Q),0));rss=np.maximum(Q[:,0,0],floor)
    else:
        if not design:
            ev,U=np.linalg.eigh(Q);Q=(U*np.maximum(ev,floor[:,None])[:,None,:])@U.swapaxes(-1,-2)
        G=Q[:,:-1,:-1];cross=Q[:,:-1,-1]
        if design:
            ev,U=np.linalg.eigh(G);G=(U*np.maximum(ev,floor[:,None])[:,None,:])@U.swapaxes(-1,-2)
        b=np.linalg.solve(G,cross[...,None])[...,0];rss=np.maximum(Q[:,-1,-1]-np.sum(b*cross,axis=1),floor)
    s=rss/df;i=np.argmin(df*np.log(s)+ld);phi,vi,vg=GRID[i];return np.r_[b[i],phi,R**2*s[i]*np.array([1,vi,vg])]

def exact_fit(m,R):
    M,B,H,h=m;n=h@np.arange(1,N+1);return fit(quad(M,B,H),np.zeros(len(GRID)),L*n+J@h,n,R)

def approx_fit(m,R):
    M,B,H,h=m;n=h@np.arange(1,N+1);return fit(quad(M,B),np.zeros(len(GRID)),L*n+DEC@(A@h),n,R)

def residual(Z,b,R):
    e=Z[:,:,-1]-Z[:,:,:-1]@b;f=np.minimum(1,R/np.maximum(np.linalg.norm(e,axis=1),1e-100));return (e*f[:,None])[...,None],np.mean(f<1)

NAMES=['pooled OLS','split OLS','compact','pilot moments','full anchor','full anchor design repair','pilot anchor']

def verify():
    a.verify();z,s=a.generate(42,7,a.REGIMES['A1']);z,_=a.clip(z);m=moments(z/a.R,s);Q=quad(*m[:2],m[2]);Ap=quad(*m[:2]);h=m[3];st=a.stats(z/a.R,s)
    for i,th in enumerate(GRID):
        q,l=a.quad(st,th);np.testing.assert_allclose(Q[i],q,rtol=1e-10,atol=1e-10);np.testing.assert_allclose(L[i]*len(z)+J[i]@h,l);assert np.linalg.eigvalsh(Ap[i]-.97*Q[i]).min()>-1e-9;assert np.linalg.eigvalsh(1.03*Q[i]-Ap[i]).min()>-1e-9
    np.testing.assert_allclose(A.sum(0),np.arange(1,N+1));e,_=residual(z,a.BETA,a.R);ms=moments(e/a.R,s);assert np.all(quad(*ms[:2],ms[2])>=0);print('grid, ramp and scalar checks passed; radius squared',RAD,flush=True)

def run(reps):
    rows=[]
    for reg,g,factor in itertools.product(a.REGIMES,[32,256],[2.5,4.]):
        R=a.R=factor*np.sqrt(T);theta=a.REGIMES[reg];truth=np.r_[a.BETA,theta[0],1,theta[1:]];loss=np.full((reps,3,len(NAMES),7),np.nan);pred=np.empty((reps,3,len(NAMES)));shifts=[];pilotsh=np.zeros((reps,3,4,4));clips=[];rclips=np.zeros((reps,3));times=np.zeros(len(NAMES));boundary=np.zeros_like(loss)
        for j in range(reps):
            raw,s=a.generate(200000+j,g,theta);z,cf=a.clip(raw);clips.append(cf);test,_=a.generate(300000+j,64,theta);m=moments(z/R,s);ex=exact_fit(m,R);ap=approx_fit(m,R);rr=exact_fit(moments(raw/R,s),R);shifts.append([rr-truth,ex-rr,ap-ex]);eo,_=residual(z,a.BETA,R);oracle=exact_fit(moments(eo/R,s),R)
            for i,rho in enumerate([.1,1.,10.]):
                # Separate deterministic streams, common pilot for the two residual fits.
                rng=[np.random.default_rng(np.random.SeedSequence([400000+j,k])) for k in range(6)];out=[]
                t=time.perf_counter();b=a.regression(z,rho,rng[0],False);out.append(np.r_[b,[np.nan]*4]);times[0]+=time.perf_counter()-t
                t=time.perf_counter();b=a.regression(z,rho,rng[1],True);out.append(np.r_[b,[np.nan]*4]);times[1]+=time.perf_counter()-t
                t=time.perf_counter();out.append(a.compact(z,s,rho,rng[2]));times[2]+=time.perf_counter()-t
                t=time.perf_counter();b=a.regression(z,rho/2,rng[3],True);er,rclips[j,i]=residual(z,b,R);p_time=time.perf_counter()-t
                t=time.perf_counter();out.append(a.compact(er,s,rho/2,rng[3],b));times[3]+=time.perf_counter()-t+p_time
                t=time.perf_counter();q=decoded(m,rho,rng[4]);out.append(fit(*q,R));times[4]+=time.perf_counter()-t
                t=time.perf_counter();out.append(fit(*q,R,design=True));times[5]+=time.perf_counter()-t
                t=time.perf_counter();mr=moments(er/R,s);cv=fit(*decoded(mr,rho/2,rng[5]),R);out.append(np.r_[b,cv]);times[6]+=time.perf_counter()-t+p_time
                xr=exact_fit(mr,R);ar=approx_fit(mr,R);pilotsh[j,i]=[oracle-truth[3:],xr-oracle,ar-xr,cv-ar]
                est=np.array(out);loss[j,i]=(est-truth)**2;pred[j,i]=np.mean((test[:,:,:-1]@(est[:,:3]-a.BETA).T)**2,axis=(0,1));boundary[j,i]=est==0
        for i,rho in enumerate([.1,1.,10.]):
            E=loss[:,i];sl=E[:,:,1:3].sum(2);cov=E[:,:,5:].sum(2);delta=sl-sl[:,[1]];cd=cov-cov[:,[2]];row=dict(regime=reg,groups=g,radius=factor,rho=rho,clip=float(np.mean(clips)),residual_clip=float(rclips[:,i].mean()),rmse=np.sqrt(E.mean(0)).tolist(),slope_rmse=np.sqrt(sl.mean(0)).tolist(),random_rmse=np.sqrt(cov.mean(0)).tolist(),prediction_rmse=np.sqrt(pred[:,i].mean(0)).tolist(),slope_delta=delta.mean(0).tolist(),slope_se=(delta.std(0,ddof=1)/np.sqrt(reps)).tolist(),random_delta=cd.mean(0).tolist(),random_se=(cd.std(0,ddof=1)/np.sqrt(reps)).tolist(),reference_shifts=np.sqrt(np.mean(np.array(shifts)**2,axis=0)).tolist(),pilot_shifts=np.sqrt(np.mean(pilotsh[:,i]**2,axis=0)).tolist(),zero_fraction=boundary[:,i,:,5:].mean(0).tolist());rows.append(row);print(reg,g,factor,rho,'slope',np.round(row['slope_rmse'],3),'random',np.round(row['random_rmse'],3),flush=True)
        print('mean method times (excludes common precompute)',times/(3*reps),flush=True)
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reps',type=int,default=24);p.add_argument('--output',default='stage_a_likelihood_results.json');args=p.parse_args();verify();rows=run(args.reps)
    with open(args.output,'w') as f:json.dump(a.clean(dict(names=NAMES,reps=args.reps,rows=rows)),f,indent=2,allow_nan=False)
