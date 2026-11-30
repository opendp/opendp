import itertools
import numpy as np
from scipy.optimize import minimize

rng = np.random.default_rng(291131)

def psd(n):
    a = rng.normal(size=(n,n))
    return a @ a.T + .1*np.eye(n)

def sym(k,n):
    a=rng.normal(size=(k,n,n)); return (a+a.transpose(0,2,1))/2

def mixture(S):
    e=np.trace(S)
    if e<1e-14:
        yield 1.,S; return
    a,U=np.linalg.eigh(S/e); a=np.where(a>1e-12,a,0); a/=a.sum()
    for i in range(len(a)):
        yield a[i]**2,e*np.outer(U[:,i],U[:,i])
        for j in range(i):
            for sign in (-1,1):
                v=(U[:,i]+sign*U[:,j])/np.sqrt(2)
                yield a[i]*a[j],e*np.outer(v,v)

def energy_max(A,b,c):
    # Use slack as an extra simplex coordinate: e>=0, sum e<=1.
    n=len(b); B=np.zeros((n+1,n+1)); B[:n,:n]=A
    v=np.r_[b,0.]; best=(-np.inf,None)
    for k in range(1,n+2):
        for ix in itertools.combinations(range(n+1),k):
            ix=np.array(ix); M=np.zeros((k+1,k+1)); M[:k,:k]=2*B[np.ix_(ix,ix)]
            M[:k,k]=-1; M[k,:k]=1
            rhs=np.r_[-v[ix],1.]
            z,*_=np.linalg.lstsq(M,rhs,rcond=None)
            if np.linalg.norm(M@z-rhs)>1e-8 or np.min(z[:k])<-1e-9: continue
            p=np.zeros(n+1); p[ix]=z[:k]
            value=p@B@p+v@p+c
            if value>best[0]: best=(value,p[:n])
    return best

min_round_gain=np.inf; max_gap=0.; max_recon=0.; interior=0
for case in range(180):
    n=3+case%5; k=3; dims=[2,2,1]
    e=np.ones(n)/np.sqrt(n); P=np.outer(e,e); C=np.eye(n)-P
    K=sym(k,n); T=[psd(k) for _ in dims]; O=psd(1+3*k)
    for i in range(3):
        sl=slice(1+i*k,1+(i+1)*k); O[sl,sl]+=T[i]+psd(k)
    L=[psd(k) for _ in dims]; cross={p:(rng.normal(size=(k,n,n)),psd(k)) for p in itertools.combinations(range(3),2)}
    f=rng.normal(size=n); f/=np.linalg.norm(f)
    def val(S):
        traces=[np.einsum('iab,ba->i',K,s) for s in S]
        a=np.r_[1.,*[t/np.sqrt(d) for t,d in zip(traces,dims)]]
        ret=a@O@a
        for i,s in enumerate(S):
            ret+=np.sum(T[i]*(np.einsum('iab,bc,jcd,da->ij',K,s,K,s)-np.outer(traces[i],traces[i])/dims[i]))
            V=np.einsum('iab,b->ia',K,f);ret+=np.sum(L[i]*(V@s@V.T))
        for (i,j),(B,H) in cross.items():
            ret+=np.sum(H*np.einsum('iab,bc,jdc,da->ij',B,S[j],B,S[i]))
        return ret
    Z=[C@rng.normal(size=(n,2)),P@rng.normal(size=(n,2)),rng.normal(size=(n,1))]
    norm=np.sqrt(sum(np.sum(z*z) for z in Z)); Z=[z/norm for z in Z]
    S=[z@z.T for z in Z]
    for j in range(3):
        old=val(S); opts=[]
        for p,s in mixture(S[j]):
            if p<=0: continue
            W=S.copy();W[j]=s; opts.append((p,val(W),W))
        assert abs(sum(p*np.trace(w[j]) for p,_,w in opts)-np.trace(S[j]))<1e-10
        avg=sum(p*v for p,v,_ in opts); assert avg>=old-1e-8
        min_round_gain=min(min_round_gain,avg-old)
        S=max(opts,key=lambda x:x[1])[2]
    Q=[s/np.trace(s) for s in S]
    assert np.linalg.norm(P@Q[0])<1e-9 and np.linalg.norm(C@Q[1])<1e-9
    def F(x):return val([t*q for t,q in zip(x,Q)])
    zero=np.zeros(3); c=F(zero); A=np.zeros((3,3)); b=np.zeros(3)
    for j in range(3):
        u=np.eye(3)[j]; A[j,j]=(F(2*u)-2*F(u)+c)/2; b[j]=F(u)-c-A[j,j]
    for i,j in itertools.combinations(range(3),2):
        u,v=np.eye(3)[i],np.eye(3)[j];A[i,j]=A[j,i]=(F(u+v)-F(u)-F(v)+c)/2
    optimum,x=energy_max(A,b,c); assert x is not None
    interior+=np.count_nonzero(x>1e-7)>1
    for _ in range(10):
        z=rng.dirichlet(np.ones(4))[:3]; recon=z@A@z+b@z+c
        max_recon=max(max_recon,abs(F(z)-recon));assert np.isclose(F(z),recon);assert F(z)<=optimum+1e-7
    for _ in range(3):
        z=rng.dirichlet(np.ones(4))[:3];res=minimize(lambda t:-F(t),z,bounds=[(0,1)]*3,constraints=[{'type':'ineq','fun':lambda t:1-t.sum()}],method='SLSQP',options={'ftol':1e-10})
        if res.success: max_gap=max(max_gap,-res.fun-optimum);assert -res.fun<=optimum+1e-5
print('coupled cases',180,'min rounding gain',min_round_gain,'max polynomial residual',max_recon,'multi-active optimum',interior,'max SLSQP excess',max_gap)
# PSD noncommuting kernels: a certified feasible bound and an explicit orthogonal-feature witness.
max_ratio=0.;max_witness_gap=0.; cases=0
for n in range(2,8):
    for _ in range(30):
        K=np.array([psd(n) for _ in range(3)])
        # public lower witness from random directions, not a certificate of max C
        U=rng.normal(size=(100,n)); U/=np.linalg.norm(U,axis=1)[:,None]
        q=np.einsum('ai,kij,aj->ak',U,K,U); u=U[np.argmax(np.sum(q*q,axis=1))]; v=np.einsum('i,kij,j->k',u,K,u); c=v@v
        Z=u[:,None]*np.array([[1.,0.]]); Y=u[:,None]*np.array([[0.,1.]])
        m=lambda z:np.einsum('ia,kij,jb->kab',z,K,z)
        gap=abs(np.sum((m(Z)-m(Y))**2)-2*c)/max(1,2*c);max_witness_gap=max(max_witness_gap,gap)
        assert gap<1e-12
        upper=sum(np.linalg.eigvalsh(a)[-1]**2 for a in K)
        for _ in range(40):
            z,y=rng.normal(size=(2,n,2));z/=np.linalg.norm(z);y/=np.linalg.norm(y)
            assert np.sum(m(z)*m(y))>=-1e-9
            ratio=np.sum((m(z)-m(y))**2)/(2*upper);max_ratio=max(max_ratio,ratio);assert ratio<=1+1e-12
        cases+=1
print('PSD cases',cases,'max witness gap',max_witness_gap,'max sampled certified-bound ratio',max_ratio)
# Pure cross block on shared energy has an interior maximum.
A=np.array([[0.,.5],[.5,0.]]);v,x=energy_max(A,np.zeros(2),0.)
assert np.isclose(v,.25) and np.allclose(x,[.5,.5])
print('pure cross',v,x)
