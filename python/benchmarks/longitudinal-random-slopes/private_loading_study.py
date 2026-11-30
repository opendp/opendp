"""TASK-002: private-loading pair composite score vs compact moments.
Research only; NumPy, known mean and residual variance; whole-person add/remove.
"""
import itertools
import json
import numpy as np

N=32
R=5.
SIZES=np.array([4,8,16,32])


def design(rng,n,kind):
    if kind=='dense':
        return rng.uniform(.4,1,n)*rng.choice([-1,1],n)
    return rng.choice([0.,.1,1.],n,p=[.5,.4,.1])*rng.choice([-1,1],n)


def upper_score(c):
    # For t=x_i^2+x_j^2 in [0,2], score in [-2R^2*t/(1+c*t)^2, t/(1+c*t)].
    t=2. if c==0 else min(2.,1/c)
    lo=-2*R**2*t/(1+c*t)**2
    hi=2/(1+2*c)
    # ordered distinct pair sum / n: sufficient interval via nonnegative weights
    return max(max(abs(2*n*lo-(n-1)*hi),abs(2*n*hi-(n-1)*lo))/(n+1) for n in range(1,N))


def score_kernel(c,t,v):
    return t/(1+c*t)-v**2/(1+c*t)**2


def precondition(c,kind):
    # Public reference discrete quadrature; independent product design law.
    if kind=='dense':
        h=np.linspace(.4,1,101)**2; p=np.ones(len(h))/len(h)
    else:
        h=np.array([0.,.01,1.]); p=np.array([.5,.4,.1])
    t=h[:,None]+h[None,:]
    return np.sum(p[:,None]*p[None,:]*(t/(1+c*t))**2)


