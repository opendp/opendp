"""Ideal-arithmetic checks of matrix tree averaging and local covariance scores."""
import numpy as np


def sym(a):
    return (a+a.T)/2


def sqrt(a):
    e,v=np.linalg.eigh(sym(a))
    return (v*np.sqrt(np.maximum(e,0)))@v.T


def norm(a):
    return np.linalg.norm(a,2)


def mat(rng,t,kappa):
    q=np.linalg.qr(rng.normal(size=(t,t)))[0]
    e=np.exp(rng.uniform(0,np.log(kappa),size=t))
    return (q*e)@q.T


def conditional(A,C,n):
    M=A+n*C
    L=C@np.linalg.inv(M)
    K=sym(A+C-n*L@C)
    return L,K


def delta_score(A,C,E,F,x,y,n):
    L,K=conditional(A,C,n)
    Mi=np.linalg.inv(A+n*C)
    Lp=F@Mi-L@(E+n*F)@Mi
    Kp=sym(E+F-n*(Lp@C+L@F))
    e=x-n*L@y
    v=np.linalg.solve(K,e)
    return np.trace(np.linalg.solve(K,Kp))-v@Kp@v-2*n*v@Lp@y


def value(A,C,x,y,n):
    L,K=conditional(A,C,n)
    e=x-n*L@y
    return np.linalg.slogdet(K)[1]+e@np.linalg.solve(K,e)


def main():
    rng=np.random.default_rng(291122)
    max_avg=0.; max_tree=0.; max_score=0.; max_err=0.; max_relative=0.
    for _ in range(500):
        t,d=4,3; kappa=float(rng.uniform(1,12)); k=(kappa+1)/(2*np.sqrt(kappa))
        ps=np.array([mat(rng,t,kappa)*np.exp(rng.uniform(-4,4)) for _ in range(5)])
        z=rng.normal(size=(5,t,d)); z/=np.linalg.norm(z,axis=(1,2))[:,None,None]
        b=np.linalg.solve(ps.sum(axis=0),np.einsum('itu,iud->td',ps,z))
        max_avg=max(max_avg,np.linalg.norm(b)/k)
        assert np.linalg.norm(b)<=k+1e-10
    for _ in range(200):
        t,d=3,2; kappa=float(rng.uniform(1,5)); k=(kappa+1)/(2*np.sqrt(kappa))
        # Shared root plus 3 subgroups. Noncommuting SPD edges with public condition cap.
        C0=mat(rng,t,kappa)*np.exp(rng.uniform(-3,3)); cs=[mat(rng,t,kappa)*np.exp(rng.uniform(-3,3)) for _ in range(3)]
        sizes=rng.integers(1,9,size=3); ids=np.repeat(np.arange(3),sizes); n=len(ids)
        V=np.kron(np.eye(n),np.eye(t))+np.kron(np.ones((n,n)),C0)
        for j,c in enumerate(cs): V+=np.kron((ids[:,None]==j)&(ids[None,:]==j),c)
        target=int(rng.integers(3)); B=np.concatenate([C0+(cs[target] if i==target else 0) for i in ids],axis=1)
        z=rng.normal(size=(n,t,d)); z/=np.linalg.norm(z,axis=(1,2))[:,None,None]
        dense=B@np.linalg.solve(V,z.reshape(n*t,d))
        # Reroot at target subgroup. Other subgroup information integrates across its edge, root prior anchors at zero.
        P=np.linalg.inv(C0); h=np.zeros((t,d))
        for j,c in enumerate(cs):
            if j==target: continue
            M=np.linalg.inv(np.eye(t)/sizes[j]+c)
            P+=M; h+=M@z[ids==j].mean(axis=0)
        center=np.linalg.solve(P,h); msg=np.linalg.inv(np.linalg.inv(P)+cs[target])
        post=np.linalg.solve(msg+sizes[target]*np.eye(t),msg@center+z[ids==target].sum(axis=0))
        assert np.linalg.norm(post-dense)<1e-9
        max_tree=max(max_tree,np.linalg.norm(dense)/k**3)
        assert np.linalg.norm(dense)<=k**3+1e-10
    for _ in range(1000):
        t=4; n=int(rng.integers(0,2000)); A=mat(rng,t,5); C=mat(rng,t,8)*np.exp(rng.uniform(-5,3)); ah=sqrt(A); ch=sqrt(C)
        E=mat(rng,t,3)-2*np.eye(t); E/=max(1,norm(E)); F=mat(rng,t,4)-2*np.eye(t); F/=max(1,norm(F)); E=ah@E@ah; F=ch@F@ch
        x,y=rng.normal(size=(2,t)); x/=np.linalg.norm(x); y/=np.linalg.norm(y)
        a=np.linalg.inv(ah); L,K=conditional(A,C,n); Mi=np.linalg.inv(A+n*C); Lp=F@Mi-L@(E+n*F)@Mi; Kp=sym(E+F-n*(Lp@C+L@F))
        # Relative perturbation of conditional covariance; and prediction derivative whitened by baseline A.
        ki=np.linalg.inv(sqrt(K)); max_relative=max(max_relative,norm(ki@Kp@ki)); assert norm(ki@Kp@ki)<=1+1e-8
        assert norm(n*a@Lp@ah)<=1.25+1e-8
        s=delta_score(A,C,E,F,x,y,n); bound=t+9*norm(np.linalg.inv(A)); max_score=max(max_score,abs(s)/bound); assert abs(s)<=bound+1e-8
        eps=1e-5; fd=(value(A+eps*E,C+eps*F,x,y,n)-value(A-eps*E,C-eps*F,x,y,n))/(2*eps)
        max_err=max(max_err,abs(fd-s)/max(1,abs(s)))
        assert abs(fd-s)/max(1,abs(s))<1e-5
    for n in [1,10,100,1000]:
        s=delta_score(np.eye(1),np.zeros((1,1)),np.zeros((1,1)),np.eye(1),np.ones(1),np.ones(1),n)
        assert s==-2*n
    print('500 matrix averages; max ratio to bound',max_avg)
    print('200 noncommuting two-level trees; max ratio to bound',max_tree)
    print('1000 relative covariance score checks; max ratio to bound',max_score)
    print('maximum relative conditional covariance derivative',max_relative)
    print('maximum normalized finite-difference discrepancy',max_err)
    print('raw variance boundary score changes exactly -2*n')


if __name__=='__main__':
    main()
