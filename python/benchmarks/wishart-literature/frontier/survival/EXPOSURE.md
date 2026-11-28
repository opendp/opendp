# Continuous covariates: exponential risk moments and exposure likelihoods

Checkpoint 4. Fixed public bounds, subject addition/removal, one terminal
event, common entry and static covariates. No production API. Independently
pursue representation comparisons before optimizing tree weights further.

## 1. Factorial-weighted tensor moments

Let ||x||<=B, ||beta||<=R, B,R>0. Write u=x/B, theta=beta/R, t=BR.
Use Frobenius-isometric coordinates in the symmetric tensor space of degree
k (including degree zero). Let c_k=t^k/k!, A_p=sum_{k=0}^p c_k and

    phi_p(u) = direct_sum_k sqrt(c_k) u^tensor(k),
    psi_p(theta) = direct_sum_k sqrt(c_k) theta^tensor(k).

Their inner product is P_p(beta^T x), the degree-p Taylor polynomial of
exp. Squared feature sensitivity of the sum is exactly A_p (attained at
||u||=1), bounded by exp(t). Release sum(phi_p) with iid ideal Gaussian
variance A_p/(2 rho). The scalar approximate risk evaluation at any fixed
public beta has noise variance

    A_p ||psi_p(theta)||^2 / (2 rho) <= A_p^2/(2 rho) <= exp(2t)/(2 rho).

This is independent of degree and ambient dimension. It is exact at the
parameter boundary. More generally for positive degree weights w_k,
the worst-case pointwise variance (over parameter ball, with risk-only
release) is (sum w_k)(sum c_k^2/w_k)/(2 rho). Cauchy-Schwarz gives the
minimum A_p^2/(2 rho), attained by w_k proportional to c_k. This is
optimal only within the independent degree-isotropic weight family for
that risk-only criterion, not for arbitrary covariance or joint scores.
This derivation extends to signed power series by using |c_k| in both
norms and the sign in the evaluation map when the absolute coefficient
series converges on the public region.

Differentiate the same approximate risk function instead of separately
approximating the numerator. For a unit direction v in beta-space,
||D_v psi_p||^2 <= sum k^2 c_k/R^2 (omit k=0). With unit theta, the full
Jacobian squared Frobenius norm equals

    sum_{k>=1} [k^2+(d-1)k] c_k / R^2.

Indeed the derivative along theta has squared tensor norm k^2, and
in each perpendicular direction the k terms are mutually orthogonal
with squared norm k. At smaller theta norms the contributions scale as
||theta||^(2k-2), so this is the maximum. Full gradient noise trace
generally scales with d, unlike scalar evaluation variance. Storage
dimension is binom(d+p,p); Gaussian suprema over the parameter ball and
adaptive estimation error need separate arguments. The release itself
is DP, and arbitrary evaluations of it remain postprocessing; the
pointwise variance bound is not a claim about adaptive error.

Uniform approximation: define e_j=exp(2t)*t^(j+1)/(j+1)!.
For nonnegative weighted risk sums S=sum_i a_i exp(beta^T x_i)>0
and S_p=sum_i a_i P_p(beta^T x_i), a_i>=0, relative error
|S_p-S|/S<=e_p, and ||grad S_p-grad S||/S<=B e_(p-1).
These follow from Taylor remainder and S>=exp(-t)*sum_i a_i.
When e_p<1,

    ||grad log S_p - grad log S||
        <= B*(e_(p-1)+e_p)/(1-e_p).

This controls noiseless profile score error by the above bound times
the total number of events. If the exact negative profile likelihood
is strongly convex with curvature >=c on the public region, an
interior approximate score root is within that score bound divided by
c of an interior exact root, by strong monotonicity. No uniform c is
asserted: sparse events and covariate degeneracy prevent it. The bound
does not account for noise, a finite beta grid, or data-dependent
denominator floors. Even Taylor degrees are positive on the real line
(the negative-argument Taylor remainder has negative sign); noisy
polynomials need not be positive.

## 2. Joint sufficient quantities and exact calibration

For binned Breslow Cox, only the aggregate event covariate sum S_x
(not time-specific event covariate moments), event count per bin D_j,
and risk sums S_j(beta) are needed for the beta score. Common-entry
risk moments are reverse cumulative sums of the pooled exit tensor
histogram M_b=sum_{i:exit=b} phi_p(u_i). A joint subject contribution
is (e_b tensor phi_p(u), delta e_b, delta u). Its exact squared norm
bound is A_p+2: take delta=1 and ||u||=1. Release all with iid Gaussian
noise calibrated to this bound. A normalized dyadic strategy in the
two time blocks has unit squared column norms and the same exact
joint sensitivity; the aggregate event covariate sum is not expanded
in time. Tree noise is reconstructed by linear GLS, not a nonlinear
marked-histogram projection. Its covariance is explicitly retained
through the linear reconstruction; the subsequent simple score repair
does not optimize that covariance.

An alternative is a single global exposure feature. Under exponential
PH with unknown baseline rate lambda, log likelihood ignoring
constants is

    D log(lambda) + beta^T S_x - lambda sum_i tau_i exp(beta^T x_i).

Profile lambda=D/sum_i tau_i exp(beta^T x_i) for D>0. Normalize tau_i by
a public horizon L. Then the beta score uses only the exposure-weighted
risk function and S_x. Release (sum_i (tau_i/L) phi_p(u_i), D, S_x/B).
The same exact squared sensitivity A_p+2 holds on the bounded domain
(or supremum at the horizon if the boundary is excluded). The time
grid disappears. Known Weibull shape or a known cumulative baseline
shape can likewise replace tau by a public transformed exposure,
normalized by its public maximum. Incorrect baseline shape changes
the estimand.

