"""Research-only whole-person logistic local score experiment; ideal Gaussian."""
import numpy as np
from scipy.special import expit
T=8; B=np.column_stack((np.ones(T),(np.arange(T)-3.5)/np.sqrt(5.25))); P=np.eye(6); P[0,0]=0
# Six columns [1,b,w,wb,a,ab]. Three repeated weighted Gram entries.
groups=[]
used=set()
repeat={(0,3):(1,2),(0,5):(1,4),(2,5):(3,4)}
for i in range(6):
    for j in range(i,6):
        if (i,j) in used: continue
        g=[(i,j)]
        if (i,j) in repeat:g.append(repeat[i,j]);used.add(repeat[i,j])
        groups.append(g)
E=[]
for g in groups:
    M=np.zeros((6,6))
    for i,j in g:M[i,j]=M[j,i]=1
    E.append(M/np.linalg.norm(M))
E=np.array(E); assert len(E)==18

def generate(G,R,strength,dep,seed):
    rng=np.random.default_rng(seed); ns=rng.integers(4,9,G); ids=np.repeat(np.arange(G),ns); n=len(ids)
    x=rng.normal(size=(n,T)); w=x-x.mean(1,keepdims=True); a=rng.normal(size=n)+x.mean(1)
    W=w[:,:,None]*B; A=a[:,None,None]*B; f=np.minimum(1,np.sqrt(R*R-2*T)/np.maximum(1e-300,np.sqrt(np.sum(W*W,axis=(1,2))+np.sum(A*A,axis=(1,2)))))
    F=np.concatenate((np.broadcast_to(B,(n,T,2)),W*f[:,None,None],A*f[:,None,None]),axis=2)
    beta=strength*np.array([-.2,.25,.65,.3,-.45,.2]); p=expit(F@beta)
    # Exogenous mixture of shared institution, shared person, and independent uniforms.
    ug=rng.random(G)[ids,None]; ui=rng.random((n,1)); u=rng.random((n,T)); k=rng.random((n,T)); u=np.where(k<dep,ug,np.where(k<2*dep,ui,u)); y=(u<p).astype(float)
    return F,y,p,beta,np.mean(f<1)

def local(F,y,b):
    p=expit(F@b); z=y-p; h=p*(1-p)
    return np.einsum('nti,nt->i',F,z),np.einsum('nti,ntj,nt->ij',F,F,h,optimize=True)

def repair(A,lo):
    e,u=np.linalg.eigh(A);return (u*np.maximum(e,lo))@u.T

def threshold(factors):
    return np.sqrt(2*np.linalg.norm(np.einsum('mij,mjk->ik',factors,factors),2)*np.log(12/.05))
HFLOOR=threshold(E)

def joint(F,y,b,R,rho,zscore,zcurv,zero=False):
    g,h=local(F,y,b); sg=R*np.sqrt(T)*(.5 if zero else 1.); sh=R*R/4
    # normalized joint radius sqrt(2), coordinate SD 1/sqrt(rho)
    g=g+sg/np.sqrt(rho)*zscore; h=h+sh/np.sqrt(rho)*np.einsum('m,mij->ij',zcurv,E)
    return g,h,sh/np.sqrt(rho)*HFLOOR

def bound(J,R):
    # Fixed B, clipped private shared Frobenius energy. Triangle for full J.
    alpha=np.linalg.norm(J[:,:2]@B.T,2)
    within=np.max(np.linalg.norm(B@J[:,2:4].T,axis=1)/np.linalg.norm(B,axis=1))
    between=np.linalg.norm(J[:,4:]@B.T,2)/np.sqrt(2*T)
    return np.sqrt(T)*min(R*np.linalg.norm(J,2),alpha+np.sqrt(R*R-2*T)*np.sqrt(within**2+between**2))

def fit0(F,y,R,rho,zs,zh,pen):
    g,h,t=joint(F,y,np.zeros(6),R,rho,zs,zh,True)
    A=repair(h+pen,t)
    return np.linalg.solve(A,g),A,t

def loss(F,p,b,truth):
    t=F@b; pred=expit(t); oracle=F@truth
    return [np.sum((b-truth)**2),np.mean((pred-p)**2),np.mean(np.logaddexp(0,t)-p*t-np.logaddexp(0,oracle)+p*oracle)]

