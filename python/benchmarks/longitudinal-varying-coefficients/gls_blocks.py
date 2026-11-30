import numpy as np


def basis(t,h):
    return np.column_stack([np.ones(len(t))]+[f(2*np.pi*j*t)*np.sqrt(2) for j in range(1,h+1) for f in (np.cos,np.sin)])


def sym_basis(p):
    a,b=np.triu_indices(p); E=np.zeros((len(a),p,p)); E[np.arange(len(a)),a,b]=1/np.sqrt(2); E[np.arange(len(a)),b,a]=1/np.sqrt(2); E[a==b,a[a==b],b[a==b]]=1
    return E


def strategy(B,Q,d,b,kind):
    T,K=B.shape; q=d+b; p=K*q; e=np.ones(T)/np.sqrt(T); C=np.eye(T)-np.outer(e,e)
    iw=np.arange(p).reshape(K,q)[:,:d].ravel(); ia=np.arange(p).reshape(K,q)[:,d:].ravel()
    S=Q*(B@B.T); Lw=np.linalg.norm(C@S@C,2); Ly=np.linalg.norm(Q,2); Lx=np.linalg.norm(S,2)
    # Every row in G and c is one independent unit-variance Gaussian coefficient.
    G=[]; H=[]
    def add(block,i,j,off=False):
        E=np.zeros((p,p)); E[np.ix_(i,j)]=block
        if off:E[np.ix_(j,i)]=block.T
        G.append(E)
    def cross(block,i):
        E=np.zeros(p); E[i]=block; H.append(E)
    if kind=='direct':
        G=list(sym_basis(p)*Lx); H=list(np.eye(p)*np.sqrt(Lx*Ly/2))
    else:
        if kind=='pooled':
            U=basis(np.arange(T)/T,(K-1))/np.sqrt(T)
            m=U.shape[1]; mult=K-np.array([0]+[j for j in range(1,K) for _ in (0,1)])
            L=np.einsum('tk,tl,tm->mkl',B,B,U)
            for j in range(m):
                for E in sym_basis(d):add(np.kron(L[j],E)*K/np.sqrt(T*mult[j]),iw,iw)
        else:
            for E in sym_basis(K*d):add(Lw*E,iw,iw)
        for E in np.eye(K*d):cross(E*np.sqrt(Lw*Ly/2),iw)
        # A=e a^T. AA is exactly a single small Gram.
        J=B.T@Q@B/T
        for E in sym_basis(b):add(np.kron(J,E),ia,ia)
        # WA uses the full centered W^T a outer-product summary; no numerical rank cutoff.
        # Each temporal coordinate is a row of a public orthonormal basis (identity).
        V=np.einsum('tk,tl->tkl',B,Q@B)/np.sqrt(T)
        V=(C@V.reshape(T,-1)).reshape(T,K,K)
        for t in range(T):
            for i in range(d):
                for j in range(b):
                    E=np.zeros((d,b)); E[i,j]=1/np.sqrt(2); add(np.kron(V[t],E),iw,ia,True)
        # Ay uses y a^T, with the same isometric cross normalization.
        for t in range(T):
            for j in range(b):
                E=np.zeros(b); E[j]=1/np.sqrt(2); cross(np.kron((Q@B)[t]/np.sqrt(T),E),ia)
    G=np.asarray(G); H=np.asarray(H)
    variance=np.linalg.norm(np.einsum('mij,mjk->ik',G,G),2)
    return G.reshape(len(G),p*p),H,np.sqrt(2*variance*np.log(p/.05)),(Lx,Lw,Ly)


def fit(g,c,pen,floor):
    e,u=np.linalg.eigh(g+pen); return u@((u.T@c)/np.maximum(e,floor))


