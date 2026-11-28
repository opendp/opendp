"""Ideal Gaussian cohort contrast inference; NumPy only."""
import numpy as np

ALPHA = .05
LAMBDAS = np.array([.025, .05, .1, .2, .35, .45])


def covariance(T, rho, reusable):
    # Normalized centered trajectory, or scalar contrast x in [-1,1].
    k = T - 1 if reusable else 1
    w2 = (T - (T % 2) / T) / 2 if reusable else 1.
    v = np.array([1., 0., -w2])
    return 3 / (2 * rho) * (np.diag([1., w2, w2*w2]) - 2*np.outer(v, v)/(1+2*(1+k)))


def exponent_coefficients(stats, Sigma, hoeffding):
    # l(mu)=l0 + l1*mu + l2*mu^2; return coefficients of l^T stats - l^T Sigma l / 2.
    B = len(stats)
    lam = np.repeat(LAMBDAS, 2)
    qlam = lam * np.tile([-1., 1.], len(LAMBDAS))
    c = np.zeros_like(lam) if hoeffding else (-np.log1p(-2*lam)-2*lam)/4
    l = np.zeros((len(lam), 3, 3))
    l[:, 0, 0] = -lam**2/2 if hoeffding else 0
    l[:, 0, 1] = qlam
    l[:, 0, 2] = -c
    l[:, 1, 0] = -qlam
    l[:, 1, 1] = 2*c
    l[:, 2, 0] = -c
    coef = np.zeros((B, len(lam), 5))
    coef[:, :, :3] = np.einsum('bi,aji->baj', stats, l)
    for i in range(3):
        for j in range(3):
            coef[:, :, i+j] -= .5*np.einsum('ai,ij,aj->a', l[:,i], Sigma, l[:,j])
    return coef


def logmeanexp(v, axis):
    m = v.max(axis=axis, keepdims=True)
    return np.squeeze(m,axis=axis)+np.log(np.exp(v-m).mean(axis=axis))


def e_interval(stats, Sigma, hoeffding, cells=160):
    # Outer enclosure of continuous acceptance set, not merely grid inversion.
    # For each exponent polynomial use midpoint value minus Taylor absolute bound.
    coef = exponent_coefficients(stats, Sigma, hoeffding)
    edges = np.linspace(-1, 1, cells+1)
    x = (edges[:-1]+edges[1:])/2
    h = 1/cells
    p = np.stack([x**i for i in range(5)])
    val = coef @ p
    derivative = coef[:,:,1:] @ (np.arange(1,5)[:,None]*p[:4])
    second = coef[:,:,2:] @ (np.array([1,3,6])[:,None]*p[:3])
    third = coef[:,:,3:] @ (np.array([1,4])[:,None]*p[:2])
    lower = val - h*np.abs(derivative) - h*h*np.abs(second) - h**3*np.abs(third) - h**4*np.abs(coef[:,:,4,None])
    accept = logmeanexp(lower,axis=1) <= np.log(2/ALPHA)
    lo = np.min(np.where(accept,edges[:-1],np.inf),axis=1)
    hi = np.max(np.where(accept,edges[1:],-np.inf),axis=1)
    # Empty acceptance set: explicitly retain empty (lo>hi).
    return lo,hi


def wald_interval(stats_g, stats_c, Sigma, correct):
    def one(stats):
        n = np.maximum(stats[:,0],1.)
        mean = np.clip(stats[:,1]/n,-1,1)
        var = np.maximum(stats[:,2]/n-mean**2,0)/n
        if correct:
            jac = np.column_stack([-mean/n,1/n,np.zeros(len(n))])
            var += np.einsum('bi,ij,bj->b',jac,Sigma,jac)
        return mean,var
    mg,vg = one(stats_g); mc,vc = one(stats_c)
    half = 1.95996398454*np.sqrt(vg+vc)
    return np.maximum(-2,mg-mc-half),np.minimum(2,mg-mc+half)


