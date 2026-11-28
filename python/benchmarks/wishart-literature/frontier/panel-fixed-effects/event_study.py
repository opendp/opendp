"""Ideal Gaussian complete-panel event-study contrast experiment."""
import numpy as np


def star_opt(k):
    if k == 1:
        return 1., 1.
    j = np.arange(1, k+1, dtype=float)
    a, c = j*(k-j)/k, j*j/k
    candidates = [np.sqrt(a0/((k-1)*c0)) for a0,c0 in zip(a,c) if a0>0]
    candidates += [(a[i]-a[l])/(c[l]-c[i]) for i in range(k) for l in range(i+1,k)
                   if (a[i]-a[l])/(c[l]-c[i])>0]
    r = min(candidates, key=lambda r: max(a+c*r)*(k-1+1/r))
    return r, max(a+c*r)


def star_noise(k, budget, rng, standard):
    r, f = star_opt(k)
    # Actual star differences are 2*R times normalized differences, R=1.
    return 2*np.sqrt(f/budget)*(standard-standard.mean()+standard.mean()/np.sqrt(r))


def contrast(s, anchor):
    return s-s[anchor]


def run():
    rng=np.random.default_rng(17943)
    for k in [1,3,7,15,31,63]:
        r,f=star_opt(k)
        # Centered sensitivity for k+1 periods; star trace of C transformed is 2*k.
        T=k+1; S=T-(T%2)/T
        print('geometry',T,'ratio',r,'risk_vs_center',4*f*(k-1+1/r)/(2*k*S))
        if k<10:
            for bits in range(1<<k):
                x=np.array([(bits>>j)&1 for j in range(k)])
                assert np.sum((x-x.mean())**2)+r*k*x.mean()**2 <= f+1e-9
    rows=[]
    for T in [4,8,16,32]:
        cohorts=[T//4, T//2, 3*T//4, T]
        for n in [25,100,400]:
            for rho in [.25,1.]:
                errors={s:[] for s in ['raw','center','star','hybrid']}
                for _ in range(100):
                    sums=[]; counts=[]
                    for g in cohorts:
                        m=int(rng.integers(max(2,n//2),n+n//2+1)); counts.append(m)
                        time=np.arange(T)
                        base=rng.normal(0,.4,(m,1))+.15*np.sin(time)
                        effects=np.where(time>=g,.15+.025*(time-g),0.) if g<T else 0.
                        z=np.clip(base+effects+rng.normal(0,.18,(m,T)),-1,1)
                        sums.append(z.sum(axis=0))
                    ref=np.array([contrast(sums[i]/counts[i]-sums[-1]/counts[-1],g-1) for i,g in enumerate(cohorts[:-1])])
                    noisy={s:[] for s in errors}
                    b=2*rho*.85
                    for i,g in enumerate(cohorts):
                        anchor=g-1 if g<T else 0
                        N=rng.normal(size=T); nc=max(1.,counts[i]+rng.normal()/np.sqrt(2*rho*.15))
                        raw=sums[i]+np.sqrt(T/b)*N
                        cen=sums[i]+np.sqrt((T-(T%2)/T)/b)*(N-N.mean())
                        idx=np.arange(T)!=anchor
                        star=np.zeros(T); star[idx]=contrast(sums[i],anchor)[idx]+star_noise(T-1,b,rng,N[idx])
                        for s,v in [('raw',raw),('center',cen),('star',star),('hybrid',star if g<T else cen)]:
                            # no clipping of means/contrasts; only shared public count floor.
                            noisy[s].append(v/nc)
                    for s in errors:
                        est=np.array([contrast(noisy[s][i]-noisy[s][-1],g-1) for i,g in enumerate(cohorts[:-1])])
                        errors[s].append(np.mean((est-ref)**2))
                row={s:float(np.mean(e)) for s,e in errors.items()}; rows.append(row)
    for s in ['raw','star','hybrid']:
        ratios=np.array([r[s]/r['center'] for r in rows]); print(s,'median',np.median(ratios),'wins',np.sum(ratios<1),'of',len(rows))
    print('datasets',len(rows)*100,'fits',len(rows)*100*4)

if __name__=='__main__': run()