def checks():
    rng=np.random.default_rng(55112); er=0; mx=0; mr=0; remainder=0
    assert np.allclose(E.reshape(18,-1)@E.reshape(18,-1).T,np.eye(18))
    for _ in range(500):
        R=rng.choice([2.5,4])*np.sqrt(T); F,y,_,_,_=generate(1,R,1,.3,rng.integers(2**32)); F=F[:1];y=y[:1]; b=rng.normal(size=6); d=rng.normal(size=6)*.1
        g,H=local(F,y,b); h=local(F,y,b+d)[0]; er=max(er,np.max(np.abs(H-np.einsum('m,mij->ij',np.einsum('mij,ij->m',E,H),E))))
        mx=max(mx,np.linalg.norm(g)**2/(R*R*T)+np.linalg.norm(H)**2/(R*R/4)**2)
        M=rng.normal(size=(6,6));J=M@M.T+.1*np.eye(6); mr=max(mr,np.linalg.norm(J@g)/bound(J,R)); remainder=max(remainder,np.linalg.norm(h-g+H@d)/(R**3*np.linalg.norm(d)**2/(12*np.sqrt(3))))
    assert er<1e-10 and mx<=2+1e-12 and mr<=1+1e-12 and remainder<=1+1e-12
    print('checks',er,mx,mr,remainder,'floor factor',HFLOOR,flush=True)

def run(reps=16):
    checks();rows=[]
    for G in (32,256):
      nref=6*G; pen=.01*nref*T*P
      for R in (2.5*np.sqrt(T),4*np.sqrt(T)):
       for strength in (1.,2.):
        for dep in (0.,.35):
         acc={rho:[] for rho in (.1,1.,10.)}; clips=[]
         for j in range(reps):
          seed=10000*G+1000*int(strength)+100*int(dep*100)+j; F,y,p,beta,cl=generate(G,R,strength,dep,200000+seed); Ft,_,pt,_,_=generate(64,R,strength,dep,300000+seed);clips.append(cl)
          # Nonprivate penalized working logistic objective, exact gradient, damped Newton.
          bnp=np.zeros(6)
          def obj(b):
              t=F@b;return np.sum(np.logaddexp(0,t)-y*t)+.5*b@pen@b
          for _ in range(30):
              g,h=local(F,y,bnp);d=np.linalg.solve(h+pen,g-pen@bnp);step=1.;o=obj(bnp)
              while obj(bnp+step*d)>o and step>1e-8:step*=.5
              bnp+=step*d
              if np.linalg.norm(step*d)<1e-8:break
          for rho in acc:
           rng=np.random.default_rng(400000+seed+int(rho*10000));zs=rng.normal(size=6);zh=rng.normal(size=18);z2=rng.normal(size=6);h2=rng.normal(size=18)
           allb,_,_=fit0(F,y,R,rho,zs,zh,pen);b,A,t=fit0(F,y,R,.4*rho,zs,zh,pen);J=np.linalg.inv(A);g,_=local(F,y,b)
           # 0.6 rho update: direct preconditioned score or score-only raw release,
           # or joint local score/curvature. Same pilot, noise draws paired.
           sd=bound(J,R)/np.sqrt(2*.6*rho); direct=b+J@(g-pen@b)+sd*z2
           raw=b+J@(g-pen@b+R*np.sqrt(T)/np.sqrt(2*.6*rho)*z2)
           gj,hj,tj=joint(F,y,b,R,.6*rho,z2,h2); jointb=b+np.linalg.solve(repair(hj+pen,tj),gj-pen@b)
           # Exact local curvature diagnostic (not private), isolates second-stage noise/floor.
           _,h=local(F,y,b); oracle=b+np.linalg.solve(h+pen,g-pen@b)
           a=np.array([loss(Ft,pt,bb,beta) for bb in (allb,b,direct,raw,jointb,bnp,oracle)])
           acc[rho].append(a)
         for rho,vals in acc.items():
          a=np.array(vals);avg=a.mean(0);dif=a[:,2,1]-a[:,4,1];rows.append((G,R,strength,dep,rho,avg,np.mean(clips)))
          print(G,round(R,3),strength,dep,rho,'pred',avg[:,1].round(6),'coef',avg[:,0].round(5),'direct-joint SE',dif.std(ddof=1)/np.sqrt(reps),flush=True)
    for key,rr in [('all',rows),('rho=.1',[x for x in rows if x[4]==.1]),('rho=1',[x for x in rows if x[4]==1]),('rho=10',[x for x in rows if x[4]==10]),('strong',[x for x in rows if x[2]==2])]:
        a=np.array([x[5] for x in rr]);print(key,len(a),'mean clipping',np.mean([x[6] for x in rr]),flush=True)
        for i,name in enumerate(('allbudget','pilot','direct','raw','joint','nonprivate','oracle-local')):print(name,'ratios vs allbudget',np.median(a[:,i]/a[:,0],axis=0),'wins',(a[:,i]<a[:,0]).sum(0),flush=True)
        print('direct/joint',np.median(a[:,2]/a[:,4],axis=0),(a[:,2]<a[:,4]).sum(0),flush=True)
    return rows
if __name__=='__main__':run()
