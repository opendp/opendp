"""Ideal Gaussian common-schedule person-add/remove benchmark."""
import itertools, json, sys
import numpy as np
from validation import simulate, clip, compact, symmetric_noise, sufficient, quadratic
T,N,D=8,8,4
GRID=np.array(list(itertools.product([-.4,0,.35,.65,.85],[0,.1,.5,1],[0,.1,.5,1])))
e=np.zeros(T);e[[0,-1]]=1;f=1-e
U=np.stack([e/np.linalg.norm(e),f/np.linalg.norm(f)],1)
K0=np.array([np.eye(T),np.diag(f),np.eye(T,k=1)+np.eye(T,k=-1),np.outer(e,e),np.outer(e,f)+np.outer(f,f)])
K=np.linalg.svd(K0.reshape(6,-1),full_matrices=False)[2].reshape(6,T,T)
ks=np.r_[0,np.geomspace(.03/.97,N/(2*np.sqrt(.03)),11)]
F=np.eye(len(ks))-np.eye(len(ks),k=1);Fi=np.linalg.inv(F)
rad=[np.sum((F@(1/(1+ks)))**2)]
for n in range(1,N):
    a=F@(1/(n+ks+1));b=F@(1/((n+ks)*(n+ks+1)));A,B,C=a@a,b@b,a@b
    ts=[-n,n]
    if A<C and abs((A-n*n*C)/(A-C))<n:ts.append(-(A-n*n*C)/(A-C))
    rad.extend(A*(1+2*n*n)+B*n**4+4*(A-n*n*C)*t+2*(A-C)*t*t for t in ts)
RAD=max(rad)
C=[];W=[];X=[];L=[];J=[]
for phi,vi,vg in GRID:
    A=phi**np.abs(np.arange(T)[:,None]-np.arange(T))+vi;P=np.linalg.inv(A);v=P.sum(1);a=v.sum();z=U.T@v;k=1/(vg*a) if vg else np.inf
    w=np.zeros(len(ks))
    if k>=ks[-1]:w[-1]=ks[-1]/k
    else:
        j=np.searchsorted(ks,k,side='right');w[j]=(k-ks[j-1])/(ks[j]-ks[j-1]);w[j-1]=1-w[j]
    C.append(np.einsum('kij,ij->k',K,P));W.append(-w[:,None,None]*np.outer(z,z)/a);X.append(-np.outer(z,z)[None]/(a*(np.arange(1,N+1)[:,None,None]+k)));L.append(np.linalg.slogdet(A)[1]);J.append(np.log1p(np.arange(1,N+1)/k))
C,W,X,L,J=map(np.array,(C,W,X,L,J));WD=np.einsum('ckij,kl->clij',W,Fi)
def moments(Z,ids):
    sizes=np.bincount(ids);h=np.bincount(sizes,minlength=N+1)[1:];M=np.einsum('nta,ktv,nvb->kab',Z,K,Z,optimize=True);u=np.einsum('ti,ntd->nid',U,Z);s=np.add.reduceat(u,np.r_[0,np.cumsum(sizes)[:-1]],axis=0);S=np.einsum('gia,gjb->gijab',s,s);H=np.zeros((N,2,2,D,D));np.add.at(H,sizes-1,S);B=np.einsum('gijab,gk->kijab',S,1/(sizes[:,None]+ks),optimize=True);return M,B,H,h
def quad(M,B,H=None):
    return np.einsum('ck,kab->cab',C,M)+(np.einsum('cnij,nijab->cab',X,H,optimize=True) if H is not None else np.einsum('ckij,kijab->cab',W,B,optimize=True))
def ramp(knots):
    k=np.array(knots);width=np.diff(k);A=np.clip(np.arange(1,N+1)[None,:]-k[:-1,None],0,width[:,None]);dec=np.diff(np.c_[np.zeros(len(GRID)),J][:,k],axis=1)/width;return A,dec
RAMPS=[ramp(np.arange(N+1)),ramp([0,1,2,4,8])]
def fit(Q,sd,ld,n,R,reml=False,design=False):
    df=T*max(n,1)-(D-1 if reml else 0);floor=np.maximum(1e-12,sd*(np.sqrt(2*D)+np.sqrt(-2*np.log(.05))))
    if not design:
        ev,U=np.linalg.eigh(Q);Q=(U*np.maximum(ev,floor[:,None])[:,None,:])@U.swapaxes(-1,-2)
    G=Q[:,:-1,:-1];cross=Q[:,:-1,-1]
    if design:
        ev,U=np.linalg.eigh(G);G=(U*np.maximum(ev,floor[:,None])[:,None,:])@U.swapaxes(-1,-2)
    b=np.linalg.solve(G,cross[...,None])[...,0];res=np.maximum(Q[:,-1,-1]-np.sum(b*cross,axis=1),floor);var=res/df;score=df*np.log(var)+ld+(np.linalg.slogdet(G)[1] if reml else 0);i=np.argmin(score);phi,vi,vg=GRID[i];return np.r_[b[i],phi,R**2*var[i]*np.array([1,vi,vg])]
