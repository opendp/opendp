# Continuous conservative projection of cluster confidence sets

Research only; postprocessing of the projected second-moment release
from [multivariate cluster regression](../multivariate-cluster/README.md).
No new privacy budget. Fixed public cluster count n, independent clusters
with mean-zero scores at the true coefficient, bounded augmented observations,
and public coefficient ball ||beta||<=R0 (R0=1 in the experiment).
Within-cluster serial dependence is permitted. All statistical guarantees
are in ideal real arithmetic; this is not a certified numerical solver.

## Fixed-bet e-test

Use the previous compact release, consisting of the noisy mean Gram G
and the projected second moment of svec(M). Decode the latter to noisy
coordinate-score quadratic forms Q_i, so for v=(-beta,1),

    S_i = (G v)_i,     q_i = v^T Q_i v.

The score coefficient in the mean svec coordinates has squared norm
g_i=(||v||^2+beta_i^2)/2. The full quadratic coefficient is svec(s_i s_i^T).
Its squared norm is g_i^2 and its inner product with the trace direction
is g_i. The projected release preserves both. If m=(d+1)(d+2)/2,
the variance of the noisy score square is vq*m/(1+m)*g_i^2,
where vq is the pre-amplification isotropic noise variance. Score noise
has variance vm*g_i and is independent of the second-moment noise.

For ease of projection use a *different* e-test from the previous study:
six candidate-independent positive bets l_j and both signs, with common
public bound R=(sqrt(1+R0^2)+R0)/2 on the absolute cluster score.
Let k_j=(-log(1-l_j R)-l_j R)/R^2. The bet locations depend on
public n, vm and six public variance scales. For each i,j the two log
e-values are

    +/- n*l_j*S_i - p_ij(beta),
    p_ij = n*k_j*q_i + n^2/2*(l_j^2*vm*g_i
                              + k_j^2*vq*m/(1+m)*g_i^2).

The Gaussian correction accounts for both score and squared-score noise;
negative noisy q_i need not be clipped. Average all 2*d*6 e-values.
Under the stated model this mixture has expectation <=1 at the true
beta. Inversion at 1/alpha gives a joint confidence set C inside the
public coefficient ball, with coverage >=1-alpha. The changed bet grid
means prior candidate-adaptive e-test benchmark widths are not directly
comparable.

## Outer-box iteration

Initialize a box B=[-R0,R0]^d containing C. For box midpoint h and
half-width r, write v0=(-h,1). A uniform upper bound on q_i for all
beta in B is

    q_i(v0) + 2*abs((Q_i v0)_X)^T r + r^T abs(Q_i,XX) r.

This is a quadratic expansion with entrywise absolute values, valid
even for indefinite noisy Q_i. Also independently upper bound on
the public ball using Q_i,yy + 2 R0 ||Q_i,Xy|| +
R0^2 max(0,lambda_max(Q_i,XX)). Take the minimum of these bounds.
Upper bound g_i using the coordinate maxima of abs(beta) in B and
the public norm bound. The penalty p_ij is increasing in q_i and g_i;
these yield upper bounds P_ij for all candidates in B intersect ball.

If a candidate is accepted, each one-sign, one-coordinate partial
sum of e-values is at most J/alpha, where J=2*d*6 is the total number
of mixture components. Since P_ij >= p_ij, it follows that

    sum_j exp(n*l_j*abs(S_i) - P_ij) <= J/alpha.

The left side is monotone in abs(S_i). Bound its inverse from above
using bisection, starting with upper bracket
min_j[(log(J/alpha)+P_ij)/(n*l_j)] and lower bracket obtained by
subtracting log(6) from the numerator's threshold. Thus the accepted
parameters satisfy linear strips

    |G_Xy - G_XX beta|_i <= U_i.

A negative upper bound is possible if the set in the box is empty;
the implementation conservatively retains the previous box on a
numerically inconsistent update. It does not certify emptiness.

