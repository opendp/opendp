"""Ideal person-add/remove Gaussian longitudinal regression simulation."""
import itertools
import json
import numpy as np
from check_anchor import factor, sensitivity

T=8; N=32; D=3; EPS=.03; R=np.sqrt(T)*2.5
BETA=np.array([.5,-.3]); SIGMA=.5

def basis():
    e=np.zeros(T);e[[0,-1]]=1; f=1-e
    Q=np.stack([e/np.linalg.norm(e),f/np.linalg.norm(f)],axis=1)
    K=np.array([np.eye(T),np.diag(f),np.eye(T,k=1)+np.eye(T,k=-1),np.outer(e,e),np.outer(e,f)+np.outer(f,e),np.outer(f,f)])
    _,s,V=np.linalg.svd(K.reshape(6,-1),full_matrices=False)
    assert s[-1]>1e-10
    return Q,V.reshape(6,T,T)

Q,K=basis(); ks=np.r_[0,np.geomspace(EPS/(1-EPS),N/(2*np.sqrt(EPS)),int(np.ceil(np.log2((N/(2*np.sqrt(EPS)))/(EPS/(1-EPS)))))+1)]
GRID=np.array(list(itertools.product((0.,.35,.7,.9),(0.,.25,1.),(0.,.25,1.,4.))))

def shape(phi,l0,lg):
    A=phi**np.abs(np.arange(T)[:,None]-np.arange(T))+l0*np.ones((T,T))
    ai=np.linalg.inv(A);v=ai@np.ones(T);a=v.sum()
    k=1/(lg*a) if lg else np.inf
    return A,ai,v,a,k

def interpolate(k):
    w=np.zeros(len(ks))
    if k>=ks[-1]: w[-1]=ks[-1]/k
    else:
        j=np.searchsorted(ks,k,side='right');l,h=ks[j-1:j+1];w[j]=(k-l)/(h-l);w[j-1]=1-w[j]
    return w

def setup():
    coeff=[]; weights=[]; det=[]; exact=[]
    for phi,l0,lg in GRID:
        A,ai,v,a,k=shape(phi,l0,lg);z=Q.T@v
        coeff.append(np.einsum('kij,ij->k',K,ai))
        weights.append(-interpolate(k)[:,None,None]*np.outer(z,z)[None]/a)
        n=np.arange(1,N+1);det.append(np.linalg.slogdet(A)[1]*n+np.log1p(n/k))
        exact.append(-np.outer(z,z)[None]/(a*(n[:,None,None]+k)))
    return map(np.array,(coeff,weights,det,exact))

C,W,L,E=setup()

def sym_noise(rng,shape,d=D):
    a=rng.normal(size=(*shape,d,d));return (a+a.swapaxes(-1,-2))/2

def moments(Z,sizes):
    M=np.einsum('nta,ktv,nvb->kab',Z,K,Z,optimize=True)
    U=np.einsum('ti,ntd->nid',Q,Z)
    sums=np.add.reduceat(U,np.r_[0,np.cumsum(sizes)[:-1]],axis=0)
    outer=np.einsum('gia,gjb->gijab',sums,sums)
    B=np.einsum('gijab,gk->kijab',outer,1/(sizes[:,None]+ks),optimize=True)
    # Exact reference only: size-indexed matrices never released.
    H=np.zeros((N,2,2,D,D));np.add.at(H,sizes-1,outer)
    h=np.bincount(sizes,minlength=N+1)[1:]
    return M,B,H,h

def base_quad(M):return np.einsum('ck,kab->cab',C,M)

def reconstruct(M,B):return base_quad(M)+np.einsum('ckij,kijab->cab',W,B,optimize=True)

def floor_solve(G,sd):
    # Same simple public noise-aware flooring for all strategies. Augmented
    # PSD flooring is a heuristic, not a certified likelihood estimator.
    ev,U=np.linalg.eigh(G)
    floor=np.maximum(1e-10,sd*(np.sqrt(2*D)+np.sqrt(-2*np.log(.05))))
    P=(U*np.maximum(ev,floor[...,None])[...,None,:])@U.swapaxes(-1,-2)
    beta=np.linalg.solve(P[...,:-1,:-1],P[...,:-1,-1,None])[...,0]
    residual=P[...,-1,-1]-np.sum(beta*P[...,:-1,-1],axis=-1)
    return beta,residual

def fit(G,sd,logdet,count):
    beta,res=floor_solve(G,sd)
    var=np.maximum(res/(T*max(1,count)),1e-12)
    score=T*max(1,count)*np.log(var)+logdet
    j=np.argmin(score)
    phi,l0,lg=GRID[j]
    return np.r_[beta[j],phi,R**2*var[j]*np.array([1,l0,lg])]

