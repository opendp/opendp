import numpy as np
import json
from pathlib import Path
L=12; U=48.; REF=1.; BETA=.7
LAM=np.geomspace(.25,4,25)

def coef(l,g):
    a=np.tanh(l*g/2)
    return a,1/a,np.log(-np.expm1(-2*l*g))

def outer(z): return z[..., :,None]*z[...,None,:]

def draw(rng,N,lo,hi,true):
    n=rng.integers(3,L+1,N); mask=np.arange(L)[None,:]<n[:,None]
    g=np.exp(rng.uniform(np.log(lo),np.log(hi),(N,L-1)))
    def proc(rate):
        z=rng.normal(size=(N,L)); r=np.exp(-rate*g)
        for j in range(1,L): z[:,j]=r[:,j-1]*z[:,j-1]+np.sqrt(1-r[:,j-1]**2)*z[:,j]
        return z
    x=proc(.7); z=np.stack([x,BETA*x+proc(true)],-1)*mask[:,:,None]
    E=(outer(z[:,0])+outer(z[np.arange(N),n-1]))/2
    P=outer((z[:,1:]+z[:,:-1])/2)*mask[:,1:,None,None]
    M=outer((z[:,1:]-z[:,:-1])/2)*mask[:,1:,None,None]
    return E,P,M,g,n,mask[:,1:]

def exact(E,P,M,g,l):
    a,b,_=coef(l,g)
    return E+np.einsum('ij,ijab->iab',a,P)+np.einsum('ij,ijab->iab',b,M)

def sym(rng,shape):
    a=rng.normal(size=shape); return (a+a.swapaxes(-1,-2))/2

def project(q,floor):
    e,v=np.linalg.eigh(q); return (v*np.maximum(e,floor)[...,None,:])@v.swapaxes(-1,-2)

def slope(q): return np.clip(q[...,0,1]/q[...,0,0],-3,3)

def fit(q,ld,count,noisy=False):
    q=project(q,1. if noisy else 1e-8); b=slope(q); s=q[...,1,1]-2*b*q[...,0,1]+b*b*q[...,0,0]
    count=max(1,count); v=np.clip(s/count,.25,4.); i=np.argmin(count*np.log(v)+ld+s/v)
    return np.array([b[i],LAM[i],v[i]])

