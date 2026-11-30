"""Paired nonlinear fitted-risk check for the public diagonal design."""
import numpy as np
from scipy.optimize import nnls
from check_joint_precision import T,F,r0,L,unpack,layout,design,d

# Explicit feasible weights from check_joint_precision.py, same eigenbasis.
H=np.array([1.8267298937489207,0.5998676468736789,1.2340968647158066,0.4750368095321287,1.9997999251560936,1.4483585399145766,1.9997895898324634,0.639880439253468,1.9997999251560936,0.8788338472933865,1.3212894862461897,0.9219418919928398,1.2933761855903783,1.4140142348957294,1.279041122339263,1.9997999251560936,0.9571651791400058,0.9969936927372975,1.254723467994631,1.9997999251560936,1.9997999251560936,1.9997999251560936,1.9997999251560936])
# Use recomputed basis and precision weights from the solver environment only.
# A different eigenbasis within a degenerate eigenspace needs re-verification.
inv=np.linalg.inv(L);units=np.array([np.sqrt(2),np.sqrt(2),1.]);phis=sorted(np.linspace(-.95,.95,39),key=abs)
gaps=abs(np.arange(T)[:,None]-np.arange(T)[None,:])

def gen(rng,G,phi,tau,gamma):
    A=np.zeros((3,3,3));B=np.zeros((2,3,3));c=shape=0.;chol=np.linalg.cholesky(phi**gaps)
    for k in rng.choice([8,16,32],G):
        x=rng.uniform(-np.sqrt(.75),np.sqrt(.75),(k,T));y=np.clip(.35*x+.1+.2*rng.normal(size=(k,T))@chol.T+rng.normal(0,tau,(k,1))+rng.normal(0,gamma),-1,1)
        Z=np.stack([x,np.ones_like(x),y],axis=-1)/units;u=Z.mean(1);mu=u.mean(0);v=Z-u[:,None,:];n=k*T;den=max(n,F*T);w=n/den
        A[0]+=v.reshape(-1,3).T@v.reshape(-1,3)/den;A[1]+=T*(u-mu).T@(u-mu)/den;A[2]+=w*np.outer(mu,mu)
        for j in [1,2]:
            C=Z[:,j:].reshape(-1,3).T@Z[:,:-j].reshape(-1,3)/den;B[j-1]+=(C+C.T)/2
        c+=w;shape+=w*(1-2/k)/np.sqrt(2)
    M=np.concatenate([A,B]);return np.array([c if j==-1 else shape if j==3 else M[j if j<3 else j-1,a,b] for j,a,b in layout])

def psd(A):
    e,U=np.linalg.eigh(A);return (U*np.maximum(e,0))@U.T

def fit(v,sd):
    c,A,shape,B=unpack(v);c=max(c,1.);A=A*units[:,None]*units[None,:];B=B*units[:,None]*units[None,:]
    ids=[0,2];mu=A[-1,ids,1]/c;A=A[:,ids][:,:,ids].copy();A[-1]-=c*np.outer(mu,mu);A=np.array([psd(a) for a in A]);frac=np.clip(.5+shape/(np.sqrt(2)*c),0,1);sh=(frac-.5)*np.sqrt(2)
    Ds=np.array([design(1.,sh,phi) for phi in phis]);ranks=np.array([1-1/T,frac/T,(1-frac)/T]);floor=2*sd*min(np.sqrt(4)+np.sqrt(-2*np.log(.05)),np.sqrt(3*np.log(2/.05)))
    def coef(w):
        G=np.einsum('k,kij->ij',w,A);b=G[0,1]/max(G[0,0],floor);return np.array([b,mu[1]-b*mu[0]])
    def var(b):
        v=np.r_[-b[0],1.];res=np.r_[[v@a@v for a in A],[np.r_[-b,1.]@a@np.r_[-b,1.] for a in B]]/c
        best=None
        for k,D in enumerate(Ds):
            vv,err=nnls(D,res)
            if best is None or err<best[0]:best=(err,k,vv)
        return best[1:]
    b=coef(np.ones(3))
    for _ in range(3):
        k,v=var(b);avg=Ds[k,:3]@v/np.maximum(ranks,1e-8);ref=max(avg.min(),1e-8);b=coef(np.maximum(1/256,ref/np.maximum(avg,ref)))
    k,v=var(b);return np.r_[b,v,phis[k]]

def run():
    rng=np.random.default_rng(291190);wins=np.zeros(6,int);ds=[]
    for G in [32,128]:
        for rho in [.25,2.]:
            for phi,tau,gamma in [(-.4,.1,.15),(.55,.1,.15),(.55,.25,.25)]:
                truth=np.array([.35,.1,.04,tau*tau,gamma*gamma,phi]);sd=r0/np.sqrt(2*rho);errors=[]
                for _ in range(40):
                    v=gen(rng,G,phi,tau,gamma);z=rng.normal(size=d)
                    a=fit(v+sd*(inv@z),sd);b=fit(v+sd*(inv@(z/np.sqrt(H))),sd)
                    errors.append([(a-truth)**2,(b-truth)**2])
                E=np.array(errors);diff=E[:,1]-E[:,0];wins+=diff.mean(0)<0;ds.append(diff.mean(0));print('FIT',G,rho,phi,tau,gamma,'mean',E.mean(0).tolist(),'diff',diff.mean(0).tolist(),'SE',(diff.std(0,ddof=1)/np.sqrt(len(E))).tolist(),flush=True)
    print('wins',wins.tolist(),flush=True)
if __name__=='__main__':run()