def run(reps=8):
    rng=np.random.default_rng(84107); T=32; t=np.arange(T)/T; d=2;b=3;q=d+b;R=3*np.sqrt(T)
    truth=np.zeros((9,q)); truth[0]=[.5,-.25,.1,.35,.2]; truth[1]=[.2,.1,.2,-.1,.15]; truth[2]=[-.2,.15,0,.1,-.1]; truth[6,0]=.25
    Bt=basis(t,4); out=[]
    def design(n,slow):
        x=rng.normal(size=(n,T,d))
        if slow:
            for j in range(1,T):x[:,j]=.85*x[:,j-1]+np.sqrt(1-.85**2)*x[:,j]
        xb=(x+.6*rng.normal(size=(n,1,d))).mean(axis=1,keepdims=True); w=x-x.mean(axis=1,keepdims=True)
        return np.concatenate([w,np.ones((n,T,1)),np.broadcast_to(xb,w.shape)],axis=2)
    for h in (1,2,4):
        B=basis(t,h); K=B.shape[1];p=K*q;pen=np.diag(np.repeat([0]+[j*j for j in range(1,h+1) for _ in (0,1)],q))
        for phi in (.5,.85):
            Q=np.linalg.inv(phi**np.abs(np.arange(T)[:,None]-np.arange(T)[None,:])+.49);Q/=np.trace(Q)/T
            Qs=[np.eye(T),Q,Q,.75*np.eye(T)+.25*Q]; kinds=['pooled','direct','block','block']
            strategies=[strategy(B,A,d,b,k) for A,k in zip(Qs,kinds)]
            print('geometry',K,phi,[(len(g),len(c),round(f,3)) for g,c,f,_ in strategies],flush=True)
            for slow in (False,True):
                for n in (128,1024):
                    for rho in (.5,4):
                        acc=[];P=pen*.005*n*T;scale=R**2/np.sqrt(2*rho)
                        for _ in range(reps):
                            z=design(n,slow);mu=np.einsum('tk,kq,ntq->nt',Bt,truth,z)
                            e=rng.normal(scale=.5*np.sqrt(1-phi**2),size=(n,T)); e[:,0]/=np.sqrt(1-phi**2)
                            for j in range(1,T):e[:,j]+=phi*e[:,j-1]
                            y=mu+e+rng.normal(scale=.35,size=(n,1)); clip=np.minimum(1,R/np.sqrt(np.sum(z*z,axis=(1,2))+np.sum(y*y,axis=1)));z*=clip[:,None,None];y*=clip[:,None]
                            f=np.einsum('tk,ntq->ntkq',B,z).reshape(n,T,p); test=design(128,slow);ft=np.einsum('tk,ntq->ntkq',B,test).reshape(128,T,p);mt=np.einsum('tk,kq,ntq->nt',Bt,truth,test)
                            vals=[]
                            for A,(G,H,floor,_) in zip(Qs,strategies):
                                af=A@f;g=np.einsum('ntp,ntq->pq',f,af);c=np.einsum('ntp,nt->p',af,y);b0=fit(g,c,P,1e-8)
                                ng=(rng.normal(size=len(G))@G).reshape(p,p)*scale;nc=rng.normal(size=len(H))@H*scale
                                v=fit(g+ng,c+nc,P,scale*floor);full=np.zeros_like(truth);full[:K]=v.reshape(K,q);full0=np.zeros_like(truth);full0[:K]=b0.reshape(K,q)
                                vals.append([np.sum((full-truth)**2),np.mean((ft@v-mt)**2),np.sum((v-b0)**2),np.sum((full0-truth)**2)])
                            acc.append(vals)
                        a=np.mean(acc,axis=0);out.append(a);print(K,phi,slow,n,rho,a[:,0].round(5),flush=True)
    a=np.array(out)
    for j in (1,2,3):
        print(j,'relative pooled',np.median(a[:,j,:]/a[:,0,:],axis=0),'wins',(a[:,j,:]<a[:,0,:]).sum(axis=0))
    print('block/direct',np.median(a[:,2,:]/a[:,1,:],axis=0),(a[:,2,:]<a[:,1,:]).sum(axis=0))
    print('nonprivate GLS/OLS',np.median(a[:,2,3]/a[:,0,3]))
    return a


if __name__=='__main__':run()
