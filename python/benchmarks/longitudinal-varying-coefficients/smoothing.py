"""Research-only smoothing selection, ideal Gaussian and exponential mechanisms."""
import numpy as np
T=24; H=4; K=2*H+1; q=3; m=2*K-1; p=K*q; R=3*np.sqrt(T)

def basis(h):
    t=np.arange(T)/T
    return np.column_stack([np.ones(T)]+[np.sqrt(2)*f(2*np.pi*j*t) for j in range(1,h+1) for f in (np.cos,np.sin)])
B=basis(H); U=basis(2*H)/np.sqrt(T); L=np.einsum('tk,tl,tm->mkl',B,B,U)
mult=K-np.array([0]+[j for j in range(1,2*H+1) for _ in (0,1)])
w=T*mult/K**2; wc=T/K
P=np.diag(np.repeat([0]+[j*j for j in range(1,H+1) for _ in (0,1)],q)); lambdas=np.array([0,.001,.01,.1,1.,10.]); fixed=2
# Feature ordering within, intercept, between. The intercept is jointly clipped, NOT literal fixed.
def data(G,rough,seed):
    rng=np.random.default_rng(seed); sizes=rng.integers(4,9,G); ids=np.repeat(np.arange(G),sizes); n=len(ids)
    x=rng.normal(size=(n,T)); a=x.mean(1,keepdims=True)+rng.normal(size=(n,1)); v=np.stack((x-x.mean(1,keepdims=True),np.ones_like(x),np.broadcast_to(a,x.shape)),axis=2)
    truth=np.zeros((K,q));truth[0]=[.6,.2,-.4];truth[1]=[.25,.1,.15];truth[2]=[-.15,.12,-.1]
    if rough:truth[6]=[.4,.15,-.25];truth[7]=[-.2,.15,.2]
    mu=np.einsum('tk,kq,ntq->nt',B,truth,v); e=rng.normal(scale=.7*np.sqrt(1-.6**2),size=(n,T));e[:,0]/=np.sqrt(1-.6**2)
    for j in range(1,T):e[:,j]+=.6*e[:,j-1]
    y=mu+e+.5*rng.normal(size=(G,1))[ids]+.35*rng.normal(size=(n,1)); z=np.concatenate((v,y[:,:,None]),axis=2)
    clip=np.minimum(1,R/np.linalg.norm(z,axis=(1,2))); z*=clip[:,None,None]
    return z,v,mu,truth,np.mean(clip<1)

def noiseless(z):
    v=z[:,:,:q]; y=z[:,:,q]; f=np.einsum('tk,ntq->ntkq',B,v).reshape(len(v),T,p)
    return np.einsum('ntp,ntq->pq',f,f),np.einsum('ntp,nt->p',f,y)

def decode(N,C):return np.einsum('mkl,mab->kalb',L,N).reshape(p,p),C.ravel()

def noise(rng):
    a=rng.normal(size=(m,q,q)); N=(a+a.swapaxes(-1,-2))/2/np.sqrt(w)[:,None,None]; C=rng.normal(size=(K,q))/np.sqrt(2)*np.sqrt(T/wc)
    N[0,0,1:]=N[0,1:,0]=0;N[1:,1:,1:]=0
    N[1:,0,1:]*=np.sqrt(w[1:]/T)[:,None]; N[1:,1:,0]*=np.sqrt(w[1:]/T)[:,None];N[0,1:,1:]*=np.sqrt(w[0]/T);C[:,1:]*=np.sqrt(wc/T)
    return decode(N,C)

def floor():
    ww=np.einsum('mij,mjk,m->ik',L,L,1/w); wa=np.einsum('mij,mjk->ik',L[1:],L[1:])/T; aa=L[0]@L[0]/T
    var=max(np.linalg.norm(ww+wa,2),np.linalg.norm(1.5*aa+.5*wa,2))
    return np.sqrt(2*var*np.log(p/.05))
FLOOR=floor()

def fits(z,rho,nref,rng):
    G,c=noiseless(z); ng,nc=noise(rng);sd=R**2/np.sqrt(2*rho);G+=sd*ng;c+=sd*nc
    out=[]
    for lam in lambdas:
        e,u=np.linalg.eigh(G+lam*nref*T*P); b=u@((u.T@c)/np.maximum(e,sd*FLOOR));b*=min(1,2/np.maximum(np.linalg.norm(b),1e-300));out.append(b)
    out=np.array(out); train=np.einsum('ap,pq,aq->a',out,G,out)-2*out@c
    return out,train