def trial(rng,N,lo,hi,true,rho):
    E,P,M,g,n,valid=draw(rng,N,lo,hi,true)
    a0,b0,_=coef(REF,g); G=E+P.sum(1)+M.sum(1); qr=exact(E,P,M,g,REF)
    def allq(E,P,M): return np.array([exact(E,P,M,g,l).sum(0) for l in LAM])
    ld=np.array([(coef(l,g)[2]*valid).sum() for l in LAM]); raw=fit(allq(E,P,M),ld,n.sum())
    scale=np.minimum(1,U/np.maximum(np.trace(G,axis1=1,axis2=2),np.trace(qr,axis1=1,axis2=2)))
    E*=scale[:,None,None]; P*=scale[:,None,None,None]; M*=scale[:,None,None,None]; G*=scale[:,None,None]
    assert np.trace(exact(E,P,M,g,REF),axis1=1,axis2=2).max()<=U+1e-8
    q=allq(E,P,M); clipped=fit(q,ld,n.sum())
    knots=np.linspace(np.log(lo),np.log(hi),int(np.ceil(np.log(hi/lo)/.33))+1); gg=np.exp(knots)
    pos=np.clip((np.log(g)-knots[0])/(knots[1]-knots[0]),0,len(knots)-1); k=np.minimum(pos.astype(int),len(knots)-2); w=pos-k
    def pool(p,m):
        A=np.zeros((len(knots),2,2)); B=A.copy(); H=np.zeros(len(knots))
        for ix,wt in [(k,1-w),(k+1,w)]:
            np.add.at(A,ix.ravel(),(p*wt[:,:,None,None]).reshape(-1,2,2)); np.add.at(B,ix.ravel(),(m*wt[:,:,None,None]).reshape(-1,2,2)); np.add.at(H,ix.ravel(),(wt*valid).ravel())
        return A,B,H
    A,B,H=pool(P,M); Ar,Br,_=pool(P*a0[:,:,None,None],M*b0[:,:,None,None]); e=E.sum(0)
    a,b,dl=coef(LAM[:,None],gg[None,:]); ak,bk,_=coef(REF,gg); ca=a/ak; cb=b/bk
    def dec(e,A,B,a,b): return e+np.einsum('ij,jab->iab',a,A)+np.einsum('ij,jab->iab',b,B)
    hat=fit(dec(e,A,B,a,b),dl@H,n.sum()); ref=fit(dec(e,Ar,Br,ca,cb),dl@H,n.sum())
    # Same count release for all likelihoods: normalized sensitivity sqrt(2).
    cs=1/np.sqrt(.2*rho); Hn=H+(L-1)*cs*rng.normal(size=len(H)); Nn=N+cs*rng.normal(); count=Nn+Hn.sum(); ldn=dl@Hn
    s=U/np.sqrt(2*.8*rho); en=sym(rng,e.shape); an=sym(rng,A.shape); bn=sym(rng,B.shape)
    dp=fit(dec(e+s*en,A+s*an,B+s*bn,a,b),ldn,count,True)
    rdp=fit(dec(e+s*en,Ar+s*an,Br+s*bn,ca,cb),ldn,count,True)
    # 9 exact anchors; interpolate in log lambda on common 25-point grid.
    ix=np.arange(0,25,3); c=np.maximum(LAM[ix],1/LAM[ix]); qa=q[ix]+sym(rng,q[ix].shape)*(s*np.sqrt(len(ix))*c)[:,None,None]
    qi=np.stack([np.interp(np.log(LAM),np.log(LAM[ix]),qa[:,i,j]) for i in range(2) for j in range(2)],-1).reshape(-1,2,2)
    adp=fit(qi,ldn,count,True)
    qt=exact(E,P,M,g,true).sum(0); c=min(max(true,1/true),1/coef(true,lo)[0]); oracle=slope(project(qt+sym(rng,(2,2))*U*c/np.sqrt(2*rho),1.))
    ols=slope(project(G.sum(0)+sym(rng,(2,2))*U/np.sqrt(2*rho),1.))
    return dict(raw=raw,clipped=clipped,hat=hat,ref=ref,gap_dp=dp,ref_dp=rdp,anchor_dp=adp,oracle=np.array([oracle,np.nan,np.nan]),pooled=np.array([ols,np.nan,np.nan])),np.mean(scale<1),len(knots)

def main():
    rng=np.random.default_rng(86219); rows=[]
    for lo in [.05,.5]:
      for true in [.5,2.]:
       for N in [128,512,2048]:
        for rho in [.25,2.]:
         vals={}; clips=[]
         for _ in range(24):
            out,cl,k=trial(rng,N,lo,5.,true,rho); clips.append(cl)
            for key,v in out.items(): vals.setdefault(key,[]).append(v)
         row=dict(lo=lo,lam=true,N=N,rho=rho,knots=k,clip=float(np.mean(clips)),methods={}); ref=np.array(vals['clipped'])
         for key,vs in vals.items():
            a=np.array(vs); m=dict(beta=float(np.sqrt(np.mean((a[:,0]-BETA)**2))),fidelity=float(np.sqrt(np.mean((a[:,0]-ref[:,0])**2))))
            if np.isfinite(a[:,1]).all(): m.update(lam=float(np.sqrt(np.mean(np.log(a[:,1]/true)**2))),boundary=float(np.mean((a[:,1]==LAM[0])|(a[:,1]==LAM[-1]))),sigma2=float(np.sqrt(np.mean((a[:,2]-1)**2))))
            row['methods'][key]=m
         rows.append(row); print(lo,true,N,rho,flush=True)
    Path(__file__).with_name('fit_results.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__': main()
