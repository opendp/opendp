"""Public capped spectral weights, ideal person-level Gaussian simulation."""
import numpy as np
from scipy.optimize import minimize
from alignment import T, lam, B, beta, CAP, data, clip, noise, fit


def optimal(c, r, gamma):
    """Solve sum c*(h-r)_+ = gamma, return max-normalized weights."""
    c,r=np.asarray(c),np.asarray(r)
    ix=np.argsort(r); c,r=c[ix],r[ix]
    h=(gamma+np.cumsum(c*r))/np.cumsum(c)
    k=np.flatnonzero(h<=np.r_[r[1:],np.inf])[0]
    return np.minimum(1,h[k]/np.asarray(r)[np.argsort(ix)])


def proxy(c,r,w,gamma):
    return (np.sum(c*r*w*w)+gamma*np.max(w)**2)/(c@w)**2


def verify():
    rng=np.random.default_rng(770)
    worst=0.
    for _ in range(100):
        c=np.exp(rng.normal(size=7)); r=np.exp(rng.normal(size=7)); gamma=10**rng.uniform(-3,2)
        w=optimal(c,r,gamma); q=proxy(c,r,w,gamma)
        # Independent convex epigraph problem, normalize c@w=1.
        z=minimize(lambda z:np.sum(c*r*z[:-1]**2)+gamma*z[-1]**2,
                   np.r_[w/(c@w),1/(c@w)],method='SLSQP',bounds=[(0,None)]*8,
                   constraints=[{'type':'eq','fun':lambda z:c@z[:-1]-1},
                                {'type':'ineq','fun':lambda z:z[-1]-z[:-1]}],
                   options={'ftol':1e-12,'maxiter':300})
        assert z.success, z.message
        worst=max(worst,abs(q-z.fun)/q)
    assert worst<1e-7
    print('100 convex optimizer checks, maximum relative discrepancy',worst)


def run(trials=96):
    print('methods: OLS, GLS, capped (oracle public), capped (beta_ref=0)')
    names=['flat','low','high']; budgets=[.1,1.,10.,100.]
    for name in names:
        c=np.ones(T-1)
        if name=='low':c[0]=12
        if name=='high':c[-1]=12
        c*=T/c.sum()
        for G in [32,256,1024]:
            m=G*CAP # public planning size, not a private observed count
            for factor in [2.5,4.]:
                R=factor*np.sqrt(T)
                weights=[]; proxies=[]
                for rho in budgets:
                    gamma=(.5+beta[1]**2)*R**4/(2*rho*m)
                    ww=[np.ones_like(lam),lam.min()/lam,optimal(c,lam,gamma),optimal(c,lam,.5*R**4/(2*rho*m))]
                    weights.append(ww); proxies.append([proxy(c,lam,w,gamma) for w in ww])
                weights=np.asarray(weights); proxies=np.asarray(proxies)
                loss=np.zeros((trials,len(budgets),4)); rawloss=loss.copy(); shift=loss.copy(); noise_shift=loss.copy(); clips=[]
                for j in range(trials):
                    raw=data(71000+j,G,name); Z,f=clip(raw,R); clips.append(f)
                    # Work in shared eigenbasis; one 2x2 symmetric Gram per mode, kept internal.
                    def per_mode(z):
                        u=B.T@z[:,:,[1,3]]
                        return np.einsum('ija,ijb->jab',u,u)
                    rawM=per_mode(raw); M=per_mode(Z)
                    e=noise(np.random.default_rng(81000+j),2)
                    for i,rho in enumerate(budgets):
                        for l,w in enumerate(weights[i]):
                            Q=np.einsum('j,jab->ab',w,M); Qr=np.einsum('j,jab->ab',w,rawM)
                            b=fit(Q,R**2/np.sqrt(2*rho),e)[0]; bc=fit(Q)[0]; br=fit(Qr)[0]
                            loss[j,i,l]=(b-beta[1])**2; rawloss[j,i,l]=(br-beta[1])**2
                            shift[j,i,l]=(bc-br)**2; noise_shift[j,i,l]=(b-bc)**2
                print(name,G,factor,'clip',round(np.mean(clips),4))
                for i,rho in enumerate(budgets):
                    L=loss[:,i]; d=L[:,2]-L[:,0]
                    print(rho,'rmse',np.round(np.sqrt(L.mean(0)),5).tolist(),'proxy ratio',np.round(proxies[i]/proxies[i,0],4).tolist(),'paired delta/se',round(d.mean(),7),round(d.std(ddof=1)/np.sqrt(trials),7),'raw/clip/noise capped',np.round(np.sqrt([rawloss[:,i,2].mean(),shift[:,i,2].mean(),noise_shift[:,i,2].mean()]),5).tolist(),'wmin',round(weights[i,2].min(),4),flush=True)

if __name__=='__main__': verify();run()
