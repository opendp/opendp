# Capped Poisson quasi-likelihood under addition/removal

2026-11-28. Research only. Correctly specified Poisson conditional mean
and distribution, public integer C>=1, ||x||<=1, public parameter radius
R and normalizer N. No certified arithmetic, production API, or novelty
claim for the statistical quasi-likelihood construction.

## Correct the estimating equation, not the released count

Let Y~Poisson(mu), mu=exp(t), t=x^T theta, and Y_C=min(Y,C).
The clipped conventional Poisson gradient (mu-Y_C)x has expected
bias delta_C(mu)x, where

    delta_C(mu)=E[(Y-C)_+]
      =mu Pr(Y>=C)-C Pr(Y>=C+1).

This is nonnegative and increasing in mu. For a strongly convex
population objective with ridge lambda the difference between the
clipped and unclipped population minimizers on the same convex ball
is at most delta_C(exp(R))/lambda (public normalized per-row
expectation; multiply by n/N for expected sums). This is a worst-case
bound, not the actual coefficient bias direction.

Instead define m_C(mu)=E[Y_C]=mu Pr(Y<=C-2)+C Pr(Y>=C),
with the first probability zero when C=1. The Poisson differentiation
identity d E[f(Y)]/d mu=E[f(Y+1)-f(Y)] gives

    d m_C / d mu = Pr(Y<C),
    d m_C(exp(t))/dt = h_C(mu)=mu Pr(Y<C)
                      =E[Y 1(Y<=C)].

Define B_C(t)=integral_0^t m_C(exp(s)) ds. The loss
B_C(x^T theta)-Y_C*x^T theta is convex and has row score
(m_C(mu)-Y_C)x and Hessian h_C(mu) xx^T. At the true theta the
unregularized score has conditional mean zero. On any finite
public parameter ball, h_C(mu)>0. If E[xx^T] is positive definite,
the population objective is strictly convex and the true parameter
in the ball is its unique unregularized minimizer. Ridge still
induces shrinkage; finite samples and noise still induce error.
Under misspecification, this score targets a different functional
from the original Poisson objective. Correction needs a correctly
specified distribution, not merely a Poisson conditional mean.

This is a quasi-likelihood, not the censored-data likelihood. For
comparison, the exact negative censored log-likelihood gradient
coefficient is mu-y if y<C and -C Pr(Y=C)/Pr(Y>=C) if y=C.
Its sensitivity can still grow as exp(R) for low uncensored counts.
A bounded quasi-score trades potential statistical efficiency for
bounded sensitivity. In the correctly specified scalar prediction
model the Godambe information of the quasi-score is
h_C(mu)^2 / Var(Y_C). The differentiation identity also gives
h_C=Cov(Y_C,Y); Cauchy-Schwarz yields h_C^2/Var(Y_C)<=mu.
For fixed C and mu tending to infinity, Var(Y_C) is asymptotic to
Pr(Y=C-1), h_C to mu*Pr(Y=C-1), so the information is asymptotic to
exp(-mu)*mu^(C+1)/(C-1)!. Thus the corrected score cannot avoid
the loss of identifiability from near-total saturation. Consider
exact censored likelihood and public cap choices as separate
comparators, rather than treating bias correction as a universal win.

## Conditional sensitivity and trust regions

Condition on the previous DP pilot. For norm R0, all t in [-R0,R0]
are attainable at unit row norm for d>=2. Exact score sensitivity
under add/remove is max(m_C(exp(R0)), C-m_C(exp(-R0))) <= C.
Hessian sensitivity is max_{|t|<=R0} h_C(exp(t)) <= min(C,exp(R0)).
The exact joint information-weighted sensitivity for independent
isotropic gradient and Frobenius Hessian blocks is

    max_{|t|<=R0} w_g max(m_C(exp(t))^2,
                         (C-m_C(exp(t)))^2) + w_H h_C(exp(t))^2.

