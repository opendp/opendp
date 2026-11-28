# Piecewise exposure regression and multiresolution exact encodings

Checkpoint 6. Common entry, one event or censoring per subject, static
bounded covariates. Public horizon and time grid; ideal Gaussian subject
addition/removal. No production API. Piecewise exponential likelihood
and its connection to Poisson regression are classical; the focus here
is the contribution geometry and the private representation.

## 1. Fractional endpoints, not expanded exposure rows

Let public edges t_0=0<...<t_T=L, and observed exit time tau in (t_(j-1),t_j],
with f=(tau-t_(j-1))/(t_j-t_(j-1)). Use right-closed event bins, including
the horizon; positive event times are assumed. Let e_0=0 and e_1,...,e_T
be standard basis vectors. The normalized exposure a_i in bin i equals
1 for i<j, f for i=j, and 0 thereafter. Define

    q(tau) = (1-f)e_(j-1) + f e_j.

Reverse cumulative summation P q gives exactly a, on irregular as
well as equal-width grids. No approximation to individual exposure
duration is introduced. The encoding is a nonnegative fractional
endpoint histogram, not the full binary at-risk history. With static
features phi(x), the joint atom is

    (q(tau) tensor phi(x), delta e_j, delta x/B).

Here delta is the terminal event flag and B>0 the public covariate
norm bound. With factorial-weighted degree-p features (EXPOSURE.md),
A_p=sum_(k=0)^p (BR)^k/k!, the exact squared Euclidean sensitivity is
A_p+2: ||q||<=1 by convexity and an event at a bin's right endpoint with
||x||=B attains the bound. Under any PSD time information H with
unit-bounded diagonal, ||q||_H<=1 follows from the triangle inequality
on the seminorm. A unit-diagonal tree for each time block and identity
for the aggregate event vector has exactly the same bound A_p+2.
This includes a single global exposure bin without a separate proof.
No observed cohort size is required for calibration.

More generally for arbitrary joint PSD precision on these coordinates,
the complete atom at fixed x, j, delta is affine in f. Its squared
Mahalanobis norm is convex in f. Therefore the worst-case value over
the entire continuous exit-time domain is exactly the supremum over
the two endpoint-limit atoms for each bin (and x,delta). Keep the event
bin fixed while evaluating the limits, even where the endpoint
itself would belong to the previous bin. The left limit is attainable
arbitrarily closely, sufficient for a privacy supremum. This provides
an exact reduction of continuous time to a finite temporal sensitivity
oracle even for cross-time, cross-mark, or cross-feature correlations.
It does not remove the remaining continuous feature optimization.

For independent endpoint precision, interior fractions have slack
A_p*2f(1-f) when j>1 and ||x||=B, in addition to any feature/mark slack.
That does not imply the binary Cox histogram is independently free:
at f approaching 0 its contrast with q tends to e_j-e_(j-1), even
though slack tends to zero. The paired Cox and exposure experiments
below are separately budgeted, not a joint release.

## 2. Exact multiresolution postprocessing

For any consecutive union J of fine bins, normalized coarse exposure is

    a_J = sum_(j in J) width_j a_j / sum_(j in J) width_j.

Event counts add, and the aggregate event covariate sum is unchanged.
Thus a single private fine-grid fractional endpoint release supports
every public coarsening by linear postprocessing, with the exact same
noiseless coarse sufficient moments as a fresh coarse encoding. The
coarse privacy covariance is the linear image of the fine covariance.
It generally differs from a directly calibrated coarse release. A
public or DP-output-dependent choice of coarsening consumes no further
privacy, but neither oracle access to true model error nor statistical
coverage after selection follows from this property. The fine release
is not sufficient to reconstruct the exact continuous Cox likelihood or
arbitrary nonnested time grids.

