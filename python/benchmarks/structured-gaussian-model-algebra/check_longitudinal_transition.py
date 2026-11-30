"""Tensor transition and occupancy reduction; ideal arithmetic diagnostics."""
import math
import numpy as np
from numpy.polynomial import Polynomial
from check_transition_skeleton import modes, skeleton, dense_bulk


def lag_kernels(T, p):
    return [np.eye(T, k=-j) for j in range(1,p+1)]


def tensor_test():
    rng = np.random.default_rng(291187)
    count = 0; worst = 0.; worst_design = 0.
    for depth in range(1,5):
        for trial in range(30):
            m = int(rng.integers(0,15)); T = int(rng.integers(2,7))
            p = T-1; F = float(rng.choice([1,3.5,8,16]))
            old = rng.integers(0,3,(m,depth)); old[:,-1] = np.arange(m)
            path = rng.integers(0,3,depth); path[-1] = m
            new = np.vstack([old,path]); N = m+1
            groups, masses, K, ranks, weights = skeleton(old,path,1,F)
            U,bases = dense_bulk(old,path,1,groups)
            P = np.ones((T,T))/T; Q = np.eye(T)-P
            Z = rng.normal(size=(N,T,4)); Z[:,:,2] = 1.
            Zflat=Z.reshape(N*T,4); A=np.einsum('ia,itd->atd',U,Z)
            bulk = [[np.einsum('ia,itd->atd',B,Z) for B in bb] for bb in bases]
            mask = np.diag(np.r_[np.ones(m),0.]); den=max(N,F); den0=max(m,F)
            delta = np.eye(N)/den-mask/den0
            small = np.diag(weights)
            kernels = [(delta,Q,small,None)]
            PN=modes(new); PO=modes(old) if m else np.zeros((depth+2,0,0))
            for j in range(1,depth+2):
                full = PN[j]/den
                if m: full[:m,:m] -= PO[j]/den0
                kernels.append((full,P,K[j],j))
            # Oriented lag kernels: no simultaneous time diagonalization.
            kernels += [(delta,L,small,None) for L in lag_kernels(T,p)]
            for full,L,H,j in kernels:
                dense=Zflat.T@np.kron(full,L)@Zflat/T
                ans=np.einsum('atd,ab,ts,bse->de',A,H,L,A)/T
                for wi,bb in zip(weights,bulk):
                    use=bb if j is None else [bb[j]]
                    for B in use:
                        ans+=wi*np.einsum('atd,ts,ase->de',B,L,B)/T
                worst=max(worst,np.max(abs(ans-dense)))
                np.testing.assert_allclose(ans,dense,atol=1e-11)
                count+=1
            # Check full observation-space covariance design: every
            # intercept kernel is person membership tensor all-ones.
            paths=np.repeat(new,T,axis=0)
            obs=modes(paths); person=modes(new)[1:]
            for k in range(depth,-1,-1):
                D=np.all(new[:,None,:k]==new[None,:,:k],axis=2).astype(float)
                cov=np.kron(D,np.ones((T,T)))
                a=np.einsum('kij,ji->k',obs,cov)/(N*T)
                b=np.r_[0.,np.einsum('kij,ji->k',person,D)/N]
                worst_design=max(worst_design,np.max(abs(a-b)))
                np.testing.assert_allclose(a,b,atol=1e-12)
    print('tensor shapes',120,'kernels',count,'max moment error',worst,'max design error',worst_design)


def components(X, kernels):
    T=len(X); mean=X.mean(0); C=X-mean
    return C.T@C/T,np.outer(mean,mean),[X.T@L@X/T for L in kernels]


