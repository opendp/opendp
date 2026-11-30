"""Research-only direct coefficient updates for TASK-003. Ideal Gaussian arithmetic."""
import numpy as np
from scipy.optimize import nnls

T=8
B=np.column_stack((np.ones(T),(np.arange(T)-3.5)/np.sqrt(5.25)))
V=B/np.sqrt(T)
U=np.linalg.qr(np.column_stack((B,B[:,1]**2)))[0]
U*=np.sign(U[0,0])
L=np.einsum('tk,tl,tm->mkl',B,B,U)
s=np.linalg.norm(U,axis=1).max(); v=np.linalg.norm(V,axis=1).max()
truth=np.array([.2,.1,.6,.2,-.4,-.15]); R=4*np.sqrt(T); r=np.sqrt(R*R-2*T); S=2.5*np.sqrt(T)
P=np.diag([0,1,0,1,0,1]); phis=np.array([-.4,0,.35,.65,.85]); C=np.eye(T)-np.ones((T,T))/T

def design(w,a):
    return np.concatenate((np.broadcast_to(B,(len(w),T,2)),w[:,:,None]*B,a[:,None,None]/np.sqrt(T)*B),axis=2)

def generate(G,regime,seed):
    rng=np.random.default_rng(seed);phi,vi,vg=regime;ns=rng.integers(4,9,size=G);gid=np.repeat(np.arange(G),ns);n=len(gid)
    x=rng.normal(size=(n,1))+rng.normal(size=(n,T));w=x-x.mean(1,keepdims=True);a=x.mean(1)*np.sqrt(T)
    f=design(w,a);mu=f@truth;e=rng.normal(size=(n,T))
    for j in range(1,T):e[:,j]=phi*e[:,j-1]+np.sqrt(1-phi**2)*e[:,j]
    y=mu+rng.normal(scale=np.sqrt(vg),size=G)[gid,None]+rng.normal(scale=np.sqrt(vi),size=(n,1))+e
    clip=np.minimum(1,r/np.sqrt(np.sum(f[:,:,2:]**2,axis=(1,2))+np.sum(y*y,axis=1)))
    return ns,w*clip[:,None],a*clip,y*clip[:,None],f,np.mean(clip<1)

def moments(w,a,y):
    n=len(a); q0=U.T@np.sum(w*w,axis=0)/s/r**2; q1=np.sqrt(2)*U[:,1:].T@(w.T@a)/r**2
    q2=a@a/r**2; q3=np.sqrt(2)*V.T@np.sum(w*y,axis=0)/v/r**2; q4=np.sqrt(2)*V.T@(y.T@a)/r**2
    q5=np.sum(y*y)/r**2; l0=U[:,1:].T@w.sum(0)/r;l1=a.sum()/r;l2=V.T@y.sum(0)/r
    return np.r_[q0,q1,q2,q3,q4,q5,l0,l1,l2,n-(np.sum(w*w)+a@a+np.sum(y*y))/r**2]

def decode(m):
    ww=m[:3]*s*r*r;wa=m[3:5]*r*r/np.sqrt(2*T);aa=m[5]*r*r
    wy=m[6:8]*v*r*r*np.sqrt(T/2);ay=m[8:10]*r*r/np.sqrt(2)
    iw=m[11:13]*r;ia=m[13]*r;iy=m[14:16]*r*np.sqrt(T)
    n=m[16]+(np.sqrt(T)*ww[0]+aa+m[10]*r*r)/r**2
    g=np.zeros((6,6));g[:2,:2]=n*T*np.eye(2);g[2:4,2:4]=np.einsum('m,mkl->kl',ww,L);g[4:,4:]=aa*np.eye(2)
    g[:2,2:4]=np.einsum('m,mkl->kl',iw,L[1:]);g[:2,4:]=np.sqrt(T)*ia*np.eye(2);g[2:4,4:]=np.einsum('m,mkl->kl',wa,L[1:]);g[2:4,:2]=g[:2,2:4].T;g[4:,:2]=g[:2,4:].T;g[4:,2:4]=g[2:4,4:].T
    return g,np.r_[iy,wy,ay]
E=np.array([decode(e)[0] for e in np.eye(17)])
floor=np.sqrt(2*np.linalg.norm(np.einsum('mij,mjk->ik',E,E),2)*np.log(6/.05))

def fit(m,noise,rho,nref):
    sd=1/np.sqrt(rho);g,c=decode(m+sd*noise);e,u=np.linalg.eigh(g+.005*nref*T*P)
    return u@((u.T@c)/np.maximum(e,sd*floor))

