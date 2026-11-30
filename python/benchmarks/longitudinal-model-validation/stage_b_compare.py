"""TASK-010 common Stage B comparison, ideal Gaussian person add/remove."""
import argparse, itertools, json
import numpy as np
import stage_bc as bc
T,N=8,8
R=4*np.sqrt(T); B=1.5; RAD=3-4/N
E=np.array([[[1,0],[0,0]],[[0,1/np.sqrt(2)],[1/np.sqrt(2),0]],[[0,0],[0,1]]])
def sv(x):return np.einsum('kab,...ab->...k',E,x)
def mat(x):return np.einsum('...k,kab->...ab',x,E)
def psd(x,lo=0,hi=np.inf):
    w,u=np.linalg.eigh((x+x.T)/2);return (u*np.clip(w,lo,hi))@u.T
def noise(rng,d):
    a=rng.normal(size=(d,d));return (a+a.T)/2
def mean(z,rho,rng):
    z=z.reshape(-1,7);sd=R**2/np.sqrt(2*rho) if rho else 0.;q=z.T@z+sd*noise(rng,7)
    b=np.linalg.solve(psd(q[:-1,:-1],max(1e-9,2*sd)),q[:-1,-1]);return b*min(1,3/max(1e-30,np.linalg.norm(b)))
def residual(z,b):return z[:,:,-1]-z[:,:,:-1]@b
def clip_res(r):
    f=np.minimum(1,R/np.maximum(np.linalg.norm(r,axis=1),1e-100));return r*f[:,None]/R,float(np.mean(f<1)) if len(f) else 0.
def global_stats(r,D,sizes,clip=True):
    z,frac=clip_res(r) if clip else (r/R,0.);l=D/np.sqrt(2*T);H=l.transpose(0,2,1)@l;v=np.einsum('ita,it->ia',l,z);ell=D[:,:,1]
    q=np.array([np.sum(z[:,:T-h]*z[:,h:]) for h in range(3)])
    w=np.array([[np.sum(ell[:,:T-h]+ell[:,h:])/(np.sqrt(2)*T),np.sum(ell[:,:T-h]*ell[:,h:])/T] for h in range(3)])
    C=np.zeros((3,3));a=np.zeros(3);j=0
    for n in sizes:
        # Forward distinct pair accumulation, no large total minus self.
        hs=np.zeros((2,2));vs=np.zeros(2)
        for h,u in zip(H[j:j+n],v[j:j+n]):
            C+=2*np.einsum('kab,bc,lcd,da->kl',E,hs,E,h)/n
            a+=2*sv(np.outer(vs,u))/n;hs+=h;vs+=u
        j+=n
    return (float(len(r)),w,q,(C+C.T)/2,a),frac
PHI=np.linspace(-.9,.95,75);F=PHI[:,None]**np.arange(3);M=np.stack([F,np.ones_like(F)],-1);PINV=np.linalg.pinv(M);K=(T-np.arange(3))/T

def fit_global(st,rho,rng):
    p,w,q,C,a=st;sd=np.sqrt(5/(2*rho)) if rho else 0.;p+=sd*rng.normal();w=w+3*sd*rng.normal(size=w.shape);q=q+np.sqrt(3)*sd*rng.normal(size=3);C=C+RAD*sd*noise(rng,3);a=a+RAD*sd*rng.normal(size=3)
    A=2*C;lam=np.linalg.solve(A.T@A+max(1e-10,4*(RAD*sd)**2)*np.eye(3),A.T@a);G=psd(mat(lam)*R**2/T,0,4);lam=sv(G)*T/R**2
    c=(q-w@lam[1:])/(max(p,1)*K)-lam[0];c*=R**2/T
    # Enumerate nonnegative least squares candidates then bound physical estimates.
    x=np.einsum('kij,j->ki',PINV,c);x1=np.stack([np.maximum(0,F@c/np.sum(F*F,axis=1)),np.zeros(len(F))],1);x2=np.broadcast_to([0,max(0,c.mean())],x.shape);xx=np.stack([x,x1,x2]);bad=np.any(x<0,axis=1);xx=np.clip(xx,0,4);err=np.sum((np.einsum('kij,akj->aki',M,xx)-c)**2,-1);err[0,bad]=np.inf;i,j=np.unravel_index(np.argmin(err),err.shape);s,vi=xx[i,j];return np.r_[s,PHI[j],vi,sv(G)]
