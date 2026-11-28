"""Fixed-size Gaussian moment calibration, synthetic public reference models."""
import itertools as it, math, json
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.optimize import minimize, nnls
from threadpoolctl import threadpool_limits

# Precision coordinates: traceless Gram, feature sum, cross-product, response sum, energy.
def constraint(d,z,t,s):
    v=z*z
    return np.array([1+v*v-2*t*t-(1-v)**2/d,1+v-2*t,1+v-2*s*t,2*(1-s),(1-v)**2])

def separate(d,h):
    A,B,C,D,T=h; M=A*(1-1/d)+T; L=B+C; K=[]
    for s in (-1,1):
        w=B+s*C; q=min(1,abs(w)/(2*A))
        K.append(constraint(d,1,-np.copysign(q,w),s))
        roots=np.roots([4*M,0,2*L-4*M,2*abs(w)])
        for z in [0,q,*[v.real for v in roots if abs(v.imag)<1e-9 and 0<v.real<q]]:
            K.append(constraint(d,z,-np.copysign(z,w),s))
    return max(K,key=lambda k:k@h)

def fit(d,W,active):
    W=np.array(W)[:,active]; W=W/W.sum(1,keepdims=True); p=len(active)
    K=np.array([constraint(d,1,t,s) for t in np.linspace(-1,1,33) for s in (-1,1)]+[constraint(d,z,t*z,s) for z in np.linspace(0,1,17) for t in (-1,1) for s in (-1,1)])[:,active]
    def solve(w):
        nonlocal K
        w=np.atleast_2d(w); x=np.r_[np.full(p,.03),np.max(np.sum(w/.03,axis=1))+1]
        for _ in range(15):
            sol=minimize(lambda x:x[-1],x,jac=lambda x:np.r_[np.zeros(p),1.],bounds=[(1e-7,2.)]*p+[(0,None)],constraints=[{'type':'ineq','fun':lambda x:1-K@x[:p],'jac':lambda x:np.column_stack((-K,np.zeros(len(K))))},{'type':'ineq','fun':lambda x:x[-1]-np.sum(w/x[:p],axis=1),'jac':lambda x:np.column_stack((w/x[:p]**2,np.ones(len(w))))}],method='SLSQP',options={'maxiter':200,'ftol':1e-9})
            x=sol.x; h=np.zeros(5); h[active]=x[:p]; v=separate(d,h); sens=v@h
            if sens<=1+1e-7: return h/max(1,sens),bool(sol.success)
            K=np.vstack((K,v[active])); x[:p]/=sens
        raise RuntimeError('separation failed')
    R=[]; gaps=[]; failures=0
    for w in W:
        h,ok=solve(w); x=h[active]; risk=np.sum(w/x); R.append(risk); failures+=not ok
        # Any convex combination of sensitivity constraints gives a lower bound
        # on the individual optimum by Cauchy-Schwarz. Recover a good dual
        # certificate from the nearly active constraints, including the exact cut.
        activeK=np.vstack((K,separate(d,h)[active])); activeK=activeK[activeK@x>=1-1e-4]
        # Ignore zero-workload coordinates when determining multipliers.
        positive=w>1e-12
        if len(activeK):
            lam,_=nnls(activeK[:,positive].T,w[positive]/x[positive]**2,maxiter=10000)
            if lam.sum()>0:
                k=lam@activeK/lam.sum(); lb=np.sum(np.sqrt(w*np.maximum(k,0)))**2
            else: lb=0.
        else: lb=0.
        gaps.append(float((risk-lb)/risk))
    R=np.array(R); h,ok=solve(W/R[:,None]); return h,W,R,ok,dict(status_failures=failures,max_relative_duality_gap=max(gaps),median_relative_duality_gap=float(np.median(gaps)))

def draw(r,d,n,shape,mean,energy):
    spectrum=np.geomspace(1,.04,d) if shape else np.ones(d); q,_=np.linalg.qr(r.normal(size=(d,d))); mu=r.normal(size=d); mu*=mean/np.linalg.norm(mu)
    def sample(n):
        x=(r.normal(size=(n,d))*np.sqrt(spectrum/spectrum.sum())*energy)@q.T+mu; return x/np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True))
    return sample(n),sample

def lr_workload(G,beta,Q):
    d=len(beta)-1; b=beta[:-1]; c=beta[-1]; inv=np.linalg.inv(G); K=inv@Q@inv; M=K[:d,:d]
    return np.maximum(0,[(b@b*np.trace(M)+b@M@b)/2-b@M@b/d,c*c*np.trace(M)+2*c*K[:d,-1]@b+K[-1,-1]*(b@b),np.trace(M),K[-1,-1],b@M@b/d**2])

