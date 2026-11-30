import numpy as np
from scipy.linalg import null_space

rng = np.random.default_rng(291154)
p, q = 3, 1
D = p+q
tri = np.triu_indices(D)
sf = np.where(tri[0]==tri[1], 1., np.sqrt(2.))
d = len(sf)
units = np.r_[np.full(p,np.sqrt(2)),1.]

def sv(A): return A[...,tri[0],tri[1]]*sf

def us(v):
    A=np.zeros(v.shape[:-1]+(D,D)); A[...,tri[0],tri[1]]=v/sf; A[...,tri[1],tri[0]]=v/sf
    return A

J=np.stack([sv(np.diag(np.r_[np.ones(p)/np.sqrt(p),0.])),sv(np.diag(np.r_[np.zeros(p),1.]))],axis=1)
Q=null_space(J.T)

def factor(k):
    V=np.zeros((k+2,1+2*k)); V[0,0]=2
    for j in range(k):
        V[0,1+2*j:3+2*j]=[-np.sqrt(p),-1]
        V[j+1,1+2*j:3+2*j]=[np.sqrt(p),-1]
        V[-1,1+2*j:3+2*j]=[np.sqrt(p),-1]
    return V,np.linalg.cholesky(np.eye(1+2*k)+V.T@V).T

V,F=factor(3)
assert np.array_equal(factor(2)[0],np.array([[2,-np.sqrt(p),-1,-np.sqrt(p),-1],[0,np.sqrt(p),-1,0,0],[0,0,0,np.sqrt(p),-1],[0,np.sqrt(p),-1,np.sqrt(p),-1]]))
# exact convex upper bound at all product-simplex vertices, arbitrary mode counts
for k in [1,2,3,5,10]:
    V0,F0=factor(k)
    for u in np.vstack([np.zeros(k),np.eye(k)]):
        for v in np.vstack([np.zeros(k),np.eye(k)]):
            scalar=np.r_[1.,np.column_stack([u/np.sqrt(p),v]).ravel()]
            assert abs(1+np.sum((u+v)**2)+np.sum((V0@scalar)**2)-5)<1e-12

# Shapes: g independent institutions, k subgroups, m observations in each.
def modes(Z):
    g,k,m,d=Z.shape
    b=Z.mean(axis=2); h=b.mean(axis=1); W=Z-b[:,:,None,:]; B=b-h[:,None,:]
    return np.stack([np.einsum('gkmi,gkmj->gij',W,W)/(k*m),np.einsum('gki,gkj->gij',B,B)/k,np.einsum('gi,gj->gij',h,h)],axis=1)

def ball(shape):
    X=rng.normal(size=shape); return X/np.maximum(1.,np.linalg.norm(X,axis=-1,keepdims=True))

max_gram=max_det=max_atom=0.
for _ in range(300):
    m,k=rng.integers(2,6,size=2); n=m*k
    Z=np.concatenate([ball((1,k,m,p-1)),np.ones((1,k,m,1)),rng.uniform(-1,1,(1,k,m,1))],axis=-1)/units
    A=modes(Z)[0]; a,b=np.exp(rng.uniform(-4,4,size=2)); H=np.kron(np.eye(k),np.ones((m,m)))
    C=np.eye(n)+a*H+b*np.ones((n,n)); z=Z.reshape(n,D)
    lam=np.array([1.,1+m*a,1+m*a+n*b]); mult=np.array([n-k,k-1,1])
    err=np.max(np.abs(z.T@np.linalg.solve(C,z)-n*np.einsum('i,ijk->jk',1/lam,A)))
    det=abs(np.linalg.slogdet(C)[1]-mult@np.log(lam)); max_gram=max(max_gram,err); max_det=max(max_det,det)
    sc=np.r_[1.,(sv(A)@J).ravel()]; energy=np.sum((F@sc)**2)+np.sum((sv(A)@Q)**2);max_atom=max(max_atom,energy)
    assert err<1e-9 and det<1e-9 and energy<=5+1e-10
print('300 dense checks',max_gram,max_det,max_atom,flush=True)

def psd(A):
    e,U=np.linalg.eigh(A); return (U*np.maximum(e,0.)[...,None,:])@np.swapaxes(U,-1,-2)

# Each mode pooled by its identical eigenvalue function: residual common,
# subgroup contrast by m, root by (m,n). All scalar traces remain stratified.
shapes=np.array([(2,2),(2,4),(4,2),(4,4)]) # m,k
ms,ks=shapes.T; ns=ms*ks; M=ns.max(); w=ns/M
keys=[(0,0),(1,2),(1,4)]+[(2,j) for j in range(len(ns))]
keyidx=np.array([[0,1 if m==2 else 2,3+j] for j,m in enumerate(ms)])
L=len(keys); Avar=np.zeros(L)
for j in range(len(ns)):
    for l in range(3): Avar[keyidx[j,l]]+=w[j]**2