More generally, piecewise exponential PH with a separate baseline
rate in each public interval gives the profiled beta objective

    beta^T S_x - sum_j D_j log(sum_i tau_ij exp(beta^T x_i)),

up to beta-independent terms, dropping zero-event bins. Breslow
Cox has the same profile form with risk indicators in place of
integrated exposure. Both use a common additive moment representation,
but they are not identical likelihoods. For common entry and a bin
with nonempty starting risk, let q_j be the fraction of its initial
weighted risk that exits before the bin ends. With constant
covariates the mean exposure-weighted risk over the bin is between
(1-q_j) times and one times its starting weighted risk. For q_j<1 the
absolute difference of log-risk terms (after dividing exposure by bin
width) is <=-log(1-q_j). The weighted covariate means differ in norm
by at most 2B q_j: the retained exposure distribution is obtained by
removing a submeasure of relative mass <=q_j and renormalizing.
q_j<=min(1,exp(2BR)*number_exits/initial_risk_count). Thus approximation
can be good with low relative attrition, but no uniform bound tends
to zero with bin width without additional assumptions. This argument
does not cover delayed entry. It also does not justify releasing exact
event-time partitions.

## 3. Experiment: trade privacy noise against baseline misspecification

Executed locally with Python 3.13.5 and NumPy 2.3.5:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python exposure.py --repetitions 32 --degree 6

The script writes exposure-results.json (regenerable). 16 configurations,
32 cohorts each, 512 cohorts total, 3 ideal Gaussian mechanisms per
cohort plus 5 nonprivate references. Public x in [-1,1], beta in [-1.5,1.5],
true beta=.7. Weibull cumulative baseline hazard t^shape, shape=1 or 2;
independent exponential censoring with mean 2 and administrative horizon 2.
n=256 or 2048; rho=.05 or .5; public bins=16 or 64. Same joint
squared sensitivity 6.4775390625 and rho-zCDP for all three mechanisms.
The tree and iid Cox draws share standard normal noise for comparison.
The exposure method uses no grid for time and uses independent noise.
Parameter search uses a public 301-point grid. Approximate mean is
clipped to [-1,1], denominator floored at .25 exp(-R), noisy event counts
floored at zero and aggregate event score clipped to the total noisy
event count. Integrate the repaired score and maximize over the grid
rather than relying on its monotonicity. This is a deliberately
simple postprocessor, not optimal constrained GLS for tensor moments.
All nonprivate comparators use the same score repair; the continuous
Cox reference assumes no tied failures (true almost surely for this
simulation, except administrative censors, which are not failures).

Each entry below is the median of the 8 configuration-specific mean
losses for the indicated baseline shape, not an average over all trials.

| True baseline shape | Method | Population MSE | Signed bias | Reference disagreement MSE |
|---:|---|---:|---:|---:|
|1|Nonprivate exposure|.009291|-.004219|0|
|1|Private exposure|.020850|-.002813|.007675|
|1|Nonprivate continuous Cox|.009428|-.003906|0|
|1|Nonprivate binned Cox|.009364|-.028125|.000995|
|1|Private iid Cox|.117272|-.023750|.111620|
|1|Private tree Cox|.023095|.012500|.017338|
|2|Nonprivate exposure|.076686|-.269688|0|
|2|Private exposure|.081822|-.273438|.003808|
|2|Nonprivate continuous Cox|.008761|.004844|0|
|2|Nonprivate binned Cox|.013581|-.034844|.001911|
|2|Private iid Cox|.189772|.022969|.184498|
|2|Private tree Cox|.066152|-.013594|.061456|

Exposure disagreement is relative to exact exposure; binned Cox
disagreement to continuous Cox; private Cox disagreement to exact
binned Cox. Noiseless degree-six polynomial versus exact score grid
fits agreed in every trial for both exposure and binned Cox. This is
not a uniform approximation claim or evidence about other degrees.

Median of paired configuration-specific population MSE ratios
(private exposure / private tree Cox): .498 when correctly specified,
1.278 when misspecified. This is not the ratio of the displayed medians.
Tree Cox vs iid Cox reference disagreement ratio: .218 and .367,
respectively, winning all 8 configurations in each shape. Grid and
clipping may bias estimates; population MSE includes sampling,
approximation, repair and noise, and is not their additive decomposition.

Limitations: scalar covariate, simple score repair, no direct private
iterative Cox comparator, synthetic data, no coverage, no private
baseline model selection. The exposure misspecification is intentional;
do not select a baseline from private data for free. Neither mechanism
uses actual cohort size in calibration. The ordinary exponential model
and Cox do not have identical statistical assumptions. The tree comparison
is within this continuous-covariate encoding, not a claim of superiority
over every private Cox strategy. Numerical mechanisms use NumPy's
noncryptographic RNG; not suitable for deployment.

## 4. Generality and next steps

Flag for cross-cutting reviewer: factorial-weighted tensor risk queries
give a degree/dimension-independent pointwise variance and an explicit
degree-weight optimality proof for absolute-convergent power series.
This is applicable to other additive analytic function moments (e.g.
GLM risk functions, subject-local exposure or longitudinal moments),
but uniform error, derivative noise, storage and joint-release constraints
are model-dependent. Compare to related feature encodings before
claiming novelty. The shared score representation across profiled
piecewise exponential and Cox is a separate survival-specific result.

Next: public-pilot centering and low-dimensional directions to reduce
tensor cost; compare direct private Cox optimization, richer
piecewise exposure models, more realistic cohorts and inference.
Assess sparse denominator repair that accounts for the joint tensor
and time covariance. Do not focus solely on tree allocation. No
production API changes.