def single_change(m,F,U,V,W,kernels):
    """Exact reduced one-level equal-length transition, m>=2.

    U is average old trajectory, V the rank-one old contrast trajectory;
    their total field energy per leaf is jointly bounded. W is new leaf.
    Shape is one retained simplex contrast; lag products can be oriented.
    """
    T=len(U); d=U.shape[1]
    a,b,c=components(U,kernels); e,f,g=components(V,kernels); i,j,k=components(W,kernels)
    s=max(m+1,F); s0=max(m,F)
    coeff=m*(1/s-1/s0)
    within=coeff*(a+e)+i/s
    means=coeff*(b+f)+j/s
    u=U.mean(0); w=W.mean(0)
    root=np.outer(m*u+w,m*u+w)/((m+1)*s)-m*b/s0
    lags=[coeff*(x+y)+z/s for x,y,z in zip(c,g,k)]
    count=(m+1)/s-m/s0
    design=((m-1)/s-(m-2)/s0)/np.sqrt(2)
    return np.r_[count,within.ravel(),(means-root).ravel(),root.ravel(),design,*[L.ravel() for L in lags]]


def above_coefficients(U,V,W,kernels):
    """Delta(lambda)=lambda*A+lambda^2*B+lambda^2/(1-lambda)*C."""
    a,b,c=components(U,kernels); e,f,g=components(V,kernels); i,j,k=components(W,kernels)
    u=U.mean(0); w=W.mean(0)
    R=np.outer(u,w)+np.outer(w,u)-2*b
    S=np.outer(w-u,w-u)
    Z=np.zeros_like(R); lag0=[np.zeros_like(x).ravel() for x in c]
    A=np.r_[0.,(i-a-e).ravel(),(j-b-f-R).ravel(),R.ravel(),0.,*[ (z-x-y).ravel() for x,y,z in zip(c,g,k)]]
    B=np.r_[0.,Z.ravel(),-S.ravel(),S.ravel(),0.,*lag0]
    C=np.zeros_like(A); C[1+3*len(u)**2]=np.sqrt(2.)
    return A,B,C


def occupancy_candidates(F, A, B, C, score):
    """Candidate integer occupancies for fixed trajectories, m>=2.

    score is any fixed linear encoder. Polynomial roots are numerical
    diagnostics, not outward-certified separation.
    """
    first=max(2,math.ceil(F)); last=math.floor(F-1)
    out={2,first}
    if last>=2: out.add(last)
    cross=math.floor(F)
    if cross>=2: out.add(cross)
    # (1-x) Delta = x A + x^2 (B-A+C) - x^3 B.
    co=np.stack([np.zeros(score.shape[0]),score@A,score@(B-A+C),-score@B])
    P=sum((Polynomial(col)**2 for col in co.T),Polynomial([0.]))
    R=Polynomial([1.,-1.])*P.deriv()+2*P
    for root in R.roots():
        if abs(root.imag)<1e-8 and 0<root.real<1/(first+1):
            m=1/root.real-1
            out.update([math.floor(m),math.ceil(m)])
    return sorted(m for m in out if m>=2)


