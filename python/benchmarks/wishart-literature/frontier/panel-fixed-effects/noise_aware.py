"""Ideal Gaussian dynamic-panel reconstruction and score inversion."""
import json
import numpy as np

GRID=np.linspace(0.,1.,101)


def contributions(y):
    T=y.shape[-1]; d=np.diff(y,axis=-1)
    A=np.array([np.sum(y[:,:T-l]*d[:,l-2:T-2]) for l in range(2,T)])
    B=np.array([np.sum(y[:,:T-l]*d[:,l-1:T-1]) for l in range(2,T)])
    return A,B


def strategies(T,rho):
    n=np.arange(T-2,0,-1,dtype=float); k=len(n); b=2*n
    for name,l in [('first',1),('short',min(3,k)),('all',k)]:
        J=np.eye(k)[:l]; D=np.kron(np.eye(2),J)
        yield name,D,np.sum(b[:l]**2)/rho*np.eye(2*l)
    # Public projection: safe triangle bound, not asserted sharp.
    w=.7**np.arange(k); w/=w.sum(); D=np.kron(np.eye(2),w[None,:])
    yield 'projected',D,(w@b)**2/rho*np.eye(2)
    # Encode A_2, B_2..B_L, E_3..E_L; decode [A,B].
    D=np.zeros((2*k,2*k)); D[0,0]=1; D[k:,1:k+1]=np.eye(k)
    for j in range(1,k):
        D[j,j]=1; D[j,k+j]=-1
    bb=np.r_[b[0],b,np.full(k-1,2.)]
    w=np.r_[.7**2,np.ones(k)+np.r_[np.full(k-1,.7**2),0.],np.full(k-1,.7**2)]
    var=bb/np.sqrt(w)*np.sum(bb*np.sqrt(w))/(2*rho)
    yield 'shared',np.eye(2*k),(D*var)@D.T


def prepare(S):
    k=len(S)//2; U=S[:k,:k]; V=S[k:,k:]; C=S[:k,k:]
    scorecov=V[None]+GRID[:,None,None]**2*U[None]-GRID[:,None,None]*(C+C.T)[None]
    inv=np.linalg.inv(scorecov); W=inv[70]
    tr=np.einsum('ij,tji->t',W,scorecov)
    return U,inv,W,tr


def identity(A,B):
    return np.clip(np.sum(A*B,1)/np.maximum(np.sum(A*A,1),1e-30),0,1)


def fit_batch(A,B,prep):
    U,inv,W,tr=prep
    dot=lambda a,w,b: np.einsum('ni,ij,nj->n',a,w,b)
    fixed=np.clip(dot(A,W,B)/np.maximum(dot(A,W,A),1e-30),0,1)
    g=B[:,None,:]-GRID[None,:,None]*A[:,None,:]
    q=np.einsum('nti,ij,ntj->nt',g,W,g)
    corrected=GRID[np.argmin(q-tr[None,:],axis=1)]
    profile=GRID[np.argmin(np.einsum('nti,tij,ntj->nt',g,inv,g),axis=1)]
    # Public ridge in whitened moment objective; midpoint fallback.
    lam=np.trace(W@U)
    shrink=np.clip((dot(A,W,B)+.5*lam)/(np.maximum(dot(A,W,A),1e-30)+lam),0,1)
    return dict(identity=identity(A,B),fixed_gls=fixed,corrected=corrected,profile=profile,shrink=shrink)


def interval_first(A,B,S,N,T,sigma,alpha=.05):
    # N is a public upper bound on count for inference, not a released count.
    n=T-2; proxy=N*sigma**2*(2+4*(n-1)); z2=2*np.log(2/alpha)
    a=A*A-z2*S[0,0]; b=-2*A*B+2*z2*S[0,1]; c=B*B-z2*(proxy+S[1,1])
    e=np.linspace(0,1,201); m=(e[:-1]+e[1:])/2; h=1/400
    # Lower bound across each cell, encloses continuous acceptance set.
    low=a[:,None]*m*m+b[:,None]*m+c[:,None]-h*np.abs(2*a[:,None]*m+b[:,None])-h*h*np.abs(a[:,None])
    acc=low<=0
    return np.min(np.where(acc,e[:-1],np.inf),axis=1),np.max(np.where(acc,e[1:],-np.inf),axis=1)