For piecewise constant baseline rate lambda_j, the subject contribution
to the likelihood is delta log(lambda_event)+delta beta^T x -
sum_j lambda_j width_j a_j exp(beta^T x). Profile the separate rates:
lambda_j=D_j/[width_j sum_i a_ij exp(beta^T x_i)]. At D_j=0 the supremum
is approached at zero rate (or attained if zero rates are permitted).
Omit constants and zero-event terms to obtain the profile score using
the same polynomial risk-function machinery as Cox. A single interval
is ordinary exponential PH. This is a different model from binned Cox,
which uses binary start-of-bin risks. The exact nonprivate references in
this study use positive exposures at failures, continuous exponential
weights and the specified grid, not Taylor approximations.

As the public mesh goes to zero, for a *fixed finite* dataset with
distinct positive exit times, eventually each event bin contains no
other exit. All other at-risk subjects contribute full exposure in
that bin, but the failing subject only contributes fraction f. Thus
the profiled piecewise likelihood need not converge to Breslow for
arbitrary grid sequences with unknown phase f; in a risk set of size
one the score is zero regardless, but for larger risk sets the failing
subject's weight fraction need not vanish. For example, two at-risk
subjects with x=0 (fails) and x=1 (later censored), beta=0, event
fraction f=1/2: Cox score -1/2, exposure score -2/3, regardless of bin
width. Exact equality holds if the bin ends at the event and no
interior exit occurs; using all exact exit times as edges would be
data-dependent. In a large-risk-set asymptotic regime the relative
weight of a single failing subject can vanish. This is not a uniform
mesh-only approximation theorem. It also qualifies the familiar
piecewise/Poisson-to-Cox relationship: event-time splitting that ignores
interior censoring is not automatically exact.

Extension (not benchmarked): with private delayed entry, normalized
exposure is the difference of two common-entry fractional exposure
vectors evaluated at exit and entry. The signed reverse differences
therefore have L1<=2 and squared L2<=2, since each q is nonnegative
with L1<=1 and the cross term is nonnegative. The joint terminal mark
and covariate score have squared norm at most 2 more after feature
scaling, giving 2 A_p+2. Exact sensitivity under a correlated strategy
must account for both fractional endpoints and their ordering. With
fixed disjoint entry/exit cells and fixed event mark, convexity reduces
the two fractional variables to vertices of their feasible rectangle
(or triangle in a shared cell); this is a finite temporal oracle.
Repeated episodes and time-varying covariates need subject-level bounds.

## 3. Evaluation

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python piecewise.py --repetitions 32

Executed with Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0 and statsmodels
0.14.6. The script writes piecewise-results.json. It checks fractional
endpoint reconstruction, width-weighted coarsening on an irregular grid
(including exact boundaries), and a saturating sensitivity atom.
The Gaussian releases use degree 6, public |x|<=1, |beta|<=1.5 and exact
joint squared sensitivity 6.4775390625. Reference size nref is public
tuning, not a private count; penalty .01*nref*beta^2/2. Nonprivate
scalar coefficients are exact bounded roots of the regularized score
(up to root-solver accuracy), with continuous Cox Breslow ties handled
by evaluating each unique failure time. Private fits integrate a repaired
score over a fixed 301-point parameter grid. The denominator floor,
mean clipping, and noisy event-count clipping match previous studies;
no moment-cone GLS or confidence intervals. They can bias the score.

Synthetic: n=256,1024, rho=.5,2, Weibull cumulative hazard t^shape for
shape 1 or 2, true beta=.7, x uniform [-1,1], exponential censor mean 2
and public horizon 2. 32 cohorts per configuration, 256 total. In each,
evaluate alternative ideal releases (not jointly budgeted): iid and
dyadic on 64 fine bins for both fractional exposure and binary Cox,
and separately calibrated native exposure trees of 1,4,16,64 bins.
Each fine exposure release supports the four nested coarsenings
without additional privacy. Shared random draws across selected
comparators reduce Monte Carlo variance.

