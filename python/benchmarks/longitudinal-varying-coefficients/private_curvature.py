"""TASK-003 independent follow-up: ideal Gaussian simulation only."""
import numpy as np
T=8; B=np.column_stack((np.ones(T),(np.arange(T)-3.5)/np.sqrt(5.25)))
V=B/np.sqrt(T); U=np.linalg.qr(np.column_stack((B,B[:,1]**2)))[0]; U*=np.sign(U[0,0])
L=np.einsum('tk,tl,tm->mkl',B,B,U); s=np.linalg.norm(U,axis=1).max(); v=np.linalg.norm(V,axis=1).max()
truth=np.array([.2,.1,.6,.2,-.4,-.15]); R=4*np.sqrt(T); r=np.sqrt(R**2-2*T); S=2.5*np.sqrt(T); P=np.diag([0,1,0,1,0,1]); blocks=(slice(0,2),slice(2,4),slice(4,6))

def design(w,a):
    return np.concatenate((np.broadcast_to(B,(len(w),T,2)),w[:,:,None]*B,a[:,None,None]/np.sqrt(T)*B),axis=2)

def generate(G,regime,scales,seed):
    rng=np.random.default_rng(seed); phi,vi,vg=regime; ns=rng.integers(4,9,size=G); gid=np.repeat(np.arange(G),ns); n=len(gid)
    x=rng.normal(size=(n,T)); u=rng.normal(size=n); w=(x-x.mean(1,keepdims=True))*scales[0]; a=(u+x.mean(1))*np.sqrt(T)*scales[1]
    f=design(w,a); mu=f@truth; e=rng.normal(size=(n,T))
    for j in range(1,T):e[:,j]=phi*e[:,j-1]+np.sqrt(1-phi**2)*e[:,j]
    y=mu+rng.normal(scale=np.sqrt(vg),size=G)[gid,None]+rng.normal(scale=np.sqrt(vi),size=(n,1))+e
    clip=np.minimum(1,r/np.sqrt(np.sum(f[:,:,2:]**2,axis=(1,2))+np.sum(y*y,axis=1)))
    return w*clip[:,None],a*clip,y*clip[:,None],f,np.mean(clip<1)

def moments(w,a,y):
    return np.r_[U.T@np.sum(w*w,axis=0)/s/r**2,np.sqrt(2)*U[:,1:].T@(w.T@a)/r**2,a@a/r**2,np.sqrt(2)*V.T@np.sum(w*y,axis=0)/v/r**2,np.sqrt(2)*V.T@(y.T@a)/r**2,np.sum(y*y)/r**2,U[:,1:].T@w.sum(0)/r,a.sum()/r,V.T@y.sum(0)/r,len(a)-(np.sum(w*w)+a@a+np.sum(y*y))/r**2]

def decode(m):
    ww=m[:3]*s*r*r; wa=m[3:5]*r*r/np.sqrt(2*T); aa=m[5]*r*r; wy=m[6:8]*v*r*r*np.sqrt(T/2); ay=m[8:10]*r*r/np.sqrt(2)
    iw=m[11:13]*r; ia=m[13]*r; iy=m[14:16]*r*np.sqrt(T); n=m[16]+(np.sqrt(T)*ww[0]+aa+m[10]*r*r)/r**2
    g=np.zeros((6,6)); g[:2,:2]=n*T*np.eye(2); g[2:4,2:4]=np.einsum('m,mkl->kl',ww,L); g[4:,4:]=aa*np.eye(2); g[:2,2:4]=np.einsum('m,mkl->kl',iw,L[1:]); g[:2,4:]=np.sqrt(T)*ia*np.eye(2); g[2:4,4:]=np.einsum('m,mkl->kl',wa,L[1:]); g[2:4,:2]=g[:2,2:4].T; g[4:,:2]=g[:2,4:].T; g[4:,2:4]=g[2:4,4:].T
    return g,np.r_[iy,wy,ay]
E=np.array([decode(e)[0] for e in np.eye(17)])
def tail(E,eta=.05):
    return np.sqrt(2*np.linalg.norm(np.einsum('mij,mjk->ik',E,E),2)*np.log(2*E.shape[1]/eta))
FLOOR=tail(E); BLOCK_FLOORS=np.array([tail(E[:,b,b],.05/3) for b in blocks])

def spectral(A,lo):
    e,u=np.linalg.eigh(A); return (u*np.maximum(e,lo))@u.T

def pilot(m,noise,rho,nref):
    sd=1/np.sqrt(rho); g,c=decode(m+sd*noise); a=g+.005*nref*T*P; repaired=spectral(a,sd*FLOOR)
    return np.linalg.solve(repaired,c),a,sd

def nominal():
    return np.diag([T,T,T-1,T-1,T+1,T+1])+.005*T*P

def private_block(A,sd,nref):
    H=np.zeros_like(A)
    for j,b in enumerate(blocks):
        t=sd*BLOCK_FLOORS[j]/nref
        H[b,b]=spectral(A[b,b]/nref+t*np.eye(2),max(t,1e-8))
    return H

def radius(J,block):
    la=np.linalg.norm(J[:,:2]@B.T,2)
    lw=np.max(np.linalg.norm(B@J[:,2:4].T,axis=1)/np.linalg.norm(B,axis=1))
    lb=np.linalg.norm(J[:,4:]@B.T,2)/np.sqrt(2*T)
    return S*(np.sqrt(la**2+r**2*max(lw**2,lb**2)) if block else la+r*np.sqrt(lw**2+lb**2))