def verify():
    rng=np.random.default_rng(312); checks=0
    for _ in range(100):
        k=int(rng.integers(1,8)); M=rng.normal(size=(2*k,2*k)); S=M@M.T+np.eye(2*k)
        x=rng.normal(size=2*k); beta=rng.random(); F=np.vstack([np.eye(k),beta*np.eye(k)])
        P=np.c_[-beta*np.eye(k),np.eye(k)]; Si=np.linalg.inv(S)
        u=np.linalg.solve(F.T@Si@F,F.T@Si@x); r=x-F@u
        assert np.allclose(r@Si@r,(P@x)@np.linalg.solve(P@S@P.T,P@x))
    for T in [4,8,16,32]:
        for _ in range(100):
            beta=rng.random(); eps=rng.uniform(-.1,.1,T); y=np.zeros(T); y[0]=rng.uniform(-.2,.2); a=rng.uniform(-.2,.2)
            for t in range(1,T): y[t]=a+beta*y[t-1]+eps[t]
            A,B=contributions(y[None,:])
            for l in range(2,T):
                coeff=np.zeros(T)
                for t in range(l,T): coeff[t]+=y[t-l]; coeff[t-1]-=y[t-l]
                assert np.isclose(B[l-2]-beta*A[l-2],coeff@eps)
                assert np.isclose(coeff[l-1],-y[0]) and np.isclose(coeff[-1],y[T-1-l]); checks+=1
    print('100 GLS profile and',checks,'lag martingale identities passed',flush=True)


def run():
    verify(); rng=np.random.default_rng(19553); reps=100; rows=[]
    for T in [8,16,32]:
        for N in [100,500,2000]:
            for rho in [.25,2.]:
                design=[(name,D,S,prepare(S)) for name,D,S in strategies(T,rho)]
                for beta in [.3,.85]:
                    raw=[]
                    for _ in range(reps):
                        mu=rng.uniform(-.3,.3,N); e=rng.choice([-1.,1.],size=(N,T))*.1
                        y=np.empty((N,T)); y[:,0]=mu
                        for t in range(1,T): y[:,t]=mu+beta*(y[:,t-1]-mu)+e[:,t]
                        assert np.max(np.abs(y))<=1
                        A,B=contributions(y);raw.append(np.r_[A,B])
                    raw=np.array(raw)
                    for name,D,S,prep in design:
                        target=raw@D.T; k=target.shape[1]//2
                        noisy=target+rng.normal(size=target.shape)@np.linalg.cholesky(S).T
                        ref=identity(target[:,:k],target[:,k:]); fits=fit_batch(noisy[:,:k],noisy[:,k:],prep)
                        row=dict(T=T,N=N,rho=rho,beta=beta,release=name,reference=float(np.mean((ref-beta)**2)),population={a:float(np.mean((v-beta)**2)) for a,v in fits.items()},perturbation={a:float(np.mean((v-ref)**2)) for a,v in fits.items()})
                        if name=='first':
                            for label,arr,cov in [('private',noisy,S),('nonprivate',target,np.zeros_like(S))]:
                                lo,hi=interval_first(arr[:,0],arr[:,1],cov,N,T,.1)
                                row[label+'_interval']=[float(np.mean((lo<=beta)&(beta<=hi))),float(np.mean(np.maximum(0,hi-lo))),float(np.mean(hi-lo>=1-1e-10))]
                        rows.append(row)
                print('done',T,N,rho,flush=True)
    with open('noise_aware_results.json','w') as f: json.dump(dict(reps=reps,rows=rows),f,indent=2)
    baseline={(r['T'],r['N'],r['rho'],r['beta']):r['population']['identity'] for r in rows if r['release']=='all'}
    for name in ['first','short','all','projected','shared']:
        for method in ['identity','fixed_gls','corrected','profile','shrink']:
            ss=[r for r in rows if r['release']==name]
            ratio=[r['population'][method]/baseline[r['T'],r['N'],r['rho'],r['beta']] for r in ss]
            print(name,method,'ratio',round(float(np.median(ratio)),4),'wins',sum(x<1 for x in ratio),'mse by beta',[round(float(np.median([r['population'][method] for r in ss if r['beta']==b])),5) for b in [.3,.85]])
    for b in [.3,.85]:
        for mode in ['private','nonprivate']:
            ss=[r[mode+'_interval'] for r in rows if r['release']=='first' and r['beta']==b]
            print('interval',b,mode,np.mean(ss,axis=0),'mincov',min(s[0] for s in ss))

if __name__=='__main__': run()
