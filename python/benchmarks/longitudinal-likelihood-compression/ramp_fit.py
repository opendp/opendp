"""Matched ideal Gaussian simulation using the parent's exact fit helpers."""
import itertools
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "structured-longitudinal-moments"))
from fit_study import (T,N,D,R,BETA,SIGMA,GRID,ks,K,C,W,L,E,shape,
                       moments,base_quad,reconstruct,sym_noise,fit)
from check_anchor import sensitivity

# Parent generate() uses only exact dyadic knots, hiding approximation bias.
def generate(rng,g,phi,l0,lg,off):
    sizes=rng.choice([4,8,16,32],size=g,p=[.35,.35,.2,.1])
    if off:
        sizes=np.clip(sizes+rng.integers(-2,3,size=g),1,N)
    n=sum(sizes)
    X=.5*rng.normal(size=(n,T,D-1))+.25*rng.normal(size=(n,1,D-1))
    V=phi**np.abs(np.arange(T)[:,None]-np.arange(T)); Lr=np.linalg.cholesky(V)
    y=X@BETA+SIGMA*(rng.normal(size=(n,T))@Lr.T+np.sqrt(l0)*rng.normal(size=(n,1))+np.sqrt(lg)*np.repeat(rng.normal(size=g),sizes)[:,None])
    Z=np.concatenate([X,y[...,None]],axis=-1)/R
    norms=np.linalg.norm(Z,axis=(1,2));Z/=np.maximum(1,norms)[:,None,None]
    return Z,sizes

la=np.array([np.linalg.slogdet(shape(*p)[0])[1] for p in GRID])
cor=L-la[:,None]*np.arange(1,N+1)

def ramp_setup(a,alpha):
    a=np.array(a); width=np.diff(a); n=np.arange(1,N+1)
    A=np.clip(n[None,:]-a[:-1,None],0,width[:,None])
    dec=np.diff(np.c_[np.zeros(len(GRID)),cor][:,a],axis=1)/width
    m=len(width); H=(1-alpha)*np.eye(m)+alpha*np.ones((m,m))
    noise=np.linalg.cholesky(np.linalg.inv(H))
    assert np.allclose(A.sum(axis=0),n)
    return A,dec,noise

names=['hist','hist_consistent','exact','exact_count','dyadic','dyadic_count','oracle_scalar','dyadic_noiseless','matrix_noiseless']
strategies=[ramp_setup(a,alpha) for a in (list(range(N+1)),[0,1,2,4,8,16,32]) for alpha in (0,.5)]

def run(reps=12,seed=8173):
    rng=np.random.default_rng(seed);nrng=np.random.default_rng(seed+1)
    F=np.eye(len(ks))-np.eye(len(ks),k=1); Fi=np.linalg.inv(F); rad=sensitivity(ks,F,N)
    records=[]
    for g,rho,phi,l0,lg,off in itertools.product((32,128,512),(.5,4.,32.),(.35,.7),(.25,1.),(.25,1.),(False,True)):
        sm=1/np.sqrt(2*.4*rho); sa=np.sqrt(rad/(2*.4*rho)); sc=1/np.sqrt(2*.2*rho)
        sd=np.sqrt(sm**2*np.sum(C*C,axis=1)+sa**2*np.sum(np.einsum('ckij,kl->clij',W,Fi)**2,axis=(1,2,3)))
        risk=np.zeros((len(names),4)); changed=np.zeros(len(names)); bias=np.zeros(4); scalarerr=np.zeros((len(names),2)); changes0=0
        true=np.r_[BETA,phi,SIGMA**2*np.array([1,l0,lg])]
        for _ in range(reps):
            Z,sizes=generate(rng,g,phi,l0,lg,off); n=sum(sizes); M,B,H,h=moments(Z,sizes)
            G0=reconstruct(M,B); Gexact=base_quad(M)+np.einsum('cnij,nijab->cab',E,H,optimize=True)
            oracle=fit(Gexact,np.zeros(len(GRID)),L@h,n)
            raw=sym_noise(nrng,(len(ks),3)); nb=np.zeros((len(ks),2,2,D,D));nb[:,0,0]=raw[:,0];nb[:,1,1]=raw[:,1];nb[:,0,1]=nb[:,1,0]=raw[:,2]/np.sqrt(2)
            G=reconstruct(M+sm*sym_noise(nrng,(len(K),)),B+sa*np.einsum('kl,lijab->kijab',Fi,nb))
            nh=nrng.normal(size=N); nn=nrng.normal(); hn=h+np.sqrt(3)*sc*nh; pn=n+np.sqrt(3)*sc*nn
            scalar=[(L@hn,pn),(la*pn+cor@hn,pn)]
            z=nrng.normal(size=N)
            for A,dec,noise in strategies:
                cn=A@h+sc*(noise@z[:len(A)]); p=cn.sum();scalar.append((la*p+dec@cn,p))
            scalar.append((L@h,n)); A,dec,_=strategies[2]; dc=dec@(A@h); scalar.append((la*n+dc,n));scalar.append((L@h,n))
            for j,(ld,p) in enumerate(scalar):
                est=fit(G if j!=8 else G0,sd if j!=8 else np.zeros(len(GRID)),ld,p)
                v=(est-true)**2; risk[j]+=[v[:2].sum(),v[2],v[3],v[4:].sum()];changed[j]+=est[2]!=oracle[2]
                scalarerr[j]+=[(p-n)**2,np.mean((ld-L@h)**2)]
            base=fit(G0,np.zeros(len(GRID)),L@h,n); approx=fit(G0,np.zeros(len(GRID)),la*n+dc,n)
            v=(base-approx)**2;bias+=[v[:2].sum(),v[2],v[3],v[4:].sum()];changes0+=not np.array_equal(base[2:],approx[2:])
        records.append(dict(g=g,rho=rho,off=off,risk=(risk/reps).tolist(),phi_change=(changed/reps).tolist(),scalarerr=(scalarerr/reps).tolist(),bias=(bias/reps).tolist(),bias_change=changes0/reps))
    return records

if __name__=='__main__':
    import json
    rec=run(int(sys.argv[1]) if len(sys.argv)>1 else 12)
    with open('ramp_fit_results.json','w') as f:json.dump(rec,f)
    for off in (False,True):
        sel=[r for r in rec if r['off']==off]
        risk=np.array([r['risk'] for r in sel]); s=np.array([r['scalarerr'] for r in sel])
        print('off',off,'names',names)
        print('pooled risk',risk.mean(axis=0))
        print('pooled relative to consistent',risk.mean(axis=0)/risk.mean(axis=0)[1])
        print('scalar mse',s.mean(axis=0))
        print('det-only bias changes',sum(r['bias_change'] for r in sel)*(int(sys.argv[1]) if len(sys.argv)>1 else 12))
