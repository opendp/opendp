# Multivariate Cox: global moments, localization and direct scores

Checkpoint 5. Subject addition/removal, fixed public grid, common entry,
one terminal event, static covariates. Continue the survival-specific
representation comparison, not shared covariance tuning. All results ideal
Gaussian arithmetic, no certified deployment samplers.

## Conditional local Taylor moments

Let ||x||<=B, a public or previously DP-released pilot b0, and a public
trust radius r>0. For beta=b0+h, ||h||<=r, write u=x/B and theta=h/r.
Use the factorial-weighted symmetric feature map of EXPOSURE.md with
t=Br. Multiply the subject feature by

    exp(b0^T x - B||b0||).

This factor lies in [exp(-2B||b0||),1]. The evaluation is the Taylor
approximation of the rescaled exponential exp(beta^T x-B||b0||).
The common rescaling cancels out of all risk means. Conditional on the
pilot, the squared feature norm is bounded by A_p(Br)=sum_{k=0}^p
(Br)^k/k!. The bound is attainable if x is parallel to b0 with norm B.
The joint risk histogram, event count histogram, and normalized global
event covariate sum have squared sensitivity A_p(Br)+2, attained for
such an event record. A dyadic time strategy with unit column norm
preserves this bound exactly. Adaptive zCDP composition gives rho0+rho1
for the pilot and local release. No assumed quality of the pilot is
needed for privacy, but quality is essential for utility.

The relative Taylor remainder and relative score approximation bound in
EXPOSURE.md now use Br in place of BR. The tilt weights are nonnegative
and hence do not worsen the deterministic relative approximation bound.
This does NOT imply smaller stochastic ratio error: the normalized
denominator can be exponentially smaller with ||b0||. One can either
rescale the released function back, amplifying noise, or retain this
normalization and use its corresponding denominator floor. Neither
removes that signal-to-noise tradeoff.

For d covariates, degree p uses binom(d+p,p) coordinates per time bin.
At d=8, cubic uses 165, quadratic 45, linear 9. A separate linear pilot
followed by local quadratic uses 54 (plus two event-count histograms and
two aggregate event covariate vectors). A single global quadratic uses
45, has no extra privacy composition, and never excludes the optimizer
by an additional trust region. The local scheme is not automatically
preferable at the same retained degree. More generally a public or
private parameter subspace can reduce dimension, but the approximation
error from projecting beta must be included: on bounded x,
|beta^T x-(P beta)^T x|<=B||(I-P)beta||. Do not treat an empirically
learned direction as public or evaluate the full-dimensional score for
free after compression.

## Direct score perturbation: sharper harmonic bound

For fixed beta, let a=exp(2B||beta||). Consider adding one subject to a
dataset with at most N old subjects. At an existing event bin j where
the new subject is at risk, let r_j be the number of OLD at-risk
subjects, d_j their old events, S_j their total exponential weight, and
w the new subject's weight. Its change to the weighted risk mean is

    (w/(S_j+w)) (x_new-mu_j).

Its contribution to the score change has norm at most
2B d_j a/(r_j+a). Common entry and terminal events imply the old
risk counts are decreasing and r_(j+1)<=r_j-d_j. Therefore the
integer blocks {r_j-d_j+1,...,r_j} are disjoint, and summing the
decreasing function a/(k+a) over these blocks bounds the existing
event term by a finite shifted harmonic sum. A new event contributes
at most 2B in addition. Thus a uniform bound conditional on beta is

    Delta(beta) <= 2B [1 + sum_{k=1}^N a/(k+a)].

For N=0 the formula remains conservative. It improves the earlier
2B[1+a H_N] bound, especially away from beta=0, without a private risk
count. Can further bound by 2B[1+a log(1+N/a)] using the integral from
0 to N. The bound applies to tied Breslow events too, since all old
failures at a bin have the same denominator. It does not cover
delayed entry or recurrent events. An unrestricted dataset-size
domain is not covered; N must be a public domain constraint, not
an observed raw size or a cohort-wide truncation rule. For add/remove
within a size<=N domain the formula with N (rather than N-1) is safe.
A fixed public beta permits one Gaussian score release; adaptive
querying uses the bound for each previously private beta and sequential
composition. A numerical iterate is not an exact optimizer or a
sensitivity certificate for the fitted parameter.

## Experiment

Run in this directory:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python optimization.py 8