ks=[np.eye(T)]+[(np.eye(T,k=h)+np.eye(T,k=-h))/2 for h in (1,2)]
lagrad=np.sqrt(np.linalg.norm(sum(k@k for k in ks),2))
def covprivate(res,ns,rho,noise):
    fac=np.minimum(1,S/np.maximum(1e-300,np.linalg.norm(res,axis=1)));rr=res*fac[:,None];n=len(rr);G=len(ns)
    q=np.array([np.sum(rr[:,h:]*rr[:,:T-h]) for h in range(3)])/S**2
    z=rr.sum(1)/np.sqrt(T);starts=np.r_[0,np.cumsum(ns)[:-1]]
    D=np.sum((np.add.reduceat(z,starts)**2-np.add.reduceat(z*z,starts))/ns)
    lag=np.r_[q,n-q[0]]+noise[:4]*lagrad/np.sqrt(2*.6*rho)
    grp=np.array([D/(3*S*S),n-G])+noise[4:]*np.sqrt(2)/np.sqrt(2*.4*rho)
    n=max(1,lag[0]+lag[3]);m=max(1,grp[1]);c=lag[:3]*S*S/(n*(T-np.arange(3)));g=grp[0]*3*S*S/(T*m)
    best=None
    for phi in phis:
        A=np.array([[1,1,1],[phi,1,1],[phi**2,1,1],[0,0,1.]])
        x,err=nnls(A,np.r_[c,g]);cand=(err,phi,*x)
        if best is None or cand[0]<best[0]:best=cand
    return np.array(best[1:])

def reference(Q):
    # Expected raw one-person curvature under public simulation covariate law.
    H=np.zeros((6,6));H[:2,:2]=B.T@Q@B;H[2:4,2:4]=B.T@(Q*C)@B;H[4:,4:]=(1+1/T)*H[:2,:2]
    return H+.005*T*P

def reference_fit(m,noise,rho,nref,weight):
    sd=1/np.sqrt(rho);g,c=decode(m+sd*noise)
    h=(1-weight)*(g+.005*nref*T*P)+weight*nref*reference(np.eye(T))
    e,u=np.linalg.eigh(h)
    return u@((u.T@c)/np.maximum(e,max(1e-8,(1-weight)*sd*floor)))

def marginal(theta,blend):
    phi,sig,vi,vg=theta
    Q=np.linalg.inv(phi**np.abs(np.arange(T)[:,None]-np.arange(T)[None,:])+np.clip((vi+vg)/max(sig,.05),0,20))
    Q/=np.trace(Q)/T
    return (1-blend)*np.eye(T)+blend*Q

def score_bound(Q,H):
    # F=[B, diag(w)B, (a/sqrt(T))B], ||diag(w)B||_F^2+2a^2<=r^2.
    # ||H^-1 F'Q||_op <= sqrt(alpha^2+r^2 max(w^2, a^2)).
    # Each row of H_w^-1 B' has normalized length per expanded-feature row.
    J=np.linalg.inv(H);Ja=J[:2,:2];Jw=J[2:4,2:4];Jb=J[4:,4:]
    la=np.linalg.norm(Ja@B.T@Q,2)
    lw=np.linalg.norm(Q,2)*np.max(np.linalg.norm(B@Jw,axis=1)/np.linalg.norm(B,axis=1))
    lb=np.linalg.norm(Jb@B.T@Q,2)/np.sqrt(2*T)
    return S*np.sqrt(la*la+r*r*max(lw*lw,lb*lb))

def update(f,y,b,Q,nref,rho,noise,refscale=(1.,1.)):
    H=reference(Q); H[2:4,2:4]*=refscale[0]; H[4:,4:]*=refscale[1]
    J=np.linalg.inv(H);radius=score_bound(Q,H)
    res=y-f@b;fac=np.minimum(1,S/np.maximum(1e-300,np.linalg.norm(res,axis=1)));res=res*fac[:,None]
    score=np.einsum('nti,nt->i',f,res@Q)
    # Release the preconditioned score directly (not Gram or unweighted score).
    shift=J@score+radius/np.sqrt(2*rho)*noise-J@(.005*nref*T*P@b)
    return b+shift/nref,np.mean(fac<1),radius

def check():
    rng=np.random.default_rng(83013);max_ratio=0.;maxerr=0.
    for _ in range(1000):
        w=rng.normal(size=(1,T));w-=w.mean(1,keepdims=True);a=rng.normal(size=1);f=design(w,a)
        y=rng.normal(size=(1,T));scale=r/np.sqrt(np.sum(f[:,:,2:]**2)+np.sum(y*y));w*=scale;a*=scale;y*=scale;f=design(w,a)
        g,c=decode(moments(w,a,y));maxerr=max(maxerr,np.max(abs(g-f[0].T@f[0])),np.max(abs(c-f[0].T@y[0])))
        Q=marginal(np.array([rng.choice(phis),1,rng.uniform(0,2),rng.uniform(0,2)]),rng.uniform());H=reference(Q)
        bound=score_bound(Q,H);actual=S*np.linalg.norm(np.linalg.solve(H,f[0].T@Q),2);max_ratio=max(max_ratio,actual/bound)
        assert actual<=bound+1e-12
    print('checks max reconstruction error',maxerr,'max score radius ratio',max_ratio,flush=True)