def pca_workloads(x):
    d=x.shape[1]; mu=x.mean(0); l,u=np.linalg.eigh(x.T@x/len(x)-np.outer(mu,mu)); k=min(3,d-1); z=u.T@mu; gaps=np.maximum(l[-k:,None]-l[None,:-k],1e-7); q=z[-k:,None]**2+z[None,:-k]**2
    return [[d*(d+1)/2-1,2*(d+1)*(mu@mu),0,0,1/d],[0,4*(mu@mu),0,0,1],[0,d,0,0,0],[np.sum(1/gaps**2),2*np.sum(q/gaps**2),0,0,0],[.5*np.sum(1/gaps),np.sum(q/gaps)+d-k,0,0,0]]

def calibrate(d,h):
    h=np.array(h,float); return h/(separate(d,h)@h)

def designs(d):
    r=np.random.default_rng(814+d); P=[]; C=[]; W=[]
    for shape,mean,energy,signal,intercept in it.product((False,True),(0.,.25),(.25,.8),(.2,1.,3.),(0.,.3)):
        x,_=draw(r,d,4096,shape,mean,energy); X=np.column_stack((x,np.ones(len(x)))); beta=r.normal(size=d); beta*=signal/np.linalg.norm(beta); y=np.clip(x@beta+intercept+r.normal(scale=.1,size=len(x)),-1,1); G=X.T@X/len(X); b=np.linalg.solve(G,X.T@y/len(X)); P.append(lr_workload(G,b,G)); Q=np.eye(d+1);Q[-1,-1]=0;C.append(lr_workload(G,b,Q));Q=np.eye(d+1)-Q;C.append(lr_workload(G,b,Q))
        if signal==.2 and intercept==0: W.extend(pca_workloads(x))
    base=calibrate(d,[1/8,1/4,1/8,1/8,1/(8*d)]); free=base.copy(); free[-1]=base[0]*(1+1/d)+base[1]+base[2]; free=calibrate(d,free)
    pred,wp,rp,ok,fail=fit(d,P,list(range(5))); multi,wm,rm,ok2,fail2=fit(d,P+C,list(range(5))); po,ww,rr,ok3,fail3=fit(d,W,[0,1,4]); pb=calibrate(d,[.5,.25,0,0,.5*(1+1/d)]);pf=pb.copy();pf[-1]+=pf[1];pf=calibrate(d,pf)
    lr={'base':base,'free_trace':free,'block_minimax':calibrate(d,[1/6,1/12,1/12,1/12,1/3]),'prediction_minimax':pred,'multi_minimax':multi};pc={'base':pb,'free_trace':pf,'model_minimax':po}
    def regrets(h,w,R,active):return {k:float(np.max(np.sum(w/v[active],axis=1)/R)) for k,v in h.items()}
    return lr,pc,dict(lr_precision={k:v.tolist() for k,v in lr.items()},pca_precision={k:v.tolist() for k,v in pc.items()},prediction_regret=regrets(lr,wp,rp,list(range(5))),multi_regret=regrets(lr,wm,rm,list(range(5))),pca_regret=regrets(pc,ww,rr,[0,1,4]),solver_success=[ok,ok2,ok3],individual_solver_failures=[fail,fail2,fail3])

def sym(r,d):
    z=r.normal(size=(d,d)); z=(z+z.T)/2; return z-np.eye(d)*np.trace(z)/d

def floor(d,h,rho):
    A,B,_,_,T=h;p=d+1;delta=.05;sd=1/math.sqrt(2*rho);sig=math.sqrt(max(1/A,2/B,1/(d*T)));iso=sig*min(math.sqrt(2*p)+math.sqrt(2*math.log(1/delta)),math.sqrt((p+1)*math.log(p/delta)));a=math.sqrt(max(1/A,1/(d*T)))*(math.sqrt(2*d)+math.sqrt(2*math.log(2/delta)));b=(math.sqrt(d)+math.sqrt(2*math.log(2/delta)))/math.sqrt(B);return sd*min(iso,(a+math.hypot(a,2*b))/2)

