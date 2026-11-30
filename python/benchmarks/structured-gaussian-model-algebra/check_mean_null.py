import numpy as np
from scipy.linalg import null_space
from itertools import combinations, permutations

rng=np.random.default_rng(291134)
T=8
b=np.arange(T)-3.5;b/=np.sqrt(5.25)
phi=.65
h=np.abs(np.arange(T)[:,None]-np.arange(T)[None,:])
R=phi**h; dR=np.where(h>0,h*phi**np.maximum(h-1,0),0.)
U=np.ones((T,T))

def sample(G=4,n=3,loading='tanh'):
    groups=np.repeat(np.arange(G),n)
    x=rng.normal(size=(G*n,1))+rng.normal(size=(G*n,T))
    X=[]; D=[]
    for a in x:
        m=a.mean();w=a-m
        X.append(np.stack([np.ones(T),b,w,w*b,np.full(T,m),m*b],axis=1))
        ell=np.tanh(a) if loading=='tanh' else np.full(T,.3)
        D.append(np.stack([np.ones(T),ell],axis=1))
    return groups,np.array(X),np.array(D)

def blocks(Di,Dj,same):
    S=[np.array([[1.,0],[0,0]]),np.array([[0.,1],[1,0]]),np.array([[0.,0],[0,1]])]
    mats=[np.block([[A,np.zeros_like(A)],[np.zeros_like(A),A]]) for A in [R,dR,U]]
    for s in S:
        C=Di@s@Dj.T if same else np.zeros((T,T))
        mats.append(np.block([[Di@s@Di.T,C],[C.T,Dj@s@Dj.T]]))
    return mats

def gram(groups,X,D,kind):
    H=np.zeros((6,6)); total=0
    for i in range(len(groups)):
        for j in range(i):
            same=groups[i]==groups[j]
            if kind=='within' and not same or kind=='across' and same:continue
            Z=null_space(np.vstack([X[i],X[j]]).T)
            if not Z.shape[1]:continue
            A=np.array([(Z.T@M@Z).ravel() for M in blocks(D[i],D[j],same)])
            H+=A@A.T; total+=1
    return np.linalg.eigvalsh(H/max(total,1))

for typ in ['tanh','constant']:
    counts={k:[] for k in ['within','across','both']}
    mins={k:[] for k in counts}
    for _ in range(50):
        groups,X,D=sample(loading=typ)
        for k in counts:
            ev=gram(groups,X,D,k)
            counts[k].append(np.sum(ev>ev[-1]*1e-10));mins[k].append(ev[0])
    print(typ, {k:(min(counts[k]),max(counts[k]),float(np.median(mins[k]))) for k in counts})
G,X,D=sample(); Z=null_space(np.vstack([X[0],X[4]]).T)
a=Z[:,0]; beta=rng.normal(size=6)
assert abs(a@np.vstack([X[0],X[4]])@beta)<1e-12
print('null residual',np.linalg.norm(Z.T@np.vstack([X[0],X[4]])))

def triple_gram(groups,X,D,kind):
    H=np.zeros((6,6));total=0
    S=[np.array([[1.,0],[0,0]]),np.array([[0.,1],[1,0]]),np.array([[0.,0],[0,1]])]
    for ids in combinations(range(len(groups)),3):
        ng=len(set(groups[list(ids)]))
        if (kind=='mixed' and ng!=2) or (kind=='across' and ng!=3) or (kind=='within' and ng!=1):continue
        Z=null_space(np.vstack(X[list(ids)]).T)
        mats=[np.kron(np.eye(3),A) for A in [R,dR,U]]
        for s in S:
            mats.append(np.block([[D[i]@s@D[j].T if groups[i]==groups[j] else np.zeros((T,T)) for j in ids] for i in ids]))
        A=np.array([(Z.T@M@Z).ravel() for M in mats]);H+=A@A.T;total+=1
    return np.linalg.eigvalsh(H/max(total,1))

for typ in ['tanh','constant']:
    counts={k:[] for k in ['mixed','across','within']};mins={k:[] for k in counts}
    for _ in range(20):
        groups,X,D=sample(G=3,n=3,loading=typ)
        for k in counts:
            ev=triple_gram(groups,X,D,k)
            counts[k].append(np.sum(ev>ev[-1]*1e-10));mins[k].append(ev[0])
    print('triple',typ,{k:(min(counts[k]),max(counts[k]),float(np.median(mins[k]))) for k in counts})

# Generic bounded mixed triple change envelope; random vector atom fixed per tuple.
max_change=0.
for rep in range(100):
    G=4; ns=rng.integers(0,5,G); old=np.repeat(np.arange(G),ns); n=len(old)
    new=np.r_[old,rng.integers(G)]
    K=rng.normal(size=(n+1,n+1,n+1,3)); K/=np.maximum(1.,np.linalg.norm(K,axis=-1,keepdims=True))
    K=(K+K.transpose(1,0,2,3))/2
    def f(gs):
        if not len(gs):return np.zeros(3)
        counts=np.bincount(gs,minlength=G); v=np.zeros(3)
        for i,j,k in permutations(range(len(gs)),3):
            if gs[i]==gs[j] and gs[i]!=gs[k]:v+=K[i,j,k]/counts[gs[i]]/len(gs)
        return v
    delta=np.linalg.norm(f(new)-f(old));max_change=max(max_change,delta)
    assert delta<=5+1e-12
print('mixed tuple checks',100,'max sampled change',max_change)
