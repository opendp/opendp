"""Intercept-constrained Gaussian moment design; synthetic, ideal arithmetic."""
import itertools,json,math
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits
from correlated_regression import baseline,corner_matrix,scalar,perturbations,moments,workloads,gram_floor,risks
from validate_correlated import simple


def data(rng,n,d,energy,signal,spike,shift,offset):
    w=np.geomspace(1,.05,d) if spike else np.ones(d)
    rot,_=np.linalg.qr(rng.normal(size=(d,d)))
    x=(rng.normal(size=(n,d))*np.sqrt(w/w.sum())*energy+shift*np.eye(d)[0])@rot.T
    x/=np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True))
    beta=rng.normal(size=d); beta*=signal/np.linalg.norm(beta)
    y=np.clip(x@beta+offset+rng.normal(scale=.2,size=n),-1,1)
    return moments(x,y)


def optimize(d,work,policy):
    base=baseline(d); M=corner_matrix(d); r0=risks(base,work)
    inf=np.arange(len(r0))%5>=3; intercept=np.arange(len(r0))%5==2
    protect=intercept if policy=='intercept' else ~inf
    def con(z):
        r=risks(z[:10],work)/r0
        return np.r_[1-M@z[:10],np.linalg.eigvalsh(scalar(z[:10]))-1e-6,z[-1]-r[inf],1-r[protect]]
    bounds=[(1e-4,None)]*7+[(None,None)]*3+[(0,None)]
    if policy=='means':
        for i in (1,3): bounds[i]=(base[i],None)
    res=minimize(lambda z:z[-1],np.r_[base,1.],bounds=bounds,constraints={'type':'ineq','fun':con},method='SLSQP',options={'maxiter':350,'ftol':1e-9})
    p=res.x[:10];p=p/max(1,max(M@p));rr=risks(p,work)/r0
    violation=max(float(max(rr[protect])-1),float(max(M@p)-1),0.)
    if violation>2e-6 or min(np.linalg.eigvalsh(scalar(p)))<=0 or max(rr[inf])>1+1e-6:
        p=base;rr=np.ones(len(r0))
    return p,dict(success=bool(res.success),violation=violation,max_risk=rr.reshape(-1,5).max(0).tolist())


def release(g,c,q,p,pert,rho,z):
    dg,dc,dq,lengths=pert
    eta=np.r_[z[:-3]/np.sqrt(np.repeat(p[:4],lengths[:4])),np.linalg.solve(np.linalg.cholesky(scalar(p)).T,z[-3:])]/math.sqrt(2*rho)
    return g+np.einsum('k,kij->ij',eta,dg),c+eta@dc,q+eta@dq


def solve(G,C,tau):
    l,u=np.linalg.eigh(G);return u@((u.T@C)/np.maximum(l,tau))


def reconstruct(G,C,Q,tau,method):
    G=G.copy();C=C.copy();n=max(len(G)+1,G[-1,-1]);G[-1,-1]=n
    if method=='full': return G,C,Q,solve(G,C,tau)
    if method=='reintercept':
        beta=solve(G,C,tau)[:-1];return G,C,Q,np.r_[beta,(C[-1]-G[-1,:-1]@beta)/n]
    E=np.clip(np.trace(G[:-1,:-1]),0,n);Q=np.clip(Q,0,n)
    S=G[:-1,-1];R=C[-1];rawmean2=(S@S)/n**2;norm=np.linalg.norm(S)
    if norm>math.sqrt(n*E): S*=math.sqrt(n*E)/norm
    R=np.clip(R,-math.sqrt(n*Q),math.sqrt(n*Q));C[-1]=R;G[-1,:-1]=S
    F=G[:-1,:-1]-np.outer(S,S)/n;v=C[:-1]-S*R/n;t=max(0.,Q-R*R/n)
    if method=='feasible':
        # Heuristic feasible reconstruction, not the exact information projection.
        l,u=np.linalg.eigh(F);l=np.maximum(0,l);cap=max(0.,E-S@S/n)
        if l.sum()>cap:l=np.maximum(0,l-np.max((np.cumsum(l[::-1])-cap)/np.arange(1,len(l)+1)))
        F=(u*l)@u.T;r=u.T@v;r[l<=1e-12]=0
        norm2=np.sum(r[l>1e-12]**2/l[l>1e-12])
        if norm2>t:r*=math.sqrt(t/norm2)
        v=u@r;G[:-1,:-1]=F+np.outer(S,S)/n;C[:-1]=v+S*R/n
    # Raw Schur lower-tail bound; after projection it is only a reference floor.
    beta=solve(F,v,tau*(1+rawmean2))
    return G,C,Q,np.r_[beta,(R-S@beta)/n]


