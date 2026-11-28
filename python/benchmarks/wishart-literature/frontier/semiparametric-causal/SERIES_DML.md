# Continuous series nuisances and privacy-aware DML

2026-11-28 research checkpoint. Ideal real-arithmetic Gaussian
addition/removal, one bounded row per user, stable disjoint folds,
iid sampling conditional on fixed balanced fold sizes. No production
API or certified numeric mechanism. This study deliberately leaves
the known categorical population-weight setting. The covariate
density is unknown to the learner, and the target is population ATE.
Assume consistency, conditional exchangeability and positivity.
Asymptotic intervals are not finite-sample honest confidence sets.

## 1. A compact private nonparametric nuisance learner

Let X in [0,1] have unknown Lebesgue density f bounded above and
below by positive public constants. Write e0=P(D=1|X), h_d=E[Y|X,D=d],
Y in [0,1]. Define two arm subdensities and two marked subdensities

    q_1=f*e0, q_0=f*(1-e0), t_d=q_d*(2*h_d-1).

Use a public orthonormal series phi=(1,sqrt(2)cos(2*pi*x),...),
p coordinates, on the reference Lebesgue measure. The series
is not assumed universal for arbitrary densities: cosine-only
approximation requires appropriate symmetry/smoothness (the
synthetic functions here are in its span at sufficient p).
Each row contributes (phi,(2Y-1)*phi) to its fold and treatment
arm only. Its squared norm is at most 2*(2p-1), attained at
X=0, outcome endpoint. Independent noise variance (2p-1)/rho_N
per coordinate releases the whole fold/arm tensor at rho_N-zCDP
by the Gaussian mechanism and disjoint parallel accounting.
No dense Gram matrices or separate covariate density release.

Recover the fold count from the sum of the two intercept
coordinates of q. Divide each coefficient vector by that private
count with public floor .05*nref, where nref is a public design
reference held fixed across neighbors. Reconstruct series q_d,t_d.
Floor q_d at a public positive value below the assumed true lower
arm-density bound and clip outcome and propensity predictions:

    qd_pos = max(qd_floor, qd_hat)
    m = q1_pos/(q0_pos+q1_pos)
    h_d_hat = clip((1+t_d_hat/qd_pos)/2,0,1)
    e = clip(m,delta,1-delta).

All steps after the release are postprocessing. Complement
fits in this study use the other fold's coefficients; with K>2
one may sum fold statistics before normalization. No public
realized count or known covariate distribution is required.
The arm density floor and propensity clipping threshold are
different parameters with different statistical implications.

## 2. Nuisance rates and privacy-dependent dimension

Let a_p bound the L2(Lebesgue) approximation error for each
of the four target subdensity functions. For a fold of size
Theta(n), the sampling squared error of the p empirical series
coefficients is O(p/n): orthonormality and bounded f,Y give
uniform second moments of the basis functions. The expected
squared Gaussian coefficient error after exact normalization
is O(p^2/(n^2*rho_N)), since p coordinates each have variance
O(p/rho_N) before normalization. The private count noise is
O_p(sqrt(p/rho_N)); relative count error is
O_p(sqrt(p)/(n*sqrt(rho_N))). When that relative error tends
to zero, the public count guard is inactive with probability
tending to one if nref is comparable to n and its floor lies
strictly below the realized fold count asymptotically. The
true coefficient norms are bounded by Parseval; expanding
the random normalization preserves the rate

    R_n = O_p(sqrt(p/n)+p/(n*sqrt(rho_N))+a_p).

No independence between noisy count and other coefficients
is needed for this order bound. Bounded density above transfers
L2(Lebesgue) error to L2(P_X). The lower arm density floor
ensures q_d>=floor in the truth; projection to that floor
does not increase q error. The ratio q1/(q0+q1) is Lipschitz
on the positive domain. For t/q, expand around the true
bounded t/q, so |t_hat/q_hat-t/q| is bounded by a constant
times |t_hat-t|+|q_hat-q| using the lower denominator bound.
Outcome clipping further contracts error. Thus both propensity
and outcome L2 errors obey R_n if the true propensity lies
in the overlap clipping interval. If not, add
||clip(e0,delta,1-delta)-e0||_2 to the propensity error.
The rates are for fixed public bounds and a fixed number
of balanced folds. Growing K, increasing density/overlap
constants, other feature systems and private model selection
require separate analysis.

For the AIPW remainder use the exact identity in ATE.md.
At fixed delta>0, it is bounded by a constant times the
product of the two nuisance error norms. For equal-rate
nuisances, sufficient root-n DML conditions are

    p=o(n^(.5)),
    p=o(n^(.75)*sqrt(rho_N)),
    a_p=o(n^(-.25)).

