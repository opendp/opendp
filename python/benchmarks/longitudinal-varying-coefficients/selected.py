import numpy as np


def basis(t,h):
    return np.column_stack([np.ones(len(t))]+[f(2*np.pi*j*t)*np.sqrt(2) for j in range(1,h+1) for f in (np.cos,np.sin)])


def sym(rng,shape):
    a=rng.normal(size=shape)
    return (a+a.swapaxes(-1,-2))/2


def fit(g,c,pen,floor):
    e,u=np.linalg.eigh(g+pen)
    return u@((u.T@c)/np.maximum(e,floor))


def run(reps=16):
    rng=np.random.default_rng(28017); T=32; t=np.arange(T)/T; q=5; R=3*np.sqrt(T); out=[]
    true=np.zeros((9,q)); true[0]=[.1,.5,-.25,.35,.2]; true[1]=[.2,.2,.1,-.1,.15]; true[2]=[0,-.2,.15,.1,-.1]; true[6,1]=.25
    Btrue=basis(t,4)
    def design(n):
        x=rng.normal(size=(n,T,2))+.6*rng.normal(size=(n,1,2)); xb=x.mean(axis=1,keepdims=True)
        return np.concatenate([np.ones((n,T,1)),x-xb,np.broadcast_to(xb,x.shape)],axis=2)
    for h in (1,2,4):
        B=basis(t,h); K=B.shape[1]; p=K*q; U=basis(t,2*h)/np.sqrt(T); m=U.shape[1]
        L=np.einsum('tk,tl,tm->mkl',B,B,U); mult=K-np.array([0]+[j for j in range(1,2*h+1) for _ in (0,1)])
        assert np.allclose(L.reshape(m,-1)@L.reshape(m,-1).T,np.diag(T*mult))
        # precisions in normalized R^2 units; both pure blocks have leverage <=1.
        weights=[T*mult/K**2,np.full(m,T/m),T*mult/K**2,T*np.sqrt(mult)/np.sqrt(mult).sum()]
        cross=[T/K**2,T/m,T/K,T/K]
        assert all(abs(w.sum()/T-1)<1e-12 for w in weights)
        # Noise spectral bound E[N_G^2] for copy-factor strategy.
        v=[(q+1)/2*np.linalg.norm(np.einsum('mij,mjk,m->ik',L,L,1/w),2) for w in weights]
        pen=np.diag(np.repeat([0]+[j*j for j in range(1,h+1) for _ in (0,1)],q))
        for phi in (.5,.85):
            Q=np.linalg.inv(phi**np.abs(np.arange(T)[:,None]-np.arange(T)[None,:])+.49)
            lx=np.linalg.norm(Q*(B@B.T),2); ly=np.linalg.norm(Q,2)
            for n in (128,512,2048):
                for rho in (.5,4):
                    acc=[]; scale=R**2/np.sqrt(2*rho); P=pen*.005*n*T
                    for _ in range(reps):
                        z=design(n); f=np.einsum('tk,ntq->ntkq',B,z).reshape(n,T,p); mu=np.einsum('tk,kq,ntq->nt',Btrue,true,z)
                        e=rng.normal(scale=.5*np.sqrt(1-phi**2),size=(n,T)); e[:,0]/=np.sqrt(1-phi**2)
                        for j in range(1,T):e[:,j]+=phi*e[:,j-1]
                        y=mu+e+rng.normal(scale=.35,size=(n,1)); clip=np.minimum(1,R/np.sqrt(np.sum(z*z,axis=(1,2))+np.sum(y*y,axis=1))); f=f*clip[:,None,None]; y=y*clip[:,None]
                        g=np.einsum('ntp,ntq->pq',f,f); c=np.einsum('ntp,nt->p',f,y); qf=Q@f; gg=np.einsum('ntp,ntq->pq',f,qf); cc=np.einsum('ntp,nt->p',qf,y)
                        b0=fit(g,c,P,1e-8); bq=fit(gg,cc,P,1e-8)
                        # Same standard draws across the four pooled methods.
                        N=sym(rng,(m,q,q)); C=rng.normal(size=(K,q))/np.sqrt(2); fits=[]
                        for w,wc,variance in zip(weights,cross,v):
                            ng=np.einsum('mkl,mab->kalb',L,N*(scale/np.sqrt(w))[:,None,None]).reshape(p,p)
                            nc=(C*scale*np.sqrt(T/wc)).ravel(); floor=scale*np.sqrt(2*variance*np.log(p/.05))
                            fits.append(fit(g+ng,c+nc,P,floor))
                        # Public known-Q comparator: normalize separate whitened block energies.
                        ng=sym(rng,(p,p))*scale*lx; nc=rng.normal(size=p)*scale*np.sqrt(lx*ly/2)
                        floor=scale*lx*np.sqrt((p+1)*np.log(p/.05))
                        fits.append(fit(gg+ng,cc+nc,P,floor))
                        test=design(256); ft=np.einsum('tk,ntq->ntkq',B,test).reshape(256,T,p); mt=np.einsum('tk,kq,ntq->nt',Btrue,true,test)
                        def metrics(b,ref):
                            full=np.zeros_like(true); full[:K]=b.reshape(K,q)
                            return [np.sum((full-true)**2),np.mean((ft@b-mt)**2),np.sum((b-ref)**2)]
                        acc.append([metrics(b0,b0),metrics(bq,bq)]+[metrics(b,b0) for b in fits[:4]]+[metrics(fits[-1],bq)])
                    a=np.mean(acc,axis=0);out.append(a)
                    print(K,phi,n,rho,'integrated',a[:,0].round(6),'prediction',a[:,1].round(6),flush=True)
    a=np.array(out); labels=['nonprivate OLS','nonprivate GLS','projected dense','uniform product','cross boosted','raw-optimal Gram','known GLS']
    for j in range(3,7):
        print(labels[j], 'ratios to projected',np.median(a[:,j,:]/a[:,2,:],axis=0),'wins',(a[:,j,:]<a[:,2,:]).sum(axis=0))
    for k in range(3):
        b=a[12*k:12*(k+1)];print('K', (3,5,9)[k], 'GLS vs cross-boosted',np.median(b[:,6,:]/b[:,4,:],axis=0))
    print('known GLS vs cross boosted', np.median(a[:,6,:]/a[:,4,:],axis=0))


if __name__=='__main__':run()