def loss(g,G,C,Q,b,b0,rss0,t0):
    n=G[-1,-1];rss=max(0.,Q-2*b@C+b@G@b);s=np.clip(rss/n,0,1);t=np.clip(Q-C[-1]**2/n,0,n);r2=np.clip(1-rss/max(t,1e-12),0,1)
    n0=g[-1,-1];diff=b-b0
    return np.array([diff@(g/n0)@diff,np.sum(diff[:-1]**2),diff[-1]**2,(s-rss0/n0)**2,(r2-(1-rss0/t0))**2])


def summarize(r):return {k:{'median':np.median(v,axis=0).tolist(),'p90':np.quantile(v,.9,axis=0).tolist()} for k,v in r.items()}


def main():
    rng=np.random.default_rng(743109);ev=np.random.default_rng(815290);allrat={};details={};evaluations=0
    for d in (2,4,8,16):
        pert=perturbations(d);w=[];s=[]
        for energy,signal,spike,shift,offset in itertools.product((.25,.8),(0.,.8),(False,True),(0.,.4),(0.,.65)):
            g,c,q=data(rng,4096,d,energy,signal,spike,shift,offset);a,b=workloads(g/4096,c/4096,q/4096,pert);w.extend(a);s.extend(b)
        work=np.array(w),np.array(s);base=baseline(d)
        designs={'baseline':base,'prior':simple(d)};info={}
        for policy in ('intercept','all','means'):designs[policy],info[policy]=optimize(d,work,policy)
        print('weights',d,{k:np.round(v,4).tolist() for k,v in designs.items()},info,flush=True)
        ratios={};floors={(k,rho):gram_floor(p,pert,rho) for k,p in designs.items() for rho in (.1,1.,8.)}
        for n,rho,energy,signal,spike,shift,offset in itertools.product((128,1024),(.1,1.,8.),(.2,.9),(.0,1.5),(False,True),(0.,.4),(0.,.65)):
            trials={}
            for j in range(4):
                g,c,q=data(ev,n,d,energy,signal,spike,shift,offset);z=ev.normal(size=len(pert[0]));b0=np.linalg.solve(g,c);rss0=q-c@b0;t0=q-c[-1]**2/g[-1,-1]
                for k,p in designs.items():
                    G,C,Q=release(g,c,q,p,pert,rho,z);tau=floors[k,rho]
                    for method in ('full','reintercept','centered','feasible'):
                        key=k+'-'+method;a,b,v,theta=reconstruct(G,C,Q,tau,method)
                        trials.setdefault(key,[]).append(loss(g,a,b,v,theta,b0,rss0,t0));evaluations+=1
            ref=np.mean(trials['baseline-full'],axis=0)
            for k,v in trials.items():ratios.setdefault(k,[]).append(np.mean(v,axis=0)/np.maximum(ref,1e-15))
        details[str(d)]={'designs':{k:v.tolist() for k,v in designs.items()},'optimization':info,'summary':summarize(ratios)}
        for k,v in ratios.items():allrat.setdefault(k,[]).extend(v)
        print('complete',d,flush=True)
    out={'metrics':['prediction','slopes','intercept','residual_variance','r_squared'],'evaluations':evaluations,'configurations':len(next(iter(allrat.values()))),'summary':summarize(allrat),'by_dimension':details}
    Path(__file__).with_name('intercept-study-results.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
