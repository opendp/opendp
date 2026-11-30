import numpy as np
from scipy.optimize import nnls

T=8
B=np.column_stack((np.ones(T),(np.arange(T)-3.5)/np.sqrt(5.25)))
V=B/np.sqrt(T)
U=np.linalg.qr(np.column_stack((B,B[:,1]**2)))[0]
U*=np.sign(U[0,0]) # first column positive constant; other signs arbitrary
L=np.einsum('tk,tl,tm->mkl',B,B,U)
s=np.linalg.norm(U,axis=1).max(); v=np.linalg.norm(V,axis=1).max()
truth=np.array([.2,.1,.6,.2,-.4,-.15])
R=4*np.sqrt(T); r=np.sqrt(R*R-2*T); S=2.5*np.sqrt(T)
P=np.diag([0,1,0,1,0,1])
phis=np.array([-.4,0,.35,.65,.85])

# Strategy: WW(3), WA(2), AA(1), Wy(2), Ay(2), yy(1),
# intercept-W(2), intercept-A(1), intercept-y(2), count deficit(1).
def contribution(w,a,y):
    return np.concatenate((U.T@(w*w)/s/r**2,np.sqrt(2)*a*(U[:,1:].T@w)/r**2,[a*a/r**2],np.sqrt(2)*V.T@(w*y)/v/r**2,np.sqrt(2)*a*(V.T@y)/r**2,[y@y/r**2],U[:,1:].T@w/r,[a/r],V.T@y/r,[1-(w@w+a*a+y@y)/r**2]))

def decode(m):
    ww=m[:3]*s*r*r; wa=m[3:5]*r*r/np.sqrt(2*T); aa=m[5]*r*r
    wy=m[6:8]*v*r*r*np.sqrt(T/2); ay=m[8:10]*r*r/np.sqrt(2)
    iw=m[11:13]*r; ia=m[13]*r; iy=m[14:16]*r*np.sqrt(T)
    n=m[16]+(np.sqrt(T)*ww[0]+aa+m[10]*r*r)/r**2
    g=np.zeros((6,6));g[:2,:2]=n*T*np.eye(2);g[2:4,2:4]=np.einsum('m,mkl->kl',ww,L);g[4:,4:]=aa*np.eye(2)
    g[:2,2:4]=np.einsum('m,mkl->kl',iw,L[1:]);g[:2,4:]=np.sqrt(T)*ia*np.eye(2);g[2:4,4:]=np.einsum('m,mkl->kl',wa,L[1:]);g=g+np.triu(g,2).T # off-block transpose, not within blocks
    # overwrite lower blocks explicitly (the preceding addition also touches symmetric blocks only at distance >=2)
    g[2:4,:2]=g[:2,2:4].T;g[4:,:2]=g[:2,4:].T;g[4:,2:4]=g[2:4,4:].T
    return g,np.r_[iy,wy,ay],n


E=np.array([decode(e)[0] for e in np.eye(17)])
floor=np.sqrt(2*np.linalg.norm(np.einsum('mij,mjk->ik',E,E),2)*np.log(6/.05))

def fit(g,c,pen,f):
    e,u=np.linalg.eigh(g+pen);return u@((u.T@c)/np.maximum(e,f))

def design(w,a):
    return np.concatenate((np.broadcast_to(B,(len(w),T,2)),w[:,:,None]*B,a[:,None,None]/np.sqrt(T)*B),axis=2)

def generate(G,regime,seed):
    rng=np.random.default_rng(seed);phi,vi,vg=regime;ns=rng.integers(4,9,size=G);gid=np.repeat(np.arange(G),ns);n=len(gid)
    x=rng.normal(size=(n,1))+rng.normal(size=(n,T));w=x-x.mean(1,keepdims=True);a=x.mean(1)*np.sqrt(T)
    f=design(w,a);mu=f@truth;e=rng.normal(size=(n,T))
    for j in range(1,T):e[:,j]=phi*e[:,j-1]+np.sqrt(1-phi**2)*e[:,j]
    y=mu+rng.normal(scale=np.sqrt(vg),size=G)[gid,None]+rng.normal(scale=np.sqrt(vi),size=(n,1))+e
    clip=np.minimum(1,r/np.sqrt(np.sum(f[:,:,2:]**2,axis=(1,2))+np.sum(y*y,axis=1)))
    return gid,ns,w*clip[:,None],a*clip,y*clip[:,None],f,y,np.mean(clip<1)

