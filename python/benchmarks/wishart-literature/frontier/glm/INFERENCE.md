# Reusable logistic inference with Gram-based bias correction

Checkpoint 2026-11-28. Research only. Ideal Gaussian arithmetic and
a correctly specified binary logistic conditional model. Independent
responses conditional on all covariates and sample size; n can be
private and randomly sampled independently as in the experiment.
No sampling theorem for arbitrary data-dependent selection or
dependence. Public feature norm bound 1 and parameter ball R.
Addition/removal protects one aligned row. No production API.

## 1. Approximate the divided difference

Write sigmoid(t)=1/2+t f(t), f(t)=tanh(t/2)/(2t), f(0)=1/4.
Approximate the even function f by P(t^2) on [-R,R] with
sup error eta. For a fixed candidate theta and direction u, use
the approximate unregularized directional score

    s_i = (u^T x_i)[y_i-1/2-(x_i^T theta) P((x_i^T theta)^2)].

Its sum is affine in the signed first moment (sum (y-1/2)x)
and even symmetric tensors of degrees 2,4,...,2 deg(P)+2.
The conditional range length of s_i is |u^T x_i| because
only y_i varies. At the true theta the exact score has
conditional mean zero. The approximation bias satisfies

    |E[s_i | x_i]| <= eta |u^T x_i| |theta^T x_i|.

For r=||theta||>0, Young's inequality bounds the total bias by

    B = eta/2 * (r u^T G u + theta^T G theta / r),

where G=sum x_i x_i^T. For theta=0 take B=0. More generally
any public positive Young parameter in place of r is valid.
For scalar x and theta, the sharper identity B=eta |theta| G
(with u=1) is precisely the same bound. For unit direction u,
B<=eta*r*n and u^T G u<=n, but the Gram-based terms are
linear in already released moments and can be much smaller.
This differs from approximating the likelihood first: the
polynomial is chosen for an anchored uniform score-error bound.
Fitting and inference need not use the same approximation;
if desired integrate t P(t^2) to obtain a compatible polynomial
objective, up to the linear and constant terms.

The experiment fits the quotient on 256 Chebyshev nodes,
keeps the even coefficients, and computes a uniform error bound
using a grid plus the Lipschitz envelope. Since f(t)=integral_0^1
sigmoid'(ut)du and max |sigmoid''|=1/(6 sqrt(3)),
|f'|<=1/(12 sqrt(3)). For the polynomial P(t^2) the derivative
bound is sum_{j>=1} 2j |P_j| R^(2j-1). The sum of these
bounds times half the grid spacing, added to the maximum grid
residual, bounds the error everywhere in exact arithmetic.
Actual coefficients and residual evaluations are floating point,
not certified outward-rounded values. A dense independent
grid check is a sanity check, not the proof.

## 2. Gaussian-corrected e-values

Let S=sum s_i, Q=u^T G u. For any fixed real bet a, conditional
Hoeffding's lemma yields

    E[exp(a S - |a| B - a^2 Q/8) | X,n] <= 1

at the null theta. No public upper bound on n is needed. The
exponent is a single linear functional l^T T of the moment release
T. For released Z=T+Gaussian(0,Sigma), fixed covariance and
fixed candidate, direction and bet,

    E_theta = exp(l^T Z - l^T Sigma l/2)

has null expectation <=1, conditioning first on the data to
integrate Gaussian noise, then using the sampling bound.
This uses the full Gaussian covariance even when the score and
penalties reuse the same coordinate (as they do for degree 2).
Count-based comparator replaces B by eta*r*n and Q by n for
unit u, with count in the same Gaussian correction as XREV-005.
The energy test does not need count. Keep the raw noisy moments;
PSD projection or clipping the count/energy before correction
does not in general preserve the MGF argument.

A fixed public mixture over directions and signed bets is an
e-value. It is valid to choose mixture weights and bets as
deterministic functions of the candidate, not of the evaluation
release. Reject if the mixture is >=1/alpha; invert over the
public ball for a 1-alpha confidence set by Markov's inequality
at the true parameter. No union bound over candidates is needed
for coverage of the true parameter; no extra privacy cost for
evaluating more candidates using the same release. A grid-only
set need not contain an off-grid true parameter, so the proof
concerns the continuous set defined by the test. The experiment
evaluates the actual generating parameter separately and reports
grid-approximated Lebesgue measure, not a certified interval
enclosure. Sets need not be connected. No claim for simultaneous
coverage of multiple different parameters or data-dependent
model selection. No nuisance estimation in this experiment.

The proof generalizes to bounded transformed-response models:
for conditional mean m(t), approximate m(t)=m(0)+t f(t)
using a polynomial for f with uniform error. The same Young
bound holds, and Hoeffding Q gets multiplied by the square
of the transformed response range length. Odd degrees may be
needed for nonsymmetric m(t), unlike logistic. In particular
the corrected Poisson model from POISSON.md fits this pattern
with range length C. Its reusable moment representation and
degree/precision tradeoffs need independent evaluation.

## 3. Experiment and limitations

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python inference.py 500

