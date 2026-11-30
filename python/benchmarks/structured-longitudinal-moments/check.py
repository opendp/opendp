"""Ideal-arithmetic checks for balanced longitudinal kernel moments."""
import numpy as np


def kernels(T, sizes):
    n = sizes[-1]
    P = [np.kron(np.eye(n // k), np.ones((k, k)) / k) for k in sizes]
    E = [a-b for a,b in zip(P,P[1:])] + [P[-1]]
    e = np.zeros(T); e[[0,-1]] = 1
    f = 1-e
    A = np.eye(T,k=1)+np.eye(T,k=-1)
    J = [np.eye(T),np.diag(f),A]
    U = [np.outer(e,e),np.outer(e,f)+np.outer(f,e),np.outer(f,f)]
    K = np.array([np.kron(np.eye(n), a) for a in J] +
                 [np.kron(p,a) for p in E for a in U])
    _,s,V = np.linalg.svd(K.reshape(len(K),-1),full_matrices=False)
    basis=V[s>1e-10*s[0]].reshape(-1,n*T,n*T)
    return P,E,J,U,K,basis


def verify(seed=30219):
    rng=np.random.default_rng(seed)
    max_inv=max_det=max_proj=max_quad=max_q=0.; count=0
    ranks={}
    for T in (3,4,5,8,12):
        for sizes in ((1,), (1,3), (1,2,4), (1,2,4,8)):
            n=sizes[-1]; N=n*T
            P,E,J,U,K,B=kernels(T,sizes)
            ranks[T,sizes]=len(B)
            for _ in range(12):
                phi=rng.uniform(-.92,.92); lam=np.exp(rng.uniform(-4,2,len(P)))
                R=phi**np.abs(np.arange(T)[:,None]-np.arange(T))
                Rinv=(J[0]+phi**2*J[1]-phi*J[2])/(1-phi**2)
                one=np.ones(T); v=Rinv@one; a=one@v
                V=np.kron(np.eye(n),R)+sum(l*np.kron(p,np.ones((T,T))) for l,p in zip(lam,P))
                Vinv=np.kron(np.eye(n),Rinv)-sum(c/(1+c*a)*np.kron(p,np.outer(v,v)) for c,p in zip(np.cumsum(lam),E))
                ld=n*(T-1)*np.log1p(-phi**2)+sum(np.trace(p)*np.log1p(c*a) for c,p in zip(np.cumsum(lam),E))
                direct=np.linalg.inv(V)
                max_inv=max(max_inv,np.linalg.norm(Vinv-direct)/np.linalg.norm(direct))
                max_det=max(max_det,abs(ld-np.linalg.slogdet(V)[1])/max(1,abs(ld)))
                coeff=np.einsum('kij,ij->k',B,Vinv)
                recon=np.einsum('k,kij->ij',coeff,B)
                max_proj=max(max_proj,np.linalg.norm(recon-Vinv)/np.linalg.norm(Vinv))
                X=rng.normal(size=(N,3)); X*=rng.random()/np.linalg.norm(X)
                y=rng.normal(size=(N,2)); y*=rng.random()/np.linalg.norm(y)
                Z=np.column_stack([X,y,np.ones(N)/np.sqrt(N)])
                M=np.einsum('ia,kij,jb->kab',Z,B,Z)
                lhs=np.einsum('k,kab->ab',coeff,M); rhs=Z.T@direct@Z
                max_quad=max(max_quad,np.linalg.norm(lhs-rhs)/np.linalg.norm(rhs))
                u=np.sum(X*X); w=np.sum(y*y)
                q=np.sum(M*M)+4*((1-u)**2+(1-w)**2)+(u-w)**2
                max_q=max(max_q,q); assert q<=9+1e-10
                count+=1
            for u,w in ((0,0),(0,1),(1,0),(1,1)):
                Z=np.ones((N,3))/np.sqrt(N)*np.sqrt([u,w,1])
                M=np.einsum('ia,kij,jb->kab',Z,B,Z)
                q=np.sum(M*M)+4*((1-u)**2+(1-w)**2)+(u-w)**2
                assert abs(q-9)<1e-10, (T,sizes,u,w,q)
    print('checks',count,'max inverse',max_inv,'max det',max_det,'max projection',max_proj,'max quadratic',max_quad,'max sampled norm²',max_q)
    print('ranks',ranks)
    assert max(max_inv,max_det,max_proj,max_quad)<1e-10
    for _ in range(100):
        N=8; K=rng.normal(size=(5,N)); bound=np.max(np.sum(K*K,axis=0))
        X=rng.normal(size=(N,3)); X/=np.linalg.norm(X)
        Y=rng.normal(size=(N,2)); Y/=np.linalg.norm(Y)
        Q=np.einsum('ia,ki,ib->kab',X,K,Y)
        assert np.sum(Q*Q)<=bound+1e-12
    print('diagonal weighted kernel checks: 100 passed')


if __name__=='__main__':
    verify()
