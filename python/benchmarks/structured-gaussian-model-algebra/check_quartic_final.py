"""Quartic spectral certificate, explicit public weights; ideal arithmetic."""
import numpy as np
from check_longitudinal_transition import single_change, lag_kernels

def make_map(T,m,F,p):
    # field blocks old X, old y, new X, new y, literal.
    # each normalized variable block has norm <=1.
    widths=[2*T,2*T,T,T,1] if m>=2 else ([T,T,T,T,1] if m==1 else [T,T,1])
    inds=np.split(np.arange(sum(widths)),np.cumsum(widths)[:-1]); n=sum(widths)
    def eval(z):
        if m>=2:
            xx,yy,x,y,c=[z[i] for i in inds]
            U=np.column_stack([xx[:T]*np.sqrt(T/2),np.full(T,c[0]/np.sqrt(2)),yy[:T]*np.sqrt(T)])
            V=np.column_stack([xx[T:]*np.sqrt(T/2),np.zeros(T),yy[T:]*np.sqrt(T)])
        elif m==1:
            xx,yy,x,y,c=[z[i] for i in inds]
            U=np.column_stack([xx*np.sqrt(T/2),np.full(T,c[0]/np.sqrt(2)),yy*np.sqrt(T)]);V=np.zeros_like(U)
        else:
            x,y,c=[z[i] for i in inds];U=V=np.zeros((T,3))
        W=np.column_stack([x*np.sqrt(T/2),np.full(T,c[0]/np.sqrt(2)),y*np.sqrt(T)])
        K=lag_kernels(T,p)
        a=single_change(m,F,U,V,W,K)
        # count and design homogenized with c^2; m=0 needs empty correction
        a[0]*=c[0]**2
        a[28]*=c[0]**2
        if m==0: a[28]=-(c[0]**2)/(np.sqrt(2)*max(1,F))
        c0=a[0]; M=a[1:28].reshape(3,3,3); design=a[28]
        lag=a[29:].reshape(p,3,3); lag=(lag+lag.transpose(0,2,1))/2
        x=np.trace(M[:,:2,:2],axis1=1,axis2=2); y=M[:,2,2]
        return np.r_[c0,M.ravel(),design,lag.ravel(),2*c0-np.sum(x+y),x-y,np.sum(x-y)]
    eye=np.eye(n); diag=np.array([eval(v) for v in eye]); A=np.zeros((diag.shape[1],n,n));A[:,np.arange(n),np.arange(n)]=diag.T
    for i in range(n):
        for j in range(i):
            a=(eval(eye[i]+eye[j])-diag[i]-diag[j])/2; A[:,i,j]=A[:,j,i]=a
    return A,inds,eval


def lifted(A, blocks):
    n=A.shape[1]; i,j=np.triu_indices(n)
    fac=np.where(i==j,1.,np.sqrt(2.))
    groups=np.concatenate([np.full(len(ix),k) for k,ix in enumerate(blocks)])
    gp=groups[j]*(groups[j]+1)//2+groups[i]
    budgets=np.array([1. if a==b else 2. for b in range(len(blocks)) for a in range(b+1)])
    # S -> sum_i Q_i S Q_i; symmetric svec basis. Public diagnostic
    # only: dense representation, not a proposed runtime implementation.
    G=np.einsum('qik,qjl->ijkl',A,A,optimize=True)
    G=(G+G.transpose(0,1,3,2))/2
    R=G[i[:,None],j[:,None],i,j]*fac[:,None]*fac[None,:]
    return R,gp,budgets,i,j,fac



# Integer weights normalize to a probability vector. Four public
# weight choices suffice for all seven occupancies.
P0=[146816,30050,434953,5819,5819,376541]
P1=[44590,18036,142124,49382,24111,72437,24111,142776,19843,210108,17872,17872,17872,17872,180995]
P2=[55671,14310,170037,71204,21102,61375,21102,208727,14310,177440,14310,16521,14310,14369,125210]
P16=[95551,24824,287386,69803,28468,44458,28468,188661,10858,124883,10858,21708,10858,21708,31509]

def run():
    rng=np.random.default_rng(291189); bound=.616
    for m,weights in [(0,P0),(1,P1),(2,P2),(15,P2),(16,P16),(17,P16),(18,P16)]:
        A,blocks,evaluate=make_map(8,m,16,2)
        R,g,b,i,j,fac=lifted(A,blocks)
        p=np.array(weights,dtype=float);p/=p.sum()
        v=np.sqrt(b[g]/p[g]);K=R*v[:,None]*v[None,:]
        radius=np.sqrt(np.linalg.eigvalsh(K)[-1])
        np.linalg.cholesky(bound**2*np.eye(len(i))-K)
        for _ in range(50):
            z=rng.normal(size=A.shape[1])
            for ix in blocks:z[ix]/=max(1.,np.linalg.norm(z[ix]))
            t=z[i]*z[j]*fac
            y=np.einsum('i,qij,j->q',z,A,z)
            np.testing.assert_allclose(y,evaluate(z),atol=1e-12)
            np.testing.assert_allclose(t@R@t,y@y,atol=1e-12)
            assert y@y<=bound**2
        print(m,radius,'dimension',len(i),flush=True)
    B2=4*((7/8)**2+(6/8)**2);C=np.sqrt(66+3.5+.5+B2);R=np.sqrt(5.5+B2)
    tail=(C+R)/20
    old=.6687439903517935;lower=.5418206345376445
    assert tail<bound
    print('tail',tail,'uniform',bound,'variance ratio',(bound/old)**2,'radius gap',bound/lower)

if __name__=='__main__':run()
