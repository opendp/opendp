"""Research only: ideal Gaussian simulation, not a DP implementation."""
import numpy as np
from gls_blocks import basis, strategy, fit


def kernels(T, average):
    a=np.zeros((T,T)); b=a.copy(); n=0.
    offsets=range(3) if average else (0,)
    for off in offsets:
        for t in range(off,T-2,3):
            u=np.zeros(T); v=u.copy(); u[t:t+3]=np.array([1,0,-1])/np.sqrt(2); v[t:t+3]=np.array([1,-2,1])/np.sqrt(6)
            a+=np.outer(u,u)/len(offsets); b+=np.outer(v,v)/len(offsets); n+=1/len(offsets)
    return np.array([a,b,np.eye(T)-a-b]),n


class Covariance:
    def __init__(self,T,kind):
        self.grid=np.linspace(-.2,.95,116); dist=np.abs(np.arange(T)[:,None]-np.arange(T)[None,:])
        if kind=='lag':
            self.K=np.array([np.eye(T)]+[(np.eye(T,k=j)+np.eye(T,k=-j))/2 for j in (1,2)])
            self.radius=np.sqrt(max(1,np.linalg.norm(np.einsum('mij,mjk->ik',self.K,self.K),2))); self.mass=np.array([1.,0.,0.])
        else:
            self.K,_=kernels(T,kind=='average'); self.radius=1.; self.mass=np.ones(3)
        self.models=np.stack([np.einsum('mij,gij->gm',self.K,self.grid[:,None,None]**dist),np.broadcast_to(self.K.sum(axis=(1,2)),(len(self.grid),3))],axis=2)
        self.pinvs=np.linalg.pinv(self.models); self.norms=np.sum(self.models**2,axis=1)
    def moments(self,res,R):
        norm=np.linalg.norm(res,axis=1); r=res*np.minimum(1,R/np.maximum(norm,1e-100))[:,None]
        return np.einsum('ni,mij,nj->m',r,self.K,r,optimize=True),np.mean(norm>R)
    def estimate(self,M,n,R,rho,rng):
        z=rng.normal(size=4)*self.radius/np.sqrt(2*rho); target=(M+R**2*z[:3])/max(1,n+z[3]+self.mass@z[:3])
        free=np.einsum('gij,j->gi',self.pinvs,target)
        first=np.maximum(0,np.einsum('gi,i->g',self.models[:,:,0],target)/self.norms[:,0]); second=np.maximum(0,np.einsum('gi,i->g',self.models[:,:,1],target)/self.norms[:,1])
        candidates=np.stack([np.maximum(free,0),np.column_stack([first,first*0]),np.column_stack([second*0,second])],axis=1)
        err=np.sum((np.einsum('gij,gkj->gki',self.models,candidates)-target)**2,axis=2); err[:,0]=np.where(np.all(free>=0,axis=1),err[:,0],np.inf)
        j,k=np.unravel_index(np.argmin(err),err.shape); return np.array([self.grid[j],*candidates[j,k]])