Intersect the strips with the current box and tighten its coordinate
bounds by linear optimization. Do not trust a local optimizer's
objective or even require the LP dual residual to be zero.
For constraints A beta<=b and ANY y>=0,

    c^T beta <= y^T b + support_B(c-A^T y).

This elementary inequality provides a certificate for every proposed
contrast c. Here support_B(z)=sum max(z_i lo_i,z_i hi_i).
Use HiGHS only to propose dual multipliers, clip them to nonnegative,
and evaluate the right side directly. On solver failure use the
unchanged box support instead. Intersect new bounds with the old box.
Repeat at most eight rounds, stopping when the largest update is small.
By induction every box contains C (in real arithmetic). Arbitrary
data-dependent iteration and stopping are postprocessing of the same
fixed confidence set: no repeated statistical testing or multiplicity
adjustment is needed. The returned coordinate intervals cover the
whole true coefficient vector simultaneously with probability >=.95.
For a general public contrast c, use the same support certificate
with the final strips rather than holding nuisance coefficients fixed.

The implementation evaluates eigenvalues, bisection, and dual bounds
in floating point, and adds an ad hoc 1e-10 padding to coordinate bounds.
This is not a formal outward-rounding certificate; numerical error
must be addressed before relying on the guarantee in production.
The relaxation can remain wide or return the entire public box; no
claim of exact projection, convexity of C, or a polynomial bound on
the cost of exact nonconvex inversion. Each fixed number of rounds
uses only 2*d small LPs per round instead of a parameter grid.

## Pilot

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m pytest -q
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python projection.py --reps 4

Three tests passed: exact decoding of projected moments, uniform
penalty bounds on sampled candidates, dual-support inequality and
containment of accepted sampled candidates. Pilot seed 518214.
36 configurations, 4 paired replicates each, 144 private releases
on 72 independently simulated datasets. d=2,4,8; n=512,2048,8192;
rho=.25,2; within-cluster Markov residual persistence phi=0,.9,
32 observations per cluster, feature norm scale .6; same model
family as the previous study. Public budget split .75 for G,
.25 for projected second moments. All methods use the same release.
For d=2 only, compare an 81-by-81 grid (step .025) restricted to
the public unit ball, using the *same* fixed-bet mixture. Every
accepted grid point was contained in the iterated outer box.
The grid hull is not an exact continuous projection or coverage
certificate. The table reports medians of configuration medians
of first-coordinate hull widths:

| d | n | One round | Iterated outer box | Accepted grid hull |
|---:|---:|---:|---:|---:|
| 2 | 512 | .9122 | .6114 | .4187 |
| 2 | 2048 | .4194 | .1382 | .1125 |
| 2 | 8192 | .1847 | .0548 | .0250 |
| 4 | 512 | 1.5047 | 1.5035 | — |
| 4 | 2048 | .5728 | .3064 | — |
| 4 | 8192 | .2244 | .1081 | — |
| 8 | 512 | 2.0000 | 2.0000 | — |
| 8 | 2048 | .9858 | .9688 | — |
| 8 | 8192 | .3627 | .1911 | — |

All 144 releases accepted the true parameter and the boxes contained
the entire true vector. This small pilot cannot estimate coverage
reliably or establish utility on broader datasets. A larger 16-replicate
sweep exceeded the available execution limit; only the completed
four-replicate pilot is reported. The script regenerates results.json
(not checked in). NumPy 2.3.5, SciPy 1.17.0.

## Decision

Use the outer-box method as a conservative continuous nuisance-projection
reference; unlike an exhaustive grid it can work with eight or more
regressors, but its interval widths and runtime need stronger validation.
In weakly identified problems it can provide little information.
Potential follow-up: tighter joint convex relaxations of the mixture,
public contrast-specific bounds, stress tests with correlated designs,
near-singular bread, and numeric certificates with directed rounding.
Do not introduce a public inference API or keep tuning this pilot
without a substantive comparison on broader model families. Single-series
HAC remains a distinct problem.
