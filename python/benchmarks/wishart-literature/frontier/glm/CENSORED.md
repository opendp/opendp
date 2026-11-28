# Bounded normalized censored Poisson scores

2026-11-28. Ideal arithmetic; add/remove one aligned unit-ball
feature row, public integer cap C>=1, known Poisson conditional
law, public normalizer N, positive public ridge. Research only.
No novelty claim for normalized estimating functions.

## 1. A convex, bounded likelihood-derived alternative

Let mu=exp(t), Y_C=min(Y,C), and let
M=E[Y|Y>=C]=mu+tau, tau=C Pr(Y=C)/Pr(Y>=C).
For the exact negative log likelihood of Y_C the derivative
with respect to t is s=mu-y for y<C, and s=-tau for y=C.
The latter follows by differentiating the Poisson survival
probability. Both scores have conditional expectation zero
at the correct model; the uncensored contribution can be
arbitrarily large. Define a normalized score sbar=s/M.
Since M>=max(C,mu), for uncensored y its range is [-y/C,1],
and for y=C its range is [-1,0]. Thus its absolute value is
globally at most one. The conditional mean remains zero
because M depends only on the candidate prediction, not y.

To prove convexity, write A=mu/M and k=d log(M)/dt.
The conditional tail distribution is an exponential family
in t, so dM/dt=Var(Y|Y>=C)>=0 and k>=0. Also
M/mu=1+Pr(Y=C-1)/Pr(Y>=C) is decreasing: the reciprocal
of the ratio in the second term is a positive power
series in mu with strictly positive derivative. Thus
k<=1. For y<C, c=y/M is in [0,1] and

    d sbar/dt = A*(1-k)+c*k in [0,1].

For y=C, sbar=A-1 and derivative A*(1-k) in [0,1].
Integrating sbar gives a smooth convex row loss with
globally bounded derivative and row curvature, even
though this is NOT a canonical B(t)-yt objective.
For finite mu and C, A is strictly increasing, so under
correct specification the expected normalized objective
identifies the true parameter if E[xx^T] is positive
definite (assuming finite public parameter domain for
the population argument). Ridge changes that target.
Incorrect count law changes the conditional score mean.

Useful numerical identities:
tau=C/hyp1f1(1,C+1,mu), since Pr(Y>=C)/Pr(Y=C)
is the corresponding positive series. For large mu
evaluate the Poisson mass divided by survival instead.
d tau/dt=tau*(C-M), so k=A+(tau/M)*(C-M).
The code uses these formulas and a numerical clamp on k
and t for overflow protection; these are not certified
gradient/residual calculations.

## 2. Information and weighting

For a fixed scalar prediction t, Fisher information of the
censored experiment is I=E[s^2]. Since E[s]=0, differentiation
of the normalized score has expectation I/M; its variance is
I/M^2. Its scalar Godambe information is exactly I.
The capped-mean quasi-score from POISSON.md has information
h_C(mu)^2/Var(Y_C)<=I by Cauchy-Schwarz with the exact
censored likelihood score. The identity is only pointwise
in scalar prediction; regression involves different M_i.
For independent random covariates, its bread and meat are
E[I(t) xx^T/M(t)] and E[I(t) xx^T/M(t)^2], respectively.
The sandwich covariance need not equal inverse Fisher
information E[I(t) xx^T]^-1. No global efficiency or
uniform statistical risk dominance claim. C=1 is a useful
special case: there are just two outcomes and the
capped-mean score already has scalar Fisher information.

Numerical ratios quasi-score information/censored Fisher
information at (C,mu)=(2,3), (5,3), (5,10), (10,10), (10,20):
.9610047, .9851699, .8809542, .9317748, .8209512.
These are exact finite sums evaluated numerically, not
private inference or empirical parameter variances.

## 3. Matched objective perturbation accounting

To avoid comparing arbitrary scalings of the ridge, divide
each score and curvature by its own expected scalar
curvature at the PUBLIC reference t=0, y from the respective
correct model. This factor is h_C(1) for the quasi-score,
I(1) for exact censored likelihood, and I(1)/M(1) for the
normalized score. The resulting expected reference
curvature is one for each method. This is one public
normalization convention, not the unique fair ridge choice.
Different prediction weights away from zero remain.

For normalized score, global raw gradient and curvature
bounds are one; for quasi-score gradient C and curvature
beta_C from COUNT_PROFILE.md. Divide both by the reference
scale before privacy accounting. For exact censored score
no global gradient bound, so it is only a nonprivate
oracle here. Use fixed sum ridge N*ridge, unconstrained
OP with subsequent public radial clipping. In either
private method, row Hessian PSD rank one gives Jacobian
shift j=log(1+beta/lambda). The half-normal bound from
PROFILE.md applies to either row-specific scalar derivative.
For normalized score, the interval endpoints are -y/C,1
for y<C and -1,0 for y=C. The sum of directional Gaussian
profiles at e-j for q and (C-1)*q/C (q=L/sigma) dominates
all these possibilities for e>=j. For quasi-score use
the complementary endpoint maximum from COUNT_PROFILE.md.
Use the minimum of this sum-envelope bound and the
half-normal bound, then invert. This is not a claim of
optimal privacy accounting. The normalized interval
width is not C-like complementary width one; do NOT use
the convexity reduction of COUNT_PROFILE.md to collapse
it to a single unit-sensitivity Gaussian profile.

Reserve 1% of both epsilon and delta for approximate
minimizer repair, as in PROFILE.md, using tau=1e-5 residual
of the scaled sum objective. At e<=j the chosen accountant
is marked infeasible rather than silently increasing ridge
or dropping the Jacobian term. This is sufficient-accountant
infeasibility, not a lower bound ruling out OP.