Executed main experiment locally using NumPy 2.3.5, SciPy 1.17.0,
500 trials per cell, 48 cells = 24,000 paired datasets and
releases. Independently executed the 500-trial stress experiment
(now included in stress()). One scalar covariate uniform on
[-scale,scale], scale=.35 or 1, y~Bernoulli(sigmoid(x theta)),
theta=.8R; R=1,4; maximum even tensor degree=2,4,8;
n~Poisson(N) independently, N=128,1024; rho=.1,1. Actual n
is not public. N is a public reference used ONLY for selecting
bets (2/sqrt(N) times [.25,.5,1,2,4,8], both signs, uniform
mixture). The feature privacy domain remains [-1,1] even in
the low-energy simulations. No private tuning, intercept,
nuisance, or high-dimensional inference.

Release (sum x(y-.5), n, sum x^2, ..., sum x^degree).
For m=degree/2, add/remove squared Euclidean sensitivity is
exactly 1.25+m; all blocks have Gaussian SD
sqrt((1.25+m)/(2rho)). This is a simple baseline, not optimized
inference-workload precision. Count and energy methods use the
identical release to isolate the statistical test improvement.
If count is not needed for another workload, omit it, reducing
squared sensitivity to .25+m; this extra benefit is not in the
experiment. Deliberately invalid negative control ignores
approximation bias while retaining energy-based Hoeffding and
Gaussian corrections. Test at exact true theta, evaluate width
on 201 equally spaced candidates (trapezoid approximation of
accepted set measure / domain width). Full-set rate is all
grid points accepted, not proof of continuous full acceptance.
No postprocessing repair. Store full per-cell summaries locally
in inference-results.json; compact aggregate results below.
No real data, comparison to exact nonprivate confidence tests,
or modern objective perturbation benchmark in this round.

Approximation error upper bounds (in ideal evaluation):

| R | degree 2 | degree 4 | degree 8 |
|---:|---:|---:|---:|
| 1 | .00969668 | .000231970 | .00000164548 |
| 4 | .07963784 | .01839683 | .00106118 |

Independent 100001-point residual sanity checks passed for
all six polynomials. Gaussian MGF proof is analytical; checks
do not certify numerical privacy or coverage in deployment.

Aggregate over 48 configuration means (nominal coverage .95):

| Method | Mean coverage | Min cell coverage | Mean width/domain | Full grid rate |
|---|---:|---:|---:|---:|
| Count correction | .999958 | .998 | .778125 | .558875 |
| Gram correction | .999292 | .994 | .587701 | .268792 |
| Ignore approximation bias (invalid) | .996917 | .944 | .569804 | .259500 |

Gram-based sets have smaller mean width in all 48 configurations;
overall relative width reduction about 24.5%. Both valid tests
are very conservative and often uninformative; observed coverage
near 100% is not a virtue over correctly calibrated tighter
methods. The 500 trials per cell do not establish precise tail
probabilities.

Mean width/domain and full grid rate across the 12 cells in
each N/scale stratum:

| N | scale | Count width | Gram width | Count full | Gram full |
|---:|---:|---:|---:|---:|---:|
| 128 | .35 | 1.0000 | .9438 | .9997 | .8293 |
| 128 | 1 | .7694 | .5730 | .3755 | .1162 |
| 1024 | .35 | .9706 | .5630 | .8603 | .1297 |
| 1024 | 1 | .3726 | .2710 | 0 | 0 |

At R=4, scale=.35, degree 2, N=1024, rho=1, the invalid
method has .944 observed coverage (sampling error alone could
explain a deviation this small). Stronger stress: same setup
with N=16384, 500 independent datasets, same public bet scaling.
Count and Gram corrections both covered 500/500; ignoring
approximation bias covered 0/500. This illustrates the asymptotic
failure: if the approximate score has nonzero mean, a bet of
matching sign of order N^(-1/2) makes its mean exponent grow
as sqrt(N) while the sampling penalty remains O(1) and fixed-rho
Gaussian correction shrinks. For iid bounded rows the exponent
diverges in probability, hence an invalid test can reject
the true parameter with probability approaching one. More
data does not repair fixed-degree score bias.

## 4. Coordination and next discriminating work

Rechecked SUGGESTIONS.md (664bff6c...) and REVIEW_FRONTIER.md
(94f386f2...) on statistical-mechanism-review; unchanged.
XREV-005 is now applied to reusable continuous score tests,
with a Gram-based bias/sampling envelope replacing count where
possible; no fold-reuse or conditional-all-pilots claim.
XREV-001 remains addressed for the radius-mixture harmonic
workload; inference has a different objective and no new
optimality claim. XREV-002 analogy only; XREV-003 prior
uniform-slack results stand. XREV-004 remains valid for
reconstruction-aware point estimation, but no nonlinear
repair is appropriate for the simple Gaussian MGF proof.
No other branches modified.

Potential generality: whenever a bounded scalar response score
has error bounded by a product of two linear forms, Young's
inequality converts the accumulated approximation error into
a linear workload on Gram information, with no count. Similarly,
conditional Hoeffding range lengths can depend on public
functions of private covariates whose squared sums are already
represented. The crucial property is affine reconstructibility
in the original Gaussian release, not a particular GLM.
Other models must check conditional mean, actual approximation
error, and sampling assumptions separately.

Next prioritize more informative inference (variance-adaptive
bounds and public covariate support comparators), multivariate
identification, corrected Poisson inference, and matched
real-data/optimization benchmarks. Finite-sample validity alone
is not sufficient justification for an inference API.
