"""Offline design of an invariant correlated Gaussian inference query.

Public synthetic workloads only. Ideal real-arithmetic sensitivity model; the
NumPy simulation is not a privacy-certified measurement. Requires scipy/numpy.
"""
import itertools
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits


def basis(d):
    """Orthonormal traceless symmetric basis (Helmert diagonal and offdiagonal)."""
    mats = []
    for i in range(1, d):
        v = np.zeros(d); v[:i] = 1; v[i] = -i
        mats.append(np.diag(v / math.sqrt(i * (i + 1))))
    for i in range(d):
        for j in range(i + 1, d):
            v = np.zeros((d, d)); v[i, j] = v[j, i] = 1 / math.sqrt(2)
            mats.append(v)
    return np.array(mats).reshape(-1, d, d)


def scalar(p):
    a, b, h, c, f, g = p[4:]
    return np.array([[a, c, f], [c, b, g], [f, g, h]])


def corner_matrix(d):
    """Exact squared add/remove sensitivity is max(corners @ p)."""
    F = 1 - 1 / d
    return np.array([[0, 0, 0, 0, 0, 1, 1, 0, 0, 2],
                     [0, 0, 0, 1, 0, 1, 0, 0, 0, 0],
                     [F, 1, 0, 0, 1, 0, 1, 0, 2, 0],
                     [F, 1, 1, 1, 1, 0, 0, 0, 0, 0]])


def baseline(d):
    # Normalized isotropic augmented Gram/cross weights, complementary
    # feature deficit and a free response deficit at response-sum precision.
    # Expressed in (E,N-E,N-Q) coordinates, normalized to sensitivity one.
    return np.array([.25, .5, .5, .5, .25 / d + .25, 1.5, .5, .25, 0, 0]) / 2


def data(rng, n, d, energy, signal, spike, shift):
    w = np.geomspace(1, .05, d) if spike else np.ones(d)
    rot, _ = np.linalg.qr(rng.normal(size=(d, d)))
    x = (rng.normal(size=(n, d)) * np.sqrt(w/w.sum()) * energy + shift*np.eye(d)[0]) @ rot.T
    x /= np.maximum(1, np.linalg.norm(x, axis=1, keepdims=True))
    b = rng.normal(size=d); b *= signal / np.linalg.norm(b)
    y = np.clip(x @ b + .2 + rng.normal(scale=.2, size=n), -1, 1)
    return x, y


def moments(x,y):
    z = np.column_stack((x, np.ones(len(x))))
    return z.T @ z, z.T @ y, y @ y


def perturbations(d):
    """Linear map from independent moment coordinates to (G,c,Q)."""
    p = d + 1
    mats = basis(d)
    lengths = [len(mats), d, d, 1, 3]
    k = sum(lengths)
    g = np.zeros((k,p,p)); c = np.zeros((k,p)); q = np.zeros(k)
    g[:len(mats),:d,:d] = mats
    i = len(mats)
    g[i:i+d, :d, d] = g[i:i+d, d, :d] = np.eye(d); i += d
    c[i:i+d, :d] = np.eye(d); i += d
    c[i,d] = 1; i += 1
    # E and D both enter N; F=N-Q.
    g[i,:d,:d] = np.eye(d)/d
    g[i:i+2,d,d] = 1
    q[i:] = [1,1,-1]
    return g,c,q,lengths


def workloads(g,c,q,pert):
    """Exact local Jacobians: predictions, slopes, intercept, RSS/N, R²."""
    dg,dc,dq,lengths=pert
    n=g[-1,-1]; b=np.linalg.solve(g,c); db=np.linalg.solve(g,(dc-dg@b).T)
    rss=q-c@b; drss=dq-2*dc@b+np.einsum('i,kij,j->k',b,dg,b)
    dn=dg[:,-1,-1]; dtss=dq-2*c[-1]/n*dc[:,-1]+(c[-1]/n)**2*dn
    tss=q-c[-1]**2/n
    dr=-(drss*tss-rss*dtss)/tss**2
    ds=(drss-rss/n*dn)/n
    W=[db.T@(g/n)@db,db[:-1].T@db[:-1],np.outer(db[-1],db[-1]),np.outer(ds,ds),np.outer(dr,dr)]
    # Each independent isotropic block needs only the trace of its workload.
    cuts=np.cumsum([0]+lengths)
    return np.array([[np.trace(w[cuts[i]:cuts[i+1],cuts[i]:cuts[i+1]]) for i in range(4)] for w in W]), np.array([w[-3:,-3:] for w in W])