# Need max(Avar) not >=1 per key. Normalize each pooled coordinate by
# its largest participating coefficient. This yields noise variance b_key^2.
bcap=np.zeros(L)
for j in range(len(ns)):
    for l in range(3): bcap[keyidx[j,l]]=max(bcap[keyidx[j,l]],w[j])
assert np.all(Avar>=bcap**2)
print('dimensions',len(ns)*(1+3*d),len(ns)*7+L*(d-2),'variance full',Avar,'direct',bcap**2,flush=True)

# Public shared grid, including zero variance components. Grid likelihood
# with normalized scatter and counts, same decoder and floor for both.
axis=np.r_[0.,np.geomspace(.015625,16,16)]
rat=np.array([(a,b) for a in axis for b in axis]); a,b=rat.T
lams=np.stack([np.ones((len(rat),len(ns))),1+a[:,None]*ms,1+a[:,None]*ms+b[:,None]*ns],axis=-1)
multiplicity=np.stack([ns-ks,ks-1,np.ones(len(ns))],axis=-1)
logd=np.sum(np.log(lams)*multiplicity[None,:,:],axis=-1)
coeff=np.zeros((len(rat),L))
for j in range(len(ns)):
    for l in range(3): coeff[:,keyidx[j,l]]=1/lams[:,j,l]
# shared eigenvalue coefficients agree wherever a key repeats
for j in range(len(ns)):
    for l in range(3): assert np.allclose(coeff[:,keyidx[j,l]],1/lams[:,j,l])

def aggregate(A):
    out=np.zeros((L,)+A.shape[2:])
    for j in range(len(ns)):
        for l in range(3):out[keyidx[j,l]]+=w[j]*A[j,l]
    return out

def fit(A,c,floor,repair=True):
    if repair: A=psd(A); c=np.maximum(c,0.)
    n=max(1.,w@c)
    G=np.einsum('gl,lij->gij',coeff,A)*units[:,None]*units[None,:]
    e,U=np.linalg.eigh(G[:,:p,:p]); v=np.einsum('gji,gj->gi',U,G[:,:p,p]); beta=np.einsum('gij,gj->gi',U,v/np.maximum(e,floor))
    r=np.c_[-beta,np.ones(len(rat))]; s=np.maximum(np.finfo(float).eps,np.einsum('gi,gij,gj->g',r,G,r)/n)
    obj=M*n*np.log(s)+logd@c; i=np.argmin(obj)
    return np.r_[beta[i],s[i],s[i]*rat[i]]

truth=np.array([.35,-.2,.1]); sigma=.2; reps=40
print('groups rho tau gamma | full/pool MSE empirical beta, prediction, sigma2, tau2, gamma2; paired diff SE',flush=True)
for ng in [64,512]:
    for rho in [.25,2.]:
        for tau,gamma in [(0.,0.),(.15,.2)]:
            results=[]; sd=np.sqrt(5/(2*rho)); fl=sd*units[0]**2*np.sqrt(Avar.max())*min(np.sqrt(2*p)+np.sqrt(-2*np.log(.05)),np.sqrt((p+1)*np.log(p/.05)))
            for rep in range(reps):
                c=rng.multinomial(ng,np.full(len(ns),1/len(ns))); A=np.zeros((len(ns),3,d))
                for j,(m,k) in enumerate(shapes):
                    X=np.concatenate([ball((c[j],k,m,p-1)),np.ones((c[j],k,m,1))],axis=-1)
                    y=np.clip(X@truth+rng.normal(0,sigma,(c[j],k,m))+rng.normal(0,tau,(c[j],k,1))+rng.normal(0,gamma,(c[j],1,1)),-1,1)
                    Z=np.concatenate([X,y[...,None]],axis=-1)/units
                    A[j]=sv(modes(Z)).sum(axis=0)
                base=aggregate(A); oracle=fit(us(base),c,1e-12,False)
                sc=np.linalg.solve(F,rng.normal(size=(7,len(ns)))).T*sd
                traces=aggregate(sc[:,1:].reshape(len(ns),3,2))@J.T
                comp=aggregate(rng.normal(size=(len(ns),3,d-2))*sd)
                full=base+traces+comp@Q.T
                pooled=base+traces+(comp*(bcap/np.sqrt(Avar))[:,None])@Q.T
                xt=np.c_[ball((256,p-1)),np.ones(256)]
                vs=[fit(us(full),c+sc[:,0],fl),fit(us(pooled),c+sc[:,0],fl)]
                results.append([[np.sum((v[:p]-oracle[:p])**2),np.mean((xt@(v[:p]-truth))**2),*((v[p:]-np.array([sigma**2,tau**2,gamma**2]))**2)] for v in vs])
            E=np.array(results); diff=E[:,1]-E[:,0]
            print(ng,rho,tau,gamma,'mean',E.mean(axis=0).tolist(),'diff',diff.mean(axis=0).tolist(),'SE',(diff.std(axis=0,ddof=1)/np.sqrt(reps)).tolist(),flush=True)
