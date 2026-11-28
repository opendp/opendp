# Gaussian-corrected likelihood-ratio inference for survival

Checkpoint 7. Common entry, fixed horizon, one terminal event, bounded static
covariates, subject addition/removal. Population coverage and privacy-only
finite-cohort coverage are different inferential targets. This checkpoint
proves ideal finite-sample tests and benchmarks an exact binary exponential
model, not a production confidence API or a general Cox inference theorem.

## 1. The reusable Gaussian likelihood-ratio construction

Under a fixed simple null parameter theta, suppose a log likelihood ratio
against a fixed alternative eta is c+a^T M(D), where M is an additive
statistic. It suffices that this affine expression LOWER bounds the true
log likelihood ratio for every admissible dataset. Release Z=M+N(0,Sigma)
with known deterministic covariance conditional on public parameters
(or a genuinely independent pilot). Define

    E(theta,eta) = exp(c+a^T Z - a^T Sigma a/2).

Conditional on D its expectation over the Gaussian noise equals
exp(c+a^T M), which is <= the likelihood ratio. Under the null, expectation
of the latter is <=1 by the likelihood-ratio identity (equality under
absolute continuity). Hence E is an e-value. The same proof works for a
public probability mixture of alternatives; the mixture may depend on
the candidate null but not on the evaluation dataset or its noise. Reject
at 1/alpha and invert to obtain finite-sample coverage >=1-alpha. An
independent pilot may choose alternatives with conditional validity under
the actual sampling assumptions; the same evaluation release cannot
choose its maximizing alternative for free. Privacy-free postprocessing
does not imply statistically valid selection. No squared score, sampling
covariance, or public upper bound on sample size is needed in this proof.
All correction terms use the actual full Gaussian covariance, including
correlations. Do not apply the formula to nonlinear repaired statistics.

In survival models with conditionally independent subjects, independent
right censoring conditional on observed static covariates and a fixed
public administrative horizon, the observed event/exposure log likelihood
ratio is

    sum_i [ delta_i log(h_eta(tau_i,x_i)/h_theta(tau_i,x_i))
            - integral_0^tau_i (h_eta(t,x_i)-h_theta(t,x_i)) dt ].

This follows by conditioning on covariates and the independent censor
times and using the likelihood for a failure or censoring before each
cutoff. For fixed positive, finite piecewise hazard rates, bounded
covariates and finite horizon it is an ordinary likelihood ratio for
this conditional experiment. Equivalently, under a correctly specified
predictable counting-process intensity, the corresponding stochastic
exponential is a nonnegative local martingale and hence a
supermartingale, with suitable filtration and no simultaneous jumps
for the product-of-subject jump expression. We use the conditional
independent-subject proof in the experiment, not a general theorem for
dependent cohorts, informative censoring or data-dependent truncation.
One can condition on the sampled covariates (including group counts)
for validity without releasing them. A random cohort size independent
of the event outcomes, conditional on the covariates, is also allowed.
Outcome-dependent selection requires its own likelihood model.

For piecewise constant baseline hazards and log-linear relative risk,
fixed candidate parameters (lambda,beta), alternative (lambda',beta'),
and widths w_j, the log ratio is exactly

    (beta'-beta)^T S_x + sum_j D_j log(lambda'_j/lambda_j)
      - sum_j w_j [lambda'_j S_j(beta')-lambda_j S_j(beta)],

where S_j(beta)=sum_i a_ij exp(beta^T x_i) and a_ij is normalized
exposure. This is affine in the exact risk-function and event
statistics for fixed parameters. For finite categorical covariates
it is exactly affine in a group-by-time fractional endpoint release.
It is not affine in a *profiled* likelihood with privately estimated
baseline rates. Instead invert tests for the full parameter and
project the accepted set onto beta. If the true full parameter is
in the public parameter domain, projection preserves coverage.
No union bound over nuisance candidates is needed; to exclude beta
all admissible nuisance values must be excluded. A finite grid alone
does not justify continuous nuisance projection.

### Continuous covariates: conservative Taylor envelopes without extra release