def risks(p, work):
    w, s=work
    vals, vec=np.linalg.eigh(scalar(p)); inv=(vec/np.maximum(vals,1e-8))@vec.T
    return w @ (1/np.maximum(p[:4],1e-8)) + np.einsum('kij,ij->k',s,inv)


def optimize(d,work,correlated=True):
    """Finite public workload minimax regret, with strictly positive precisions.

    SLSQP is an offline numerical search, not a proof of global optimality.
    Every returned design is renormalized using the exact corner constraints.
    The 1e-5 precision floor avoids singular boundary designs.
    """
    M=corner_matrix(d); start=baseline(d)
    bounds=[(1e-5, None)]*7+[(None,None)]*3
    if not correlated:
        start[7:]=0; bounds[7:]=[(0,0)]*3
    def constraints(p):
        return np.r_[1-M@p,np.linalg.eigvalsh(scalar(p))-1e-5]
    def normalize(p):
        if np.linalg.eigvalsh(scalar(p)).min()<=0 or min(p[:4])<=0:
            raise ValueError('nonpositive precision')
        return p/max(1,float(np.max(M@p)))
    minima=[]; starts=[]; failures=0
    for i in range(len(work[0])):
        # Scale the objective at a feasible starting point.
        ref=risks(start,work)[i]
        f=lambda p: risks(p,work)[i]/ref
        result=minimize(f,start,method='SLSQP',bounds=bounds,
                        constraints={'type':'ineq','fun':constraints},
                        options={'maxiter':350,'ftol':1e-9})
        if not result.success: failures+=1
        candidate=normalize(result.x) if constraints(result.x).min()>-2e-6 else start
        if f(candidate)>f(start): candidate=start
        minima.append(risks(candidate,work)[i]); starts.append(candidate)
    minima=np.array(minima)
    # Use common individual-workload minima when comparing families externally.
    def solve(reference):
        init=np.mean(starts+[start],axis=0); r0=max(risks(init,work)/reference)
        result=minimize(lambda z:z[-1],np.r_[init,r0],method='SLSQP',bounds=bounds+[(0,None)],
                        constraints=[{'type':'ineq','fun':lambda z:constraints(z[:-1])},
                                     {'type':'ineq','fun':lambda z:z[-1]-risks(z[:-1],work)/reference}],
                        options={'maxiter':500,'ftol':1e-9})
        candidate=normalize(result.x[:-1]) if constraints(result.x[:-1]).min()>-2e-6 else init
        if max(risks(candidate,work)/reference)>max(risks(start,work)/reference): candidate=start
        return candidate, bool(result.success)
    return minima,solve,failures


def gram_floor(p,pert,rho,delta=.05):
    dg,_,_,lengths=pert
    var=np.repeat(1/p[:4],lengths[:4]); cov=np.linalg.inv(scalar(p))
    # E[N²] for the Gaussian matrix series; one-sided spectral bound.
    v=np.einsum('k,kij,kjl->il',var,dg[:-3],dg[:-3])+np.einsum('kl,kij,ljm->im',cov,dg[-3:],dg[-3:])
    return math.sqrt(np.linalg.eigvalsh(v)[-1]*math.log(len(v)/delta)/rho)


