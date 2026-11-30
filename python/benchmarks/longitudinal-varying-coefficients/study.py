import numpy as np


def basis(t, h):
    return np.column_stack([np.ones(len(t))] + [f(2*np.pi*j*t)*np.sqrt(2) for j in range(1,h+1) for f in (np.cos,np.sin)])


def symnoise(rng, shape):
    a = rng.normal(size=shape)
    return (a + a.swapaxes(-1,-2))/np.sqrt(2)


def fit(g, c, penalty, floor):
    ev, u = np.linalg.eigh(g + penalty)
    return u @ ((u.T @ c)/np.maximum(ev, floor))


def run(reps=24):
    rng = np.random.default_rng(93219)
    T=32; t=np.arange(T)/T; d=2; q=1+2*d; r=q+1
    out=[]
    for h in (1,2,4):
        B=basis(t,h); K=B.shape[1]; p=K*q
        U=basis(t,2*h)/np.sqrt(T); m=U.shape[1]
        prod=np.einsum('ta,tb->tab',B,B).reshape(T,K*K)
        assert np.max(abs(prod-U@(U.T@prod)))<1e-12
        lift=np.einsum('ta,tb,tm->mab',B,B,U)
        lin=B.T@U
        radius=3*np.sqrt(T)
        beta=np.zeros((K,q)); beta[0]=[.1,.5,-.25,.35,.2]; beta[1]=[.2,.2,.1,-.1,.15]; beta[2]=[0,-.2,.15,.1,-.1]
        extra=.25*np.sqrt(2)*np.sin(2*np.pi*(h+1)*t)
        pen=np.diag(np.repeat([0]+[j**2 for j in range(1,h+1) for _ in range(2)],q))
        # n is a public reference size, fixed independently of the input.
        for n in (128,512,2048):
            for rho in (.5,4):
                acc=[]
                for _ in range(reps):
                    x=rng.normal(size=(n,T,d))+.6*rng.normal(size=(n,1,d)); xb=x.mean(axis=1,keepdims=True); xw=x-xb
                    v=np.concatenate([np.ones((n,T,1)),xw,np.broadcast_to(xb,x.shape)],axis=2)
                    f=np.einsum('tk,ntq->ntkq',B,v).reshape(n,T,p)
                    e=rng.normal(scale=.45,size=(n,T)); e[:,0]/=np.sqrt(1-.5**2)
                    for j in range(1,T):e[:,j]+=.5*e[:,j-1]
                    y=f@beta.ravel()+extra[None,:]*xw[:,:,0]+rng.normal(scale=.35,size=(n,1))+e
                    z=np.concatenate([v,y[:,:,None]],axis=2); clip=np.minimum(1,radius/np.linalg.norm(z,axis=(1,2))); z=z*clip[:,None,None]; v=z[:,:,:q]; y=z[:,:,q]
                    f=np.einsum('tk,ntq->ntkq',B,v).reshape(n,T,p)
                    g=np.einsum('ntp,ntq->pq',f,f); c=np.einsum('ntp,nt->p',f,y)
                    S=np.einsum('nta,ntb->tab',z,z); M=np.einsum('tm,tab->mab',U,S)
                    def decode(M):
                        G=np.einsum('mkl,mab->kalb',lift,M[:,:q,:q]).reshape(p,p)
                        C=(lin@M[:,:q,q]).ravel()
                        return G,C
                    gg,cc=decode(M); assert np.allclose(gg,g) and np.allclose(cc,c)
                    sd_d=radius**2*K/np.sqrt(2*rho); sd_c=radius**2*np.sqrt(m/T)/np.sqrt(2*rho)
                    D=symnoise(rng,(p+1,p+1))/np.sqrt(2)*sd_d
                    N=symnoise(rng,(m,r,r))/np.sqrt(2)*sd_c
                    ng,nc=decode(N)
                    # Public heuristic spectral floor, not a tail certificate.
                    floor_d=2*sd_d*np.sqrt(p); floor_c=2*sd_c*np.sqrt(np.sum(lift**2)*q*(q+1)/2/p)
                    P=pen*(.005*n*T)
                    b0=fit(g,c,P,1e-8)
                    bd=fit(g+D[:p,:p],c+D[:p,p],P,floor_d)
                    bc=fit(g+ng,c+nc,P,floor_c)
                    loss=lambda b: np.sum((b-beta.ravel())**2)+.25**2
                    # In-sample proxy: clipped retained design, unclipped omitted term.
                    pred=lambda b: np.mean((f@(b-beta.ravel())-extra[None,:]*xw[:,:,0])**2)
                    acc.append([loss(b0),loss(bd),loss(bc),np.sum((bd-b0)**2),np.sum((bc-b0)**2),pred(b0),pred(bd),pred(bc),np.mean(clip<1)])
                a=np.mean(acc,axis=0); out.append((K,n,rho,*a))
    for row in out: print(' '.join(f'{v:.6g}' for v in row))
    print('median ratios compressed/dense true, perturbation, prediction',np.median([x[5]/x[4] for x in out]),np.median([x[7]/x[6] for x in out]),np.median([x[10]/x[9] for x in out]))


if __name__=='__main__':run()