def moments(w,a,y):
    return np.sum([contribution(*z) for z in zip(w,a,y)],axis=0)

def covstats(res,ns):
    fac=np.minimum(1,S/np.maximum(1e-300,np.linalg.norm(res,axis=1)));rr=res*fac[:,None];n=len(rr);G=len(ns)
    q=np.array([np.sum(rr[:,h:]*rr[:,:T-h]) for h in range(3)])/S**2
    z=rr.sum(1)/np.sqrt(T);starts=np.r_[0,np.cumsum(ns)[:-1]]
    D=np.sum((np.add.reduceat(z,starts)**2-np.add.reduceat(z*z,starts))/ns)
    return np.r_[q,n-q[0]],np.array([D/(3*S*S),n-G]),np.mean(fac<1)

ks=[np.eye(T)]+[(np.eye(T,k=h)+np.eye(T,k=-h))/2 for h in (1,2)]
lagrad=np.sqrt(np.linalg.norm(sum(k@k for k in ks),2))
def covfit(lag,grp):
    n=max(1,lag[0]+lag[3]);m=max(1,grp[1]);c=lag[:3]*S*S/(n*(T-np.arange(3)));g=grp[0]*3*S*S/(T*m)
    best=None
    for phi in phis:
        A=np.array([[1,1,1],[phi,1,1],[phi**2,1,1],[0,0,1.]])
        x,err=nnls(A,np.r_[c,g]);cand=(err,phi,*x)
        if best is None or cand[0]<best[0]:best=cand
    return np.array(best[1:]) # phi, sigma2, vi, vg

def covprivate(res,ns,rho,rng):
    l,g,frac=covstats(res,ns)
    return covfit(l+rng.normal(size=4)*lagrad/np.sqrt(2*.6*rho),g+rng.normal(size=2)*np.sqrt(2)/np.sqrt(2*.4*rho)),frac

def gls(f,y,ns,theta,rho,rng,pen):
    phi,sig,vi,vg=theta;vi=np.clip(vi/max(sig,.05),0,20);vg=np.clip(vg/max(sig,.05),0,20)
    A=phi**np.abs(np.arange(T)[:,None]-np.arange(T)[None,:])+vi
    Q=np.linalg.inv(A);v0=Q@np.ones(T);a0=v0.sum();z=np.concatenate((f,y[:,:,None]),axis=2)
    M=np.einsum('nti,ntj->ij',z,Q@z);u=np.einsum('t,ntk->nk',v0,z);tot=np.add.reduceat(u,np.r_[0,np.cumsum(ns)[:-1]],axis=0)
    c=vg/(1+vg*ns*a0);M-=np.einsum('n,ni,nj->ij',c,tot,tot)
    # parent regularized mean scatter: <=3 R^2 ||v||^2/a, omitted at vg=0
    delta=R*R*(np.linalg.norm(Q,2)+(3*(v0@v0)/a0 if vg>0 else 0));sd=delta/np.sqrt(2*rho)
    N=rng.normal(size=(7,7));N=(N+N.T)/2*sd;f0=sd*np.sqrt(7*np.log(6/.05))
    return fit(M[:6,:6]+N[:6,:6],M[:6,6]+N[:6,6],pen,f0)

def checks():
    rng=np.random.default_rng(8291);mx=0.;err=0.
    for _ in range(1000):
        w=rng.normal(size=T);w-=w.mean();a=rng.normal();y=rng.normal(size=T);norm=np.sqrt(w@w+a*a+y@y);w*=r/norm;a*=r/norm;y*=r/norm
        m=contribution(w,a,y);mx=max(mx,m@m);f=design(w[None,:],np.array([a]))[0];g,c,n=decode(m);err=max(err,np.max(np.abs(g-f.T@f)),np.max(np.abs(c-f.T@y)),abs(n-1));assert m@m<=2+1e-12
        for h in (1,2):
            z=np.column_stack((w,np.full(T,a/np.sqrt(T)),y));up=U[h:];coef=np.linalg.lstsq(up,(B[h:,:,None]*B[:-h,None,:]).reshape(T-h,4),rcond=None)[0]
            M=np.einsum('tm,ta,tb->mab',up,z[h:],z[:-h]);target=np.einsum('tk,tl,ta,tb->klab',B[h:],B[:-h],z[h:],z[:-h]);assert np.allclose(np.einsum('mkl,mab->klab',coef.reshape(3,2,2),M),target)
    print('checks max norm2/reconstruction',mx,err,'lagrad',lagrad,'floor',floor,flush=True)

