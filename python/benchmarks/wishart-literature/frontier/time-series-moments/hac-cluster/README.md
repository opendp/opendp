# HAC versus cluster covariance under trajectory privacy

Research only: bounded vector scores, ideal Gaussian arithmetic,
fixed public number n of independent trajectories of common length L,
replacement of an entire trajectory. The covariance target is the
covariance of a trajectory's mean score, not of an individual score.
The experiment uses mean-zero score processes at a fixed parameter,
not fitted regression residuals. No conditional martingale assumption
within a trajectory is required for the cluster covariance estimator.

## Bartlett HAC as a PSD moment

For scores x_t with ||x_t||<=1, and public integer bandwidth parameter
1<=b<=L, use

    H_b = sum_t x_t x_t^T
          + sum_(h=1)^(b-1) (1-h/b) sum_(t=h+1)^L
              (x_t x_(t-h)^T + x_(t-h) x_t^T).

Equivalently zero-pad the score sequence, sum every length-b sliding
window w_t, including both partial ends, and compute

    H_b = (1/b) sum_t w_t w_t^T.

Thus H_b is PSD without eigenvalue clipping. Since the kernel weights
are nonnegative and all pairwise inner products are <=1, the sharp
trace bound is

    tr(H_b) <= L*b - (b^2-1)/3.

A constant unit-vector series attains equality. Write
A_b=H_b/(L*b), c_b=1-(b^2-1)/(3*L*b). Then A_b is PSD with trace
<=c_b. The per-trajectory HAC approximation to the covariance of
the mean score is H_b/L^2=(b/L)*A_b. Under replacement the squared
Frobenius sensitivity of A_b is <=2*c_b^2. Moreover

    ||A-B||_F^2 + (tr(A)-tr(B))^2 <= 2*c_b^2

for PSD A,B with traces <=c_b: use tr(AB)>=0 and maximize
a^2+b^2+(a-b)^2 over a,b in [0,c_b]. (Here a,b denote traces.)
Both bounds are sharp for dimension>=2 by orthogonal constant
unit-vector trajectories. Thus the trace coordinate of the
Frobenius-isometric symmetric encoding may have precision 1+d
instead of 1, leaving traceless noise unchanged. For the mean
of n contributions, multiply sensitivity by 1/n, and for the
HAC covariance target multiply by b/L. Privacy noise scales
approximately as b/L; truncation and taper bias increase when
b is too small for the dependence structure. No independence
of overlapping windows is used in the privacy proof.

For a single protected score event rather than a trajectory,
a conservative bound for the unnormalized H_b is
||delta H_b||_F <= sqrt(2)+4*(b-1): the changed lag-zero outer
product has norm <=sqrt(2), and the off-zero contribution is
delta x*v^T+v*delta x^T where v is the weighted sum of neighboring
scores, ||v||<=b-1. This is not claimed sharp or benchmarked.
It applies to replacing one bounded score, not arbitrary changes
to a fitted parameter or to multiple scores sharing a raw event.

## Cluster covariance without bandwidth selection

Put u_g=(1/L) sum_t x_gt, so ||u_g||<=1, and release the mean
of u_g*u_g^T. If E[u_g]=0, this estimates the average cluster
covariance without truncating any within-cluster dependence.
Independent clusters imply the sampling covariance of their mean
is 1/n times this population target. No stationarity within
clusters is needed. The same PSD trace argument applies with
c=1, giving trace precision 1+d.

There is also an exact joint release of the score mean and
cluster second moment. For a bounded u, the raw encoded
contribution is

    (u, svec(u*u^T)/sqrt(2), sqrt(3/2)*||u||^2).

Its squared replacement sensitivity is exactly 4, equal to
the mean alone. To prove it, let a=||u||^2, b=||v||^2, t=u^T v.
The squared difference is

    a+b-2*t+(a^2+b^2-2*t^2)/2+3*(a-b)^2/2.

At fixed a,b it decreases in t on [-sqrt(a*b),sqrt(a*b)].
With x=sqrt(a), y=sqrt(b), the upper bound is
(x+y)^2*(1+2*(x-y)^2). Put z=x+y in [0,2],
|x-y|<=2-z. Then z^2*(1+2*(2-z)^2)<=4 since
2*z^2*(2-z)<=2+z (use z*(2-z)<=1 and z<=2).
Antipodal unit vectors saturate the bound. This strengthens the
previous free-quadratic-moment construction with an additional
trace observation, which can be fused analytically.