These follow from R_n=o(n^(-.25)), not necessary conditions
for every learner or DGP. If rho_N is of order n^(-r) and
a_p=O(p^(-s)), a sufficient polynomial sieve choice p~n^k
requires 1/(4s)<k<min(1/2,3/4-r/2).
The interval is nonempty at fixed rho if s>1/2,
and at rho_N~1/n if s>1. At rho_N~1/n the series dimension
must be o(n^1/4). These are approximation exponents for
the chosen basis, not universal smoothness lower bounds.
If nuisance rates differ, use the product directly;
if their stochastic errors cancel, the sufficient bound
can be loose. The result isolates a p-dependent privacy
restriction of this direct coefficient release, not a minimax
lower bound for all private series estimators.

An additional point: target-release privacy is not necessarily
the dominant asymptotic restriction. Even if its noise is
negligible at root-n scale, nuisance estimation must meet
the product condition, which can fail in a growing sieve.

## 3. A Gaussian-aware asymptotic DML interval

Use fixed public propensity clip delta and radius R=1/delta.
For fixed nuisance pilots the bounded AIPW pseudo-outcome
w has |w|<=R, from the exact armwise range in README.md.
Let z=w/R. Release pooled (N,S,Q)=(sum 1,sum z,sum(z²-1))
with independent precision a=.4*rho_S, b=1.6*rho_S, b
respectively. Exact rectangle sensitivity a+b=2*rho_S.
Training and score budgets compose rho_N+rho_S; pooling
is one conditional query, not K separate score noises.
The coefficient noise is independent of training and data
because its precision and radius are public and fixed.
Use public denominator guard .1*nref, and define

    theta_hat=R*Stilde/Ntilde,
    Vhat=R²*max(0,(Qtilde+Ntilde)/Ntilde
                       -(Stilde/Ntilde)^2),
    se²=Vhat/Ntilde+(R²/b+theta_hat²/a)/Ntilde².

Replace Ntilde by guarded count in the actual implementation.
No nonlinear repair enters an exact e-value calculation here:
this is asymptotic delta-method inference only.
The free square coordinate estimates the sampling score
variance; the final term is the count/score Gaussian variance.

Proof outline: if true e0 is inside the clipping interval,
nuisance errors are o_p(1) and their product is o_p(n^-1/2),
the fixed-fold cross-fit mean of w differs from the oracle
mean by o_p(n^-1/2). Indeed each fold's conditional bias
is the orthogonal remainder, and conditional variance
of the centered score difference is O(R_n^2/n) for bounded
outcomes and fixed positivity. Condition on each fold's own
complement fit and combine a fixed number of bounds; do not
condition on all pilots jointly. The oracle score CLT has
variance V=Var(w0), the nonparametric ATE efficiency bound
under the usual iid model. Bounded score convergence also
gives consistency of the empirical second moment by the same
foldwise argument. Assume V>0. If n*rho_S has positive
limit or tends to infinity, n*sqrt(rho_S) tends to infinity,
so count noise relative to n and square noise per row vanish.
The ratio expansion gives

    theta_hat-theta0 =
      (sum_i(w0_i-theta0))/n
       +(R*Z_S-theta0*Z_N)/n + o_p(n^-1/2).

Here Z_N,Z_S are independent centered Gaussian noises with
variances 1/a,1/b, independent of the sample and all nuisance
fits. The Gaussian contribution is first order if n*rho_S
converges to a positive constant. With rho_S fixed or
n*rho_S -> infinity it vanishes at root-n scale. If
a=c_a*rho_S,b=c_b*rho_S and n*rho_S -> t in (0,infinity),
the limiting variance of sqrt(n)*(theta_hat-theta0) is

    V + (R²/c_b+theta0²/c_a)/t.

Studentization with the displayed se is consistent for
these regimes; the symmetric normal interval has pointwise
asymptotic coverage under the conditions, not a finite-sample
or uniform guarantee. At n*rho_S -> infinity it attains the
nonprivate semiparametric efficiency bound if nuisance rates
hold. If n*rho_S -> 0, the preceding root-n expansion does
not establish validity (a different noise-dominated scaling
and remainder conditions may be possible). Pilot-dependent
Gaussian scales require additional convergence/stable-limit
arguments; the experiment uses a public radius.

If clipping excludes e0, h consistency may still identify
the ATE, but bias can be first-order in outcome error. The
score variance need not be the efficiency bound and the
preceding DML expansion is not automatically valid. A variance
correction cannot repair that bias. The experiment explicitly
includes such stress cases.

## 4. Continuous simulation

Run node series.mjs 512, node series.mjs 2048, node series.mjs
8192, and node series.mjs --test. Batches use seeds 591702+n.
The original 100-replicate full sweep exceeded the execution
limit; completed 40 replicates per configuration for 512 and
2048 and 20 for 8192. Eight DGP/privacy configurations per
size: overlap parameter .03 or .25, simple/complex nuisance
frequencies, rho=.25 or 20/n. 800 datasets total, 14 estimates
per dataset (11,200), paired draws across methods. Compare
p=3,8,20 series fits (private and nonprivate), delta=.05,.2,
and private oracle nuisances. 65% of private budget for
nuisances, 35% for score; oracle spends full budget on score.
Oracle outcome fits remain correct even if oracle propensity
is clipped, but are not necessarily efficient in that case.
The oracle diagnostic error fields in the JSON are zero
placeholders (not computed); do not read them as zero
propensity error when clipping is active.