This is a univariate analytic maximum, not necessarily attained at
endpoints. The benchmark deliberately uses separate bounds (not a
grid-calibrated joint mechanism) and splits local rho in proportion
to sqrt(d)*score_bound and sqrt((d+1)/2)*h*curvature_bound, where
h is the public trust radius. This minimizes the separate pointwise
score-noise objective at h. It does not minimize repaired or fitted
risk. For ordinary clipped Poisson use the analogous exact conditional
score bound and curvature bound exp(R0). Both mechanisms condition on
the DP pilot and compose; no raw-data-dependent cap or trust choice.

The third derivative of B_C is h_C(mu)-mu^2 Pr(Y=C-1).
Its absolute value is bounded on the public interval; even globally
a conservative bound is C(C+2), since
mu^2 Pr(Y=C-1)=C(C+1)Pr(Y=C+1). Thus LOCAL.md's local Taylor
score bound applies with the corrected derivative instead of exp(R).
Tighter univariate bounds could improve trust selection, but the
benchmark uses two fixed trust radii.

## Reproduction and observed results

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python poisson.py 3

Executed locally. Initial larger run timed out; reduced gradient
cost by avoiding objective quadrature for gradient-only iterations,
used 20/60 steps instead of 20/80, and completed the above three-repeat
run. 24 configurations (N=256,2048; R=1,3; C=2,5,10; ridge=.005,.05),
72 paired independent datasets, d=3, rho=.5, holdout size 512.
Generate isotropic Gaussian x scaled by 1/sqrt(d) then clip the row
norm; beta norm .9R, correctly specified Poisson counts. Training
counts clipped for both private methods; unmodified test counts.
N is a public normalizer (n=N in simulations), adjacency remains
addition/removal. No realized count used to scale the mechanism.
Exact-objective oracles are numerical nonprivate SLSQP fits to
unclipped, naively clipped, and corrected objectives. Corrected
objective integral uses 24-node Gauss-Legendre quadrature. Derivative
checks passed on 401 points for each of four caps (1,2,5,10), including
the curvature inequality and numerical primitive derivative.
Solvers check feasibility and finite objective, not optimality or
numerical residual certification. Gaussian samples and CDF arithmetic
are idealized; this is not deployment code.

Both local methods spend public pilot fraction .25 or .5 on a
quadratic around zero, with remaining rho on local exact score and
Hessian at the pilot; PSD-project the noisy Hessian and add ridge.
Trust radius .5R or R; matched standard Gaussian draws within
the paired local alternatives. These alternatives are individually
private, not a jointly released menu with the same budget.
Direct gradient baselines use conditional score bounds, public
smoothness ridge+curvature_bound(R), and average the final half of
20 or 60 iterates with equal rho per step. Actual n<=N is needed
for the smoothness proof, not privacy. No global polynomial
comparators in this experiment, nor Gaussian OP or real data.
Do not compare numbers across earlier experiments with different
designs as though paired. Full per-configuration summaries regenerate
in poisson-results.json; compact tables are archived here.

Median across four configuration means per (R,C) of squared distance
to the true beta (not per-coordinate MSE); clipping rate averaged over
the same four configurations:

| R | C | Clip rate | Unclipped oracle | Naive oracle | Corrected oracle | Naive local | Corrected local |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 | .11735 | .023471 | .131128 | .044487 | .132558 | .049424 |
| 1 | 5 | .00264 | .023457 | .023784 | .023355 | .048555 | .048357 |
| 1 | 10 | 0 | .026326 | .026326 | .026326 | .037260 | .037261 |
| 3 | 2 | .26607 | .033060 | 2.471915 | .668989 | 2.507103 | .738859 |
| 3 | 5 | .11296 | .020639 | .514669 | .151842 | .479179 | .227771 |
| 3 | 10 | .03577 | .025551 | .066355 | .044934 | .173590 | .132900 |

Local here uses .25 pilot fraction and .5R trust radius. The
corrected variant wins vs naive in 9/12 configurations at R=1
and 11/12 at R=3. The advantage is strongest when the cap
meaningfully binds. At R=3,C=2 even corrected nonprivate risk
remains far above the unclipped oracle; correction does not undo
information loss or ridge bias. At R=1,C=10 no count exceeded cap
in the simulations, and both objectives are almost identical.
The metric is coefficient fidelity to truth, not prediction.
The actual script also measures coefficient distances to unclipped
and corrected regularized oracles and holdout Poisson loss.
At R=3,C=2 median holdout loss (without log(y!)) is -.8662
(unclipped oracle), -.1191 (naive local), -.6329 (corrected local).
At R=3,C=10 corrected local loss -.6922 vs naive -.7047: predictive
ordering can disagree with coefficient risk.

