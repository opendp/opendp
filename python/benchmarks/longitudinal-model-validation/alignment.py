"""Ideal Gaussian research: public covariance, person addition/removal."""
import numpy as np
from scipy.linalg import null_space

T=8; PHI=.85; VI=VG=.5; CAP=6
E=null_space(np.ones((1,T))); q=np.ones(T)/np.sqrt(T)
A=PHI**np.abs(np.arange(T)[:,None]-np.arange(T))
lam,U=np.linalg.eigh(E.T@A@E)
B=E@U; beta=np.array([.2,.6,-.4]); P=np.linalg.inv(A+VI)
v=P.sum(1); a=v.sum(); k=1/(VG*a)
n=np.arange(CAP); D=np.max((2*n+abs(1-n*n/(n+k)))/(n+k+1))
full_bound=np.linalg.norm(P,2)+(v@v/a)*D


def data(seed,G,alignment):
    rng=np.random.default_rng(seed); m=G*CAP
    weights=np.ones(T-1)
    if alignment=='low': weights[0]=12
    if alignment=='high': weights[-1]=12
    weights*=T/weights.sum()
    x=(rng.normal(size=(m,T-1))*np.sqrt(weights))@B.T
    z=np.broadcast_to(rng.normal(size=(m,1)),(m,T))
    X=np.stack([np.ones_like(x),x,z],-1)
    y=X@beta+np.repeat(rng.normal(size=G)*np.sqrt(VG),CAP)[:,None]+rng.normal(size=(m,1))*np.sqrt(VI)+rng.normal(size=(m,T))@np.linalg.cholesky(A).T
    return np.concatenate([X,y[...,None]],-1)


def clip(Z,R):
    f=np.minimum(1,np.sqrt(R*R-T)/np.maximum(np.linalg.norm(Z[:,:,1:],axis=(1,2)),1e-100))
    Z=Z.copy(); Z[:,:,1:]*=f[:,None,None]
    return Z,np.mean(f<1)


def gram(Z,K): return np.einsum('ita,tu,iub->ab',Z,K,Z,optimize=True)


def moments(Z):
    S=Z.reshape(-1,CAP,T,4).sum(1)
    full=gram(Z,P)-VG/(1+CAP*VG*a)*gram(S,np.outer(v,v))
    within=Z[:,:,[1,3]]; between=Z[:,:,[0,2,3]]
    blocks=[gram(within,E@E.T)]
    for s in [.25,1.]:
        W=1/((1-s)+s*lam); W/=W.max()
        blocks.append(gram(within,(B*W)@B.T))
    return [gram(Z,np.eye(T)),full],blocks,gram(between,np.outer(q,q))


def noise(rng,d):
    x=rng.normal(size=(d,d)); return (x+x.T)/2


def fit(Q,sd=0.,e=0.):
    Q=Q+sd*e; w,U=np.linalg.eigh(Q[:-1,:-1]); floor=max(2*sd,1e-10)
    return (U/np.maximum(w,floor))@U.T@Q[:-1,-1]


def estimates(M,R,rho,e):
    full,blocks,between=M; sd=R*R/np.sqrt(2*rho)
    b=fit(between,sd,e[2]); result=[fit(full[0],sd,e[0]),fit(full[1],sd*full_bound,e[0])]
    for Q in blocks:
        w=fit(Q,sd,e[1]); result.append(np.array([b[0],w[0],b[1]]))
    return np.array(result)


def run(trials=64):
    print('methods OLS full-GLS split-OLS split25 split-GLS; full bound',full_bound)
    rng=np.random.default_rng(991); z=np.array([noise(rng,3) for _ in range(30000)])
    np.testing.assert_allclose(z[:,0,0].std(),1,atol=.02)
    np.testing.assert_allclose((np.sqrt(2)*z[:,0,1]).std(),1,atol=.02)
    print('svec SD checks',z[:,0,0].std(),(np.sqrt(2)*z[:,0,1]).std())
    for alignment in ['flat','low','high']:
        for G in [32,256]:
            for factor in [2.5,4.]:
                R=factor*np.sqrt(T); losses=[]; pred=[]; perturb=[]; base=[]; clips=[]
                for j in range(trials):
                    raw=data(41000+j,G,alignment); Z,f=clip(raw,R); clips.append(f)
                    M=moments(Z); Mr=moments(raw)
                    rng=np.random.default_rng(51000+j); e=[noise(rng,d) for d in [4,2,3]]
                    test=data(61000+j,64,alignment)[:,:,:-1]
                    r=estimates(Mr,0,1,e); c=estimates(M,0,1,e)
                    base.append(np.stack([np.sum((r[:,1:]-beta[1:])**2,1),np.sum((c[:,1:]-beta[1:])**2,1),np.sum((c[:,1:]-r[:,1:])**2,1)]))
                    ls=[]; ps=[]; ds=[]
                    for rho in [.1,1.,10.]:
                        b=estimates(M,R,rho,e); diff=b-beta
                        ls.append(np.sum(diff[:,1:]**2,1)); ps.append(np.mean((test@diff.T)**2,axis=(0,1))); ds.append(np.sum((b[:,1:]-c[:,1:])**2,1))
                    losses.append(ls); pred.append(ps); perturb.append(ds)
                L=np.array(losses); Pr=np.array(pred); Pp=np.array(perturb)
                print(alignment,G,factor,'clip',round(np.mean(clips),3),'raw/clipped/shift',np.round(np.sqrt(np.mean(base,0)),4).tolist())
                for i,rho in enumerate([.1,1.,10.]):
                    l=L[:,i]; delta=l-l[:,[0]]
                    print(rho,'slope',np.round(np.sqrt(l.mean(0)),4).tolist(),'pred',np.round(np.sqrt(Pr[:,i].mean(0)),4).tolist(),'noise-shift',np.round(np.sqrt(Pp[:,i].mean(0)),4).tolist(),'paired',np.round(delta.mean(0),5).tolist(),'se',np.round(delta.std(0,ddof=1)/np.sqrt(trials),5).tolist(),flush=True)

if __name__=='__main__': run()