def lr_trial(r,x,test,y,rho,strategies):
    n,d=x.shape;X=np.column_stack((x,np.ones(n)));Q=np.column_stack((test,np.ones(len(test))));G=X.T@X;c=X.T@y;b=np.linalg.lstsq(X,y,rcond=None)[0];z=sym(r,d);E=r.normal();S=r.normal(size=d);V=r.normal(size=d);Y=r.normal();sd=1/math.sqrt(2*rho);out={}
    for name,h in strategies.items():
        A,B,C,D,T=h;g=G.copy();g[:d,:d]+=sd*(z/math.sqrt(A)+np.eye(d)*E/(d*math.sqrt(T)));g[:d,-1]+=sd*S/math.sqrt(B);g[-1,:d]=g[:d,-1];cross=c+sd*np.r_[V/math.sqrt(C),Y/math.sqrt(D)];l,u=np.linalg.eigh(g);f=floor(d,h,rho);theta=u@((u.T@cross)/np.maximum(l,f));err=theta-b;out[name]=[np.mean((Q@err)**2),np.sum(err[:-1]**2),err[-1]**2]
        if name in ('block_minimax','prediction_minimax','multi_minimax'):
            # Congruence makes all Gram coordinates at most the feature GOE
            # variance. Rescale coefficients after the same eigensolve.
            gamma=math.sqrt(B/(2*A)); scale=np.r_[np.ones(d),gamma]
            l,u=np.linalg.eigh(g*np.outer(scale,scale)); p=d+1
            f=sd*math.sqrt(max(1/A,1/(d*T)))*min(math.sqrt(2*p)+math.sqrt(-2*math.log(.05)),math.sqrt((p+1)*math.log(p/.05)))
            theta=scale*(u@((u.T@(scale*cross))/np.maximum(l,f)));err=theta-b
            out[name+'_congruence']=[np.mean((Q@err)**2),np.sum(err[:-1]**2),err[-1]**2]
    return out

def pc_trial(r,x,rho,strategies):
    n,d=x.shape;G=x.T@x;S=x.sum(0);E=np.trace(G);mu=S/n;cov=(G-n*np.outer(mu,mu))/n;l,u=np.linalg.eigh(cov);k=min(3,d-1);P=u[:,-k:]@u[:,-k:].T;z=sym(r,d);e=r.normal();v=r.normal(size=d);sd=1/math.sqrt(2*rho);out={}
    for name,(A,B,_,_,T) in strategies.items():
        energy=np.clip(E+sd*e/math.sqrt(T),0,n);m=(S+sd*v/math.sqrt(B))/n;norm=np.linalg.norm(m)
        if norm>math.sqrt(energy/n):m*=math.sqrt(energy/n)/norm
        g=G+sd*z/math.sqrt(A)+np.eye(d)*(energy-E)/d-n*np.outer(m,m);vals,U=np.linalg.eigh(g);pos=np.maximum(vals,0);cap=max(0,energy-n*m@m)
        if pos.sum()>cap:pos=np.maximum(pos-np.max((np.cumsum(pos[::-1])-cap)/np.arange(1,d+1)),0)
        H=(U*pos/n)@U.T;Q=U[:,-k:]@U[:,-k:].T;out[name]=[np.linalg.norm(Q-P,'fro')**2,np.linalg.norm(H-cov,'fro')**2,(np.trace(H)-np.trace(cov))**2,np.sum((m-mu)**2)]
    return out

def summarize(groups,names):
    out={}
    for key,pred in [('all',lambda k:True)]+[(str(d),lambda k,d=d:k[0]==d) for d in (2,8,32)]:
        ratios=defaultdict(list)
        for k,v in groups.items():
            if not pred(k):continue
            base=np.mean(v['base'],axis=0)
            for m,a in v.items():ratios[m].append(np.divide(np.mean(a,axis=0),base,out=np.full_like(base,np.nan),where=base>1e-20))
        out[key]={m:{metric:[float(np.nanmedian(a)),float(np.nanquantile(a,.9)),int(np.sum(a<1-1e-10)),int(np.sum(np.isfinite(a)))] for metric,a in zip(names,np.array(v).T)} for m,v in ratios.items()}
    return out

def main():
    r=np.random.default_rng(982711);L=defaultdict(lambda:defaultdict(list));P=defaultdict(lambda:defaultdict(list));ds={}
    for d in (2,8,32):
        lr,pc,ds[d]=designs(d);print('design',d,ds[d],flush=True)
        for n,rho,shape,mean,energy,trial in it.product((128,2048),(.25,2.),(False,True),(0.,.3),(.2,.9),range(4)):
            x,draw_test=draw(r,d,n,shape,mean,energy);test=draw_test(256);key=(d,n,rho,shape,mean,energy)
            for m,v in pc_trial(r,x,rho,pc).items():P[key][m].append(v)
            for signal,intercept in it.product((.1,.8,2.,5.),(0.,.4)):
                beta=r.normal(size=d);beta*=signal/np.linalg.norm(beta);y=np.clip(x@beta+intercept+r.normal(scale=.1,size=n),-1,1)
                for m,v in lr_trial(r,x,test,y,rho,lr).items():L[(*key,signal,intercept)][m].append(v)
        print('completed',d,flush=True)
    result=dict(designs=ds,configurations={'pca':len(P),'regression':len(L)},evaluations={'pca':sum(sum(map(len,v.values())) for v in P.values()),'regression':sum(sum(map(len,v.values())) for v in L.values())},pca=summarize(P,['subspace','covariance','trace','mean']),regression=summarize(L,['prediction','slopes','intercept']))
    Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
