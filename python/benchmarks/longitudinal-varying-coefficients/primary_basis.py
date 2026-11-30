"""Research-only primary Stage B person-local selected Gram fixture."""
import numpy as np
T=8
B=np.column_stack((np.ones(T),(np.arange(T)-3.5)/np.sqrt(5.25)))
b=B[:,1]; e=B[:,0]/np.sqrt(T)
# Private columns: clipped time, W0,W1,A0,A1,y.
# Each listed group of entries shares a value. Unlisted entries are zero.
groups=(((0,0),),((0,1),),((0,2),),((0,4),),((0,5),),
        ((1,1),),((1,2),),((1,4),(2,3)),
        ((1,5),),((2,2),),((2,4),),((2,5),),((3,3),(4,4)),
        ((3,5),),((4,5),),((5,5),))
# Orthonormal symmetric Frobenius basis for the quotient.
E=[]
for group in groups:
    M=np.zeros((6,6))
    for i,j in group:M[i,j]=M[j,i]=1
    E.append(M/np.linalg.norm(M))
E=np.array(E)
linear=np.array([2,3,5])

def clip(x,y,R):
    w=x-x.mean(); a=x.mean()*np.sqrt(T)
    Z=np.column_stack((b,w,w*b,np.full(T,a/np.sqrt(T)),a*b/np.sqrt(T),y))
    r=np.sqrt(R*R-T); f=min(1.,r/max(np.linalg.norm(Z),1e-300))
    return f*Z, f

def encode(Z,R):
    r=np.sqrt(R*R-T); G=Z.T@Z/r**2
    q=np.einsum('mij,ij->m',E,G); l=(Z.T@e/r)[linear]
    return np.r_[q,l,1-np.trace(G)]

def decode(m,R):
    r=np.sqrt(R*R-T); Q=np.einsum('m,mij->ij',m[:16],E)
    n=m[-1]+np.trace(Q); l=np.zeros(6); l[linear]=m[16:19]
    A=np.zeros((7,7)); A[0,0]=T*n; A[0,1:]=A[1:,0]=np.sqrt(T)*r*l; A[1:,1:]=r*r*Q
    return A,n

def lag_decode(x,y,R,h):
    Z,f=clip(x,y,R); w=x-x.mean(); a=x.mean()
    X=np.column_stack((np.ones(T),np.full(T,f),f*w,np.full(T,f*a),f*y))
    idx=np.array([0,1,2,2,3,3,4]); powr=np.array([0,1,0,1,0,1,0]); F=X[:,idx]*b[:,None]**powr
    U=np.linalg.qr(np.column_stack((np.ones(T-h),b[h:],b[h:]**2)))[0]
    assert np.linalg.norm(X)**2<=R*R+1e-10
    M=np.einsum('tm,ti,tj->mij',U,X[h:],X[:-h]); assert np.linalg.norm(M)<=R*R/2+1e-10
    weights=b[h:,None,None]**powr[None,:,None]*b[:-h,None,None]**powr[None,None,:]
    D=np.linalg.lstsq(U,weights.reshape(T-h,49),rcond=None)[0].reshape(3,7,7)
    L=np.einsum('mij,mij->ij',D,M[:,idx[:,None],idx[None,:]])
    return L,F[h:].T@F[:-h]

def run():
    rng=np.random.default_rng(91127); worst=0.; err=0.; lagerr=0.; clipped=0; minf=1.; sumerr=0.
    assert np.allclose(E.reshape(16,-1)@E.reshape(16,-1).T,np.eye(16))
    for R in (2.5*np.sqrt(T),4*np.sqrt(T)):
        sums=np.zeros(20); exact=np.zeros((7,7))
        for _ in range(1000):
            x=rng.normal(size=T)*np.exp(rng.uniform(-2,2))+rng.normal(); y=rng.normal(size=T)*np.exp(rng.uniform(-2,2))
            Z,f=clip(x,y,R); m=encode(Z,R); F=np.column_stack((np.ones(T),Z)); A,n=decode(m,R)
            worst=max(worst,m@m); err=max(err,np.max(abs(A-F.T@F)),abs(n-1)); clipped+=f<1; minf=min(minf,f)
            assert m@m<=2+1e-12 and np.linalg.norm(F)**2<=R*R+1e-10
            for h in (1,2):
                L,L0=lag_decode(x,y,R,h); lagerr=max(lagerr,np.max(abs(L-L0)))
            sums+=m; exact+=F.T@F
        A,n=decode(sums,R); sumerr=max(sumerr,np.max(abs(A-exact)),abs(n-1000))
    # Exact skew witness; intercept-to-W0 and reverse differ at lag one.
    x=np.r_[1.,-1.,np.zeros(T-2)]; y=np.zeros(T); L,L0=lag_decode(x,y,4*np.sqrt(T),1)
    assert np.allclose(L,L0) and abs(L[0,2]-L[2,0])>0.5
    R=4*np.sqrt(T); Z,f=clip(np.zeros(T),1e8*np.ones(T),R); witness=encode(Z,R)@encode(Z,R)
    assert abs(witness-2)<1e-12
    assert err<1e-10 and lagerr<1e-10 and sumerr<1e-8
    print('max norm squared',worst,'max single reconstruction error',err,'max lag error',lagerr,'max summed error',sumerr,'clipped',clipped,'min scale',minf,'skew entries',L[0,2],L[2,0],'limiting witness',witness)
if __name__=='__main__':run()
