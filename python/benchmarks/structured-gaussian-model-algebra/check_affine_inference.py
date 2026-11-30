import numpy as np

rng=np.random.default_rng(291142)
N=8; Q=32; alpha1=.04; alpha2=.01; p=2; d=5; m=d*(d+1)//2
D=int(np.ceil(Q*np.sqrt(2)+np.sqrt(d+m)))

def basis(n):
    out=[]
    for i in range(n):
        for j in range(i,n):
            A=np.zeros((n,n)); A[i,j]=A[j,i]=1 if i==j else 1/np.sqrt(2)
            out.append(A)
    return np.array(out)
E=basis(p); F=basis(d)

def decoder(theta):
    L=np.c_[np.eye(p),-np.einsum('kij,j->ik',E,theta)]
    Fmap=np.einsum('aij,ik,bkl,jl->ab',E,L,F,L)
    return L,Fmap

def evaluate(theta, release, sd, ridge, q_exact=None, noise=None):
    L,A=decoder(theta); k=len(E)
    U=release[:,:d]@L.T
    v=release[:,d:]@A.T*(2*N-1)
    V=np.einsum('na,aij->nij',v,E)
    delta=(2*N-1)*(sd*np.sqrt(2*np.log(2*k/alpha2))*np.linalg.norm(A)+np.linalg.norm(A,2)*np.sqrt(m)/(2*Q))
    S=sd**2*L@L.T
    err=np.linalg.norm(L,2)*np.sqrt(d)/(2*Q)
    ev,Z=np.linalg.eigh(V+delta*np.eye(p)); Vplus=(Z*np.maximum(ev,0)[:,None,:])@Z.transpose(0,2,1)
    H=Vplus+S+ridge*np.eye(p)
    quad=np.einsum('ni,ni->n',U,np.linalg.solve(H,U[...,None])[...,0])
    loge=.5*(np.maximum(0,np.sqrt(np.maximum(0,quad))-err/np.sqrt(ridge))**2+p*np.log(ridge)-np.linalg.slogdet(H)[1])
    if q_exact is None: return loge
    exactV=np.einsum('na,aij->nij',q_exact[:,d:]@A.T*(2*N-1),E)
    idealU=(q_exact[:,:d]+noise[:,:d])@L.T
    H0=exactV+S+ridge*np.eye(p)
    oracle=.5*(np.einsum('ni,ni->n',idealU,np.linalg.solve(H0,idealU[...,None])[...,0])+p*np.log(ridge)-np.linalg.slogdet(H0)[1])
    good=np.linalg.eigvalsh(Vplus-exactV)[:,0]>=-1e-10
    assert np.all(loge[good]<=oracle[good]+1e-9)
    return loge,oracle,good

# Bounded raw regression, x=(1,+/-1)/sqrt(2), shared symmetric institution errors.
# Public domain accepts norm<=1 person vector w=(xy,svec(xx'))/sqrt(2).
# Fixed nuisance is not assumed: joint candidate includes intercept and slope.
# Truncated discrete Gaussian is a diagnostic approximation, not native sampling.
theta=np.array([.2,.3]); wrong=np.array([.2,.45]); trials=2000
for G in [32,256]:
    ns=np.resize(np.arange(4,9),G); n=ns.sum(); groups=np.repeat(np.arange(G),ns)
    for rho in [1.,10.]:
        t=D/np.sqrt(2*rho); sd=t/Q; rail=int(np.ceil(12*t)); supp=np.arange(-rail,rail+1); prob=np.exp(-.5*(supp/t)**2); prob/=prob.sum()
        # Public ridge chosen independently of realized score and counts.
        ridge=.025*G
        reject=oracle_reject=bad=wrong_reject=0; max_loggap=-np.inf
        for batch in range(trials//100):
            xsgn=rng.choice([-1.,1.],(100,G))[:,groups]
            X=np.stack([np.ones_like(xsgn),xsgn],axis=-1)/np.sqrt(2)
            y=X@theta+rng.uniform(-.35,.35,(100,G))[:,groups]+rng.uniform(-.1,.1,(100,n))
            assert np.max(np.abs(y))<=1
            b=X*y[...,None]; aa=np.einsum('kij,bni,bnj->bnk',E,X,X)
            w=np.concatenate([b,aa],axis=-1)/np.sqrt(2)
            assert np.max(np.linalg.norm(w,axis=-1))<=1+1e-12
            W=np.add.reduceat(w,np.r_[0,np.cumsum(ns)[:-1]],axis=1)
            H=np.einsum('bgi,bgj->bij',W,W)
            q=np.c_[W.sum(1),np.einsum('kij,bij->bk',F,H)/(2*N-1)]
            noise=rng.choice(supp,size=q.shape,p=prob)/Q
            rel=np.round(Q*q)/Q+noise
            loge,oracle,good=evaluate(theta,rel,sd,ridge,q,noise)
            reject+=np.sum(loge>=-np.log(alpha1));oracle_reject+=np.sum(oracle>=-np.log(alpha1));bad+=np.sum(~good)
            max_loggap=max(max_loggap,np.max((loge-oracle)[good]))
            wrong_reject+=np.sum(evaluate(wrong,rel,sd,ridge)>=-np.log(alpha1))
        print('G rho',G,rho,'true reject',reject/trials,'oracle e-reject',oracle_reject/trials,'meat upper failure',bad/trials,'fixed false reject',wrong_reject/trials,'max loge-oracle on good',max_loggap)
print('lattice dimension',d+m,'D',D,'Q',Q,'truncation per-coordinate tail bound',2*np.exp(-72))