def run(reps=12):
    checks();rows=[]
    for G in (32,256):
        for ri,reg in enumerate(((0,0,0),(.65,.5,.5),(.85,.1,0),(.52,.03,.02))):
            ref=np.array([reg[0],1,reg[1],reg[2]]);acc={rho:[] for rho in (.1,1,10)};clip=[]
            for j in range(reps):
                seed=1000*G+100*ri+j;_,ns,w,a,y,fraw,yraw,cl=generate(G,reg,200000+seed);f=design(w,a);m=moments(w,a,y);g,c,n=decode(m);pen=.005*6*G*T*P;_,_,_,_,_,ft,_,_=generate(64,reg,300000+seed);mt=ft@truth
                b0=fit(g,c,pen,1e-8);br=fit(np.einsum('nti,ntj->ij',fraw,fraw),np.einsum('nti,nt->i',fraw,yraw),pen,1e-8)
                lor,gor,_=covstats(y-f@truth,ns);co=covfit(lor,gor);lraw,graw,_=covstats(yraw-fraw@truth,ns);cr=covfit(lraw,graw);clip.append(cl)
                for rho in acc:
                    rng=np.random.default_rng(400000+seed+int(rho*10000000));noise=rng.normal(size=17);vals=[];covs=[]
                    for frac in (1,.5,.25):
                        sd=np.sqrt(2)/np.sqrt(2*rho*frac);gg,cc,_=decode(m+sd*noise);b=fit(gg,cc,pen,sd*floor)
                        if frac<1:
                            cv,rc=covprivate(y-f@b,ns,rho*(.5 if frac==.5 else .25),rng);covs.append(np.r_[(cv-ref)**2,rc])
                        if frac==.25:b=gls(f,y,ns,cv,.5*rho,rng,pen)
                        vals.append([np.sum((b-truth)**2),np.mean((ft@b-mt)**2),np.sum((b-b0)**2),*[(b[k:k+2]-truth[k:k+2])@(b[k:k+2]-truth[k:k+2]) for k in (0,2,4)]])
                    acc[rho].append(np.r_[np.array(vals).ravel(),np.array(covs).ravel(),np.sum((b0-truth)**2),np.sum((br-truth)**2),np.sum((b0-br)**2),(co-ref)**2,(cr-ref)**2])
            for rho,arr in acc.items():
                arr=np.asarray(arr);a0=arr.mean(0);rows.append(a0);diff=arr[:,6]-arr[:,0];print(G,ri,rho,'mean loss',a0[[0,6,12]],'cov',a0[18:22],a0[23:27],'clip',np.mean(clip),'paired diff se',diff.std(ddof=1)/np.sqrt(reps),flush=True)
    a=np.array(rows);print('mean ratios split/all',np.median(a[:,6:12]/a[:,:6],axis=0),'wins',(a[:,6:12]<a[:,:6]).sum(0));print('gls/all',np.median(a[:,12:18]/a[:,:6],axis=0),'wins',(a[:,12:18]<a[:,:6]).sum(0));print('cov gls/split',np.median(a[:,23:27]/np.maximum(a[:,18:22],1e-30),axis=0));print('cov split median rmse',np.median(np.sqrt(a[:,18:22]),axis=0),'oracle',np.median(np.sqrt(a[:,31:35]),axis=0));print('resclip',a[:,22].mean(),a[:,27].mean(),'np raw/clipped loss',np.median(a[:,29]),np.median(a[:,28]),'clip shift',np.median(a[:,30]));return a

if __name__=='__main__':run()
