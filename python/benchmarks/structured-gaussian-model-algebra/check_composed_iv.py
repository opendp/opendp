import numpy as np
from time import perf_counter

rng = np.random.default_rng(291161)
p, m, q, T = 4, 6, 3, 6

def svec(A):
    i,j=np.triu_indices(len(A)); return A[i,j]*np.where(i==j,1.,np.sqrt(2.))

def unsvec(v,d):
    i,j=np.triu_indices(d); A=np.zeros((d,d)); A[i,j]=v/np.where(i==j,1.,np.sqrt(2.)); A[j,i]=A[i,j]; return A

def spectral(d,sd):
    return sd*min(np.sqrt(2*d)+np.sqrt(-2*np.log(.05)),np.sqrt((d+1)*np.log(d/.05)))

def truncate(B,rank):
    if rank is None: return B
    u,s,v=np.linalg.svd(B,full_matrices=False); return (u[:,:rank]*s[:rank])@v[:rank]

def quadratic(G,C,fl,rank=None,alpha=0.):
    e,V=np.linalg.eigh(G); e=np.maximum(e,fl)+alpha
    return V@(truncate((V.T@C)/np.sqrt(e)[:,None],rank)/np.sqrt(e)[:,None])

def iv(G,A,C,sd,rank=None,alpha=0.):
    f=max(np.finfo(float).eps,spectral(len(G),sd)); e,V=np.linalg.eigh(G)
    W=V.T/np.sqrt(np.maximum(e,f))[:,None]
    u,s,v=np.linalg.svd(W@A,full_matrices=False)
    h=np.maximum(s,max(np.finfo(float).eps,sd/np.sqrt(f)))
    # Stabilize the quadratic rather than the original cross-product alone.
    H=(v.T*h**2)@v; J=(v.T*h)@(u.T@W@C)
    return quadratic(H,J,np.finfo(float).tiny,rank,alpha)

def iv_source(G,A,C,sd):
    f=max(np.finfo(float).eps,spectral(len(G),sd)); e,V=np.linalg.eigh(G)
    W=V.T/np.sqrt(np.maximum(e,f))[:,None]; u,s,v=np.linalg.svd(W@A,full_matrices=False)
    return v.T@((u.T@W@C)/np.maximum(s,max(np.finfo(float).eps,sd/np.sqrt(f)))[:,None])

# Test algebra and actual source decoder, including indefinite noisy G.
mx=0.; obj=0.
for _ in range(300):
    Z=rng.normal(size=(20,m)); X=rng.normal(size=(20,p)); Y=rng.normal(size=(20,q)); G=Z.T@Z+rng.normal(size=(m,m))*8; G=(G+G.T)/2
    A=Z.T@X; C=Z.T@Y; sd=np.exp(rng.uniform(-2,2))
    a=iv(G,A,C,sd); b=iv_source(G,A,C,sd); mx=max(mx,np.max(abs(a-b))); assert np.allclose(a,b,rtol=1e-8,atol=1e-9)
    f=spectral(m,sd); e,V=np.linalg.eigh(G); W=V.T/np.sqrt(np.maximum(e,f))[:,None]; u,s,v=np.linalg.svd(W@A,full_matrices=False); h=np.maximum(s,sd/np.sqrt(f)); L=h[:,None]*v; R=u.T@W@C
    z=iv(G,A,C,sd,rank=1,alpha=.3); assert np.linalg.matrix_rank(z,tol=1e-8)==1
    # Ridge is an augmented least-squares objective; exact optimal rank-one loss.
    H=L.T@L+.3*np.eye(p); e,V=np.linalg.eigh(H); J=L.T@R; target=(V.T@J)/np.sqrt(e)[:,None]
    val=np.linalg.norm(L@z-R)**2+.3*np.linalg.norm(z)**2; opt=np.linalg.norm(R)**2-np.linalg.svd(target,compute_uv=False)[0]**2
    obj=max(obj,abs(val-opt));assert np.isclose(val,opt,rtol=1e-8,atol=1e-8)
