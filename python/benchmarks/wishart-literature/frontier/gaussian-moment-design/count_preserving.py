"""Count-preserving scalar correlation and a relaxed intercept risk frontier."""
import itertools,json,math
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits
from correlated_regression import baseline,corner_matrix,scalar,perturbations,workloads,gram_floor,risks
from intercept_study import data,release,reconstruct,loss,summarize


def count_preserving(d):
    p=baseline(d);a,b,h,c,f,g=p[4:]; k=a+b-2*c
    t=p[2]/(2*k)
    p[8]=t*(a-c);p[9]=t*(c-b);p[6]=h-2*p[9]
    assert max(corner_matrix(d)@p)<=1+1e-12
    assert min(np.linalg.eigvalsh(scalar(p)))>0
    return p


def relaxed(d,work,tol):
    base=baseline(d); M=corner_matrix(d); ref=risks(base,work)
    inf=np.arange(len(ref))%5>=3; protect=~inf
    def con(z):
        r=risks(z[:10],work)/ref
        return np.r_[1-M@z[:10],np.linalg.eigvalsh(scalar(z[:10]))-1e-6,z[-1]-r[inf],1+tol-r[protect]]
    res=minimize(lambda z:z[-1],np.r_[base,1.],bounds=[(1e-4,None)]*7+[(None,None)]*3+[(0,None)],constraints={'type':'ineq','fun':con},method='SLSQP',options={'maxiter':350,'ftol':1e-9})
    p=res.x[:10];p=p/max(1,max(M@p));r=risks(p,work)/ref
    if min(np.linalg.eigvalsh(scalar(p)))<=0 or max(r[protect])>1+tol+2e-6 or max(r[inf])>1+1e-6:p=base;r=np.ones_like(ref)
    return p, {'success':bool(res.success),'max_risk':r.reshape(-1,5).max(0).tolist()}


def main():
    rng=np.random.default_rng(743109);ev=np.random.default_rng(91321);allrat={};details={};evaluations=0
    for d in (2,4,8,16,32):
        pert=perturbations(d);w=[];s=[]
        for energy,signal,spike,shift,offset in itertools.product((.25,.8),(0.,.8),(False,True),(0.,.4),(0.,.65)):
            g,c,q=data(rng,4096,d,energy,signal,spike,shift,offset);a,b=workloads(g/4096,c/4096,q/4096,pert);w.extend(a);s.extend(b)
        work=np.array(w),np.array(s);base=baseline(d);p=count_preserving(d);designs={'baseline':base,'count-preserving':p};info={}
        for tol in (.05,.1,.2):designs[str(tol)],info[str(tol)]=relaxed(d,work,tol)
        # Scalar covariance in (E,N,Q) coordinates.
        J=np.array([[1,0,0],[1,1,0],[1,1,-1]])
        V0=J@np.linalg.inv(scalar(base))@J.T;V1=J@np.linalg.inv(scalar(p))@J.T
        np.testing.assert_allclose(V0[1],V1[1],rtol=1e-12,atol=1e-12)
        ratios={};floors={(k,rho):gram_floor(p,pert,rho) for k,p in designs.items() for rho in (.1,1.,8.)}
        for n,rho,energy,signal,spike,shift,offset in itertools.product((128,1024),(.1,1.,8.),(.2,.9),(.0,1.5),(False,True),(0.,.4),(0.,.65)):
            trials={}
            for _ in range(4):
                g,c,q=data(ev,n,d,energy,signal,spike,shift,offset);z=ev.normal(size=len(pert[0]));b0=np.linalg.solve(g,c);rss0=q-c@b0;t0=q-c[-1]**2/g[-1,-1]
                for k,p in designs.items():
                    G,C,Q=release(g,c,q,p,pert,rho,z);a,b,v,theta=reconstruct(G,C,Q,floors[k,rho],'full');trials.setdefault(k,[]).append(loss(g,a,b,v,theta,b0,rss0,t0));evaluations+=1
            ref=np.mean(trials['baseline'],axis=0)
            for k,v in trials.items():ratios.setdefault(k,[]).append(np.mean(v,axis=0)/np.maximum(ref,1e-15))
        details[str(d)]={'designs':{k:v.tolist() for k,v in designs.items()},'optimization':info,'count_preserving_scalar_variance_ratios':(np.diag(V1)/np.diag(V0)).tolist(),'summary':summarize(ratios)}
        for k,v in ratios.items():allrat.setdefault(k,[]).extend(v)
        print('complete',d,details[str(d)]['count_preserving_scalar_variance_ratios'],info,flush=True)
    out={'metrics':['prediction','slopes','intercept','residual_variance','r_squared'],'evaluations':evaluations,'configurations':len(next(iter(allrat.values()))),'summary':summarize(allrat),'by_dimension':details}
    Path(__file__).with_name('count-preserving-results.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