def generate(rng,g,phi,l0,lg):
    sizes=rng.choice([4,8,16,32],size=g,p=[.35,.35,.2,.1]); n=sum(sizes)
    X=.5*rng.normal(size=(n,T,D-1))+.25*rng.normal(size=(n,1,D-1))
    V=phi**np.abs(np.arange(T)[:,None]-np.arange(T)); Lr=np.linalg.cholesky(V)
    y=X@BETA+SIGMA*(rng.normal(size=(n,T))@Lr.T+np.sqrt(l0)*rng.normal(size=(n,1))+np.sqrt(lg)*np.repeat(rng.normal(size=g),sizes)[:,None])
    Z=np.concatenate([X,y[...,None]],axis=-1)/R
    norms=np.linalg.norm(Z,axis=(1,2));Z/=np.maximum(1,norms)[:,None,None]
    return Z,sizes,np.mean(norms>1)

def moment_fit(Z,sizes,rho,rng):
    # Selected ordinary and two lag Grams, plus one cross-person mean Gram.
    H=np.array([np.eye(T), (np.eye(T,k=1)+np.eye(T,k=-1))/2,
                (np.eye(T,k=2)+np.eye(T,k=-2))/2])
    hn=np.linalg.norm(H,axis=(1,2)); H/=hn[:,None,None]
    M=np.einsum('nta,htv,nvb->hab',Z,H,Z,optimize=True)
    u=Z.sum(axis=1)/np.sqrt(T)
    starts=np.r_[0,np.cumsum(sizes)[:-1]]
    S=np.add.reduceat(u,starts,axis=0)
    selfG=np.add.reduceat(np.einsum('ia,ib->iab',u,u),starts,axis=0)
    cross=np.sum((np.einsum('ga,gb->gab',S,S)-selfG)/sizes[:,None,None],axis=0)
    sm=1/np.sqrt(2*.4*rho); sc=3/np.sqrt(2*.4*rho)
    sn=np.sqrt(2/(2*.2*rho))
    M+=sm*sym_noise(rng,(3,));cross+=sc*sym_noise(rng,())
    n,g=np.array([len(Z),len(sizes)])+sn*rng.normal(size=2)
    beta,_=floor_solve(M[0]*hn[0],np.array(sm*hn[0]))
    v=np.r_[-beta,1.]
    c=R**2*np.einsum('a,hab,b->h',v,M,v)*hn/(np.arange(T,T-3,-1)*max(1,n))
    # Fit the three marginal autocovariances on the same public phi grid,
    # with nonnegative residual variance and total random-intercept variance.
    best=None
    for phi in np.unique(GRID[:,0]):
        A=np.column_stack([phi**np.arange(3),np.ones(3)])
        x=np.linalg.lstsq(A,c,rcond=None)[0]
        options=[np.array([max(0,A[:,0]@c/(A[:,0]@A[:,0])),0]),
                 np.array([0,max(0,c.mean())])]
        if np.min(x)>=0: options.append(x)
        for x in options:
            loss=np.sum((A@x-c)**2)
            if best is None or loss<best[0]:best=(loss,phi,*x)
    _,phi,sigma,total=best
    shared=np.clip(R**2*(v@cross@v)/(T*max(1,n-g)),0,total)
    return np.r_[beta,phi,sigma,total-shared,shared]