Sample X from f(x)=1+.3*cos(2*pi*x); learner does NOT know f.
Simple e=.5+(.5-overlap)*cos(2*pi*x); complex uses a weighted
mixture of frequencies 1 and 6. Baseline outcome mean
.35+.1*cos(2*pi*x)+.06*cos(2*pi*j*x), j=2 or 7.
Treatment effect .2+.08*cos(4*pi*x), population ATE .2
by Fourier orthogonality with f. Bounded symmetric outcome
noise +/- .1. The stated overlap is a lower bound; the
complex propensity may not attain it. Public arm-density
floor .01 is below all true arm-density bounds (.7*.03).
The full true marked subdensity functions lie in the
20-coordinate basis; smaller bases may be misspecified.
Thus this is a continuous finite Fourier-family pilot,
not a general high-dimensional or real-data validation.

Mean corrected/naive coverage across simple/complex settings,
p=8, at fixed rho=.25:

| n | overlap bound | delta | Corrected | Naive | mean abs population bias |
|---:|---:|---:|---:|---:|---:|
| 512 | .25 | .05 | .900 | .363 | .0612 |
| 2048 | .25 | .05 | .975 | .400 | .00244 |
| 8192 | .25 | .05 | .925 | .500 | .000236 |
| 512 | .03 | .2 | .800 | .488 | .0312 |
| 2048 | .03 | .2 | .663 | .438 | .0146 |
| 8192 | .03 | .2 | .550 | .550 | .00706 |
| 8192 | .25 | .2 | .950 | .900 | .000229 |

At n=8192, rho=20/n, overlap .25, p=8 and delta=.2,
corrected coverage .950 vs naive .325, mean width .0672.
At overlap .03 the corresponding corrected coverage .675,
naive .250, mean width .0680. Under fixed rho and overlap
.25, delta=.2, corrected coverage is .900,.950,.950 as n
grows; under .03 coverage deteriorates, even though point
MSE can look favorable at smaller sample sizes. The bias
diagnostic is numerical quadrature of the actual signed
fold-average conditional population bias using the true
synthetic density and nuisances; it is not a private
confidence certificate. Differences across sizes are pilot
estimates with substantial Monte Carlo variability (40 or
20 replicates per individual configuration). Do not claim
precise coverage or monotone convergence from these data.

At n=512, fixed rho, averaged across overlap/complexity,
p=3,8,20 and delta=.05 private MSE .0152,.0213,.0597;
more expressive bases can worsen finite-sample nuisance
accuracy. At n=2048 these are .0008,.0009,.0017 (rounded).
The 20-coefficient correct basis is not a uniform winner.
This motivates public smoothness-based tuning or separately
private adaptive selection rather than simply maximizing p.
No private model selection has been performed.

The score variance correction greatly improves coverage
relative to ignoring Gaussian noise in low-rho regimes.
It is insufficient under substantial nuisance bias.
The oracle comparator is much closer to nominal even when
the fitted estimator undercovers. All results are exploratory;
no proof of finite-sample honesty, real-data performance
or general minimax efficiency. The LCG/Box-Muller RNG is
idealized simulation only. Execution used the checked-in
computational body with Node file I/O replaced by return.
Basis sensitivity, score moment and stable deletion tests
passed. Results in series-results-{512,2048,8192}.json.

## 5. Review disposition and next work

Rechecked SUGGESTIONS.md and REVIEW_FRONTIER.md. No new IDs
beyond XREV-007. Prior dispositions retained. XREV-007:
asymptotic nonprivate DML and private oracle comparisons
are statistical diagnostics only, not finite-sample honest
tests or identification lower bounds. XREV-005: affine
reuse of score squares from these nonlinear ratio nuisances
would require a substantially larger or approximate workload;
direct adaptive compression is appropriate here. XREV-004
and XREV-006 remain separate reconstruction objectives,
not needed for this asymptotic rate analysis.
Cross-cutting applicability: direct bounded orthonormal
coefficient releases have a sampling/approximation/privacy
rate decomposition that applies to density ratios,
conditional means, and other series-based nuisance learners.
The distinction between first-order score privacy and
higher-order nuisance privacy is relevant to orthogonal
estimating equations beyond ATE. No other branches edited.

Next investigate a less favorable multivariate or
nonparametric nuisance family (vary effective dimension
and smoothness), joint public model-complexity/budget choices,
clipping bias mitigation or overlap-weighted estimands,
and public causal data. Compare higher-order bias correction
only after establishing ordinary DML rate/coverage failures.
Retain the finite-sample categorical methods as distinct
honest-inference baselines; do not confuse the Wald intervals
here with those guarantees.
