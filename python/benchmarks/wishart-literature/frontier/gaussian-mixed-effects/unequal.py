"""Interpolated group sizes: idealized Gaussian research, group add/remove."""
import itertools,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from study import information,noise,perturb,moments
S=np.arange(2,33); K=np.array([2,4,8,16,32]); F=np.unique(np.rint(2*2**(np.arange(9)/2)).astype(int)); L=np.r_[0.,np.geomspace(.002,128,48)]

def weights(k,soft):
    if soft:
        w=np.array([np.interp(S,k,np.eye(len(k))[i]) for i in range(len(k))]); np.testing.assert_allclose(k@w,S)
    else: w=np.eye(len(k))[:,np.argmin(abs(np.log(k[:,None]/S)),axis=0)]
    np.testing.assert_allclose(w.sum(0),1); assert w.min()>=0 and (w*w).sum(0).max()<=1+1e-12
    return w

def data(r,N,d,tau,het):
    p=1/S if het else np.ones(len(S)); ns=r.multinomial(N,p/p.sum()); W=np.zeros((len(S),d+1,d+1)); B=np.zeros((len(S),d+2,d+2)); beta=r.normal(size=d); beta*=.55/np.linalg.norm(beta)
    for i,(m,n) in enumerate(zip(S,ns)):
        if not n: continue
        h=.25+.5*(m-2)/30 if het else .5
        x=.6*(np.sqrt(h)*r.normal(size=(n,m,d))+np.sqrt(1-h)*r.normal(size=(n,1,d)))/np.sqrt(d)
        x/=np.maximum(1,np.linalg.norm(x,axis=(1,2),keepdims=True)/np.sqrt(m)); y=x@beta+.15+tau*r.normal(size=(n,1))+.12*r.normal(size=(n,m)); y/=np.maximum(1,np.linalg.norm(y,axis=1,keepdims=True)/np.sqrt(m)); W[i],B[i]=moments(x,y)
    return W,B

def fit(W,B,k,scale):
    d=W.shape[-1]-1;p=d+1; B=B.copy(); c=B[:,-1,-1]; y=np.sort(c)[::-1]; c=np.maximum(c-max((np.cumsum(y)-max(1,c.sum()))/np.arange(1,len(c)+1)),0); B[:,-1,-1]=c; n=k@c
    V=np.zeros((p+1,p+1)); V[:-1,:-1]=np.einsum('k,kij->ij',k,W); w=k/(1+L[:,None]*k); M=V+np.einsum('rk,kij->rij',w,B); ix=[*range(d),d+1,d]; M=M[:,ix][:,:,ix]
    l,u=np.linalg.eigh(M); M=(u*np.maximum(l[:,None,:],0))@u.swapaxes(-1,-2); G=M[:,:p,:p]; C=M[:,:p,p]; Q=M[:,p,p]; l,u=np.linalg.eigh(G)
    floor=scale*np.sqrt(np.sum(k*k)+np.sum(w*w,axis=1))*(np.sqrt(2*p)+np.sqrt(2*np.log(20))); theta=np.einsum('rij,rj->ri',u,np.einsum('rji,rj->ri',u,C)/np.maximum(l,np.maximum(floor[:,None],1e-10)))
    rss=Q-2*np.sum(theta*C,1)+np.einsum('ri,rij,rj->r',theta,G,theta); sig=np.maximum(rss/n,1e-12); j=np.argmin(n*np.log(sig)+np.log1p(L[:,None]*k)@c); return theta[j],sig[j],L[j]*sig[j]

def err(est,true,G):
    b,s,t=est; a,u,v=true; db=b-a;return [db@G@db,(s-u)**2,(t-v)**2,(s+t-u-v)**2]

def validate():
    for a,b in zip(K,K[1:]):
        m=np.linspace(a,b,100); z=np.geomspace(1e-8,1e8,200)[:,None]; w=(m-a)/(b-a); f=m/(1+z*m); gap=f-(1-w)*a/(1+z*a)-w*b/(1+z*b); assert gap.min()>-1e-12 and (gap/f).max()<=((np.sqrt(b)-np.sqrt(a))/(np.sqrt(b)+np.sqrt(a)))**2+1e-12
        g=np.log1p(z*m)-(1-w)*np.log1p(z*a)-w*np.log1p(z*b); h=(b-a)/np.log(b/a); assert g.min()>-1e-12 and g.max()<=np.log(h/a)-(h-a)/(b-a)*np.log(b/a)+1e-12

def run(reps=6):
    validate();r=np.random.default_rng(90817); rows=[]; schemes={name:(k,weights(k,soft),k-2) for name,k,soft in [('exact',S,True),('hard',K,False),('soft',K,True),('fine',F,True)]}
    for N,d,rho,tau,het in itertools.product((128,512,2048),(2,8),(.25,2.),(.05,.2),(False,True)):
        H=information(d,2,4,1); scale=3/np.sqrt(2*rho); loss={k:[] for k in schemes}; app={k:[] for k in schemes}
        for _ in range(reps):
            W,B=data(r,N,d,tau,het); true=fit(W,B,S,0); G=np.einsum('k,kij->ij',S,B); G[:-1,:-1]+=np.einsum('k,kij->ij',S,W); ix=[*range(d),d+1]; G=G[np.ix_(ix,ix)]/G[-1,-1]; nw,nb=map(np.array,zip(*(perturb(np.zeros_like(W[0]),np.zeros_like(B[0]),noise(r,d),H,scale) for i in S)))
            for k,(m,h,idx) in schemes.items():
                ww=np.einsum('ki,iab->kab',h,W); bb=np.einsum('ki,iab->kab',h,B); app[k].append(err(fit(ww,bb,m,0),true,G)); loss[k].append(err(fit(ww+nw[idx],bb+nb[idx],m,scale),true,G))
        rows.append(dict(N=N,d=d,rho=rho,tau=tau,heterogeneous=het,mse={k:np.mean(v,0).tolist() for k,v in loss.items()},approximation={k:np.mean(v,0).tolist() for k,v in app.items()}))
    def summary(rs):
        return {k:dict(median=np.median(np.array([x['mse'][k] for x in rs])/np.maximum(np.array([x['mse']['exact'] for x in rs]),1e-20),0).tolist(),wins=np.sum(np.array([x['mse'][k] for x in rs])<np.array([x['mse']['exact'] for x in rs]),0).tolist(),approx_median=np.median([x['approximation'][k] for x in rs],0).tolist()) for k in schemes if k!='exact'}
    return dict(configurations=len(rows),reps=reps,evaluations=len(rows)*reps*len(schemes),metrics=['prediction','within_variance','random_intercept_variance','total_variance'],knots={k:m.tolist() for k,(m,_,_) in schemes.items()},overall=summary(rows),by_N={str(n):summary([x for x in rows if x['N']==n]) for n in (128,512,2048)},rows=rows)

if __name__=='__main__':
    with threadpool_limits(limits=1): out=run()
    Path(__file__).with_name('unequal-results.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))
