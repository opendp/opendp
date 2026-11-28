"""Ideal Gaussian dynamic panel experiments; no certified implementation."""
import itertools
import json
import numpy as np


def contributions(y, L):
    T=y.shape[-1]
    B=np.stack([np.sum(y[..., :T-l]*(y[..., l:]-y[..., l-1:T-1]),axis=-1) for l in range(1,L+1)],axis=-1)
    A=np.stack([np.sum(y[..., :T-l]*(y[..., l-1:T-1]-y[..., l-2:T-2]),axis=-1) for l in range(2,L+1)],axis=-1)
    E=np.stack([y[...,T-l]*(y[...,T-1]-y[...,T-2]) for l in range(2,L+1)],axis=-1)
    return A,B,E


def diag_sd(bounds, weights, rho):
    return np.sqrt(bounds/np.sqrt(weights)*np.sum(bounds*np.sqrt(weights))/(2*rho))


def verify():
    rng=np.random.default_rng(681)
    count=0
    for T in range(3,11):
        y=np.array(list(itertools.product([-1.,1.],repeat=T)))
        y=np.vstack([y,rng.uniform(-1,1,(200,T))])
        for L in range(2,T):
            A,B,E=contributions(y,L); n=np.arange(T-2,T-L-1,-1)
            assert np.allclose(A,B[:,:-1]-E)
            direct=np.sum(A*A+B[:,1:]**2,axis=1)
            enhanced=np.sum(((B[:,1:]-A)**2+3*(B[:,1:]+A)**2)/2,axis=1)
            bound=8*np.sum(n*n)
            assert direct.max()<=bound+1e-8 and enhanced.max()<=bound+1e-8
            assert np.isclose(direct.max(),bound) and np.isclose(enhanced.max(),bound)
            count+=len(y)
    print('trajectory/lag configurations checked',count)


def mechanisms(A,B,E,T,L,rho,rng,beta_ref=.7):
    k=L-1; n=np.arange(T-2,T-L-1,-1,dtype=float)
    bounds=2*n; b=2*rho
    sd=np.sqrt(2*np.sum(bounds*bounds)/b)
    z=rng.normal(size=(2,k)); u,v=z
    yield 'direct_iso',A+sd*u,B[1:]+sd*v
    # Exact diagonal optimum for sum of score variances at public beta_ref.
    ss=diag_sd(np.tile(bounds,2),np.r_[np.full(k,beta_ref**2),np.ones(k)],rho)
    yield 'direct_diag',A+ss[:k]*u,B[1:]+ss[k:]*v
    # Orthogonal sum/difference; contract sum noise by sqrt(3).
    common=(u+v)/2/np.sqrt(3); diff=(v-u)/2
    yield 'direct_amp',A+sd*(common-diff),B[1:]+sd*(common+diff)
    bb=2*np.arange(T-1,T-L-1,-1,dtype=float); eb=np.full(k,2.)
    q=rng.normal(size=L+k)
    sd0=np.linalg.norm(np.r_[bb,eb])/np.sqrt(b)
    bn=B+sd0*q[:L]; en=E+sd0*q[L:]
    yield 'compact_iso',bn[:-1]-en,bn[1:]
    wb=np.r_[0.,np.ones(k)]+np.r_[np.full(k,beta_ref**2),0.]
    sc=diag_sd(np.r_[bb,eb],np.r_[wb,np.full(k,beta_ref**2)],rho)
    bn=B+sc[:L]*q[:L]; en=E+sc[L:]*q[L:]
    yield 'compact_diag',bn[:-1]-en,bn[1:]
    # Minimal strategy: A_2, B_2..B_L, E_3..E_L.
    mb=np.r_[bounds[0],bounds,eb[1:]]
    mw=np.r_[beta_ref**2,np.ones(k)+np.r_[np.full(k-1,beta_ref**2),0.],np.full(k-1,beta_ref**2)]
    sn=diag_sd(mb,mw,rho)*rng.normal(size=len(mb))
    bn=B[1:]+sn[1:k+1]
    an=np.r_[A[0]+sn[0],bn[:-1]-E[1:]-sn[k+1:]]
    yield 'minimal_diag',an,bn


def fit(A,B):
    # Public coefficient interval; scalar identity-weight GMM.
    return np.clip(np.dot(A,B)/max(np.dot(A,A),1e-30),0,1)


def run():
    verify(); rng=np.random.default_rng(76912); rows=[]; reps=100
    for T in [8,16,32]:
        for L in [2,min(6,T-1),T-1]:
            for N in [100,500,2000]:
                for rho in [.25,2.]:
                    for beta in [.3,.85]:
                        errs={}; risks={}; strength=[]; ref_err=[]
                        for _ in range(reps):
                            # Random intercept component and bounded AR(1) innovations.
                            # Uniform absolute outcome bound <= .3+.1/(1-.85)<1.
                            mu=rng.uniform(-.3,.3,N); e=rng.choice([-1.,1.],size=(N,T))*.1
                            y=np.empty((N,T)); y[:,0]=mu
                            for t in range(1,T): y[:,t]=mu+beta*(y[:,t-1]-mu)+e[:,t]
                            assert np.max(np.abs(y))<=1
                            a,b,e=contributions(y,L); A=a.sum(0); B=b.sum(0); E=e.sum(0)
                            ref=fit(A,B[1:]); ref_err.append((ref-beta)**2); strength.append(np.linalg.norm(A)/N)
                            for name,aa,bb in mechanisms(A,B,E,T,L,rho,rng):
                                est=fit(aa,bb); errs.setdefault(name,[]).append((est-ref)**2)
                                risks.setdefault(name,[]).append((est-beta)**2)
                        rows.append(dict(T=T,L=L,N=N,rho=rho,beta=beta,reference_mse=float(np.mean(ref_err)),strength=float(np.mean(strength)),perturbation={k:float(np.mean(v)) for k,v in errs.items()},population={k:float(np.mean(v)) for k,v in risks.items()}))
    print('configurations',len(rows),'datasets',len(rows)*reps,'private fits',len(rows)*reps*6)
    for name in rows[0]['perturbation']:
        ratios=np.array([r['perturbation'][name]/max(r['perturbation']['direct_iso'],1e-30) for r in rows]); print(name,'median',np.median(ratios),'wins',sum(ratios<1),'p90',np.quantile(ratios,.9))
    for Lmode in ['single','all']:
        rr=[r for r in rows if (r['L']==2 if Lmode=='single' else r['L']==r['T']-1)]
        print(Lmode,[(name,round(float(np.median([r['perturbation'][name]/max(r['perturbation']['direct_iso'],1e-30) for r in rr])),4)) for name in rows[0]['perturbation']])
    with open('dynamic_results.json','w') as f:json.dump(dict(reps=reps,rows=rows),f,indent=2)

if __name__=='__main__':run()
