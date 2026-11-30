import numpy as np
from scipy.integrate import quad
from scipy.stats import norm

# Exact normal-density L2 difference: symmetrized location vs variance.
for a in [.1, .2, .35, .5]:
    f=lambda x: np.exp(-a*a/2)*np.cosh(a*x)
    g=lambda x: np.exp(a*a*x*x/(2*(1+a*a)))/np.sqrt(1+a*a)
    numerical=quad(lambda x: (f(x)-g(x))**2*norm.pdf(x),-12,12,epsabs=1e-14)[0]
    exact=np.cosh(a*a)+1/np.sqrt(1-a**4)-2*np.exp(a**4/2)
    assert np.isclose(numerical,exact,atol=2e-14)
    print('density',a,'L2 squared',numerical,'ratio to a^8',numerical/a**8)

rng=np.random.default_rng(291133)
# Projected person means: random institutional intercept plus independent person error.
# All statistics use raw outcomes. This is a toy submodel, not Stage A fixture.
w=.8; v=.8; tau=.5; rho_values=[.1,1.,10.]; shifts=[0.,.5,1.5]
reps=200
for G in [32,256]:
    for rho in rho_values:
        sq=np.zeros((len(shifts),2)); paired=np.zeros((len(shifts),reps))
        inv_err=0.
        for j in range(reps):
            ns=rng.integers(4,9,G); idx=np.repeat(np.arange(G),ns); n=len(idx)
            x=rng.normal(0,np.sqrt(tau),G)[idx]+rng.normal(0,np.sqrt(v),n)
            # Pair kernel is invariant to common shift; unordered pairs times 2/n_g.
            pair=0.
            for g in range(G):
                z=x[idx==g]; ph=np.exp(1j*w*z/np.sqrt(2))
                pair+=(abs(ph.sum())**2-len(z))/len(z)
            pair_count=n-G
            # Split rho equally. Radius sqrt(2) for (cos,sin,count), sqrt(10) for (pair,pair_count).
            sig=np.sqrt(2/rho); sigp=np.sqrt(10/rho)
            noise=rng.normal(size=3)*sig; pn=rng.normal(size=2)*sigp
            pc=np.clip((pair+pn[0])/max(1.,pair_count+pn[1]),np.exp(-w*w*4/2),1.)
            vest=-2*np.log(pc)/w**2
            h=np.exp(1j*w*x).sum(); nno=max(1.,n+noise[2]); noisez=noise[0]+1j*noise[1]
            for k,mu in enumerate(shifts):
                # Rotate noise for phase method to expose samplewise invariance;
                # scalar comparator gets identical real standardized draw at all shifts.
                rot=np.exp(1j*w*mu)
                noisy=(h+noisez)*rot
                inv_err=max(inv_err,abs(abs(noisy)-abs(h+noisez)))
                vals=[(h*rot).real+noise[0],abs(noisy)]
                estimates=[]
                for i,m in enumerate(vals):
                    mv=np.clip(m/nno,np.exp(-w*w*4/2),1.)
                    tv=np.clip(-2*np.log(mv)/w**2-vest,0,3)
                    sq[k,i]+=(tv-tau)**2; estimates.append(tv)
                paired[k,j]=(estimates[1]-tau)**2-(estimates[0]-tau)**2
        print('G rho',G,rho,'max phase invariance discrepancy',inv_err)
        for k,mu in enumerate(shifts):
            print(' shift',mu,'RMSE real/phase',np.sqrt(sq[k]/reps),'paired MSE phase-real',paired[k].mean(),'MCSE',paired[k].std(ddof=1)/np.sqrt(reps))