Use the factorial-weighted degree-p feature of EXPOSURE.md and
fractional endpoints of PIECEWISE.md. For any fixed candidate and
alternative let

    P_j(x)=lambda'_j P_p(beta'^T x)-lambda_j P_p(beta^T x)
    C_j=lambda'_j exp(B||beta'||)(B||beta'||)^(p+1)/(p+1)!
        +lambda_j exp(B||beta||)(B||beta||)^(p+1)/(p+1)!.

For positive rates, P_j+C_j majorizes the true difference of hazards
uniformly on ||x||<=B by Taylor's remainder. A sharper C_j is a
uniform bound on the difference of the two remainder series; the
displayed sum is simple and conservative. Use this majorant in the
negative exposure term of the log ratio. Since exposure is nonnegative,
the resulting expression is an affine LOWER bound on the true log
ratio. Degree zero of the existing feature includes sum_i a_ij, so
the deterministic approximation penalty is itself an affine statistic:
no raw N, extra event-count bound or extra privacy release is needed.
In the Gaussian correction include the coefficient of this degree-zero
penalty in a^T Sigma a. It may be correlated with every other exposure
coordinate. The private penalty may be negative; clipping it invalidates
the simple exact noise identity.

This yields a population e-value for continuous bounded covariates
with the exact sampling likelihood even when the released risk
function is approximate. It is potentially conservative because the
approximation slack accumulates with exposure; approximate equality
without the one-sided envelope is not a valid e-value. No empirical
continuous-covariate inference claim yet. Test inversion over continuous
high-dimensional candidate/nuisance parameters is an outstanding
computational problem. Public fixed mixtures of alternatives on different
nested baseline grids are possible using the same fine-grid fractional
release, if the null hazard belongs to the represented model and
alternatives are defined on that common refinement. Selecting a null
model or maximizing evidence using that release is not automatically valid.

Generality flag: this Gaussian correction of an affine LOWER bound
on a log likelihood ratio applies beyond survival to sufficient
statistics and polynomial approximations of likelihood differences,
where the true likelihood-ratio identity holds. It is different from
the reviewer's bounded-score/squared-score test: it trades robustness
of moment conditions for stronger likelihood assumptions. Novelty
relative to existing private likelihood/e-value literature is not
established. In particular, no analogous affine Cox partial-likelihood
claim follows from this proof.

## 2. Binary exponential PH and a continuous nuisance certificate

For a binary public-domain covariate g in {0,1} (its realized values
are private), measure follow-up in units of a public horizon. For
each group release D_g=sum delta and A_g=sum tau, tau in [0,1].
A subject contributes to only one group and has squared norm
delta^2+tau^2<=2, attained at a terminal event at horizon (or as
a limit). Four independent Gaussian coordinates have variance
sigma^2=1/rho, so the release is rho-zCDP under addition/removal.
This is a special exact case of the exposure representation.
No private count is used. Rates r_g are dimensionless horizon
cumulative hazards under the exponential model; beta=log(r_1/r_0).

For each null r>0 and alternative r exp(h), the log e-value is

    h Dtilde - r(expm1(h)) Atilde
       - sigma^2 [h^2+r^2 expm1(h)^2]/2.

Average over the ten public alternatives h=+/-{.125,.25,.5,1,2}.
For each group conditional on all covariates the mixture is an e-value.
For independent subjects conditional on these covariates and independent
Gaussian noise between groups, the two group e-values are conditionally
independent. Their product is a joint e-value for the full rate pair,
without splitting alpha. This product argument would not apply to
arbitrarily correlated Gaussian noise or shared dependent outcomes;
a single full-joint LR correction can instead account for covariance.
Compare separate group tests with alpha/2 and joint product at alpha.

Take a public candidate rate domain [.01,8] for both groups.
Use 400 geometrically spaced cells, but do not assume the true rate
is a grid point. For fixed h, the displayed log e-value is a concave
quadratic in r even with negative noisy exposure. Its minimum on a
closed cell is the smaller endpoint value. Summing the corresponding
exponentiated minima and dividing by the mixture size gives a
certified LOWER bound on the group e-value everywhere in that cell
(in ideal arithmetic). Exclude a rate cell only when its lower
bound exceeds the test threshold. For the joint procedure, multiply
the group cell lower bounds. Retain entire rectangles passing the
test and report the hull of log rate ratios over their union.
The upper/lower rate endpoints yield the ratio extrema exactly.
Efficient projection sorts group-1 lower bounds and stores prefix
min/max cell indices; one binary search per group-0 cell replaces
the O(K^2) rectangle enumeration by O(K log K). The code checks
this implementation against brute-force rectangles and checks
the cell bound at midpoints. Hulls can be wide or empty; they
do not encode disconnected accepted components. The continuous
certificate is analytic, not a floating-point interval-arithmetic
certificate. Use conservative rounding in a production proof.

## 3. Different target: exact finite-cohort bounded MLE

For fixed realized data, the exponential group score in log-rate
coordinates is D_g-r_g A_g. For an interior exact-data optimizer
it vanishes. At its true rate r, the noisy score error is centered
Gaussian with variance sigma^2(1+r^2). Accept when

    |Dtilde-r Atilde| <= z_(1-alpha/4) sigma sqrt(1+r^2)

for each group (two-sided Bonferroni). At the lower rate bound the
exact score is <=0; allow the endpoint if noisy score is <= the
radius. At the upper bound it is >=0; allow if noisy score is >=
minus the radius. These tests include any fixed constrained maximizer
with probability >=1-alpha jointly; no sampling model required.
When D=A=0 the objective is flat and any predetermined choice in
the public domain is a maximizer. This is a Fieller-like inversion,
not a noisy ratio with a forced positive denominator. On each rate
cell the minimum absolute residual is zero if it crosses zero,
otherwise its smaller endpoint magnitude. The largest radius is at
the upper endpoint. Retain the cell if the minimum is <= that radius;
also include permitted boundary cells. This outer set preserves
coverage of the continuous optimizer. Project to beta by the two
rate hulls as above. An all-zero noisy release passes every cell;
the code explicitly checks this case. The finite-cohort target is
bounded by construction and depends on the data; it is NOT the
population parameter. No amount of noise correction adds sampling
uncertainty without a sampling model.

## 4. Evaluation

Run in this directory:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python inference.py --repetitions 256

Executed locally with NumPy 2.3.5 and SciPy 1.17.0, seed 20261128.
The script writes all 120 configuration/method summaries to
inference-results.json (regenerable; table retained here). 24
configurations, 256 independent synthetic cohorts each, 6,144 cohorts.
True beta=log(2), binary covariate with probability .5, public horizon
1, Weibull cumulative hazard baseline*r_g_multiplier*t^shape with
baseline .12 or .8, shape 1 or 2, n=256/2048, rho=.05/.5/2. Censor
rates .3 and 2 by group, independent of failure time conditional on
group. Differential censoring is intentional: with shape 2, an
exponential working model generally estimates a different log rate
ratio. The observed event fraction ranges from about .078 to .42.
No cohort-size information enters any mechanism or interval calculation.
All procedures use the SAME four-coordinate Gaussian release.
Separate and joint e-value hulls nominal 95%; finite-cohort score hull
nominal 95% for the finite target. Heuristic Wald comparators use
positive-clipped noisy event/exposure values and a sampling plug-in
variance sum 1/Dtilde; the corrected version adds delta-method noise
variance sigma^2 sum(1/Dtilde^2+1/Atilde^2). Neither is finite-sample
certified. All hulls restricted to public beta range +/-log(800).
Empty hulls count as zero width and zero coverage (none observed).

Correctly specified exponential model: means across 12 configurations
(equivalently pooled coverage, because equal trial counts); width is
the mean across configuration-specific mean log-HR hull widths.

| Method | Population coverage | Finite-cohort coverage | Mean width | Minimum config population coverage |
|---|---:|---:|---:|---:|
| Separate e | 1.0000 | 1.0000 | 2.4367 | 1.0000 |
| Joint e | .9997 | 1.0000 | 2.0057 | .9961 |
| Finite-cohort inversion | .6318 | .9993 | .7723 | .3008 |
| Wald ignores noise | .9242 | .9883 | .8151 | .8242 |
| Wald with noise | .9564 | .9990 | 1.0096 | .9336 |

The joint e-value procedure covers 3071/3072 population coefficients;
the finite-cohort procedure covers 3070/3072 exact-data targets.
The joint population hull is about 18% narrower than the separate
population hull by mean width, but roughly twice the corrected Wald
width; both exact e tests are very conservative. The Wald comparator
has near nominal pooled coverage with a weak worst configuration;
this is evidence of a utility gap, not a proof of Wald validity.
For n=256, baseline=.12 and rho=.05 the joint e hull mean width is
6.739 (true beta .693), so rigorous coverage can be practically
uninformative. The finite-cohort procedure is NOT an alternative
population interval, as its coverage column demonstrates.

Misspecified Weibull shape 2: pooled population coverage of the joint
e test is .7448, minimum configuration zero. The separate e test gives
.7969, corrected Wald .4958, finite-cohort .2913. The finite-cohort
inversion still covers the exact exponential working-model target
.9990, as its conditional Gaussian argument does not use correct
hazards. At baseline .8 and n=2048, the nonprivate working-model
log-HR averages about .255 instead of true .693; joint e coverage
across increasing rho is .0508/.0234/0. The coverage failure is not
a violation of its theorem. More information about a wrong model
can make its confidence intervals more confidently wrong. No robustness
claim for likelihood-ratio tests under model misspecification.

## 5. Next

1. Improve informativeness of the exact population construction with
   public or independently piloted alternative mixtures, including
   finer local alternatives at larger n. Compare to nonprivate and
   corrected Wald, score e-values and sampling-model-specific
   martingale tests, with valid budget accounting.
2. Apply the one-sided likelihood-difference polynomial construction
   to piecewise continuous-covariate models, then develop practical
   continuous nuisance-region exclusion and public-cohort finite-target
   widths. Do not use a grid-only confidence assertion.
3. Develop misspecification-robust inference for additive exposure
   estimating equations under explicit population moment assumptions,
   and separately investigate Cox risk-set martingale inference.
   Do not claim the above likelihood-ratio guarantee for Cox or
   unknown baseline misspecification.
4. Include competing causes and repeated episodes under justified
   joint intensities and contribution bounds.

All results are research-only. No production samplers, APIs,
certified numerics, or PR changes. No new public-cohort experiment
in this checkpoint; prior piecewise public-data comparison remains
a point-estimation study. Binary model, restrictive sampling
assumptions, conservative hulls and public rate range are substantive
limitations, not implementation details.