Public configuration robustness, medians over 12 cell means at
each R, squared distance to true beta:

| Corrected method | R=1 | R=3 |
|---|---:|---:|
| Local .25, .5R | .044574 | .202462 |
| Local .25, R | .044021 | .249774 |
| Local .5, .5R | .049935 | .284869 |
| Local .5, R | .050659 | .327859 |
| GD20 tail average | .079543 | 1.926076 |
| GD60 tail average | .044624 | .329798 |

A quarter-budget pilot and half-radius refinement is a promising
public comparator, NOT a universal default. The grid is tiny
(three trials per cell, fixed d and rho, no uncertainty intervals).
The strongest direct optimization baseline remains open; large
global L and few iterations make GD especially slow at large R.
Further validation should vary cap, ridge, d, rho, dispersion and
true signal, and compare strong Gaussian OP and local/global
polynomial methods under identical settings.

## XREV-005: private-count score inversion (theory only)

The reviewer's Gaussian correction applies directly to a bounded
corrected Poisson score at a fixed candidate theta. A simpler
Hoeffding e-value also works here. For public unit direction u,
s_i=u^T x_i (m_C(exp(x_i^T theta))-Y_Ci) is conditionally mean
zero at the true parameter and has conditional range length
<=C. Given independent conditional responses, or a score
filtration with the same conditional bound, exp(a S_n - a^2 C^2 n/8)
has expectation <=1 at a fixed horizon (or finite stopping
time under the corresponding filtration). Release (S_n,n)
with joint centered Gaussian noise of covariance Sigma independent
conditional on the fixed evaluation data. For l=(a,-a^2 C^2/8),
exp(l^T noisy_stat-l^T Sigma l/2) has null expectation <=1 by
the Gaussian MGF, including covariance between score and count.
This gives a fixed-candidate test without treating the private count
as public or clipping it before correction. Mix public directions
and bets for one test, and invert pointwise tests for a confidence
set. A distinct query for each candidate costs privacy; reusable
inversion needs a release supporting those scores (possibly
polynomial approximations with uniform bias allowance or public
finite feature support). Not claiming a simultaneously private
continuous score oracle. No coverage/power experiments yet. The
reviewer's self-normalized squared-score construction is another
option if the additional product workload is available.

## Coordination and potential generality

Reviewed updated SUGGESTIONS.md (664bff6...) and REVIEW_FRONTIER.md
(94f386f...), plus PRIVATE_COUNT_INFERENCE.md and RECONSTRUCTION.md.
XREV-001 addressed previously in RADIUS.md; not further tuning this
workload. XREV-002 indirectly related as before; XREV-003 uniform
slack accounted for in REVIEW.md. XREV-004 valid for repaired
estimator risk, especially the PSD-projected local Hessian near weak
curvature; defer a reconstruction-aware precision design until
realistic boundary workloads and stronger baselines are defined.
No implication that the raw score optimum also optimizes repaired
risk. XREV-005 accepted for fixed-candidate inference as above;
fold reuse requires sufficient score-product representation and
separate evaluation data, not conditioning on all fitted pilots.

Potential reuse: for a scalar model with known conditional law and
bounded transformed outcome phi(Y), use model mean m(t)=E[phi(Y)|t]
in an estimating equation rather than the untransformed mean.
When m is increasing, integrating it gives a convex loss with
unbiased bounded score. Curvature and identifiability need separate
analysis; monotonicity can follow from a monotone likelihood ratio.
This may apply to other count families and bounded robust
estimating equations. It is a statistical modeling choice, not a
generic private mechanism or a proposed library abstraction.

Next: more reliable public cap/trust/degree choices, censoring
and misspecification comparisons, realistic count data, strong
private optimization and reusable inference. Keep independent GLM
exploration; no edits to review or other research branches.