print('300 source and rank-ridge identities',mx,obj,flush=True)

# Exogenous instrument signs, endogenous predictor/error signs; bounded
# entire rows deterministically. Individual intercept cancels under centering.
# Fixed public T, whole-person addition/removal; no clipping of responses.
rng=np.random.default_rng(291162)
U=np.linalg.qr(rng.normal(size=(p,p)))[0]; V=np.linalg.qr(rng.normal(size=(q,q)))[0]
B1=(U[:,:1]*.65)@V[:,:1].T; B3=(U[:,:3]*np.array([.65,.50,.35]))@V.T

def signs(shape): return rng.choice([-1.,1.],size=shape)/np.sqrt(shape[-1])

def gen(n,strength,B):
    Z=signs((n,T,m)); e=signs((n,T,p)); X=strength*Z[:,:,:p]+.35*e; Y=X@B+.25*e[:,:,:q]+.1*signs((n,1,q))
    assert max(np.linalg.norm(X,axis=-1).max(),np.linalg.norm(Y,axis=-1).max(),np.linalg.norm(Z,axis=-1).max())<=1+1e-12
    return Z,X,Y


def gram(A,B): return np.einsum('gti,gtj->gij',A,B)/T

def moments(Z,X,Y):
    Z,X,Y=(a-a.mean(axis=1,keepdims=True) for a in [Z,X,Y]); G=gram(Z,Z); A=gram(Z,X); C=gram(Z,Y); H=gram(X,X); J=gram(X,Y)
    assert np.max(np.sum(G*G,axis=(1,2))+np.sum(A*A,axis=(1,2))+np.sum(C*C,axis=(1,2)))<=3+1e-12
    assert np.max(np.sum(H*H,axis=(1,2))+2*np.sum(J*J,axis=(1,2)))<=3+1e-12
    return [a.sum(axis=0) for a in [G,A,C,H,J]]

start=perf_counter(); timing=np.zeros(3); count=0
for strength in [.65,.10]:
    for B,rank in [(B1,1),(B3,3)]:
        for n in [128,1024]:
            for rho in [.5,4.]:
                rows=[]; sd=np.sqrt(3/(2*rho)); reps=40
                for _ in range(reps):
                    G,A,C,H,J=moments(*gen(n,strength,B)); oracle=iv_source(G,A,C,1e-10)
                    Gn=G+unsvec(sd*rng.normal(size=m*(m+1)//2),m); An=A+sd*rng.normal(size=A.shape); Cn=C+sd*rng.normal(size=C.shape)
                    Hn=H+unsvec(sd*rng.normal(size=p*(p+1)//2),p); Jn=J+sd/np.sqrt(2)*rng.normal(size=J.shape)
                    t=perf_counter(); full=iv_source(Gn,An,Cn,sd);timing[0]+=perf_counter()-t
                    t=perf_counter(); low=iv(Gn,An,Cn,sd,rank=1);timing[1]+=perf_counter()-t
                    t=perf_counter(); ols=quadratic(Hn,Jn,spectral(p,sd),rank=1);timing[2]+=perf_counter()-t
                    # Fresh within-person covariates, structural mean contrast.
                    _,xt,_=gen(128,strength,B);xt=xt-xt.mean(axis=1,keepdims=True)
                    rows.append([[np.sum((v-B)**2),np.mean(np.sum((xt@(v-B))**2,axis=-1)),np.sum((v-oracle)**2)] for v in [full,low,ols,oracle]])
                    count+=1
                E=np.array(rows);diff=E[:,1]-E[:,0];print('FIT',strength,rank,n,rho,'means',E.mean(axis=0).tolist(),'paired',diff.mean(axis=0).tolist(),'SE',(diff.std(axis=0,ddof=1)/np.sqrt(reps)).tolist(),flush=True)
print('datasets',count,'total seconds',perf_counter()-start,'decoder seconds',timing.tolist())
