"""Research-only random-slope comparison; ideal Gaussian arithmetic, NumPy."""
import itertools
import json
import numpy as np


def symbasis(r):
    a=[]
    for i in range(r):
        for j in range(i,r):
            x=np.zeros((r,r)); x[i,j]=x[j,i]=1 if i==j else 1/np.sqrt(2)
            a.append(x)
    return np.array(a)


def span(a):
    a=np.array(a); t=a.shape[-1]
    _,s,v=np.linalg.svd(a.reshape(-1,t*t),full_matrices=False)
    return v[s>1e-10*s[0]].reshape(-1,t,t)


def kernels(b):
    t=len(b); i=np.eye(t); j=np.eye(t,k=1)+np.eye(t,k=-1); d=i.copy(); d[0,0]=d[-1,-1]=0
    l=[b,-j@b,d@b]
    w=span([sum(l[a]@c@l[k-a].T for a in range(3) if 0<=k-a<3) for c in symbasis(b.shape[1]) for k in range(5)])
    return span([i,j,d,*w]),w


def gram(z,k):
    return np.einsum('nta,ktu,nub->kab',z,k,z,optimize=True)


def noise(rng,shape,sd):
    d=shape[-1]; return sd*np.einsum('...k,kab->...ab',rng.normal(size=(*shape[:-2],d*(d+1)//2)),symbasis(d))


def psd(m,floor=0):
    e,v=np.linalg.eigh(m); return (v*np.maximum(e,floor)[...,None,:])@v.swapaxes(-1,-2)


def slope(m,sd):
    m=psd(m,max(1e-10,2*sd)); return np.linalg.solve(m[:-1,:-1],m[:-1,-1])


def ar(t,phi):
    return phi**np.abs(np.arange(t)[:,None]-np.arange(t))


def weights(k,ks):
    w=np.zeros(len(ks))
    if k>=ks[-1]: w[-1]=ks[-1]/k
    else:
        j=np.searchsorted(ks,k,side='right')-1; f=(k-ks[j])/(ks[j+1]-ks[j]); w[j]=1-f; w[j+1]=f
    return w


def rad(ks,F,N):
    best=np.linalg.norm(F@(1/(1+ks)))**2
    for n in range(1,N):
        a=F@(1/(n+ks+1)); b=F@(1/((n+ks)*(n+ks+1)))
        A=a@a; B=b@b; C=a@b; c=A*(1+2*n*n)+B*n**4; l=4*(A-n*n*C); q=2*(A-C)
        ts=[-n,n]+([np.clip(-l/(2*q),-n,n)] if q<0 else [])
        best=max(best,max(c+l*t+q*t*t for t in ts))
    return np.sqrt(best)


def setup(t=8,N=16):
    x=np.linspace(-1,1,t); b=np.linalg.qr(np.stack([x**0,x],axis=1))[0]; r=b.shape[1]
    I=np.eye(t); J=I-np.outer(b[:,0],b[:,0])-np.outer(b[:,1],b[:,1]); A=np.eye(t,k=1)+np.eye(t,k=-1)
    U,W=kernels(b); B=np.array([b@c@b.T for c in symbasis(r)])
    K=span([I,*B,J,J@A@J,J@(np.eye(t,k=2)+np.eye(t,k=-2))@J]); Q=span([J,J@A@J,J@(np.eye(t,k=2)+np.eye(t,k=-2))@J])
    phis=[0,.4,.75]; shapes=[np.array([[2.,.65],[.65,1.]]),np.array([[1.,-.45],[-.45,2.]])]
    gs=[np.zeros((r,r))]+[a*s for a in [.6,2.] for s in shapes]
    ks=np.r_[0,np.geomspace(.03/.97,N/(2*np.sqrt(.03)),int(np.ceil(np.log2(N/(2*np.sqrt(.03))/(.03/.97))))+1)]
    F=np.eye(len(ks))-np.eye(len(ks),k=1); Fi=np.linalg.inv(F)
    candidates=[]
    for phi,g0,g1 in itertools.product(phis,gs,gs):
        R=ar(t,phi); a=R+b@g0@b.T; ai=np.linalg.inv(a); h=b.T@ai@b; e,v=np.linalg.eigh(h); hs=(v*np.sqrt(e))@v.T; hi=(v/np.sqrt(e))@v.T
        lam,o=np.linalg.eigh(hs@g1@hs); rows=o.T@hi@b.T@ai
        c=np.einsum('ktu,tu->k',U,ai); ac=np.zeros((len(ks),len(W)))
        for l,row in zip(lam,rows):
            if l>1e-14: ac+=np.outer(weights(1/l,ks),np.einsum('ktu,t,u->k',W,row,row))
        ld=np.arange(1,N+1)*np.linalg.slogdet(a)[1]+np.log1p(np.arange(1,N+1)[:,None]*np.maximum(lam,0)).sum(axis=1)
        candidates.append((phi,g0,g1,c,ac,ld))
    return b,U,W,B,K,Q,phis,shapes,ks,F,Fi,candidates


def direct(z,sz,starts,phi,g0,g1,b,rng,rho):
    a=ar(len(b),phi)+b@g0@b.T; c=b@g1@b.T
    ai=np.linalg.inv(a); m=np.einsum('nta,tu,nub->ab',z,ai,z,optimize=True)
    ss=np.add.reduceat(z,starts,axis=0)
    for n in np.unique(sz):
        # Difference of individual precision and group mean precision.
        correction=(ai-np.linalg.inv(a+n*c))/n
        s=ss[sz==n]; m-=np.einsum('nta,tu,nub->ab',s,correction,s,optimize=True)
    # Conditional increment PSD: whitened conditional covariance >= I,
    # and conditional prediction from n prior rows is a contraction of their mean.
    # Conservative add/remove bound 4||A^-1||, independent of occupancy.
    bounds=[np.linalg.norm(np.linalg.inv(a+c),2)]
    for n in range(1,16):
        L=c@np.linalg.inv(a+n*c); K=a+c-n*L@c; Ki=np.linalg.inv(K)
        e,v=np.linalg.eigh(Ki); H=(v*np.sqrt(e))@v.T; J=n*H@L
        # Weighted Cauchy-Schwarz; public finite grid, each entry is a bound.
        bound=min(np.linalg.eigvalsh(Ki/(1-w)+J@J.T/w)[-1] for w in np.linspace(.025,.975,39))
        bounds.append(min(bound,(np.linalg.norm(H,2)+np.linalg.norm(J,2))**2))
    sd=min(max(bounds),4*np.linalg.norm(ai,2))/np.sqrt(2*rho)
    return slope(m+noise(rng,m.shape,sd),sd)


def trial(rng,setup_,groups,rho,phi,shape):
    b,U,W,B,K,Q,phis,shapes,ks,F,Fi,cands=setup_; t,r=b.shape; d=3; N=16
    sz=rng.choice([2,4,8,16],groups,p=[.2,.35,.3,.15]); starts=np.r_[0,np.cumsum(sz)[:-1]]; n=sz.sum()
    beta=np.array([.5,-.3]); sig=.5; g0=.6*shapes[shape]; g1=2*shapes[1-shape]
    x=rng.normal(size=(n,t,2))*.55+rng.normal(size=(n,1,2))*.45
    e=rng.normal(size=(n,t))@np.linalg.cholesky(ar(t,phi)).T
    e+=(rng.normal(size=(n,r))@np.linalg.cholesky(g0).T)@b.T
    e+=np.repeat((rng.normal(size=(groups,r))@np.linalg.cholesky(g1).T)@b.T,sz,axis=0)
    y=x@beta+sig*e; z=np.concatenate([x,y[...,None]],axis=2); norms=np.linalg.norm(z,axis=(1,2)); radius=2.5*np.sqrt(t); z/=np.maximum(radius,norms)[:,None,None]
    scale=radius**2; sums=np.add.reduceat(z,starts,axis=0); sizes=np.bincount(sz,minlength=N+1)[1:]; counts=np.array([n,groups])
    M=gram(z,K); cross=gram(sums/np.sqrt(sz)[:,None,None],B)-gram(z/np.sqrt(np.repeat(sz,sz))[:,None,None],B)
    # Recover I, basis and residual projected moments by orthonormal decoding.
    i_co=np.einsum('ktu,tu->k',K,np.eye(t)); b_co=np.einsum('jtu,ktu->jk',B,K); q_co=np.einsum('jtu,ktu->jk',Q,K)
    def compact(budget):
        sd=1/np.sqrt(2*.4*budget); md=M+noise(rng,M.shape,sd); xd=cross+noise(rng,cross.shape,3/np.sqrt(2*.4*budget)); ct=counts+rng.normal(size=2)*np.sqrt(2)/np.sqrt(2*.2*budget)
        bb=slope(np.einsum('k,kab->ab',i_co,md),sd*np.linalg.norm(i_co)); v=np.r_[-bb,1]; nc=max(1,ct[0]); cc=max(1,ct[0]-ct[1])
        qobs=np.einsum('jk,kab,a,b->j',q_co,md,v,v)*scale/nc
        opts=[]
        for p in phis:
            q=np.einsum('ktu,tu->k',Q,ar(t,p)); s=max(.01,q@qobs/(q@q)); opts.append((np.linalg.norm(qobs-s*q),p,s))
        _,p,s=min(opts)
        m=np.einsum('jk,kab,a,b->j',b_co,md,v,v)*scale/nc
        g1raw=np.einsum('j,jab->ab',np.einsum('kab,a,b->k',xd,v,v)*scale/cc,symbasis(r))
        g0raw=np.einsum('j,jab->ab',m,symbasis(r))-s*b.T@ar(t,p)@b-g1raw
        return bb,p,s,psd(g0raw),psd(g1raw),g0raw,g1raw
    cmp=compact(rho); pilot=compact(rho/2); p,s=pilot[1:3]
    def cap(g):
        ev,v=np.linalg.eigh(g/s); return (v*np.clip(ev,0,10))@v.T
    adapt=direct(z,sz,starts,p,cap(pilot[3]),cap(pilot[4]),b,rng,rho/2)
    oracle=direct(z,sz,starts,phi,g0,g1,b,rng,rho)
    sd=1/np.sqrt(2*rho)
    # Direct Gram sensitivity 1: Frobenius norm of Z^T Z <= 1.
    ols=slope(gram(z,np.eye(t)[None])[0]+noise(rng,(d,d),sd),sd)
    individual=gram(z,U); anchors=np.array([gram(sums/np.sqrt(sz+k)[:,None,None],W) for k in ks]); Fanchors=np.einsum('ij,jkab->ikab',F,anchors)
    si=1/np.sqrt(2*.4*rho); sa=rad(ks,F,N)/np.sqrt(2*.4*rho); sh=np.sqrt(3)/np.sqrt(2*.2*rho)
    ino=individual+noise(rng,individual.shape,si); ano=Fanchors+noise(rng,Fanchors.shape,sa); hn=sizes+rng.normal(size=N)*sh
    nn=max(1,n+rng.normal()*sh)
    def fit(private):
        best=None
        for p,h0,h1,c,ac,ld in cands:
            af=Fi.T@ac if private else ac
            m=np.einsum('k,kab->ab',c,ino if private else individual)-np.einsum('jk,jkab->ab',af,ano if private else anchors)
            sd=np.sqrt(si**2*(c@c)+sa**2*np.sum(af*af)) if private else 0
            m=psd(m,max(1e-10,2*sd)); bb=np.linalg.solve(m[:-1,:-1],m[:-1,-1]); v=np.r_[-bb,1]; count=nn if private else n
            s=max(.0001,v@m@v*scale/(t*count)); obj=t*count*(np.log(s)+1)+ld@(hn if private else sizes)
            if best is None or obj<best[0]: best=(obj,bb,p,s,s*h0,s*h1)
        return best[1:]
    ml=fit(True); ref=fit(False)
    def loss(est):
        bb,p,s,h0,h1=est[:5]; return [np.sum((bb-beta)**2),(p-phi)**2,(s-sig**2)**2,np.sum((h0-sig**2*g0)**2)+np.sum((h1-sig**2*g1)**2)]
    return dict(compact=loss(cmp),anchor=loss(ml),noiseless_anchor=loss(ref),pilot=[np.sum((adapt-beta)**2)],public_gls=[np.sum((oracle-beta)**2)],ols=[np.sum((ols-beta)**2)],raw_cov=[np.sum((cmp[5]-sig**2*g0)**2)+np.sum((cmp[6]-sig**2*g1)**2)],clip=[np.mean(norms>radius)])


def main(reps=12):
    rng=np.random.default_rng(291120); st=setup(); results=[]
    for groups,rho,phi,shape in itertools.product([32,128,512],[.5,4],[.4,.75],[0,1]):
        trials=[trial(rng,st,groups,rho,phi,shape) for _ in range(reps)]
        results.append(dict(groups=groups,rho=rho,phi=phi,shape=shape,**{k:np.mean([x[k] for x in trials],axis=0).tolist() for k in trials[0]}))
    print('dimensions U,W,B,K,Q,anchors:',*[len(st[i]) for i in [1,2,3,4,5,8]])
    for g in [32,128,512]:
        rr=[x for x in results if x['groups']==g]; print(g,'compact/anchor',np.median([np.array(x['compact'])/np.maximum(x['anchor'],1e-30) for x in rr],axis=0),'pilot/OLS',np.median([x['pilot'][0]/x['ols'][0] for x in rr]),'anchor/OLS',np.median([x['anchor'][0]/x['ols'][0] for x in rr]),'public GLS/OLS',np.median([x['public_gls'][0]/x['ols'][0] for x in rr]),'PSD/raw',np.median([x['compact'][3]/x['raw_cov'][0] for x in rr]))
    print('mean clip',np.mean([x['clip'][0] for x in results]))
    with open('results.json','w') as f: json.dump(results,f,indent=2)

if __name__=='__main__':
    import sys
    main(int(sys.argv[1]) if len(sys.argv)>1 else 12)
