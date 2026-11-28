"""Just-identified scalar IV: bounded conditional moment, fixed public n."""
import itertools,json
from pathlib import Path
import numpy as np
from scipy.stats import norm
from score_inference import invert


def main():
    rng=np.random.default_rng(376291); rows=[]; reps=4000; beta=.5
    # z=+-1, x=strength*z+.35*u, y=beta*x+.25*u+.2*e.
    # u,e independent Rademacher; E[z*(y-beta*x)|z]=0, |error|<=.45.
    for n,rho,strength in itertools.product((128,512,2048),(.1,1.,8.),(.005,.03,.15,.5)):
        z=rng.choice([-1.,1.],size=n)
        # Sum of z*u and z*e are independent Rademacher sums conditional on z.
        u=2*rng.binomial(n,.5,size=reps)-n; e=2*rng.binomial(n,.5,size=reps)-n
        B=n*strength+.35*u; C=beta*B+.25*u+.2*e
        # Per replacement sensitivity squared 8 for (zx,zy) in [-1,1]^2.
        v=4/rho; b=B+rng.normal(scale=np.sqrt(v),size=reps); c=C+rng.normal(scale=np.sqrt(v),size=reps)
        # Conservative Hoeffding proxy and sharper public model proxy via
        # independence of u,e, each a centered Rademacher with known scales.
        losses=[]
        for U in (n*.45**2,n*(.25**2+.2**2)):
            A,L,K,width,empty=invert(b,c,U,v,v,.05)
            finite=np.isfinite(width)
            losses.append(dict(coverage=float(np.mean(A*beta**2+L*beta+K<=0)),unbounded=float(np.mean(~finite)),median_finite_width=float(np.median(width[finite])) if np.any(finite) else None))
        # Oracle sampling variance for a favorable comparison to Wald.
        bhat=c/b; se=np.sqrt(n*(.25**2+.2**2)+v*(1+bhat*bhat))/abs(b)
        losses.append(dict(coverage=float(np.mean(abs(bhat-beta)<=norm.ppf(.975)*se)),unbounded=0.,median_finite_width=float(np.median(2*norm.ppf(.975)*se))))
        rows.append(dict(n=n,rho=rho,strength=strength,methods=losses))
    out=dict(configurations=len(rows),replicates=reps,fits=len(rows)*reps,methods=['bounded_error_score','known_proxy_score','oracle_variance_wald'],rows=rows)
    Path(__file__).with_name('iv-results.json').write_text(json.dumps(out,indent=2)+'\n')
    for s in (.005,.03,.15,.5):
        a=[r for r in rows if r['strength']==s]
        print(s,[(float(np.mean([r['methods'][j]['coverage'] for r in a])),float(np.mean([r['methods'][j]['unbounded'] for r in a])),float(np.median([r['methods'][j]['median_finite_width'] for r in a if r['methods'][j]['median_finite_width'] is not None]))) for j in range(3)])
    print('min coverage',[min(r['methods'][j]['coverage'] for r in rows) for j in range(3)])

if __name__=='__main__':main()