def update(f,y,b,H,nref,rho,noise,block=True,eta=1.):
    J=np.linalg.inv(H); delta=radius(J,block); res=y-f@b
    scale=np.minimum(1,S/np.maximum(1e-300,np.linalg.norm(res,axis=1))); score=np.einsum('nti,nt->i',f,res*scale[:,None])
    shift=J@(score-.005*nref*T*P@b)+delta/np.sqrt(2*rho)*noise
    return b+eta*shift/nref,delta,np.mean(scale<1)

def checks():
    rng=np.random.default_rng(95711); err=0; max_ratio=0; max_full=0
    for _ in range(500):
        w=rng.normal(size=(1,T)); w-=w.mean(1,keepdims=True); a=rng.normal(size=1); y=rng.normal(size=(1,T)); f=design(w,a); scale=r/np.sqrt(np.sum(f[:,:,2:]**2)+np.sum(y*y)); w*=scale; a*=scale; y*=scale; f=design(w,a)
        g,c=decode(moments(w,a,y)); err=max(err,np.max(abs(g-f[0].T@f[0])),np.max(abs(c-f[0].T@y[0])))
        J=np.zeros((6,6))
        for b in blocks:
            M=rng.normal(size=(2,2));J[b,b]=M@M.T+.1*np.eye(2)
        max_ratio=max(max_ratio,S*np.linalg.norm(J@f[0].T,2)/radius(J,True))
        M=rng.normal(size=(6,6));J=M@M.T+.1*np.eye(6)
        max_full=max(max_full,S*np.linalg.norm(J@f[0].T,2)/radius(J,False))
    assert max_ratio<=1+1e-12 and max_full<=1+1e-12 and err<1e-10
    print('diagnostics',err,max_ratio,max_full, 'floors',FLOOR,BLOCK_FLOORS,flush=True)

def run(reps=16):
    checks(); rows=[]; regimes=((0,0,0),(.65,.5,.5),(.85,.1,0),(.52,.03,.02)); scales_list=((1,1),(.5,2),(2,.5)); names=('all','split','nominal','private block','private block damped','private full','isotropic','oracle curvature')
    for G in (32,256):
        nref=6*G
        for ri,reg in enumerate(regimes):
            for si,scales in enumerate(scales_list):
                acc={rho:[] for rho in (.1,1,10)}
                for j in range(reps):
                    seed=1000*G+100*ri+j; w,a,y,_,cl=generate(G,reg,scales,200000+seed); f=design(w,a); m=moments(w,a,y); _,_,_,ft,_=generate(64,reg,scales,300000+seed); mt=ft@truth
                    for rho in acc:
                        rng=np.random.default_rng(810000+seed+int(rho*10000000)); noise=rng.normal(size=17); z=rng.normal(size=6)
                        allb,_,_=pilot(m,noise,rho,nref); split,_,_=pilot(m,noise,.75*rho,nref); b,A,sd=pilot(m,noise,.25*rho,nref)
                        H=private_block(A,sd,nref); t=sd*FLOOR/nref; HF=spectral(A/nref+t*np.eye(6),max(t,1e-8)); HO=nominal(); HO[2:4,2:4]=(T-1)*scales[0]**2*np.eye(2)+.005*T*P[2:4,2:4];HO[4:,4:]=(T+1)*scales[1]**2*np.eye(2)+.005*T*P[4:,4:]
                        opts=[update(f,y,b,HH,nref,.5*rho,z,block,eta) for HH,block,eta in ((nominal(),True,1),(H,True,1),(H,True,.5),(HF,False,1),(T*np.eye(6)+.005*T*P,True,1),(HO,True,1))]
                        def loss(b):return [np.sum((b-truth)**2),np.mean((ft@b-mt)**2),*[np.sum((b[k:k+2]-truth[k:k+2])**2) for k in (0,2,4)]]
                        vals=np.array([loss(bb) for bb in [allb,split]+[o[0] for o in opts]])
                        acc[rho].append((vals,np.array([o[1] for o in opts]),cl))
                for rho,a0 in acc.items():
                    vals,ds,clip=map(np.array,zip(*a0)); mean=vals.mean(0);rows.append((G,ri,si,rho,mean,ds.mean(0),clip.mean())); dif=vals[:,3,0]-vals[:,1,0];print(G,ri,si,rho,mean[:,0].round(5),'private-split paired SE',round(dif.std(ddof=1)/np.sqrt(reps),5),flush=True)
    for si in (0,1,2,None):
        selected=[x for x in rows if si is None or x[2]==si]; a=np.array([x[4] for x in selected]); d=np.array([x[5] for x in selected]);print('scale',si,'rows',len(a),'clip',np.mean([x[6] for x in selected]),'median radii',np.median(d,axis=0),flush=True)
        for j,name in enumerate(names):print(name,'relative split',np.median(a[:,j]/a[:,1],axis=0),'wins',(a[:,j]<a[:,1]).sum(0),flush=True)
        print('private block vs nominal',np.median(a[:,3]/a[:,2],axis=0),'wins',(a[:,3]<a[:,2]).sum(0),flush=True)
    return rows
if __name__=='__main__':run()