def projection(D,r,sizes):
    n=len(D);ell=D[:,:,1];w=np.zeros((n,T,6));w[:,:,0]=1;w[:,:,3]=1;w[:,:,4]=np.sqrt(2)*ell;w[:,:,5]=ell**2
    rows=[w.reshape(-1,6)/np.sqrt(5)];z=[r.ravel()/5**.25];mass=[np.full(n*T,1/(3*T))]
    for h in (1,2):
        w=np.zeros((n,T-h,6));w[:,:,h]=1;w[:,:,5]=(ell[:,h:]-ell[:,:-h])**2/2;rows.append(w.reshape(-1,6)/np.sqrt(5));z.append(((r[:,h:]-r[:,:-h])/np.sqrt(2)/5**.25).ravel());mass.append(np.full(n*(T-h),1/(3*(T-h))))
    p=np.stack([np.ones_like(ell),ell],1)/(np.sqrt(2)*T);d=p@D;v=np.einsum('iat,it->ia',p,r);pw=[];x=[];y=[];pm=[];j=0
    for n in sizes:
        i,k=np.where(~np.eye(n,dtype=bool));di=d[j+i];dj=d[j+k];u=sv(di[:,:,None,:,None]*dj[:,None,:,None,:]).reshape(-1,3);pw.append(np.pad(u,((0,0),(3,0))));x.append(np.broadcast_to(v[j+i,:,None],(len(i),2,2)).ravel());y.append(np.broadcast_to(v[j+k,None,:],(len(i),2,2)).ravel());pm.append(np.full(len(i)*4,1/(4*n*RAD)));j+=n
    return np.concatenate(rows),np.concatenate(z),np.concatenate(mass),np.concatenate(pw),np.concatenate(x),np.concatenate(y),np.concatenate(pm)
def outer(w,m):return np.einsum('n,ni,nj->ij',m,w,w,optimize=True)
def decode(q):
    a=max(.05,q[1]);phi=np.clip(q[2]/a-1,-.5,.95);s=np.clip(a/(1-phi),.05,4);vi=np.clip(q[0]-s,0,4);G=psd(mat(q[3:]),0,4);return np.r_[s+vi,s*(1-phi),s*(1-phi**2),sv(G)],np.r_[s,phi,vi,sv(G)]
def projected(r,D,sizes,rho,rng):
    w,z,m,pw,x,y,pm=projection(D,r,sizes);H=outer(w,m)+outer(pw,pm);q=w.T@(m*np.clip(z/B,-1,1)**2)+pw.T@(pm*np.clip(x/B,-1,1)*np.clip(y/B,-1,1));sd=2*np.sqrt(2)/np.sqrt(2*(rho/2)) if rho else 0.;g1,g2=rng.normal(size=(2,6));h1,h2=noise(rng,6),noise(rng,6)
    def fit(q,H,sd):return decode(B**2*np.linalg.solve(psd(H,max(1e-7,2*sd)),q))
    p,_=fit(q+sd*g1,H+sd*h1,sd);_,compact=fit(q+sd*(g1+g2)/2,H+sd*(h1+h2)/2,sd/np.sqrt(2));_,clean=fit(q,H,0)
    a=np.exp(-np.maximum(w@p,0)/2);t=np.tanh(pw@p);sc=w.T@(m*(a-np.cos(z))/2)+pw.T@(pm*(np.sin(x)*np.sin(y)-t*np.cos(x)*np.cos(y)));J=outer(w,m*a/4)+outer(pw,pm*(1-t*t)*np.cos(x)*np.cos(y));delta=np.linalg.solve(psd(J+sd*h2,max(1e-7,2*sd)),sc+sd*g2);delta*=min(1,2/max(1e-30,np.linalg.norm(delta)));hy=decode(p+delta)[1];return compact,hy,clean