def run(reps=24,seed=48013):
    rng=np.random.default_rng(seed);mom_rng=np.random.default_rng(seed+1);records=[]
    Fs=[factor(len(ks),k) for k in ('direct','difference')]; invs=[np.linalg.inv(f) for f in Fs]; rad=[sensitivity(ks,f,N) for f in Fs]
    for g,rho,phi,l0,lg in itertools.product((32,128,512),(.5,4.,32.),(.35,.7),(.25,1.),(.25,1.)):
        ix=np.flatnonzero(np.all(GRID==[phi,l0,lg],axis=1))[0]
        A,ai,v,a,k=shape(phi,l0,lg)
        # direct known-shape covariance release: individual + shared correction
        # triangle certificate; compare only coefficients, no variance fit.
        db=max([1/(1+k)]+[(2*n+abs(1-n*n/(n+k)))/(n+k+1) for n in range(1,N)])
        known_rad=np.linalg.norm(ai,2)+(v@v/a)*db
        known_sd=known_rad/np.sqrt(2*rho)
        # use a common budget split to isolate the anchor factor
        sm=1/np.sqrt(2*.4*rho); sh=np.sqrt(3/(2*.2*rho)); sa=np.sqrt(np.array(rad)/(2*.4*rho))
        sd=[np.sqrt(sm**2*np.sum(C*C,axis=1)+s**2*np.sum(np.einsum('ckij,kl->clij',W,f)**2,axis=(1,2,3))) for s,f in zip(sa,invs)]
        losses=np.zeros((6,5)); truevar=np.zeros((4,4)); clips=0.; oracle_shape=0; selected=np.zeros(4)
        for _ in range(reps):
            Z,sizes,clip=generate(rng,g,phi,l0,lg); clips+=clip; n=sum(sizes)
            M,B,H,h=moments(Z,sizes)
            exact=base_quad(M)+np.einsum('cnij,nijab->cab',E,H,optimize=True)
            approx=reconstruct(M,B)
            oracle=fit(exact,np.zeros(len(GRID)),L@h,n)
            interp=fit(approx,np.zeros(len(GRID)),L@h,n)
            oracle_shape+=np.allclose(oracle[2],phi)
            nm=sym_noise(rng,(len(K),)); nh=rng.normal(size=N); nn=rng.normal()
            # Generate the isometric Sym(2) x Sym(D) Gaussian directly.
            raw=sym_noise(rng,(len(ks),3)); nb=np.zeros((len(ks),2,2,D,D))
            nb[:,0,0]=raw[:,0];nb[:,1,1]=raw[:,1];nb[:,0,1]=nb[:,1,0]=raw[:,2]/np.sqrt(2)
            obs=[]
            for f,s,dev in zip(invs,sa,sd):
                Bn=B+s*np.einsum('kl,lijab->kijab',f,nb)
                est=fit(reconstruct(M+sm*nm,Bn),dev,L@(h+sh*nh),n+sh*nn)
                obs.append(est)
            olsG=np.einsum('nta,ntb->ab',Z,Z); noise=sym_noise(rng,())
            ols,_=floor_solve(olsG+noise/np.sqrt(2*rho),np.array(1/np.sqrt(2*rho)))
            gls,_=floor_solve(exact[ix]+known_sd*noise,np.array(known_sd))
            true=np.r_[BETA,phi,SIGMA**2*np.array([1,l0,lg])]
            # compare coefficients to same clipped-data exact grid ML; true
            # parameters also useful but clipping changes Gaussian model.
            mom=moment_fit(Z,sizes,rho,mom_rng)
            for j,est in enumerate([interp,*obs,np.r_[ols,np.zeros(4)],np.r_[gls,np.zeros(4)],mom]):
                losses[j,0]+=np.sum((est[:2]-oracle[:2])**2)
                losses[j,1]+=np.sum((est[:2]-BETA)**2)
                if j<3 or j==5:
                    jj=j if j<3 else 3
                    truevar[jj]+=(est[2:]-true[2:])**2
                    losses[j,2]+= (est[2]-oracle[2])**2
                    losses[j,3]+= (est[3]-oracle[3])**2
                    losses[j,4]+=np.sum((est[4:]-oracle[4:])**2)
                    selected[jj]+=np.allclose(est[2],oracle[2])
        records.append(dict(groups=g,rho=rho,phi=phi,l0=l0,lg=lg,clip=clips/reps,loss=(losses/reps).tolist(),agreement=(selected/reps).tolist(),truevar=(truevar/reps).tolist(),oracle_phi=oracle_shape/reps))
    return records

if __name__=='__main__':
    import sys
    rec=run(int(sys.argv[1]) if len(sys.argv)>1 else 24)
    with open('fit_results.json','w') as f:json.dump(rec,f)
    print('configs',len(rec),'clip',np.mean([r['clip'] for r in rec]))
    for g in (32,128,512,'all'):
        a=np.array([r['loss'] for r in rec if g=='all' or r['groups']==g])
        print(g,'median absolute',np.median(a,axis=0))
        print('diff/direct',np.median(a[:,2]/np.maximum(a[:,1],1e-30),axis=0),'wins',(a[:,2]<a[:,1]).sum(axis=0))
        print('diff/ols, diff/gls',np.median(a[:,2,:2]/a[:,3,:2],axis=0),np.median(a[:,2,:2]/a[:,4,:2],axis=0))
        print('mom/diff',np.median(a[:,5]/np.maximum(a[:,2],1e-30),axis=0),'wins',(a[:,5]<a[:,2]).sum(axis=0))
        t=np.array([r['truevar'] for r in rec if g=='all' or r['groups']==g])
        print('mom/diff true variance ratios',np.median(t[:,3]/np.maximum(t[:,2],1e-30),axis=0))
        print('mom/diff true joint random variance ratio',np.median(t[:,3,2:].sum(axis=1)/np.maximum(t[:,2,2:].sum(axis=1),1e-30)))