def occupancy_test():
    rng = np.random.default_rng(291188); worst=0.; max_candidates=0; count=0; interior=0
    for trial in range(240):
        T=int(rng.integers(2,7)); d=3
        F=float(rng.choice([1.,2.,3.5,8.,16.,32.25,128.]))
        kernels=lag_kernels(T,T-1)
        U,V,W=rng.normal(size=(3,T,d)); U[:,1]=W[:,1]=np.sqrt(.5);V[:,1]=0.
        # Independent raw feature and response field energy caps, with
        # the public literal energy separated.
        for sl,cap in [(slice(0,1),np.sqrt(T/2)),(slice(2,3),np.sqrt(T))]:
            old=np.sqrt(np.sum(U[:,sl]**2)+np.sum(V[:,sl]**2))
            U[:,sl]*=cap/max(cap,old);V[:,sl]*=cap/max(cap,old)
            W[:,sl]*=cap/max(cap,np.linalg.norm(W[:,sl]))
        A,B,C=above_coefficients(U,V,W,kernels)
        score=rng.normal(size=(int(rng.integers(1,15)),len(A)))
        for m in [max(2,math.ceil(F)),max(2,math.ceil(F))+1,1000]:
            x=1/(m+1)
            v=x*A+x*x*B+x*x/(1-x)*C
            np.testing.assert_allclose(v,single_change(m,F,U,V,W,kernels),atol=1e-12)
        # Direct realization with m old persons on relaxed sector energy.
        m=int(rng.integers(2,10)); e=np.zeros(m);e[:2]=[1/np.sqrt(2),-1/np.sqrt(2)]
        X=np.concatenate([U[None]+np.sqrt(m)*e[:,None,None]*V[None],W[None]])
        def stat(Z):
            N=len(Z); den=max(N,F); mu=Z.mean(1); c=Z-mu[:,None]
            within=np.einsum('itd,ite->de',c,c)/(T*den)
            means=mu.T@mu/den; root=N/den*np.outer(mu.mean(0),mu.mean(0))
            lags=[np.einsum('itd,ts,ise->de',Z,L,Z)/(T*den) for L in kernels]
            return np.r_[N/den,within.ravel(),(means-root).ravel(),root.ravel(),(N-2)/(np.sqrt(2)*den),*[v.ravel() for v in lags]]
        np.testing.assert_allclose(stat(X)-stat(X[:-1]),single_change(m,F,U,V,W,kernels),atol=1e-12)
        cand=occupancy_candidates(F,A,B,C,score)
        val=lambda m:np.linalg.norm(score@single_change(m,F,U,V,W,kernels))
        # Dense integer scan is independent of polynomial candidate selection.
        ms=np.arange(2,1025,dtype=float); below=ms+1<=F; above=ms>=F
        vals=np.zeros(len(ms)); x=1/(ms[above]+1)
        vals[above]=np.linalg.norm((x[:,None]*A+x[:,None]**2*B+(x*x/(1-x))[:,None]*C)@score.T,axis=1)
        for idx in np.flatnonzero(~above): vals[idx]=val(int(ms[idx]))
        got=max(map(val,cand)); expected=vals.max()
        worst=max(worst,expected-got);assert got>=expected-1e-10
        max_candidates=max(max_candidates,len(cand)); count+=1
        if any(m>max(2,math.ceil(F)) for m in cand): interior+=1
    print('occupancy checks',count,'max deficit vs integer scan',worst,'max candidates',max_candidates,'interior cases',interior)


def reference_witness():
    # Current source modal precision; all fixed literal aliases respected.
    T=8; F=16.; K=lag_kernels(T,2)
    U=np.tile([-np.sqrt(.5),np.sqrt(.5),-1.],(T,1))
    W=np.tile([np.sqrt(.5),np.sqrt(.5),1.],(T,1)); V=np.zeros_like(U)
    def encode(a):
        c=a[0]; M=a[1:28].reshape(3,3,3); design=a[28]
        lag=a[29:].reshape(2,3,3); lag=(lag+lag.transpose(0,2,1))/2
        x=np.trace(M[:,:2,:2],axis1=1,axis2=2); y=M[:,2,2]
        return np.r_[c,M.ravel(),design,lag.ravel(),2*c-np.sum(x+y),x-y,np.sum(x-y)]
    A,B,C=above_coefficients(U,V,W,K)
    E=np.array([encode(e) for e in np.eye(len(A))]).T
    cand=occupancy_candidates(F,A,B,C,E)
    witness=max(np.linalg.norm(encode(single_change(m,F,U,V,W,K))) for m in cand)
    # Existing raw and whole-institution bounds, same encoded norm.
    B2=4*sum((1-j/T)**2 for j in [1,2]); R=np.sqrt(5.5+B2)
    raw=np.sqrt(66+3.5+.5+B2)
    previous=max(raw/F,np.sqrt((np.sqrt(66)+2)**2+3.5+2+4*B2)/(F+1))
    cutoff=(raw+R)/witness-1
    print('reference witness',witness,'previous upper',previous,'radius ratio',witness/previous,'tail cutoff',cutoff)
    assert 0<witness<=previous and 21<cutoff<22


if __name__=='__main__':
    tensor_test();occupancy_test();reference_witness()
