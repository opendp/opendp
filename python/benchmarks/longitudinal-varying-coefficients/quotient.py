import numpy as np


def basis(t,h):
    return np.column_stack([np.ones(len(t))]+[f(2*np.pi*j*t)*np.sqrt(2) for j in range(1,h+1) for f in (np.cos,np.sin)])


def sym(rng,shape):
    a=rng.normal(size=shape)
    return (a+a.swapaxes(-1,-2))/2


def fit(g,c,pen,floor):
    e,u=np.linalg.eigh(g+pen)
    return u@((u.T@c)/np.maximum(e,floor))


def run(reps=12):
    rng=np.random.default_rng(40872); T=32; t=np.arange(T)/T; d=2; a=3; q=d+a; R=3*np.sqrt(T)
    truth=np.zeros((9,q)); truth[0]=[.5,-.25,.1,.35,.2]; truth[1]=[.2,.1,.2,-.1,.15]; truth[2]=[-.2,.15,0,.1,-.1]; truth[6,0]=.25
    Bt=basis(t,4); out=[]
    def design(n):
        x=rng.normal(size=(n,T,d))+.6*rng.normal(size=(n,1,d)); xb=x.mean(axis=1,keepdims=True)
        return np.concatenate([x-xb,np.ones((n,T,1)),np.broadcast_to(xb,x.shape)],axis=2)
    for h in (1,2,4):
        B=basis(t,h); K=B.shape[1]; U=basis(t,2*h)/np.sqrt(T); m=U.shape[1]; p=K*q
        L=np.einsum('tk,tl,tm->mkl',B,B,U); mult=K-np.array([0]+[j for j in range(1,2*h+1) for _ in (0,1)])
        w=T*mult/K**2; wc=T/K
        pen=np.diag(np.repeat([0]+[j*j for j in range(1,h+1) for _ in (0,1)],q))
        # Public Gaussian matrix series variance proxy for each strategy.
        # Block rows of E[E^2] are independent by the feature block symmetry.
        # Each symmetric svec block has E[N^2]=(dim+1)/2 I; rectangular entries variance 1/2.
        def varproxy(quotient,boost):
            wa=np.full(m,T) if boost else w
            wb=T if boost else w[0]
            ii=np.arange(1,m) if quotient else np.arange(m)
            jj=np.array([0]) if quotient else np.arange(m)
            wg=np.einsum('mij,mjk,m->ik',L,L,1/w)
            cross=np.einsum('mij,mjk,m->ik',L[ii],L[ii],1/wa[ii])
            const=np.einsum('mij,mjk,m->ik',L[jj],L[jj],np.full(len(jj),1/wb) if quotient else 1/w[jj])
            return max(np.linalg.norm((d+1)/2*wg+a/2*cross,2),np.linalg.norm((a+1)/2*const+d/2*cross,2))
        for n in (128,512,2048):
            for rho in (.5,4):
                scale=R**2/np.sqrt(2*rho); P=pen*.005*n*T; acc=[]
                for _ in range(reps):
                    z=design(n); mu=np.einsum('tk,kq,ntq->nt',Bt,truth,z); e=rng.normal(scale=.5*np.sqrt(1-.7**2),size=(n,T)); e[:,0]/=np.sqrt(1-.7**2)
                    for j in range(1,T):e[:,j]+=.7*e[:,j-1]
                    y=mu+e+rng.normal(scale=.35,size=(n,1)); clip=np.minimum(1,R/np.sqrt(np.sum(z*z,axis=(1,2))+np.sum(y*y,axis=1))); z*=clip[:,None,None]; y*=clip[:,None]
                    f=np.einsum('tk,ntq->ntkq',B,z).reshape(n,T,p); g=np.einsum('ntp,ntq->pq',f,f); c=np.einsum('ntp,nt->p',f,y)
                    M=np.einsum('tm,nta,ntb->mab',U,z,z,optimize=True)
                    assert np.max(np.abs(M[0,:d,d:]))<1e-9 and np.max(np.abs(M[1:,d:,d:]))<1e-9
                    assert np.allclose(np.einsum('mkl,mab->kalb',L,M).reshape(p,p),g)
                    N=sym(rng,(m,q,q)); C=rng.normal(size=(K,q))/np.sqrt(2); b0=fit(g,c,P,1e-8)
                    test=design(128); ft=np.einsum('tk,ntq->ntkq',B,test).reshape(128,T,p); mt=np.einsum('tk,kq,ntq->nt',Bt,truth,test)
                    vals=[]
                    for quotient,boost in ((False,False),(True,False),(True,True)):
                        noise=N*(scale/np.sqrt(w))[:,None,None]; nc=C*scale*np.sqrt(T/wc)
                        if quotient:
                            noise[0,:d,d:]=0; noise[0,d:,:d]=0; noise[1:,d:,d:]=0
                        if boost:
                            noise[1:,:d,d:]*=np.sqrt(w[1:]/T)[:,None,None]; noise[1:,d:,:d]*=np.sqrt(w[1:]/T)[:,None,None]; noise[0,d:,d:]*=np.sqrt(w[0]/T); nc[:,d:]*=np.sqrt(wc/T)
                        ng=np.einsum('mkl,mab->kalb',L,noise).reshape(p,p); floor=scale*np.sqrt(2*varproxy(quotient,boost)*np.log(p/.05))
                        b=fit(g+ng,c+nc.ravel(),P,floor); full=np.zeros_like(truth); full[:K]=b.reshape(K,q)
                        vals.append([np.sum((full-truth)**2),np.mean((ft@b-mt)**2),np.sum((b-b0)**2),np.sum((full[:,:d]-truth[:,:d])**2),np.sum((full[:,d:]-truth[:,d:])**2)])
                    acc.append(vals)
                arr=np.mean(acc,axis=0); out.append(arr); print(K,n,rho,arr[:,0].round(6),flush=True)
    arr=np.array(out)
    for j in (1,2):
        print(j,'ratios',np.median(arr[:,j,:]/arr[:,0,:],axis=0),'wins',(arr[:,j,:]<arr[:,0,:]).sum(axis=0))
    print('boost vs quotient',np.median(arr[:,2,:]/arr[:,1,:],axis=0),(arr[:,2,:]<arr[:,1,:]).sum(axis=0))


if __name__=='__main__':run()