def run(reps=8):
    rng=np.random.default_rng(81092); T=30; d=2;b=3;q=d+b;R=3*np.sqrt(T); Rr=1.25*np.sqrt(T); time=np.arange(T)/T
    truth=np.zeros((9,q)); truth[0]=[.5,-.25,.1,.35,.2]; truth[1]=[.2,.1,.2,-.1,.15]; truth[2]=[-.2,.15,0,.1,-.1]; truth[6,0]=.25
    Bt=basis(time,4); covs=[Covariance(T,k) for k in ('lag','triple','average')]; dist=np.abs(np.arange(T)[:,None]-np.arange(T)[None,:]); out=[]
    print('radii', [c.radius for c in covs],flush=True)
    def design(n):
        x=rng.normal(size=(n,T,d))
        for j in range(1,T):x[:,j]=.85*x[:,j-1]+np.sqrt(1-.85**2)*x[:,j]
        xb=x.mean(axis=1,keepdims=True)+.6*rng.normal(size=(n,1,d)); w=x-x.mean(axis=1,keepdims=True)
        return np.concatenate([w,np.ones((n,T,1)),np.broadcast_to(xb,w.shape)],axis=2)
    for h in (2,4):
        B=basis(time,h); K=B.shape[1]; p=K*q; pen=np.diag(np.repeat([0]+[j*j for j in range(1,h+1) for _ in (0,1)],q)); G,H,floor,_=strategy(B,np.eye(T),d,b,'pooled')
        for phi in (.25,.7,.9):
            for n in (128,1024):
                for rho in (.5,4):
                    acc=[]; P=pen*.005*n*T
                    for _ in range(reps):
                        z=design(n); mu=np.einsum('tk,kq,ntq->nt',Bt,truth,z); e=rng.normal(scale=.5*np.sqrt(1-phi**2),size=(n,T)); e[:,0]/=np.sqrt(1-phi**2)
                        for j in range(1,T):e[:,j]+=phi*e[:,j-1]
                        y=mu+e+rng.normal(scale=.35,size=(n,1)); clip=np.minimum(1,R/np.sqrt(np.sum(z*z,axis=(1,2))+np.sum(y*y,axis=1))); z*=clip[:,None,None]; y*=clip[:,None]
                        f=np.einsum('tk,ntq->ntkq',B,z).reshape(n,T,p); g=np.einsum('ntp,ntq->pq',f,f); c=np.einsum('ntp,nt->p',f,y)
                        ng=(rng.normal(size=len(G))@G).reshape(p,p); nc=rng.normal(size=len(H))@H
                        def pilot(frac):
                            s=R**2/np.sqrt(2*rho*frac); return fit(g+ng*s,c+nc*s,P,s*floor)
                        bfull=pilot(1); bsplit=pilot(.75); badapt=pilot(.4)
                        test=design(128); ft=np.einsum('tk,ntq->ntkq',B,test).reshape(128,T,p); mt=np.einsum('tk,kq,ntq->nt',Bt,truth,test)
                        def metrics(b):
                            full=np.zeros_like(truth);full[:K]=b.reshape(K,q); return [np.sum((full-truth)**2),np.mean((ft@b-mt)**2)]
                        vals=[metrics(bfull),metrics(bsplit),metrics(badapt)]; errors=[]; clips=[]
                        for cov in covs:
                            M,cl=cov.moments(y-f@bsplit,Rr); est=cov.estimate(M,n,Rr,rho*.25,rng); errors.append((est-[phi,.25,.1225])**2); clips.append(cl)
                        M,cl=covs[-1].moments(y-f@badapt,Rr); est=covs[-1].estimate(M,n,Rr,rho*.2,rng); errors.append((est-[phi,.25,.1225])**2);clips.append(cl)
                        ph,s,v=est; Q=np.linalg.inv(ph**dist+np.clip(v/max(s,.025),0,5));Q/=np.trace(Q)/T
                        Lx=np.linalg.norm(Q*(B@B.T),2); Ly=np.linalg.norm(Q,2); sc=R**2/np.sqrt(2*rho*.4)
                        a=rng.normal(size=(p,p)); ng2=(a+a.T)/2*sc*Lx; nc2=rng.normal(size=p)*sc*np.sqrt(Lx*Ly/2)
                        af=Q@f; gg=np.einsum('ntp,ntq->pq',f,af); cc=np.einsum('ntp,nt->p',af,y)
                        bg=fit(gg+ng2,cc+nc2,P,sc*Lx*np.sqrt((p+1)*np.log(p/.05))); vals.append(metrics(bg)); acc.append((vals,errors,clips))
                    a=np.mean([v[0] for v in acc],axis=0); e=np.mean([v[1] for v in acc],axis=0); cl=np.mean([v[2] for v in acc],axis=0); out.append((a,e,cl)); print(K,phi,n,rho,'fit',a[:,0].round(5),'cov',e.round(5),'clip',cl.round(4),flush=True)
    a=np.array([v[0] for v in out]); e=np.array([v[1] for v in out]); cl=np.array([v[2] for v in out]); print('fit ratios full',np.median(a[:,1:]/a[:,0,None],axis=0),'wins',(a[:,1:]<a[:,0,None]).sum(axis=0)); print('cov ratios lag',np.median(e[:,1:]/np.maximum(e[:,0,None],1e-20),axis=0),'wins',(e[:,1:]<e[:,0,None]).sum(axis=0));print('mean clip',cl.mean(axis=0));print('cov mean squared',e.mean(axis=0));print('mean fit',a.mean(axis=0))


if __name__=='__main__':run()
