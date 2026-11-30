"""Rotation-invariant quartic spectral reduction, ideal arithmetic."""
import numpy as np
from itertools import combinations


def basis(n, skew=False):
    out=[]
    for i in range(n):
        if not skew:
            A=np.zeros((n,n)); A[i,i]=1; out.append(A)
        for j in range(i+1,n):
            A=np.zeros((n,n)); A[i,j]=1/np.sqrt(2); A[j,i]=(-1 if skew else 1)/np.sqrt(2);out.append(A)
    return np.array(out).reshape(-1,n,n)


def traceless(d):
    out=[]
    for i in range(d):
        for j in range(i+1,d):
            A=np.zeros((d,d));A[i,j]=A[j,i]=1/np.sqrt(2);out.append(A)
    for i in range(1,d):
        A=np.zeros((d,d));A[np.arange(i),np.arange(i)]=1/np.sqrt(i*(i+1));A[i,i]=-i/np.sqrt(i*(i+1));out.append(A)
    return out


def reduced(s,d,diag,selfs,cross,weights,alpha=1.):
    """Encoded kernels: diag list of slot block lists; selfs=(a,skew,K);
    cross=(a,b,K), offdiag K tensor matrix unit / sqrt(2).
    weights[a][b] is a slot-entrywise pair majorant (symmetric transpose).
    Return matrices in orthonormal slot bases, with irrep multiplicities.
    """
    B=[basis(n) for n in s]; A=[basis(n,True) for n in s]
    def blockmat(bs,action):
        cols=[action(x) for x in bs]
        return bs.reshape(len(bs),-1)@np.array(cols).reshape(len(bs),-1).T
    def self_action(a,L,kind):
        W=weights[a][a];W=W[kind] if isinstance(W,dict) else W
        out=sum(K[a]@L@K[a] for K in diag)-W*L
        for i,sk,K in selfs:
            if i!=a:continue
            if kind=='trace':factor=(1-d[a])/2 if sk else (d[a]+1)/2-1/d[a]
            elif kind=='sym':factor=.5 if sk else .5-1/d[a]
            else:factor=-.5 if sk else -.5-1/d[a]
            out+=alpha*factor*K@L@K
            if (kind=='skew' and sk) or (kind=='sym' and not sk):out+=(1-alpha)*K*np.sum(K*L)
        return out
    # Trace sector includes transfers across field blocks.
    offsets=np.cumsum([0]+[len(b) for b in B]); n=offsets[-1]; R=np.zeros((n,n))
    for a,b in enumerate(B):R[offsets[a]:offsets[a+1],offsets[a]:offsets[a+1]]=blockmat(b,lambda L:self_action(a,L,'trace'))
    for a,b,K in cross:
        C=B[a].reshape(len(B[a]),-1)@np.array([K@X@K.T for X in B[b]]).reshape(len(B[b]),-1).T*np.sqrt(d[a]*d[b])/2
        i=slice(offsets[a],offsets[a+1]);j=slice(offsets[b],offsets[b+1]);R[i,j]+=alpha*C;R[j,i]+=alpha*C.T
    out=[('trace',1,R)]
    for a in range(len(s)):
        if d[a]>1:
            out.append((f'sym{a}',d[a]*(d[a]+1)//2-1,blockmat(B[a],lambda L:self_action(a,L,'sym'))))
            if len(A[a]):out.append((f'skew{a}',d[a]*(d[a]-1)//2,blockmat(A[a],lambda L:self_action(a,L,'skew'))))
    for a,b in combinations(range(len(s)),2):
        bs=np.eye(s[a]*s[b]).reshape(-1,s[a],s[b])
        def action(L):
            out=sum(K[a]@L@K[b] for K in diag)-weights[a][b]*L
            for i,j,K in cross:
                if (i,j)==(a,b):out+=alpha*K@L.T@K/2+(1-alpha)*K*np.sum(K*L)
            return out
        out.append((f'cross{a},{b}',d[a]*d[b],blockmat(bs,action)))
    return out


def dense(s,d,diag,selfs,cross,weights,alpha=1.):
    sizes=[a*b for a,b in zip(s,d)];ends=np.cumsum([0]+sizes);N=ends[-1];ss=[slice(a,b) for a,b in zip(ends,ends[1:])]
    Q=[]
    for ks in diag:
        q=np.zeros((N,N))
        for a,K in enumerate(ks):q[ss[a],ss[a]]=np.kron(K,np.eye(d[a]))
        Q.append(q)
    n_diag=len(Q)
    for a,sk,K in selfs:
        for F in (basis(d[a],True) if sk else traceless(d[a])):
            q=np.zeros((N,N));q[ss[a],ss[a]]=np.kron(K,F);Q.append(q)
    for a,b,K in cross:
        for F in np.eye(d[a]*d[b]).reshape(-1,d[a],d[b]):
            q=np.zeros((N,N));q[ss[a],ss[b]]=np.kron(K,F)/np.sqrt(2);q[ss[b],ss[a]]=q[ss[a],ss[b]].T;Q.append(q)
    W=np.zeros((N,N))
    for a in range(len(s)):
        for b in range(len(s)):W[ss[a],ss[b]]=np.repeat(np.repeat(weights[a][b],d[a],axis=0),d[b],axis=1)
    Q=np.array(Q);B=basis(N)
    C=np.einsum('qik,xkl,qlj->xij',Q[:n_diag],B,Q[:n_diag],optimize=True)-W*B
    D=Q[n_diag:];C+=alpha*np.einsum('qik,xkl,qlj->xij',D,B,D,optimize=True)
    C+=(1-alpha)*np.einsum('qij,qkl,xkl->xij',D,D,B,optimize=True)
    return B.reshape(len(B),-1)@C.reshape(len(B),-1).T


def test():
    rng=np.random.default_rng(291190);worst=0.;maxdim=0
    for trial in range(60):
        s=[int(rng.integers(1,4)),int(rng.integers(1,3)),1];d=[int(rng.integers(1,5)),int(rng.integers(1,4)),1]
        def sym(n,sk=False):
            X=rng.normal(size=(n,n));return (X+(-1 if sk else 1)*X.T)/2
        diag=[[sym(n) for n in s] for _ in range(2)]
        selfs=[(a,sk,sym(n,sk)) for a,n in enumerate(s) for sk in [False,True] for _ in range(2)]
        cross=[(a,b,rng.normal(size=(s[a],s[b]))) for a,b in combinations(range(3),2) for _ in range(2)]
        weights=[[None]*3 for _ in range(3)]
        for a in range(3):
            for b in range(a,3):
                X=rng.uniform(.1,2,(s[a],s[b]));X=(X+X.T)/2 if a==b else X;weights[a][b]=X;weights[b][a]=X.T
        alpha=[0.,.3,1.][trial%3]
        blocks=reduced(s,d,diag,selfs,cross,weights,alpha)
        e=np.sort(np.concatenate([np.tile(np.linalg.eigvalsh(R),mult) for _,mult,R in blocks]))
        ref=np.linalg.eigvalsh(dense(s,d,diag,selfs,cross,weights,alpha));assert len(e)==len(ref)
        err=np.max(abs(e-ref));worst=max(worst,err);maxdim=max(maxdim,len(ref));np.testing.assert_allclose(e,ref,atol=1e-10)
    print('full spectra',60,'max error',worst,'max full dimension',maxdim)
    for p in [1,2,8,32,128]:
        # Three T=8 trajectories; scalar response and literal.
        N=24*p+24+1; trace=2*24*25//2+1
        print('p',p,'full',N*(N+1)//2,'largest reduced',trace,'cross',24*24)

def pair_energy_test():
    rng=np.random.default_rng(291191);worst=0.
    for d in [1,2,3,8,32]:
        for _ in range(60):
            X,Y=rng.normal(size=(3,d)),rng.normal(size=(4,d))
            A=np.einsum('ia,jb->ijab',X,Y);tr=np.einsum('ijaa->ij',A)
            P=tr[:,:,None,None]*np.eye(d)/d
            B=(A+A.swapaxes(-1,-2))/2-P;C=(A-A.swapaxes(-1,-2))/2
            energy=np.array([np.sum(P*P),np.sum(B*B),np.sum(C*C)])
            e=np.sum(X*X)*np.sum(Y*Y);c=np.sum(tr*tr)
            expected=[c/d,(e+c)/2-c/d,(e-c)/2]
            worst=max(worst,np.max(abs(energy-expected))/e);np.testing.assert_allclose(energy,expected,atol=1e-10)
            if d>1:
                theta=rng.uniform(.2,.8);u=(1-theta)/(1-1/d)
                assert energy@np.array([d*theta,u,2-u])<=e*(1+1e-12)
            else:assert np.isclose(energy[0],e)
    print('pair energy checks',300,'max relative error',worst)


def source_reference(width,alpha=1.,split=False,m=16,theta=None,operators=False):
    """Same full modal source precision, T8, m=16, floor=16 people.

    Width only changes the feature irreps, never the slot kernels.
    Pair weights from scalar ALG-095, not reoptimized for width.
    """
    T=8; F=16; s=max(m+1,F); s0=max(m,F)
    P=np.ones((T,T))/T; Q=np.eye(T)-P
    w=np.diag([m*(1/s-1/s0)]*2+[1/s]); v=np.array([m,0,1.])
    root=np.outer(v,v)/((m+1)*s);root[0,0]-=m/s0
    K=[np.kron(w,Q)/T,np.kron(w-root,P)/T,np.kron(root,P)/T]
    K += [np.kron(w,(np.eye(T,k=j)+np.eye(T,k=-j))/2)/T for j in [1,2]]
    maps=[np.eye(3*T)*np.sqrt(T/2),np.eye(3*T)*np.sqrt(T),np.r_[np.ones(T),np.zeros(T),np.ones(T)][:,None]/np.sqrt(2)]
    S=[3*T,3*T,1];D=[width,1,1];diag=[];selfs=[];cross=[];traces=[]
    for L in K:
        A=[M.T@L@M for M in maps];traces.append(A)
        for a in range(3):
            ds=[np.zeros((n,n)) for n in S];ds[a]=A[a]/np.sqrt(D[a]);diag.append(ds)
            if D[a]>1:selfs.append((a,False,A[a]))
        for a,b in combinations(range(3),2):cross.append((a,b,maps[a].T@L@maps[b]))
    count=(m+1)/s-m/s0;design=((m-1)/s-(m-2)/s0)/np.sqrt(2)
    def const(c):return [np.zeros((S[0],S[0])),np.zeros((S[1],S[1])),np.array([[c]])]
    diag.extend([const(count),const(design)])
    diag.append([x-sum(a[j] for a in traces[:3]) for j,x in enumerate(const(2*count))])
    diffs=[[A[0],-A[1],A[2]] for A in traces[:3]];diag+=diffs;diag.append([sum(a[j] for a in diffs) for j in range(3)])
    p=np.array([95551,24824,287386,69803,28468,44458,28468,188661,10858,124883,10858,21708,10858,21708,31509] if m>=16 else [55671,14310,170037,71204,21102,61375,21102,208727,14310,177440,14310,16521,14310,14369,125210],float);p/=p.sum()
    groups=[np.r_[np.zeros(2*T,int),np.full(T,2)],np.r_[np.ones(2*T,int),np.full(T,3)],np.array([4])]
    def majorant(radius,theta=None):
        result=[]
        for g in groups:
            row=[]
            for h in groups:
                lo=np.minimum(g[:,None],h);hi=np.maximum(g[:,None],h);idx=hi*(hi+1)//2+lo
                row.append(radius**2*p[idx]/np.where(lo==hi,1.,2.))
            result.append(row)
        if theta is not None and width>1:
            base=result[0][0]; u=(1-theta)/(1-1/width)
            result[0][0]={"trace":width*theta*base,"sym":u*base,"skew":(2-u)*base}
        return result
    from scipy.linalg import eigvalsh
    # Solve generalized eigenproblem by diagonal scaling in slot bases.
    R=reduced(S,D,diag,selfs,cross,majorant(0.),alpha)
    if operators:
        # Fix symmetric weight u=.5, giving theta=1-u*(1-1/d).
        # Congruence scales the predictor trace slot subspace by 1/sqrt(d).
        M=reduced(S,D,[],[],[],majorant(1.,1-.5*(1-1/width)))
        r=[];d=[]
        for (name,_,A),(_,_,B) in zip(R,M):
            v=np.ones(len(A))
            if name=='trace':v[:S[0]*(S[0]+1)//2]/=np.sqrt(width)
            r.append(A*v[:,None]*v[None,:]);d.append(-B*v[:,None]*v[None,:])
        return r,d
    def evaluate(theta):
        M=reduced(S,D,[],[],[],majorant(1.,theta));vals=[]
        for (name,_,A),(_,_,B) in zip(R,M):
            b=-np.diag(B);assert np.all(b>0);np.testing.assert_allclose(B,-np.diag(b),atol=1e-14)
            C=A/np.sqrt(np.outer(b,b));e=eigvalsh(C,subset_by_index=[len(C)-1,len(C)-1])[0];vals.append((name,e))
        return np.sqrt(max(e for _,e in vals)),max(vals,key=lambda a:a[1])[0]
    if split and width>1:
        return min((evaluate(theta)+(theta,) for theta in np.linspace(.1,.9,9)),key=lambda x:x[0])
    return evaluate(theta)



def all_widths():
    from scipy.linalg import eigvalsh
    for m in [1,2,15,16,17,18]:
        r2,d2=source_reference(2,m=m,operators=True)
        r4,d4=source_reference(4,m=m,operators=True)
        r0=[2*b-a for a,b in zip(r2,r4)];d0=[2*b-a for a,b in zip(d2,d4)]
        r8,d8=source_reference(8,m=m,operators=True)
        for x,y,z in [(r0,r2,r8),(d0,d2,d8)]:
            for a,b,c in zip(x,y,z):np.testing.assert_allclose(.75*a+.25*b,c,atol=1e-12)
        vals=[]
        for R,D in [(r0,d0),(r2,d2)]:
            top=0.
            for A,B in zip(R,D):
                b=np.diag(B);assert np.all(b>0);np.testing.assert_allclose(B,np.diag(b),atol=1e-14)
                C=A/np.sqrt(np.outer(b,b));top=max(top,eigvalsh(C,subset_by_index=[len(C)-1,len(C)-1])[0])
            vals.append(np.sqrt(top))
        print('all widths m',m,'limit and width2',vals,flush=True)


if __name__=='__main__':
    test();pair_energy_test()
    for width in [1,2,4,8,32]:
        radius,sector=source_reference(width);hybrid,hs=source_reference(width,0.);print('source width',width,'rearranged',radius,sector,'hybrid',hybrid,hs,'split',source_reference(width,1.,True),flush=True)
    for width,theta in [(1,None),(2,.7),(4,.6),(8,.6),(32,.5),(128,.5)]:
        vals=[source_reference(width,m=m,theta=theta)[0] for m in [1,2,15,16,17,18]]
        lag2=4*((7/8)**2+(6/8)**2); R=np.sqrt(5.5+lag2); C=np.sqrt(66+3.5+.5+lag2)
        upper=max(*vals,R/16,(C+R)/20)
        print('uniform width',width,'theta',theta,'radii',vals,'upper',upper,flush=True)
    all_widths()
