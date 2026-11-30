"""Mean/contrast spectral Gram encoding; public allocation, ideal Gaussian."""
import argparse
import json
import numpy as np
from adaptive_weights import D,T,B,ar,noise,moments,fit,combine,pilot_spectrum,RHO,BETA

ALPHAS = (.5, .8)


def factors(alpha):
    return alpha*D, (1-alpha)*D/(D-1)


def hybrid_noise(e, alpha):
    a,b = factors(alpha)
    mean = e.mean(0,keepdims=True)
    return mean/np.sqrt(a)+(e-mean)/np.sqrt(b)


def variance(w, alpha):
    a,b = factors(alpha)
    return D*w.mean()**2/a+np.sum((w-w.mean())**2)/b


def weights(c,r,gamma,alpha):
    a,b = factors(alpha)
    # Covariance is diagonal plus a rank-one correction; use direct formula.
    d = c*r+gamma/b
    k = gamma*(1/a-1/b)/D
    w = c/d-(k*np.sum(c/d)/(1+k*np.sum(1/d)))/d
    assert np.all(w>0)
    return w/w.max()


def verify():
    rng=np.random.default_rng(1091)
    for alpha in ALPHAS:
        a,b=factors(alpha)
        P=b*np.eye(D)+(a-b)*np.ones((D,D))/D
        np.testing.assert_allclose(P.diagonal(),1)
        for _ in range(100):
            c,r=np.exp(rng.normal(size=(2,D))); gamma=10**rng.uniform(-3,3)
            w=weights(c,r,gamma,alpha)
            M=np.diag(c*r)+gamma*np.linalg.inv(P)
            v=np.linalg.solve(M,c); v/=v.max()
            np.testing.assert_allclose(w,v,rtol=1e-10,atol=1e-10)
            np.testing.assert_allclose(variance(w,alpha),w@np.linalg.solve(P,w))
        e=noise(rng,(30000,D))[:,:,0,0]
        mean=e.mean(1,keepdims=True); n=mean/np.sqrt(a)+(e-mean)/np.sqrt(b)
        root=np.sqrt(b)*np.eye(D)+(np.sqrt(a)-np.sqrt(b))*np.ones((D,D))/D
        np.testing.assert_allclose(np.cov((n@root).T),np.eye(D),atol=.03)
    print('200 weight/variance checks and empirical covariance checks passed')


def run(trials):
    rows=[]
    for phi in [-.5,.2,.85]:
        r=np.diag(B.T@ar(phi)@B)
        for alignment in ['flat','high']:
            c=np.ones(D)
            if alignment=='high': c[-1]=12
            c*=T/c.sum()
            for m in [192,1536]:
                for factor in [2.5,4.]:
                    R=factor*np.sqrt(T)
                    losses=np.empty((trials,len(RHO),5))
                    for j in range(trials):
                        _,M,_=moments(101000+j,m,phi,c,R)
                        rng=np.random.default_rng(102000+j); e=noise(rng,()); es=noise(rng,(D,))
                        for i,rho in enumerate(RHO):
                            sd=R**2/np.sqrt(2*rho); gamma=.5*R**4/(2*rho*m)
                            est=[fit(M.sum(0)+sd*e,sd)]
                            for alpha in ALPHAS:
                                N=M+sd*hybrid_noise(es,alpha)
                                # Sum pilot's true SD is sd/sqrt(alpha).
                                # pilot_spectrum expects independent-stack SD so divide by sqrt(D).
                                ch,rh=pilot_spectrum(N,m,sd/np.sqrt(alpha*D))
                                for w in [weights(ch,rh,gamma,alpha),weights(c,r,gamma,alpha)]:
                                    est.append(fit(combine(N,w),sd*np.sqrt(variance(w,alpha))))
                            losses[j,i]=(np.array(est)-BETA)**2
                    for i,rho in enumerate(RHO):
                        L=losses[:,i]; delta=L-L[:,[0]]
                        rows.append(dict(phi=phi,alignment=alignment,m=m,radius=factor,rho=rho,rmse=np.sqrt(L.mean(0)).tolist(),paired_delta=delta.mean(0).tolist(),paired_se=(delta.std(0,ddof=1)/np.sqrt(trials)).tolist()))
    return rows


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--trials',type=int,default=64);p.add_argument('--output',default='hybrid_results.json');args=p.parse_args()
    verify();rows=run(args.trials)
    for rho in RHO:
        a=np.array([r['rmse'] for r in rows if r['rho']==rho]);print(rho,np.round(np.median(a/a[:,[0]],axis=0),3))
    a=np.array([r['rmse'] for r in rows]);q=a/a[:,[0]];print('wins',np.sum(q<1-1e-10,axis=0),'median',np.round(np.median(q,axis=0),4),'worst',np.round(q.max(0),3))
    for r in rows:
        if r['phi']==.85 and r['m']==1536 and r['radius']==4 and r['alignment']=='high':print(r['rho'],np.round(r['rmse'],5),np.round(r['paired_delta'],7),np.round(r['paired_se'],7))
    with open(args.output,'w') as f:json.dump(dict(trials=args.trials,names=['OLS','adaptive .5','oracle .5','adaptive .8','oracle .8'],rows=rows),f,indent=2)
