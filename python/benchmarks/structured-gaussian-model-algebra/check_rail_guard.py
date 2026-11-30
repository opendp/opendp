import itertools
import numpy as np
from scipy.special import logsumexp

# Exhaustive small-carrier check: final pre-noise clamp and post-noise clamp.
# The guard never accepts a saturated query if every noise coordinate is < r.
lo, hi = -7, 9
clip = lambda x: min(hi, max(lo, x))
checks = accepted = 0
for r in range(1, 9):
    for k, j in itertools.product(range(-25, 26), range(-25, 26)):
        y = clip(clip(k) + j)
        if lo+r <= y <= hi-r and abs(j)<r:
            assert lo < k < hi
            assert y == k+j
            accepted += 1
        checks += 1
print('exhaustive scalar cases', checks, 'guard and small-noise accepted', accepted)

# For ideal lattice noise, bound the chance of accepting a pre-clamped query.
# Numerical mass sums are diagnostics only; truncation is at 20 scales.
maxratio=0.; cases=0
for t in [.2,.5,1.,2.,5.,10.]:
    L=max(40,int(np.ceil(20*t)))
    J=np.arange(-L,L+1); logp=-J*J/(2*t*t); logp-=logsumexp(logp)
    for r in range(1,9):
        for k in [-100,lo-1,lo,hi,hi+1,100]:
            y=np.clip(np.clip(k,lo,hi)+J,lo,hi)
            logprob=logsumexp(logp[(y>=lo+r)&(y<=hi-r)])
            logbound=-r*r/(2*t*t)
            maxratio=max(maxratio,np.exp(logprob-logbound))
            assert logprob<=logbound+1e-12
            cases+=1
print('lattice tail cases',cases,'max accept probability / one-sided bound',maxratio)

# Example r chosen from a public union-bound allowance, no private size/range test.
m=42; t=10**7; alpha=.001
r=int(np.ceil(t*np.sqrt(2*np.log(2*m/alpha))))
print('illustrative guard integer units',r,'tail allowance',2*m*np.exp(-r*r/(2*t*t)))