Executed locally, 16 configurations (d=2,8; T=16,32; public reference
size nref=512,2048; rho=.5,2), 8 independent simulated cohorts each,
128 total. The generated JSON contains all configuration summaries.
The quadratic method uses an independent deterministic RNG stream;
other draws use the seed 20261128. Cohorts have size nref by simulation
design; mechanisms only use this as a public tuning reference and the
direct method's public domain cap is N=2*nref. The simulated data are
spherical directions scaled to radii uniform on [.5,1], true beta=.7e1,
exponential event rate exp(x^T beta), independent exponential censoring
mean 2, administrative horizon 2. The unit parameter ball and fixed
public ridge coefficient .01*nref are shared by all methods. All
estimators use this penalty, so the population coefficient error
includes regularization bias.

Compare the exact *binned score* reference (40 deterministic projected
gradient steps, not a verified exact optimum); noiseless cubic with the
same solver; global cubic tree; global quadratic tree; linear pilot
at rho/3 then local quadratic tree at 2rho/3 and radius .5 around pilot;
pilot alone (only rho/3, diagnostic); and direct score perturbation
with 12 steps at rho/12 each. The direct step size decays as
4/(nref sqrt(j+1)); moment postprocessing uses 4/nref for 40 steps.
These are public heuristic optimization schedules, not tuned optima.
After local projection the global unit-ball projection preserves
membership in the trust ball (its center is in the global ball);
this is feasible but is not necessarily the metric projection onto
the intersection. Local optimization starts at the pilot; all global
methods start at zero. The noisy moment score uses public floors and
clips weighted means to the unit ball and the total event score to
the nonnegative noisy event total. It need not be a gradient of a
convex objective. No convergence claim for these postprocessors.
No private validation or stopping rule.

Median across the eight configurations at each dimension of mean
squared Euclidean errors (not per-coordinate MSE):

| d | Method | Population error | Binned reference error |
|---:|---|---:|---:|
|2|Exact reference|.01798|0|
|2|Noiseless cubic|.01713|.00072|
|2|Global cubic|.01754|.00264|
|2|Global quadratic|.02297|.00131|
|2|Pilot/local quadratic|.02997|.01831|
|2|Direct 12|.08166|.07359|
|8|Exact reference|.13642|0|
|8|Noiseless cubic|.13832|.00010|
|8|Global cubic|.23953|.08673|
|8|Global quadratic|.18222|.05911|
|8|Pilot/local quadratic|.36704|.21653|
|8|Direct 12|1.06197|.98527|

For paired configuration-specific ratios relative to global cubic
(median population error ratio, then median reference error ratio):
global quadratic 1.197/.481 (d=2), 1.044/.757 (d=8);
pilot/local 1.378/3.466 and 1.537/2.978;
direct12 5.271/18.933 and 2.769/14.718.
The lower displayed median population error for quadratic at d=8
does not imply a median paired win: quadratic wins only 3/8
configurations there and 2/8 at d=2. Pilot/local wins 1/16 and
direct12 wins 0/16 in population error versus cubic. The pilot
misses the reference trust ball in a median fraction .4375 of trials
across d=8 configurations (and the population truth in .6875);
at d=2 both median fractions are zero. These are medians of
configuration-specific proportions, not pooled proportions.
Small Monte Carlo sample; use this as a screening study, not a
reliable ranking of closely performing global polynomial degrees.

The lesson is not that iterative methods or localization cannot
win. The direct score calibration and optimization schedule are
simple, do not exploit local curvature or subsampling, and require
a public size bound. The pilot's global degree-one approximation
is weak; a better pilot, different trust radius, or lower-cost
parametric pilot might change the comparison. But direct optimization
and two-stage approximation should not be presumed preferable to the
much simpler global quadratic/cubic reference. A significant amount
of error is already present in the regularized nonprivate estimator.

Limitations: no continuous-time reference in this experiment, no real
cohort, modest d, 8 trials per configuration, heuristic fixed-step
solvers, no confidence coverage, and ideal rather than numerically
certified privacy. No proof that the approximate degree-three or
degree-two repaired score always yields a convex criterion. No
claim of optimal privacy/utility for any iterative method.

## Next

Prioritize real-data validation and continuous-time versus binned
estimands before more covariance tuning. Compare piecewise exposure
and Cox under a flexible public baseline family, then develop
privacy-aware score inference. Investigate score methods that avoid
the global harmonic sensitivity by using public risk floors or
sample-and-aggregate with explicit estimand and clipping analysis.
The conditional local power-series release is reusable in analytic
GLMs but its signal-to-noise and trust-region failure modes should
be recorded alongside any positive approximation theorem.