def loss_range(bs):
    # each candidate's per-time loss matrix is u_t u_t^T, u_t=(-beta(t),1).
    co=np.einsum('tk,akq->atq',B,bs.reshape(-1,K,q)); v=np.concatenate((-co,np.ones((*co.shape[:2],1))),axis=2)
    aa=np.sum(v*v,axis=2); ab=np.einsum('atq,btq->abt',v,v); tr=aa[:,None,:]-aa[None,:,:]
    rad=np.sqrt(np.maximum(0,(aa[:,None,:]+aa[None,:,:])**2-4*ab**2))
    return R**2*np.max((abs(tr)+rad)/2)

def val_losses(z,bs):
    g,c=noiseless(z);return np.einsum('ap,pq,aq->a',bs,g,bs)-2*bs@c

def selector(z,bs,rho,rng):
    true=val_losses(z,bs);ng,nc=noise(rng);sd=R**2/np.sqrt(2*rho)
    noisy=true+sd*(np.einsum('ap,pq,aq->a',bs,ng,bs)-2*bs@nc)
    delta=loss_range(bs);eta=np.sqrt(8*rho)/max(delta,1e-300)
    # Gumbel max is exact exponential weights in ideal real arithmetic.
    choice=np.argmax(-eta*(true-true.min())+rng.gumbel(size=len(bs))) if delta>1e-12 else 0
    return np.argmin(true),np.argmin(noisy),choice,delta

def run(reps=16):
    rows=[]; rng=np.random.default_rng(20261129); worst=0.
    for _ in range(300):
        bs=rng.normal(size=(len(lambdas),p));bs/=np.maximum(1,np.linalg.norm(bs,axis=1,keepdims=True)/2);z,_,_,_,_=data(1,True,rng.integers(2**32));d=loss_range(bs)
        for zz in z:
            r=val_losses(zz[None],bs);worst=max(worst,np.ptp(r)/d);assert np.ptp(r)<=d+1e-10
    print('range diagnostic',worst,'floor',FLOOR,flush=True)
    for G in (24,96,384):
      Gtr=2*G//3; Gv=G-Gtr
      for rough in (False,True):
       for rho in (.1,1,10):
        vals=[]; picks=[]; ranges=[];clips=[]
        for j in range(reps):
            seed=10000*G+1000*int(rough)+j; tr,_,_,truth,cl=data(Gtr,rough,seed); va,_,_,_,cv=data(Gv,rough,seed+12345678); _,vt,mu,_,_=data(64,rough,seed+23456789);clips.append([cl,cv])
            rng=np.random.default_rng(seed+int(rho*100000)+34567890); bs,tl=fits(tr,rho,6*Gtr,rng); full,_=fits(np.concatenate((tr,va)),rho,6*G,rng)
            oracle,gram,exp,delta=selector(va,bs,rho,rng);ranges.append(delta);train=np.argmin(tl);test=np.einsum('tk,akq,ntq->ant',B,bs.reshape(-1,K,q),vt);risk=np.mean((test-mu)**2,axis=(1,2));coef=np.sum((bs-truth.ravel())**2,axis=1)
            bf=full[fixed];fullrisk=np.mean((np.einsum('tk,kq,ntq->nt',B,bf.reshape(K,q),vt)-mu)**2);fullcoef=np.sum((bf-truth.ravel())**2)
            inds=[fixed,train,oracle,gram,exp,np.argmin(risk)];vals.append(np.r_[risk[inds],fullrisk,coef[inds],fullcoef]);picks.append(inds)
        a=np.array(vals);avg=a.mean(0);rows.append((G,rough,rho,avg));diff=a[:,4]-a[:,0];print(G,rough,rho,'pred',avg[:7].round(5),'coef',avg[7:].round(5),'median indices',np.median(picks,0),'range',round(np.median(ranges),1),'clipping',np.mean(clips,0).round(4),'exp-fixed SE',round(diff.std(ddof=1)/np.sqrt(reps),5),flush=True)
    for label,rs in [('all',rows),('smooth',[x for x in rows if not x[1]]),('rough',[x for x in rows if x[1]]),('rho .1',[x for x in rows if x[2]==.1]),('rho 1',[x for x in rows if x[2]==1]),('rho 10',[x for x in rows if x[2]==10])]:
        a=np.array([x[3] for x in rs]);print(label,'prediction ratio',np.median(a[:,:7]/a[:,[0]],0).round(5),'coef ratio',np.median(a[:,7:]/a[:,[7]],0).round(5),'prediction wins',(a[:,:7]<a[:,[0]]).sum(0),flush=True)
if __name__=='__main__':run()
