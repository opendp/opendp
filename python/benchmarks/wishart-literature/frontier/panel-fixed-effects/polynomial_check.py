"""Check exact polynomial ranks modulo a prime, and first-moment geometry."""
import itertools as it
from math import comb
import numpy as np

P = 1009


def basis(n):
    E = np.eye(n, dtype=np.int64)
    return [*E, *(E[i]+E[j] for i in range(n) for j in range(i+1,n))]


def rank_mod(rows, n):
    pivots = {}
    for row in rows:
        row = np.asarray(row, dtype=np.int64) % P
        while np.any(row):
            j = int(np.flatnonzero(row)[0])
            if j not in pivots:
                pivots[j] = row * pow(int(row[j]), -1, P) % P
                break
            row = (row-row[j]*pivots[j]) % P
    return len(pivots)


def check_rank(p,k):
    variables=[(i,j) for i in range(k) for j in range(i,p)]
    # One symmetric coordinate per Gram entry touching the direction set.
    m=len(variables); pairs=list(it.combinations_with_replacement(range(m),2))
    I,J=np.array(pairs).T
    mult=np.where(I==J,1,2)
    quartics=[tuple(sorted((*variables[i],*variables[j]))) for i,j in pairs]
    keys=sorted(set(quartics)); idx=np.array([keys.index(x) for x in quartics])
    def rows(fixed,rank_one):
        for a0 in (np.eye(k,dtype=int) if fixed else basis(k)):
            a=np.r_[a0,np.zeros(p-k,dtype=int)]
            for b in basis(p):
                l=np.array([a[i]*b[j]+(a[j]*b[i] if i!=j else 0) for i,j in variables])
                q=mult*l[I]*l[J]
                if rank_one:
                    u=np.zeros(len(keys),dtype=np.int64); np.add.at(u,idx,q); q=u
                yield q
    q=p-k
    fixed=k*comb(p+1,2)-comb(k,2)
    joint=comb(m+1,2)-comb(k,2)*comb(q,2)
    rank_one=comb(k+3,4)+q*comb(k+2,3)+comb(q+1,2)*comb(k+1,2)
    actual=[rank_mod(rows(f,r),len(keys) if r else len(pairs)) for f,r in [(True,False),(False,False),(True,True),(False,True)]]
    assert actual==[fixed,joint,fixed,rank_one],(p,k,actual,[fixed,joint,fixed,rank_one])
    return actual


def geometry():
    rng=np.random.default_rng(8712); n=0
    for p in [2,4,8,16]:
        for k in range(1,p+1):
            for j in range(80):
                Z=rng.normal(size=(p,1 if j%2 else p)); G=Z@Z.T; G/=np.trace(G); G*=1 if j%3 else rng.random()
                X=G[:k,:k]; Y=G[k:,:k]
                value=1+np.sum(X*X)+2*np.sum(Y*Y)+(1-np.trace(X))**2
                assert value<=2+1e-10
                if j%2 and j%3: assert abs(value-2)<1e-10
                n+=1
    print('geometry',n)


def noise_ratios():
    # rho=1, p=k+1, a=e1, b=(-.3/sqrt(k),...,1).
    for k in [1,2,4,8,16,32]:
        p=k+1; a=np.eye(k)[0]; b=np.full(k,-.3/np.sqrt(k)); ab=a@b
        xnorm=(np.dot(b,b)+ab*ab)/2; ynorm=1.
        direct=xnorm+ynorm/2-ab*ab/(k+2)
        c=.5 if k==1 else 1/k; r2=.25 if k==1 else 1-1/k; w=1+max(0,1-2/k)
        m=p*k-k*(k-1)//2
        lifted=1.5*(r2*(xnorm+ynorm/w)+(c*ab)**2*(1-2/(3+2*m)))
        print('variance ratio',k,round(direct/lifted,6))


if __name__=='__main__':
    n=0
    for p in range(2,9):
        for k in range(1,p+1): check_rank(p,k); n+=1
    print('rank checks',n,'configurations,',4*n,'exact modular ranks')
    geometry();noise_ratios()