def direct(Z,rho,rng,split=False):
    sd=1/np.sqrt(2*rho)
    def solve(Q):
        Q=Q+symmetric_noise(rng,len(Q),sd);ev,U=np.linalg.eigh(Q[:-1,:-1]);return (U/np.maximum(ev,2*sd))@U.T@Q[:-1,-1]
    if not split:return solve(np.einsum('ita,itb->ab',Z,Z))
    u=Z[:,:,[1,3]];u=u-u.mean(1,keepdims=True);v=Z[:,:,[0,2,3]].sum(1)/np.sqrt(T);w=solve(np.einsum('ita,itb->ab',u,u));b=solve(v.T@v);return np.array([b[0],w[0],b[1]])
NAMES=['raw grid ML','clipped grid ML','noiseless anchor','noiseless dyadic','hist ML','exact ramp ML','dyadic ramp ML','dyadic REML','dyadic design repair','compact','OLS','split OLS']
def verify():
    Z,ids,_=simulate(42,7,T,.65,.5,.5,N);R=4*np.sqrt(T);Z,_=clip(Z,R);Z/=R;M,B,H,h=moments(Z,ids);Q=quad(M,B,H);A=quad(M,B);st=sufficient(Z,ids)
    for i in range(len(GRID)):
        q,ld=quadratic(st,GRID[i]);np.testing.assert_allclose(Q[i],q,rtol=1e-10,atol=1e-10);np.testing.assert_allclose(L[i]*len(Z)+J[i]@h,ld);assert np.linalg.eigvalsh(A[i]-.97*Q[i]).min()>-1e-9;assert np.linalg.eigvalsh(1.03*Q[i]-A[i]).min()>-1e-9
    for A,d in RAMPS:np.testing.assert_allclose(A.sum(0),np.arange(1,N+1))
    np.testing.assert_allclose(RAMPS[0][1]@RAMPS[0][0],J);print('checks passed',len(GRID),'anchor squared radius',RAD,flush=True)
def run(reps):
    rows=[];zero=np.zeros(len(GRID))
    for groups,theta,factor in itertools.product([32,256],[(0.,0.,0.),(.65,.5,.5),(.85,.1,0.)],[2.5,4.]):
        R=factor*np.sqrt(T);loss=np.empty((reps,3,len(NAMES),7));shifts=[];clips=[]
        for j in range(reps):
            raw,ids,b=simulate(130000+j,groups,T,*theta,N);z,f=clip(raw,R);clips.append(f);z/=R;raw/=R;true=np.r_[b,theta[0],1,theta[1],theta[2]];n=len(z);M,B,H,h=moments(z,ids);Mr,Br,Hr,hr=moments(raw,ids);exact=quad(M,B,H);approx=quad(M,B);ld=L*n+J@h;A,dec=RAMPS[1]
            base=[fit(quad(Mr,Br,Hr),zero,ld,n,R),fit(exact,zero,ld,n,R),fit(approx,zero,ld,n,R),fit(approx,zero,L*n+dec@(A@h),n,R)];shifts.append(np.diff(base,axis=0))
            for i,rho in enumerate([.1,1.,10.]):
                rng=np.random.default_rng(140000+j);sm=1/np.sqrt(.8*rho);sa=np.sqrt(RAD/(.8*rho));sc=1/np.sqrt(.4*rho);nm=np.array([symmetric_noise(rng,D,1) for _ in K]);nb=np.array([[symmetric_noise(rng,D,1) for _ in range(3)] for _ in ks]);noise=np.zeros((len(ks),2,2,D,D));noise[:,0,0]=nb[:,0];noise[:,1,1]=nb[:,1];noise[:,0,1]=noise[:,1,0]=nb[:,2]/np.sqrt(2)
                Q=quad(M+sm*nm,B+sa*np.einsum('kl,lijab->kijab',Fi,noise));sd=np.sqrt(sm**2*np.sum(C*C,axis=1)+sa**2*np.sum(WD*WD,axis=(1,2,3)));hist=h+np.sqrt(3)*sc*rng.normal(size=N);nh=n+np.sqrt(3)*sc*rng.normal();fits=[fit(Q,sd,L*nh+J@hist,nh,R)];eps=rng.normal(size=N)
                for A,dec in RAMPS:
                    c=A@h+sc*eps[:len(A)];p=c.sum();det=L*p+dec@c;fits.append(fit(Q,sd,det,p,R))
                fits += [fit(Q,sd,det,p,R,True),fit(Q,sd,det,p,R,design=True)];bm,cv=compact(z*R,ids,R,rho,rng);fits.append(np.r_[bm,cv]);fits.extend([np.r_[direct(z,rho,rng,s),np.full(4,np.nan)] for s in [False,True]]);loss[j,i]=(np.array(base+fits)-true)**2
        for i,rho in enumerate([.1,1.,10.]):
            l=loss[:,i];score=l[:,:,1:3].sum(2);delta=score-score[:,[-1]];row=dict(groups=groups,theta=theta,radius=factor,rho=rho,clip=float(np.mean(clips)),mse=np.mean(l,axis=0).tolist(),slope_delta=np.mean(delta,axis=0).tolist(),slope_se=(np.std(delta,axis=0,ddof=1)/np.sqrt(reps)).tolist(),shift_rms=np.sqrt(np.mean(np.array(shifts)**2,axis=0)).tolist());rows.append(row);print(groups,theta,factor,rho,'slope',np.round(np.sqrt(score.mean(0)),3),flush=True)
    return rows
if __name__=='__main__':
    verify();reps=int(sys.argv[1]) if len(sys.argv)>1 else 24;rows=run(reps)
    with open('joint_results.json','w') as f:json.dump(dict(names=NAMES,reps=reps,rows=rows),f,indent=2)