Decode the Gaussian mechanism to give independent mean noise
variance 2/(rho*n^2) per coordinate, and second-moment noise
variance 4/(rho*n^2) on each unit traceless direction and
4/(rho*n^2*(1+3*d)) on the normalized trace direction. The
joint mechanism has half the mean variance of an equal-budget
split, at the price of twice the traceless covariance noise;
its trace noise is smaller for d>1. Do not claim dominance
over all possible allocations. If the mean is unknown, the
second moment must be centered to estimate covariance; this
study focuses on zero-mean scores.

## Experiment

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m pytest -q
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py --reps 64

NumPy 2.3.5, SciPy 1.17.0 environment. Four tests passed:
Bartlett identity/trace bound, sensitivity and noise covariance,
simulation covariance formula, and sharp trace/joint query bounds.
Seed 281996. 72 configurations, 64 replicates, nine mechanisms
per configuration, 41,472 mechanism evaluations. Independent
stationary Markov sign coordinates scaled by 1/sqrt(d), with
lag correlation phi^h. n=64,256,1024; L=32,128; d=2,4;
phi=0,.5,.9; rho=.25,2. The exact covariance of a cluster mean
is I_d times [L+2*sum_(h=1)^(L-1)(L-h)*phi^h]/(L^2*d).
Methods share data and standard Gaussian draws. Separate mean
and covariance releases each use rho/2; the joint release
uses all rho. The covariance estimates are unbiased for their
respective *moment targets* before projection, but HAC targets
are generally biased for the true covariance. PSD projection
is used for illustrative normal intervals only. These intervals
include the known mean privacy-noise variance but are NOT
finite-sample confidence guarantees. This is a fixed-parameter
score experiment; no fitted regression, sandwich bread,
unknown nuisance coefficients or clipping bias analysis.

Median per-configuration covariance MSE ratios relative to
plain split cluster covariance (before PSD projection):

| phi | Bartlett b=1, trace | b=4, trace | b=16, trace | Cluster trace |
|---|---:|---:|---:|---:|
| 0 | .00047 | .00629 | .07461 | .90255 |
| .5 | 1.32146 | .28947 | .15209 | .90091 |
| .9 | 34.81012 | 24.22375 | 6.07570 | .94336 |

Mean empirical coverage of illustrative nominal 95% normal
intervals (first mean coordinate):

| phi | Bartlett b=1, trace | b=4, trace | b=16, trace | Cluster trace | Joint cluster |
|---|---:|---:|---:|---:|---:|
| 0 | .9551 | .9551 | .9570 | .9629 | .9583 |
| .5 | .8867 | .9297 | .9479 | .9538 | .9518 |
| .9 | .6641 | .7669 | .8796 | .9349 | .9355 |

Joint cluster vs split cluster with trace enhancement, median
ratios for covariance MSE / trace MSE / mean interval width:
phi=0: 1.862/.852/.818; phi=.5: 1.830/.863/.858;
phi=.9: 1.424/.951/.946. Joint release improves mean accuracy
but hurts full covariance MSE; narrower intervals alone are
not evidence of better inference. Even the cluster estimates
can undercover with strong persistence. 64 replicates per
configuration are insufficient for precise coverage estimates;
the results are diagnostic, not a default recommendation.
Script regenerates results.json (not checked in).

## Regression integration and decision

For a fixed public candidate coefficient, bounded regression
scores x*(y-x^T beta) can be transformed into HAC or cluster
covariance contributions. For a private fitted coefficient,
condition a second-stage mechanism on the first DP output,
calibrate a public score bound (for instance via a public
coefficient norm bound), and compose privacy costs. If scores
are clipped, the target and sampling assumptions can change.
The estimated bread, coefficient noise and covariance noise
must be incorporated into inference; a private plug-in
sandwich is not automatically valid. General score-dependent
HAC bandwidth selection is still open. A data-dependent
bandwidth must use DP statistics or pay for its selection.

For independent protected trajectories, prioritize cluster
covariance as a bandwidth-free robust reference; Bartlett
smoothing can be much more accurate under short-range
dependence, but substantial truncation bias under persistent
scores makes it unsafe as a universal default. Retain the
analytic joint mean/second-moment construction as a workload
option, not a replacement for all allocations. Next validate
on fitted regression with explicitly accounted coefficient
noise and general dependent-score inference. No production
constructor or numeric certification.
