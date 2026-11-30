"""Stage B same-release lag decoder audit; no new mechanism."""
import itertools, json
import numpy as np
from scipy.optimize import lsq_linear
import stage_b_compare as b
import stage_bc as bc


def lag(c, exact):
    f=b.F; m=b.M; x=np.einsum('kij,j->ki',b.PINV,c)
    if exact:
        candidates=[x]
        for s in [0.,4.]:
            candidates.append(np.stack([np.full(len(f),s),np.clip((c-s*f).mean(1),0,4)],1))
        for v in [0.,4.]:
            candidates.append(np.stack([np.clip(f@(c-v)/np.sum(f*f,axis=1),0,4),np.full(len(f),v)],1))
        bad=np.any((x<0)|(x>4),axis=1)
    else:
        candidates=[x,np.stack([np.maximum(0,f@c/np.sum(f*f,axis=1)),np.zeros(len(f))],1),np.broadcast_to([0,max(0,c.mean())],x.shape)]
        bad=np.any(x<0,axis=1)
    xx=np.clip(np.stack(candidates),0,4)
    err=np.sum((np.einsum('kij,akj->aki',m,xx)-c)**2,-1);err[0,bad]=np.inf
    i,j=np.unravel_index(np.argmin(err),err.shape);s,v=xx[i,j]
    return np.array([s,b.PHI[j],v]),float(err[i,j])


def release(st,rho,rng):
    p,w,q,C,a=st;sd=np.sqrt(5/(2*rho)) if rho else 0.
    p+=sd*rng.normal();w=w+3*sd*rng.normal(size=w.shape);q=q+np.sqrt(3)*sd*rng.normal(size=3);C=C+b.RAD*sd*b.noise(rng,3);a=a+b.RAD*sd*rng.normal(size=3)
    A=2*C;lam=np.linalg.solve(A.T@A+max(1e-10,4*(b.RAD*sd)**2)*np.eye(3),A.T@a);G=b.psd(b.mat(lam)*b.R**2/b.T,0,4);lam=b.sv(G)*b.T/b.R**2
    return ((q-w@lam[1:])/(max(p,1)*b.K)-lam[0])*b.R**2/b.T,b.sv(G)


def verify():
    rng=np.random.default_rng(281)
    # Independent bounded least squares on all grid candidates, including corners.
    for c in rng.normal(size=(40,3))*6:
        x,e=lag(c,True); ref=min(np.sum((M@lsq_linear(M,c,bounds=(0,4),tol=1e-12).x-c)**2) for M in b.M)
        np.testing.assert_allclose(e,ref,rtol=1e-9,atol=1e-9)
        assert e<=lag(c,False)[1]+1e-10
    print('40 independent box-solver comparisons passed',flush=True)


def run(reps=24):
    rows=[]
    for reg,g,rho in itertools.product(['interior','near'],[32,256],[.1,1.]):
        losses=[]; obj=[]; changed=[]; shifts=[]
        for j in range(reps):
            d=bc.generate_b(200000+j,g,reg);dc,_=bc.clip(d,b.R);z=np.array(d.Z);D=np.array(d.loadings)
            rng=lambda k:np.random.default_rng(np.random.SeedSequence([400000+j,k]))
            beta=b.mean(np.array(dc.Z),rho/2,rng(1)); st,_=b.global_stats(b.residual(z,beta),D,d.sizes)
            c,G=release(st,rho/2,rng(2));x,e=lag(c,False);y,f=lag(c,True)
            np.testing.assert_allclose(np.r_[x,G],b.fit_global(st,rho/2,rng(2)),rtol=1e-12,atol=1e-12)
            assert f<=e+1e-10
            truth=np.array([1,d.theta[0],d.theta[1]])
            losses.append([(x-truth)**2,(y-truth)**2]);obj.append([e,f]);changed.append(np.max(abs(x-y))>1e-9);shifts.append((x-y)**2)
        L=np.array(losses);delta=L[:,1]-L[:,0];O=np.array(obj);row=dict(regime=reg,groups=g,rho=rho,changed=int(sum(changed)),rmse=np.sqrt(L.mean(0)).tolist(),paired_mse_delta=delta.mean(0).tolist(),paired_se=(delta.std(0,ddof=1)/np.sqrt(reps)).tolist(),objective_mean=O.mean(0).tolist(),objective_improved=int(sum(O[:,0]-O[:,1]>1e-10)),shift_rms=np.sqrt(np.mean(shifts,0)).tolist());rows.append(row);print(row,flush=True)
    return rows

if __name__=='__main__':
    verify();rows=run();json.dump(dict(reps=24,rows=rows),open('lag_box_results.json','w'),indent=2)
