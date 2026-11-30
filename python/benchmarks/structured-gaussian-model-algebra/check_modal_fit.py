"""Paired source-equation fit comparison; same public source floor."""
import numpy as np
from check_modal_contacts import contacts, solve, source_modal


def repair(A):
    e,U=np.linalg.eigh(A)
    return (U*np.maximum(e,0))@U.T


def decoder(O,t,blocks):
    # Use orthonormal scalar, traceless and rectangular coordinates.
    p,q=3,1; h=2; d=p+q
    # Deterministic basis of symmetric traceless X coordinates.
    basis=[]
    for i in range(p):
        for j in range(i+1,p):
            A=np.zeros((p,p));A[i,j]=A[j,i]=1/np.sqrt(2);basis.append(A)
    for j in range(1,p):
        a=np.zeros(p);a[:j]=1/np.sqrt(j*(j+1));a[j]=-j/np.sqrt(j*(j+1));basis.append(np.diag(a))
    basis=np.array(basis)
    e,U=np.linalg.eigh(O); root=(U/np.sqrt(e))@U.T
    def noise(z):
        u=root@z[:5]; A=np.zeros((h,d,d)); idx=5
        for j in range(h):
            A[j,:p,:p]=np.eye(p)*u[1+2*j]/np.sqrt(p);A[j,p,p]=u[2+2*j]
        for k,(j,a,c) in enumerate(blocks):
            if a==c:
                A[j,:p,:p]+=np.einsum('i,ijk->jk',z[idx:idx+len(basis)]/np.sqrt(t[k]),basis);idx+=len(basis)
            else:
                A[j,:p,p]=A[j,p,:p]=z[idx:idx+p]/np.sqrt(t[k]);idx+=p
        assert idx==len(z)
        return u[0],A
    return noise


def fit(count,A,floor,T):
    W,B=map(repair,A);c=max(1.,count);best=None
    for ratio in np.geomspace(1.,256.,65):
        G=W+B/ratio; e,U=np.linalg.eigh(G[:-1,:-1]); theta=U@((U.T@G[:-1,-1])/np.maximum(e,floor));v=np.r_[-theta,1.]
        sig=max(np.finfo(float).eps,v@G@v/c); obj=c*(T*np.log(sig)+np.log(ratio))
        if best is None or obj<best[0]:best=(obj,theta,sig,sig*(ratio-1)/T)
    return np.r_[best[1],best[2:]]


def run():
    rng=np.random.default_rng(291183); T=8; beta=np.array([.35,-.2,.1]); units=np.r_[np.sqrt(2.)*np.ones(3),1.]; C,V,w,tr,blocks=contacts(2,[3,1]); O,t,*_=solve(C,V,w); old=decoder(*source_modal(2,[3,1],blocks),blocks); new=decoder(O,t,blocks); wins=np.zeros(3,int)
    for n in [64,512]:
        for rho in [.25,2.]:
            for tau in [0.,.2]:
                E=[]; clipped=0; floor=2*np.sqrt(5/(2*rho))*min(np.sqrt(6)+np.sqrt(-2*np.log(.05)),np.sqrt(4*np.log(3/.05)))
                for _ in range(60):
                    X=rng.normal(size=(n,T,2));X/=np.maximum(1.,np.linalg.norm(X,axis=-1,keepdims=True));X=np.concatenate([X,np.ones((n,T,1))],axis=-1)
                    raw=X@beta+rng.normal(0,.2,(n,T))+rng.normal(0,tau,(n,1));y=np.clip(raw,-1,1);clipped+=np.count_nonzero(raw!=y)
                    Z=np.concatenate([X,y[...,None]],axis=-1);mu=Z.mean(1);center=Z-mu[:,None,:]; A=np.array([center.reshape(-1,4).T@center.reshape(-1,4)/T,mu.T@mu]);
                    noise=rng.normal(size=21);pair=[]
                    for dec in [old,new]:
                        c,G=dec(noise);f=fit(n+c/np.sqrt(2*rho),A+G*np.outer(units,units)/np.sqrt(2*rho),floor,T);err=(f-np.r_[beta,.04,tau*tau])**2;pair.append(np.r_[err[:3].sum(),err[3:]])
                    E.append(pair)
                E=np.array(E);diff=E[:,1]-E[:,0];wins+=diff.mean(0)<0
                print(n,rho,tau,'mean',E.mean(0).tolist(),'diff',diff.mean(0).tolist(),'SE',(diff.std(0,ddof=1)/np.sqrt(len(E))).tolist(),'clip',clipped/(60*n*T))
    print('wins',wins.tolist())

if __name__=='__main__':run()