Median population coefficient MSE over four configurations per shape:

| Release | Exponential truth | Weibull truth |
|---|---:|---:|
| Native exposure 1 | .0105 | .0918 |
| Native exposure 4 | .0153 | .0339 |
| Native exposure 16 | .0196 | .0276 |
| Native exposure 64 | .0298 | .0588 |
| Fine tree coarsened to 4 | .0203 | .0337 |
| Fine tree coarsened to 16 | .0224 | .0335 |
| Fine tree exposure 64 | .0396 | .0479 |
| Fine tree Cox 64 | .0349 | .0465 |
| Fine iid Cox 64 | .1027 | .1645 |

Paired median MSE ratios to fine tree Cox for native 1/4/16 bins
are .519/.566/.648 for exponential and 5.294/.903/.823 for Weibull.
The coarsened fine-tree 16-bin exposure ratio is .747/.787; it wins
all four configurations per shape. This screening experiment has only
four configurations per shape, no claim of universal best grid.
Directly releasing the chosen coarse grid sometimes improves accuracy;
the fine release's advantage is flexibility, not dominance.

## 4. First public cohort: transplant survival

Statsmodels packaged [Miller heart transplant data](https://www.statsmodels.org/stable/datasets/generated/heart.html),
69 subjects, age and observed death/censor time (indicator 1=death).
Use fixed research choices age center 45, scale 25, clip [-1,1],
administrative horizon 730 days (40 observed deaths retained), nref=64
for penalty only. These are illustrative bounds, not a clinically
validated analysis protocol. One fixed cohort with 128 independent
noise draws at each rho; no bootstrap, population truth or coverage.
Coefficients refer to 25 years of age on the clipped scale.

Nonprivate continuous Breslow reference beta=1.0691. Nonprivate
exposure 1/4/16/64 estimates 1.4246/1.2348/1.1555/1.0614; fine binned
Cox .9725. These differences reflect actual representation and penalty,
not known population bias. Private MSE to continuous reference:

| Release | rho=.5 | rho=2 |
|---|---:|---:|
| Native exposure 1 | .6016 | .1745 |
| Native exposure 4 | .6868 | .1690 |
| Native exposure 16 | 1.0245 | .2145 |
| Fine tree coarsened to 1 | .4296 | .2013 |
| Fine tree coarsened to 4 | .5140 | .1882 |
| Fine tree coarsened to 16 | .7213 | .2509 |
| Fine tree exposure 64 | 1.5717 | .5706 |
| Fine tree Cox 64 | 1.5777 | .6084 |

Small cohort; errors and boundary frequencies are substantial. Even at
rho=2 roughly 38% of fine-tree 4-bin fits hit one of the public parameter
bounds. The stronger native/fine-coarsened coarse candidates are not
accurate enough to support clinical conclusions. The finite-cohort
simulation measures mechanism and representation error only. No dataset
redistribution, no network dependence beyond installing dependencies.
The JSON uses zero placeholders for population MSE on heart, labeled
synthetic-only; never interpret as a measured zero population loss.

## 5. Generality and next

Flag for cross-cutting review: any additive time-integrated bounded
feature over a subject-local interval with common entry admits an
exact fractional-endpoint encoding and exact nested-grid coarsening.
Convexity reduces continuous endpoint sensitivity for PSD precision
to cell-vertex limits. This may also apply to longitudinal time
averages, exposure-adjusted counts and panel designs; feature variation,
dependent endpoints and contribution caps still need separate proofs.

Next prioritize uncertainty: private finite-dataset score or likelihood
regions using the un-repaired Gaussian experiment, then sampling
inference for bounded subject-local exposure scores under a specified
hazard/censor model. Distinguish continuous Cox's risk-set dependent
martingale scores from additive subject exposure scores. Compare more
public cohorts and higher-dimensional exposure fits. Do not declare a
universal best coarsening or design a production survival API.
