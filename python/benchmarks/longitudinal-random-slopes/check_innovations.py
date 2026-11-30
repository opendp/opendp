"""Research checks for exact two-ball and nested conditional GLS bounds."""
import numpy as np
from scipy.optimize import minimize_scalar


def sqrt_psd(a):
    e,v=np.linalg.eigh((a+a.T)/2)
    return (v*np.sqrt(np.maximum(e,0)))@v.T


def exact_two_ball(H,J):
    P=H@H.T; Q=J@J.T
    if not np.any(Q):
        return np.linalg.eigvalsh(P)[-1], np.linalg.eigh(P)[1][:,-1]
    def obj(w):
        return np.linalg.eigvalsh(P/(1-w)+Q/w)[-1]
    res=minimize_scalar(obj,bounds=(1e-12,1-1e-12),method='bounded',options={'xatol':1e-14})
    w=res.x; _,v=np.linalg.eigh(P/(1-w)+Q/w); u=v[:,-1]
    # For generic simple top eigenvalues the minimizing direction is a witness.
    lower=(np.linalg.norm(H.T@u)+np.linalg.norm(J.T@u))**2
    return obj(w), lower


def message(A,C,children,leaf=None):
    """Children messages (P,h,M,ld), or leaf joint data, integrate node increment C."""
    if leaf is not None:
        P=np.linalg.inv(A); h=P@leaf; M=leaf.T@h; ld=np.linalg.slogdet(A)[1]
    else:
        P,h,M,ld=(sum(c[i] for c in children) for i in range(4))
    U=sqrt_psd(C); K=np.eye(len(A))+U@P@U; J=U@np.linalg.solve(K,U)
    return P-P@J@P,h-P@J@h,M-h.T@J@h,ld+np.linalg.slogdet(K)[1]


def dense(A,C1,C2,groups):
    ids=np.repeat(np.arange(len(groups)),[len(g) for g in groups]); n=len(ids)
    return np.kron(np.eye(n),A)+np.kron(ids[:,None]==ids,C1)+np.kron(np.ones((n,n)),C2)


def root_message(A,C1,C2,groups):
    zero=np.zeros_like(A)
    return message(A,C2,[message(A,C1,[message(A,zero,[],leaf=z) for z in group]) for group in groups])


def main():
    rng=np.random.default_rng(291121); maxerr=np.zeros(4); ratios=[]
    for _ in range(300):
        t=int(rng.integers(2,9)); n=int(rng.integers(1,20)); x=rng.normal(size=(t,t)); A=np.eye(t)+x@x.T/t; x=rng.normal(size=(t,t)); C=x@x.T/t
        L=C@np.linalg.inv(A+n*C); K=A+C-n*L@C; H=sqrt_psd(np.linalg.inv(K)); J=n*H@L
        upper,lower=exact_two_ball(H,J)
        maxerr[0]=max(maxerr[0],abs(upper-lower)/upper)
        assert lower<=upper+1e-10 and (upper-lower)/upper<1e-6
        ratios.append(upper/(4*np.linalg.norm(np.linalg.inv(A),2)))
    for _ in range(120):
        t=4; d=3; x=rng.normal(size=(t,t)); A=np.eye(t)+x@x.T/t; x=rng.normal(size=(t,2)); C1=x@x.T; x=rng.normal(size=(t,2)); C2=x@x.T
        sizes=rng.integers(1,5,size=3); groups=[rng.normal(size=(n,t,d)) for n in sizes]; z=np.concatenate(groups).reshape(-1,d); V=dense(A,C1,C2,groups); m=z.T@np.linalg.solve(V,z); ld=np.linalg.slogdet(V)[1]
        _,_,mm,ll=root_message(A,C1,C2,groups)
        maxerr[1]=max(maxerr[1],np.linalg.norm(mm-m)/np.linalg.norm(m)); maxerr[2]=max(maxerr[2],abs(ll-ld)/abs(ld))
        target=int(rng.integers(0,4)); new=rng.normal(size=(t,d)); ids=np.repeat(np.arange(3),sizes)
        cross=np.concatenate([C2+(C1 if j==target else 0) for j in ids],axis=1); L=np.linalg.solve(V,cross.T).T; K=A+C1+C2-L@cross.T
        inc=(new-L@z).T@np.linalg.solve(K,new-L@z)
        groups2=[g.copy() for g in groups]
        if target==3: groups2.append(new[None])
        else: groups2[target]=np.concatenate([groups2[target],new[None]])
        mm2=root_message(A,C1,C2,groups2)[2]
        maxerr[3]=max(maxerr[3],np.linalg.norm(mm2-mm-inc)/max(1,np.linalg.norm(inc)))
    assert max(maxerr[1:])<1e-10
    # Degenerate top eigenspace: any single top eigenvector need not attain equality.
    P=np.diag([4.,1.]); Q=np.diag([1.,4.]); u=np.array([1.,1.])/np.sqrt(2)
    assert np.isclose((np.sqrt(u@P@u)+np.sqrt(u@Q@u))**2,10)
    # Commuting two-level hierarchy violates single-institution 4 bound.
    # Existing near people carry first coordinate; far people carry second.
    n,m=20,2000; c=100.; p=np.array([n*c/(1+n*c),m*c/(1+(n+m)*c)])
    k=np.array([1+c/(1+n*c),1+c/(1+(n+m)*c)])
    new=-p/np.linalg.norm(p); change=np.sum((new-p)**2/k)
    assert change>4 and change< (1+np.sqrt(2))**2
    print('max errors (two-ball witness gap, tree Gram, tree logdet, increment):',maxerr)
    print('exact / universal 4 bound ratios (min, median, max):',np.quantile(ratios,[0,.5,1]))
    print('nested counterexample sensitivity witness:',change,'rank-2 bound:',(1+np.sqrt(2))**2)


if __name__=='__main__': main()