def run(reps=16):
    check();rows=[];regimes=((0,0,0),(.65,.5,.5),(.85,.1,0),(.52,.03,.02))
    for G in (32,256):
        nref=6*G
        for ri,reg in enumerate(regimes):
            ref=np.array([reg[0],1,reg[1],reg[2]]);acc={rho:[] for rho in (.1,1,10)}
            for j in range(reps):
                seed=1000*G+100*ri+j;ns,w,a,y,_,_=generate(G,reg,200000+seed);f=design(w,a);m=moments(w,a,y)
                _,_,_,_,ft,_=generate(64,reg,300000+seed);mt=ft@truth
                for rho in acc:
                    rng=np.random.default_rng(710000+seed+int(rho*10000000));noise=rng.normal(size=17);cvnoise=rng.normal(size=6);scnoise=rng.normal(size=6)
                    allb=fit(m,noise,rho,nref);split=fit(m,noise,.75*rho,nref);pilot=fit(m,noise,.25*rho,nref)
                    cvsplit=covprivate(y-f@split,ns,.25*rho,cvnoise);cvpilot=covprivate(y-f@pilot,ns,.25*rho,cvnoise)
                    b0,cl0,d0=update(f,y,pilot,np.eye(T),nref,.5*rho,scnoise)
                    b1,cl1,d1=update(f,y,pilot,marginal(cvpilot,.25),nref,.5*rho,scnoise)
                    b2,cl2,d2=update(f,y,pilot,marginal(cvpilot,1),nref,.5*rho,scnoise)
                    # Diagnostic public-information direct target from a fixed zero pilot, all mean budget .75rho.
                    bz,clz,dz=update(f,y,np.zeros(6),np.eye(T),nref,.75*rho,scnoise)
                    cvz=covprivate(y-f@bz,ns,.25*rho,cvnoise)
                    cvols=covprivate(y-f@b0,ns,.25*rho,cvnoise)
                    bunder,_,_=update(f,y,pilot,np.eye(T),nref,.5*rho,scnoise,(.5,.5))
                    bover,_,_=update(f,y,pilot,np.eye(T),nref,.5*rho,scnoise,(2.,2.))
                    bref=reference_fit(m,noise,.75*rho,nref,1.)
                    bhalf=reference_fit(m,noise,.75*rho,nref,.5)
                    def loss(b):return [np.sum((b-truth)**2),np.mean((ft@b-mt)**2),*[np.sum((b[k:k+2]-truth[k:k+2])**2) for k in (0,2,4)]]
                    acc[rho].append((np.array([loss(b) for b in (allb,split,pilot,b0,b1,b2,bz,bunder,bover,bref,bhalf)]),np.array([(cv-ref)**2 for cv in (cvsplit,cvpilot,cvz,cvols)]),np.array([cl0,cl1,cl2,clz]),np.array([d0,d1,d2,dz])))
            for rho,a in acc.items():
                vals,covs,clips,ds=map(np.array,zip(*a));means=vals.mean(0);rows.append((means,covs.mean(0),clips.mean(0),ds.mean(0)))
                diff=vals[:,3,0]-vals[:,1,0];print(G,ri,rho,'integrated',means[:,0].round(5),'paired diff SE',round(diff.std(ddof=1)/np.sqrt(reps),5),flush=True)
    vals,covs,clips,ds=map(np.array,zip(*rows));
    for j,label in enumerate(('all','split','pilot','targeted OLS','targeted blend','targeted marginal GLS','direct zero pilot','under curvature','over curvature','reference moments','half-reference moments')):
        print(label,'ratios vs split',np.median(vals[:,j]/vals[:,1],axis=0),'wins',(vals[:,j]<vals[:,1]).sum(0))
    print('cov rmse',np.median(np.sqrt(covs),axis=0));print('late covariance vs split',np.median(covs[:,3]/np.maximum(covs[:,0],1e-30),axis=0),(covs[:,3]<covs[:,0]).sum(0));print('late covariance vs early',np.median(covs[:,3]/np.maximum(covs[:,1],1e-30),axis=0),(covs[:,3]<covs[:,1]).sum(0));print('resclip',clips.mean(0),'radius',np.median(ds,axis=0));print('targeted OLS vs all',np.median(vals[:,3]/vals[:,0],axis=0),(vals[:,3]<vals[:,0]).sum(0));print('targeted blend vs OLS',np.median(vals[:,4]/vals[:,3],axis=0),(vals[:,4]<vals[:,3]).sum(0));print('targeted OLS vs half-reference',np.median(vals[:,3]/vals[:,10],axis=0),(vals[:,3]<vals[:,10]).sum(0));print('targeted OLS vs reference',np.median(vals[:,3]/vals[:,9],axis=0),(vals[:,3]<vals[:,9]).sum(0));print('direct vs all',np.median(vals[:,6]/vals[:,0],axis=0),(vals[:,6]<vals[:,0]).sum(0));return rows

if __name__=='__main__':run()
