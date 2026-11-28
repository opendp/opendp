"""Exact score-test inversion for bounded scalar conditional-mean regression.
Synthetic fixed-design, fixed-count, no intercept. Ideal Gaussian sampling.
"""
import itertools,json
from pathlib import Path
import numpy as np
from scipy.stats import norm


def invert(g,c,U,vg,vc,alpha):
    # (c-g*b)^2 <= k²*(U+vc+vg*b²), since Gaussian noises independent.
    k2=2*np.log(2/alpha)
    A=g*g-k2*vg; B=-2*g*c; C=c*c-k2*(U+vc)
    disc=B*B-4*A*C
    bounded=(A>0)&(disc>=0)
    empty=(A>0)&(disc<0)
    width=np.full_like(g,np.inf);width[empty]=0
    width[bounded]=np.sqrt(disc[bounded])/A[bounded]
    return A,B,C,width,empty


def main():
    rng=np.random.default_rng(812306); rows=[]; reps=4000; alpha=.05; gamma=.005
    for n,rho,rms,beta in itertools.product((128,512,2048),(.1,1.,8.),(.03,.1,.4),(0.,.6)):
        x=np.clip(rng.normal(size=n)*rms,-1,1); G=x@x
        # Rademacher outcome with exact conditional mean beta*x.
        y=(rng.random((reps,n))<(1+beta*x)/2)*2.-1
        C=y@x; vg=1/rho; vc=2/rho
        g=G+rng.normal(scale=np.sqrt(vg),size=reps); c=C+rng.normal(scale=np.sqrt(vc),size=reps)
        U=np.clip(g+norm.ppf(1-gamma)*np.sqrt(vg),0,n)
        result=[]
        for upper,a in [(np.full_like(g,n),alpha),(U,alpha-gamma)]:
            A,B,K,width,empty=invert(g,c,upper,vg,vc,a)
            covered=(A*beta**2+B*beta+K<=0)
            finite=np.isfinite(width)
            result.append(dict(coverage=float(np.mean(covered)),unbounded=float(np.mean(~finite)),empty=float(np.mean(empty)),median_finite_width=float(np.median(width[finite])) if np.any(finite) else None))
        # Comparison: plug-in delta interval using a public spectral floor.
        gp=np.maximum(g,norm.ppf(.95)*np.sqrt(vg)); bhat=c/gp
        sig2=np.clip((n-2*bhat*c+bhat*bhat*g)/(n-1),0,1)
        se=np.sqrt(sig2/gp+(vc+bhat*bhat*vg)/gp**2)
        width=2*norm.ppf(.975)*se
        result.append(dict(coverage=float(np.mean(abs(bhat-beta)<=width/2)),unbounded=0.,empty=0.,median_finite_width=float(np.median(width))))
        rows.append(dict(n=n,rho=rho,rms=rms,actual_rms=float(np.sqrt(G/n)),beta=beta,methods=result))
    out=dict(replicates=reps,configurations=len(rows),fits=reps*len(rows),methods=['public_n_score','private_gram_upper_score','delta'],rows=rows)
    Path(__file__).with_name('score-results.json').write_text(json.dumps(out,indent=2)+'\n')
    for rms in (.03,.1,.4):
        sub=[r for r in rows if r['rms']==rms]
        print(rms,[(float(np.mean([r['methods'][j]['coverage'] for r in sub])),float(np.mean([r['methods'][j]['unbounded'] for r in sub])),float(np.median([r['methods'][j]['median_finite_width'] for r in sub if r['methods'][j]['median_finite_width'] is not None]))) for j in range(3)])
    print('min coverage', [min(r['methods'][j]['coverage'] for r in rows) for j in range(3)])

if __name__=='__main__':main()