def evaluate(rng,g,c,q,p,pert,rho,standard):
    dg,dc,dq,lengths=pert
    eta=np.r_[standard[:-3]/np.sqrt(np.repeat(p[:4],lengths[:4])),np.linalg.solve(np.linalg.cholesky(scalar(p)).T,standard[-3:])]/math.sqrt(2*rho)
    G=g+np.einsum('k,kij->ij',eta,dg); C=c+eta@dc; Q=q+eta@dq
    n=max(len(G)+1,G[-1,-1]); G[-1,-1]=n
    l,u=np.linalg.eigh(G); b=u@((u.T@C)/np.maximum(l,gram_floor(p,pert,rho)))
    # A bounded residual-variance estimate for the clipped-response model.
    rss=max(0.,Q-2*b@C+b@G@b); s=np.clip(rss/n,0,1)
    total=np.clip(Q-C[-1]**2/n,0,n)
    r2=np.clip(1-rss/max(total,1e-12),0,1)
    b0=np.linalg.solve(g,c); rss0=q-c@b0; n0=g[-1,-1]; total0=q-c[-1]**2/n0
    diff=b-b0
    return np.array([diff@(g/n0)@diff,np.sum(diff[:-1]**2),diff[-1]**2,(s-rss0/n0)**2,(r2-(1-rss0/total0))**2])


def main():
    rng=np.random.default_rng(28392); results={}; allrat=[]; evals=0
    for d in (2,4,8,16):
        pert=perturbations(d); ws=[]; ss=[]
        for energy,signal,spike in itertools.product((.35,.85),(.3,1.5),(False,True)):
            x,y=data(rng,4096,d,energy,signal,spike,.2)
            g,c,q=moments(x,y); w,s=workloads(g/len(x),c/len(x),q/len(x),pert)
            ws.extend(w);ss.extend(s)
        work=np.array(ws),np.array(ss)
        base=baseline(d); assert np.max(corner_matrix(d)@base)<=1+1e-12
        refs,solve,fail=optimize(d,work); corr,success=solve(refs)
        _,solve_diag,faildiag=optimize(d,work,False); diag,successdiag=solve_diag(refs)
        strategies={'baseline':base,'diagonal':diag,'correlated':corr}
        ratios=[]
        for n,rho,energy,signal,spike,shift in itertools.product((128,1024),(.25,2.),(.2,.9),(.2,1.,3.),(False,True),(0.,.4)):
            losses={k:[] for k in strategies}
            for trial in range(8):
                x,y=data(rng,n,d,energy,signal,spike,shift); g,c,q=moments(x,y)
                standard=rng.normal(size=len(pert[0]))
                for k,p in strategies.items():losses[k].append(evaluate(rng,g,c,q,p,pert,rho,standard));evals+=1
            baseline_loss=np.mean(losses['baseline'],axis=0)
            ratios.append([np.mean(losses[k],axis=0)/np.maximum(baseline_loss,1e-15) for k in ('diagonal','correlated')])
        ratios=np.array(ratios); allrat.extend(ratios)
        results[d]={'precision':{k:p.tolist() for k,p in strategies.items()},'regret':{k:float(max(risks(p,work)/refs)) for k,p in strategies.items()},'sensitivity_squared':{k:float(max(corner_matrix(d)@p)) for k,p in strategies.items()},'solver_success':[success,successdiag],'individual_solver_failures':[fail,faildiag],'median_ratios':np.median(ratios,axis=0).tolist(),'p90_ratios':np.quantile(ratios,.9,axis=0).tolist()}
        print(d,results[d],flush=True)
    out={'metrics':['prediction','slopes','intercept','residual_variance','r_squared'],'strategies':['diagonal','correlated'],'evaluations':evals,'by_dimension':results,'median_ratios':np.median(allrat,axis=0).tolist(),'p90_ratios':np.quantile(allrat,.9,axis=0).tolist()}
    Path(__file__).with_name('correlated-results.json').write_text(json.dumps(out,indent=2)+'\n');print(out['median_ratios'])


if __name__=='__main__':
    with threadpool_limits(limits=1): main()