def verify():
    d=bc.generate_b(42,5);r=residual(np.array(d.Z),d.beta);D=np.array(d.loadings);w,z,m,pw,x,y,pm=projection(D,r,d.sizes);assert max(np.linalg.norm(w,axis=1))<=1+1e-12;assert max(np.linalg.norm(pw,axis=1))<=1+1e-12
    g,_=global_stats(r,D,d.sizes);H=g[3];assert np.linalg.eigvalsh(H).min()>0
    # Verify exact operator versus explicit ordered pairs.
    l=D/np.sqrt(2*T);h=l.transpose(0,2,1)@l;C=np.zeros((3,3));j=0
    for n in d.sizes:
        for i,k in itertools.permutations(range(j,j+n),2):C+=np.einsum('kab,bc,lcd,da->kl',E,h[i],E,h[k])/n
        j+=n
    np.testing.assert_allclose(C,H,atol=1e-10)
    # Actual removal diagnostic including singleton creation/deletion.
    rng=np.random.default_rng(1);mx=0
    for n in range(1,N+1):
        for _ in range(20):
            D=np.stack([np.ones((n,T)),rng.uniform(-1,1,(n,T))],-1);r=rng.normal(size=(n,T))*R;g,_=global_stats(r,D,[n]);h,_=global_stats(r[:-1],D[:-1],[n-1] if n>1 else []);ds=[(a-b)/c for a,b,c in zip(g,h,[1,3,np.sqrt(3),RAD,RAD])];v=np.sqrt(sum(np.sum(x*x) for x in ds))/np.sqrt(5);mx=max(mx,v);assert v<=1+1e-12
    print('checks passed, max sampled relative global radius',mx,flush=True)
NAMES=['global raw pilot','global clipped pilot','projected compact','bounded hybrid','global oracle noisy','global oracle raw noiseless','global oracle clipped residual noiseless','global raw pilot noiseless','global clipped pilot noiseless','projected compact noiseless']
def run(reps):
    rows=[]
    for reg,g,rho in itertools.product(['interior','near'],[32,256],[.1,1.]):
        err=[];meanerr=[];pred=[];cond=[];clip=[];rclip=[];sh=[]
        for j in range(reps):
            d=bc.generate_b(200000+j,g,reg);dc,fr=bc.clip(d,R);test=bc.generate_b(300000+j,64,reg);Z=np.array(d.Z);zc=np.array(dc.Z);D=np.array(d.loadings);phi,vi,G=d.theta;truth=np.r_[1,phi,vi,sv(G)];rng=lambda k:np.random.default_rng(np.random.SeedSequence([400000+j,k]));b=mean(zc,rho/2,rng(1));ball=mean(zc,rho,rng(1));bn=mean(zc,0,rng(1));blist=[b,ball,bn];meanerr.append([(x-d.beta)**2 for x in blist]);pred.append([bc.predict_rms(test,x)**2 for x in blist]);clip.append(fr)
            r=residual(Z,b);rc=residual(zc,b);ro=residual(Z,d.beta);gp,f=global_stats(r,D,d.sizes);gc,_=global_stats(rc,D,d.sizes);go,_=global_stats(ro,D,d.sizes);gu,_=global_stats(ro,D,d.sizes,False);rclip.append(f);ev=np.linalg.eigvalsh(gp[3]);cond.append(ev[0]/ev[-1]);full,hy,clean=projected(r,D,d.sizes,rho/2,rng(3));vals=np.array([fit_global(gp,rho/2,rng(2)),fit_global(gc,rho/2,rng(2)),full,hy,fit_global(go,rho/2,rng(2)),fit_global(gu,0,rng(2)),fit_global(go,0,rng(2)),fit_global(gp,0,rng(2)),fit_global(gc,0,rng(2)),clean]);err.append((vals-truth)**2);sh.append([(vals[6]-vals[5])**2,(vals[7]-vals[6])**2,(vals[0]-vals[7])**2])
        e=np.array(err);loss=np.stack([e[:,:,0],e[:,:,1],e[:,:,2],e[:,:,3:].sum(2)],-1);delta=loss-loss[:,[0]];row=dict(regime=reg,groups=g,rho=rho,clip=float(np.mean(clip)),residual_clip=float(np.mean(rclip)),condition=float(np.mean(cond)),rmse=np.sqrt(loss.mean(0)).tolist(),paired_mse_delta=delta.mean(0).tolist(),paired_se=(delta.std(0,ddof=1)/np.sqrt(reps)).tolist(),mean_rmse=np.sqrt(np.mean(meanerr,axis=0)).tolist(),prediction_rmse=np.sqrt(np.mean(pred,axis=0)).tolist(),shift_rms=np.sqrt(np.mean(sh,axis=0)).tolist());rows.append(row);print(reg,g,rho,'RMSE rows',np.round(row['rmse'][:5],3).tolist(),'prediction',np.round(row['prediction_rmse'],4),'cond',row['condition'],flush=True)
    return rows
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reps',type=int,default=24);p.add_argument('--output',default='stage_b_compare_results.json');args=p.parse_args();verify();rows=run(args.reps);json.dump(dict(names=NAMES,reps=args.reps,rows=rows),open(args.output,'w'),indent=2)