def trial(rng,groups,rho,c,kind):
    sz=rng.choice(SIZES,groups); n=sz.sum(); x=design(rng,n,kind)
    y=x*np.repeat(rng.normal(scale=np.sqrt(c),size=groups),sz)+rng.normal(size=n)
    z=np.clip(y,-R,R)/R; h=x*x; a=x*z
    starts=np.r_[0,np.cumsum(sz)[:-1]]; s=np.add.reduceat(a,starts); sh=np.add.reduceat(h,starts)
    # Known residual variance one: E[sum h*(z^2-1/R^2)] = c/R^2 sum h^2.
    # And E[cross(a)] = c/R^2 cross(h). All four quantities are private.
    J=np.sum(h*(z*z-1/R**2)); H2=h@h
    A=np.sum((s*s-np.add.reduceat(a*a,starts))/sz)
    C=np.sum((sh*sh-np.add.reduceat(h*h,starts))/sz)
    raw=np.array([J,H2,A,C],float)
    # Marginal signed numerator abs <= 1, H2 <=1, A <=3, C <=1.
    # C nonnegative distinct-pair scatter of h in [0,1] has abs change <=1.
    # Use public diagonal scales; choose normalized coordinate sensitivity (1,1,3,1).
    d=np.array([1.,1.,3.,1.]); sd=d*2/np.sqrt(rho) # half budget: sqrt(4/(2*(rho/2)))
    first=raw+rng.normal(size=4)*sd; second=raw+rng.normal(size=4)*sd
    def fit(m,noise_sd):
        j,h2,a,cross=m; h2=max(1,h2); cross=max(1,cross)
        # first-pass ratio with numerator variance weights, then denominator noise included.
        v=np.array([j,a]); b=np.array([h2,cross]); ss=noise_sd[[0,2]]**2
        p=np.clip(np.sum(b*v/ss)/np.sum(b*b/ss),0,8/R**2)
        ss=ss+p*p*noise_sd[[1,3]]**2
        return np.clip(R**2*np.sum(b*v/ss)/np.sum(b*b/ss),0,8)
    pilot=fit(first,sd); full=fit((first+second)/2,sd/np.sqrt(2))
    # Pair composite score includes marginal information, unlike cross-only moment.
    # Compute pair arrays with vectorized packed upper triangles, group weights 2/n.
    ti=[]; vi=[]; vr=[]; wi=[]
    for k,st in zip(sz,starts):
        i,j=np.triu_indices(k,1); xx=x[st:st+k]; yy=z[st:st+k]*R
        ti.append(xx[i]**2+xx[j]**2); vi.append(xx[i]*yy[i]+xx[j]*yy[j]); yr=y[st:st+k]; vr.append(xx[i]*yr[i]+xx[j]*yr[j]); wi.append(np.full(len(i),2/k))
    t=np.concatenate(ti); v=np.concatenate(vi); vraw=np.concatenate(vr); w=np.concatenate(wi)
    score=np.dot(w,score_kernel(pilot,t,v))
    # Public design/size law; estimate group count from the first noisy H2.
    eh2=(1-.4**5)/(5*.6) if kind=='dense' else .10004
    ng=max(1.,first[1]/(eh2*SIZES.mean()))
    info=max(1.,ng*(SIZES.mean()-1)*precondition(pilot,kind))
    bound=upper_score(pilot)
    draw=rng.normal()
    noisy=score+draw*bound/np.sqrt(rho)
    def step(s): return np.clip(pilot-np.clip(s/info,-2.,2.),0,8)
    private=step(noisy); nonprivate=step(score)
    # Bounded characteristic-function score on raw residuals; no outcome clipping.
    k0=np.exp(-.5); weight=t/(1+pilot*t)
    arg=np.divide(vraw,np.sqrt(t*(1+pilot*t)),out=np.zeros_like(t),where=t>0)
    cs=np.dot(w,weight*(np.cos(arg)-k0))
    lo=-(1+k0)*2/(1+2*pilot); hi=(1-k0)*2/(1+2*pilot)
    cb=max(max(abs(2*n*lo-(n-1)*hi),abs(2*n*hi-(n-1)*lo))/(n+1) for n in range(1,N))
    ci=max(1.,.5*k0*info)
    def cstep(s): return np.clip(pilot-np.clip(s/ci,-2.,2.),0,8)
    cosine=cstep(cs+draw*cb/np.sqrt(rho)); noiseless_cosine=cstep(cs)
    # Fixed-shape full likelihood at the pilot, diagnostic only, unprivatized.
    hi=np.add.reduceat(h,starts); bi=np.add.reduceat(x*z*R,starts)
    fs=np.sum(hi/(1+pilot*hi)-bi**2/(1+pilot*hi)**2)
    fi=max(1.,np.sum((hi/(1+pilot*hi))**2))
    exact_step=np.clip(pilot-np.clip(fs/fi,-2.,2.),0,8)
    return dict(compact=(full-c)**2,pilot=(pilot-c)**2,pair=(private-c)**2,
                noiseless_pair=(nonprivate-c)**2,noiseless_full=(exact_step-c)**2, cosine=(cosine-c)**2,noiseless_cosine=(noiseless_cosine-c)**2,cosine_radius=cb,
                clip=np.mean(np.abs(y)>R),radius=bound,pilot_value=pilot)


def main(reps=24):
    rng=np.random.default_rng(291126); results=[]
    for groups,rho,c,kind in itertools.product([32,256],[.5,4.],[0.,.05,2.],['dense','sparse']):
        runs=[trial(rng,groups,rho,c,kind) for _ in range(reps)]
        results.append(dict(groups=groups,rho=rho,c=c,kind=kind,**{k:float(np.mean([r[k] for r in runs])) for k in runs[0]}))
    for field,vals in [('c',[0.,.05,2.]),('kind',['dense','sparse']),('groups',[32,256])]:
        for val in vals:
            rr=[r for r in results if r[field]==val]
            print(field,val,[(k,round(float(np.median([r[k]/max(r['compact'],1e-30) for r in rr])),5)) for k in ['pilot','pair','cosine','noiseless_pair','noiseless_cosine','noiseless_full']], 'radii',np.mean([r['radius'] for r in rr]),np.mean([r['cosine_radius'] for r in rr]))
    print('wins pair, cosine',sum(r['pair']<r['compact'] for r in results),sum(r['cosine']<r['compact'] for r in results),'/',len(results),'clip',np.mean([r['clip'] for r in results]))
    with open('private_loading_results.json','w') as f: json.dump(results,f,indent=2)

if __name__=='__main__':
    import sys
    main(int(sys.argv[1]) if len(sys.argv)>1 else 24)