## 4. Paired experiment and results

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python censored.py 8

Executed with NumPy 2.3.5, SciPy 1.17.0. 24 cells x 8 paired
datasets = 192 trials. N=256,2048; C=2,5,10; ridge=.002,.02;
epsilon=1,3; delta=1e-6; d=3, R=3, true coefficient norm
.9R, correctly specified Poisson response, unit radially
clipped normal covariates, 512 holdout observations.
Actual n=N in simulations, but normalizer is public N.
All methods use the same data, capped responses and
independent standard normal OP and repair draws shared
across alternatives, not joint release. Exact censored,
quasi, normalized nonprivate regularized unconstrained
roots clipped to R are diagnostic oracles. Both private
methods solve their globally convex perturbed objective
by Newton iterations with backtracking on gradient norm
and add independent repair Gaussian noise before clipping.
No private exact-censored comparison: its uncapped
gradient is not globally bounded. No local/iterative
comparison in this round.

Derivative finite differences, magnitude and curvature
checks on 2001 points for each observed outcome and
C=1,2,5,10 (44,022 combinations); finite-sum conditional
unbiasedness and information checks on five means per
cap all passed. Maximum observed private solver residual
9.813916e-6 across 312 solves. Failure raises; neither
guaranteed termination nor a privacy-accounted failure
policy is proved. CDFs, roots, normal draws and residual
evaluations lack outward-rounded certification. The
numerical score clamps t to [-700,700] and k to [0,1],
so the implementation is not a certified evaluator of
the exact mathematical score. The experiments do not
establish production privacy.

Feasible configurations: quasi OP 21/24, normalized
OP 18/24. Both feasible in the same 18 cells. All missing
cells have .99*epsilon<=j in the chosen sufficient
accountant. At N=256,ridge=.002,epsilon=1 both fail for
all three caps; normalized additionally fails for cap 10
at (N,ridge,epsilon)=(256,.002,3),(256,.02,1),(2048,.002,1).
The normalization needed to match expected reference
curvature matters: a raw derivative bound of one is not
a free improvement after scaling the ridge comparably.

Median of configuration mean squared coefficient errors
to the true parameter (not per-coordinate MSE); oracles
across four cells per cap/ridge:

| Cap | Ridge | Exact censored | Quasi | Normalized |
|---:|---:|---:|---:|---:|
| 2 | .002 | .031124 | .044254 | .037301 |
| 2 | .02 | .186792 | .311047 | .269922 |
| 5 | .002 | .018590 | .021696 | .019115 |
| 5 | .02 | .050981 | .086491 | .067237 |
| 10 | .002 | .011238 | .011353 | .011350 |
| 10 | .02 | .014898 | .018092 | .016469 |

Private median comparison RESTRICTED to mutually feasible
cells, so no mismatched configuration averages:

| Cap | Ridge | Paired cells | Quasi OP | Normalized OP |
|---:|---:|---:|---:|---:|
| 2 | .002 | 3 | .027847 | .034429 |
| 2 | .02 | 4 | .345293 | .303506 |
| 5 | .002 | 3 | .034581 | .179999 |
| 5 | .02 | 4 | .125000 | .109911 |
| 10 | .002 | 1 | .003648 | .004391 |
| 10 | .02 | 3 | .025970 | .026230 |

Normalized OP wins 9/18 coefficient-risk cell means,
median paired cell risk ratio .985682, and wins 10/18
on holdout Poisson mean loss. It improves nonprivate
oracle fidelity in the displayed aggregate strata but
does not systematically improve private utility. It
also has fewer feasible calibrations. The main finding
is negative: boundedness and pointwise Fisher efficiency
are insufficient to justify replacing the simpler
capped-mean score. The prior stronger complementary
accountant and curvature bound are important comparators;
a pilot run with a weaker common half-normal accountant
and coarse quasi curvature bound was more favorable
to normalization but is not the final comparison.
The script prints per-method medians over all feasible
cells; use the paired restriction above for comparisons.
Full per-cell output regenerates in censored-results.json.
Eight replicates per cell, no uncertainty intervals,
synthetic correctly specified data only. Real count
data not yet evaluated; no production choice or API.

## 5. Coordination

Reviewed SUGGESTIONS.md d894092d... and REVIEW_FRONTIER.md
098cd8d8.... XREV-012 pertains to existing PCA/OLS Gram
helper consolidation; no new GLM production encoder
needed for this study. XREV-013 ratio tests/identified-set
semantics may apply to bounded transformed-response
inference, but neither a ratio estimand nor a confidence
set is constructed here. No new statistical guarantee
from that suggestion. XREV-008/009/010 dispositions in
LOCAL_EXTENSION.md and EXTENSION_FIT.md unchanged.
XREV-007 remains accepted and deferred to dedicated
inference. XREV-001–006 and XREV-011 unchanged.

Potential generality: normalize an unbiased scalar
likelihood score by a candidate-dependent positive
function to bound its magnitude without altering the
pointwise scalar Godambe information. This can preserve
a convex primitive only if the normalized score is
monotone for EVERY outcome, which must be proved.
For censored Poisson the tail conditional mean provides
that property via exponential-family monotonicity and
the decreasing M/mu ratio. Other count or censored
families need their own proof, and multivariate efficiency
and sensitivity/curvature tradeoffs must be evaluated.
No generic loss normalization or new library abstraction
recommended.

Next prioritize realistic count data and identification-aware
inference, rather than another small score modification
without a compelling new statistical regime. No changes
to other branches, PRs or production APIs.