def concentration_interval(stats, Sigma):
    # Per-cohort failure <= .025: .005 upper count, .02 two-sided residual.
    N = stats[:,0]; S = stats[:,1]
    upper = np.maximum(N+2.5758293035489004*np.sqrt(Sigma[0,0]),0.)
    v = Sigma[0,0]+Sigma[1,1]+2*abs(Sigma[0,1])
    radius = np.sqrt(2*(upper+v)*np.log(2/.02))
    safe = np.where(N!=0,N,1.)
    center = S/safe; half = radius/np.abs(safe)
    lo = np.where(N!=0,np.maximum(-1,center-half),np.where(abs(S)<=radius,-1.,np.inf))
    hi = np.where(N!=0,np.minimum(1,center+half),np.where(abs(S)<=radius,1.,-np.inf))
    return lo,hi


def sample_stats(rng, n, reps, mu, amp, p):
    count = rng.integers(max(2,n//2), n+n//2+1, size=reps)
    plus = rng.binomial(count,p)
    a,b = mu-amp*p,mu+amp*(1-p)
    assert -1<=a<=b<=1
    return np.column_stack([count,(count-plus)*a+plus*b,(count-plus)*a*a+plus*b*b])


def run():
    rng=np.random.default_rng(84723)
    rows=[]; reps=400
    for T in [4,16,64]:
        for n in [25,100,400]:
            for rho in [.25,2.]:
                for regime,amp,p in [('low',.3,.5),('high',1.4,.5),('skew',.9,.15)]:
                    g=sample_stats(rng,n,reps,.2,amp,p)
                    c=sample_stats(rng,n,reps,-.2,amp,p)
                    Ng=rng.normal(size=g.shape); Nc=rng.normal(size=c.shape)
                    for reusable in [False,True]:
                        Sigma=covariance(T,rho,reusable); L=np.linalg.cholesky(Sigma)
                        G=g+Ng@L.T; C=c+Nc@L.T
                        intervals={}
                        for name,flag in [('wald',False),('wald_dp',True)]:
                            intervals[name]=wald_interval(G,C,Sigma,flag)
                        gl,gh=concentration_interval(G,Sigma); cl,ch=concentration_interval(C,Sigma)
                        intervals['concentration']=(np.where((gl<=gh)&(cl<=ch),gl-ch,np.inf),np.where((gl<=gh)&(cl<=ch),gh-cl,-np.inf))
                        for name,flag in [('hoeffding',True),('variance_e',False)]:
                            gl,gh=e_interval(G,Sigma,flag); cl,ch=e_interval(C,Sigma,flag)
                            intervals[name]=(np.where((gl<=gh)&(cl<=ch),gl-ch,np.inf),np.where((gl<=gh)&(cl<=ch),gh-cl,-np.inf))
                        for name,(lo,hi) in intervals.items():
                            width=np.maximum(hi-lo,0.)
                            rows.append((T,n,rho,regime,reusable,name,np.mean((lo<=.4)&(.4<=hi)),np.mean(width),np.mean(width>=3.999999),np.mean(lo>hi)))
    print('configurations',len(rows)//5,'intervals',len(rows)*reps)
    for reuse in [False,True]:
        for name in ['wald','wald_dp','concentration','hoeffding','variance_e']:
            vals=np.array([r[6:] for r in rows if r[4]==reuse and r[5]==name]);
            print('reusable',reuse,name,'avg cov,width,full,empty',np.round(vals.mean(axis=0),5),'min cov',vals[:,0].min())
        for T in [4,16,64]:
            for n in [25,400]:
                vals=np.array([r[6:] for r in rows if r[4]==reuse and r[5]=='variance_e' and r[0]==T and r[1]==n]);
                print('variance_e',reuse,T,n,np.round(vals.mean(axis=0),4))
    import json
    with open('cluster_results.json','w') as f: json.dump(dict(reps=reps,columns=['T','n','rho','regime','reusable','method','coverage','width','full','empty'],rows=rows),f,indent=2)


if __name__=='__main__': run()
