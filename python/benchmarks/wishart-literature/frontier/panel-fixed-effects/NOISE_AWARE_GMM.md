# Noise-aware dynamic GMM and predictable-score inference

Checkpoint 2026-11-28. Follow-up to [DYNAMIC_PANEL](DYNAMIC_PANEL.md).
Scalar complete bounded panel, whole-person addition/removal. Ideal
Gaussian arithmetic. No production API. The statistical model is
separate from the privacy domain. All public choices in this study
(including lag caps, projection weights, coefficient bounds, noise
weights and shrinkage reference) are fixed without confidential data.

## Review coordination

Re-read SUGGESTIONS.md and REVIEW_FRONTIER.md, sixth pass. XREV-001:
the previous exact diagonal linear workload optimality is retained,
but point-estimator MSE is a different objective. XREV-002/003:
retain the distinct dynamic-panel lag and sum-direction results;
no new amplification. XREV-004/006: demonstrate reconstruction
effects using the identical shared-lag Gaussian experiment; no PSD
projection of indefinite cross-moments. XREV-005/007: finite-sample
score inversion uses a public count upper bound and predictable
innovation mgf, with exact nonprivate same-test comparator. This is
not an optimal-test confidence-set lower bound. XREV-008/011:
dynamic cluster cross-moments share bounded vector accumulation
and affine decoding but NOT the PSD selected-column geometry.
XREV-009: the GLS estimator is postprocessing of an existing
experiment, not a new fixed-marginal extension. XREV-010: compute
the exact covariance of the affine score, retaining correlations.
XREV-012: no direct application of the Gram+cross consolidation
to the indefinite dynamic moments; no new production constructor.
XREV-013: use score inversion, not direct ratio intervals assuming
a denominator of known sign; distinguish confidence-set hull,
empty/full sets, point coverage and continuous enclosure. The
positive/negative score parts needed for the suggested ratio bet
are not affine in these released A,B moments, and releasing them
just for this test is not justified here. No review or other
branch edits.

## 1. Gaussian moment-error reconstruction

Write x=(Atilde,Btilde)=(A,B)+eta with fixed Gaussian covariance

    Sigma = [[U,C],[C^T,V]],

where A and B are the summed cluster moments in DYNAMIC_PANEL.
At any candidate beta the score and its exact privacy covariance are

    g(beta)=Btilde-beta*Atilde,
    Omega(beta)=V+beta^2 U-beta(C+C^T).

These formulas apply to any affine score using a fixed public
linear decoder; the shared-lag strategy has off-diagonal C
and Omega. No assumption that its decoded coordinates are
independently noised.

Fixed GLS chooses W=Omega(.7)^-1, a public positive definite
matrix. Minimize g^T W g on [0,1], i.e. clip
(Atilde^T W Btilde)/(Atilde^T W Atilde). This accounts only for
privacy noise, not the sampling covariance of cluster scores;
it is not an efficient-GMM claim.

For fixed W, conditional on the realized sample moments,

    E_eta[g^T W g - tr(W Omega(beta))]
        = (B-beta A)^T W (B-beta A).

The bias-corrected objective is quadratic in beta with curvature
coefficient Atilde^T W Atilde-tr(W U) and linear coefficient
-2(Atilde^T W Btilde-tr(W C)) (W symmetric). For positive
curvature minimize by clipping the vertex; otherwise compare
endpoints (handle a constant objective explicitly). The benchmark
uses a 101-point public grid instead of exact minimization.
Unbiased objective is not unbiased argmin. Under weak identification
the curvature can become negative, forcing endpoint choices.

An alternative is the working Gaussian model with unknown latent
identifying vector a and exact latent relation B=beta*a. Put
F=[I;beta I], P=[-beta I,I]. Then

    min_a (x-F a)^T Sigma^-1 (x-F a)
      = (P x)^T (P Sigma P^T)^-1 P x
      = g(beta)^T Omega(beta)^-1 g(beta).

Proof: the affine set of residual vectors x-Fa equals the set
r satisfying P r=P x, since ker P=col F. Minimizing the positive
definite quadratic with that linear constraint gives
r=Sigma P^T(P Sigma P^T)^-1 P x. This also proves the
matrix-parameter version for any full-row-rank constraint P
whose kernel is the working latent mean space. No log determinant
of Omega(beta) is added: the original likelihood has constant
Sigma and profiles a rather than integrating it out. This is
exact for a deterministic latent moment-error model, NOT the
actual panel likelihood, because empirical B-beta A is not zero
even at the true beta. Do not infer likelihood-ratio coverage
from this profile objective without a separate sampling model.

A heuristic regularized GLS adds lambda*(beta-.5)^2 to g^T W g
with lambda=tr(W U) >=0 (expected noise contribution to the
uncorrected quadratic curvature). Its clipped vertex is

    (Atilde^T W Btilde + .5 lambda) /
      (Atilde^T W Atilde + lambda).

This is deliberately simple public shrinkage, not a minimax
estimator and not an identification guarantee. Include the
data-independent .5 estimator to expose improvements driven
by shrinkage rather than information in the private moments.

## 2. Public lag cap and projection

Compare first lag only (l=2), first three lags (l=2,3,4),
all lags (l=2,...,T-1), a public one-dimensional projection
of all moments with weights proportional to .7^(l-2), and
the previous minimal shared-lag encoding with diagonal
score-risk allocation at reference .7. All are alternative
releases at full rho, not simultaneously released mechanisms.

For weights w on lags, a public one-dimensional projection
(w^T A,w^T B) has isotropic squared sensitivity <=
8 R^4 (sum |w_l| (T-l))^2, from the triangle inequality.
No assertion of simultaneous attainment for arbitrary signs
of w. Unlike the full all-lag release, choosing a smaller
public cap actually reduces calibrated noise; dropping
coordinates after releasing all lags does not recover the
smaller-cap experiment. Optimizing w for the population
identifying moment requires a sampling/reference model.
The geometric weights are a public heuristic, not privately
estimated or workload optimal. No adaptive selection here.

## 3. Predictable innovation representation and finite-sample test

At the true beta suppose the dynamic model
y_t=alpha+beta*y_(t-1)+epsilon_t holds with |y_t|<=R, and
innovations are conditionally centered sigma-subgaussian
given prior levels, individual effect and initial conditions.
For a complete trajectory and l>=2, write n=T-l. Then

    g_l(beta) = sum_{t=l}^{T-1} y_(t-l)(epsilon_t-epsilon_(t-1))
              = sum_{j=l-1}^{T-1} c_j epsilon_j,

where c_(l-1)=-y_0, c_(T-1)=y_(T-1-l), and for l<=j<T-1,

    c_j=y_(j-l)-y_(j+1-l).

Each coefficient is predictable because j+1-l<=j-1.
The sequence of exponential supermartingale bounds yields

    E exp(s*g_l(beta)) <= exp(s^2 v_l/2),
    v_l = sigma^2 R^2 [2+4(n-1)].

Indeed the two endpoint coefficients have magnitude <=R
and n-1 interior coefficients <=2R. This is a linear-in-T
sampling proxy rather than the quadratic worst-case proxy for
a generic bounded whole-person score. It is NOT a smaller DP
sensitivity: privacy still ranges over arbitrary bounded
trajectories. More generally, if a public bound D on actual
calendar increments is valid under the sampling model, replace
4R^2 by D^2 for the interior coefficients; no such improvement
is used in the experiment. The temporal argument depends on the
sequential conditional mgf, not conditioning on the whole
realized instrument matrix. It fails if the instrument uses
future innovations, or if clipping/outcome-dependent eligibility
invalidates that mgf. Arbitrary cluster dependence is not covered.

For independent persons and a public count upper bound Nmax,
the aggregate proxy is Nmax*v_l. The same reasoning applies
conditional on a fixed count with independent trajectories;
the count bound is an inference assumption, not a release of
an exact sensitive count. Independent ideal Gaussian privacy
noise adds Omega_l(beta), the exact marginal variance of the
affine score. Hence the set

    { beta in [0,1]:
        (Btilde_l-beta Atilde_l)^2
         <= 2 log(2/alpha) [Nmax*v_l+Omega_l(beta)] }

covers the true beta with probability >=1-alpha. No noisy
denominator inverse, estimated bread or identification lower
bound needed for validity. It may be empty, disconnected,
or the entire parameter domain. This is point coverage for
a true scalar parameter, not simultaneous coverage of an
identified set or an ATT estimand. For multiple public lag
tests, intersect using Bonferroni or a justified joint mgf
bound; no independence of lag scores is required for the
union bound. Replacing Nmax by a private noisy upper
confidence bound on count requires allocating its failure
probability and including the count release in the privacy
calibration. No private count used here.

The scalar test is a quadratic inequality, permitting exact
continuous inversion in real arithmetic. The prototype uses
200 cells, rejects a cell only when the Taylor lower bound
on the quadratic is strictly positive everywhere, and reports
the hull of remaining cells, retaining emptiness. This is
an outer enclosure rather than finite-grid point coverage;
no directed-rounding guarantee. This distinction is a concrete
response to XREV-013.

## 4. Executed experiments

Run OPENBLAS_NUM_THREADS=1 python noise_aware.py (NumPy only).
Executed in the container with seed 19553. Geometry seed 312:
100 random positive definite GLS profile identities and 5200
lag-level predictable-score identities passed, spanning 400
trajectories of lengths 4,8,16,32.

36 data configurations, 100 replicates: T=8,16,32;
N=100,500,2000; rho=.25,2; beta=.3,.85. 3600 data sets,
18000 alternative private releases, 90000 point estimates
(5 strategies x 5 reconstruction rules). Same data across
strategies, independent Gaussian draws across strategies.
Within each release all estimators see the same noise. Exact
nonprivate identity-weight sample estimate also recorded
for each representation. The generator is the earlier bounded
AR(1) random-intercept model: mu uniform [-.3,.3], y_0=mu,
innovations independent +/- .1, y_t=mu+beta*(y_(t-1)-mu)+eps_t.
No clipping necessary. No adaptive privacy allocation, no
sampling covariance supplied to GLS, no claim of simulation
realism. Profile and corrected objective minimized on grid
spacing .01, fixed and regularized GLS use closed form.

Median per-configuration POPULATION coefficient MSE ratio
to all-lag isotropic identity-weight GMM (not the previous
checkpoint's perturbation metric):

| Release | Identity | Fixed GLS | Corrected | Profile | Shrink |
|---|---:|---:|---:|---:|---:|
| First | .8301 | .8301 | .5122 | .6578 | .6292 |
| First three | .9481 | .9481 | .6675 | .7188 | .7159 |
| All | 1 | 1 | 1.0190 | .9425 | .5885 |
| Projected | 1.0536 | 1.0536 | .9740 | .9562 | .8500 |
| Shared diagonal | .9519 | .7272 | 1.0818 | .7982 | .3993 |

Shared fixed GLS and shared shrink beat the all/identity
baseline in all 36 configurations. The shared experiment
contains strong correlations between decoded A,B, which the
identity fit ignores. Corrected and profile estimators are
not uniformly preferable. First-lag identity beats all-lag
identity in 21/36 configurations, but not universally.
Median configuration population MSE by true beta:

| Release/reconstruction | beta=.3 | beta=.85 |
|---|---:|---:|
| All / identity | .06446 | .52424 |
| First / identity | .14678 | .34209 |
| Shared / identity | .06123 | .54535 |
| Shared / fixed GLS | .05274 | .21106 |
| Shared / shrink | .02718 | .14457 |
| No-data midpoint | .04000 | .12250 |

The no-data midpoint is a crucial comparator. Shared shrink
beats it in only 18/36 configurations; the median paired
MSE ratio to the midpoint is .99675. Shared fixed GLS beats
the midpoint in only 5/36; first-lag identity in 7/36.
The gains against a bad private estimator are not evidence
of strong private identification. At N=2000,rho=2,T=32,
beta=.85, first-lag identity MSE=.02435, shared fixed GLS
=.03738, shared shrink=.05479, nonprivate first-lag MSE
=.00013. Stronger data can favor less shrinkage or fewer
instruments. This is not an argument for a universal
midpoint estimate; results depend on the selected parameter
values and public interval.

## 5. Executed finite-sample first-lag inference

Same 3600 simulated data sets, 7200 intervals (private
first-lag release and exact nonprivate moments). Use R=1,
sigma=.1, Nmax=nominal N (true N equals it in this benchmark).
The public parameter set is [0,1]. 200 continuous-enclosure
cells, nominal 95% coverage. Mean configuration summaries:

| True beta | Release | Coverage | Width | Full domain |
|---|---|---:|---:|---:|
| .30 | Private | .99722 | .96990 | .86556 |
| .30 | Nonprivate | 1.00000 | .91621 | .66444 |
| .85 | Private | .99389 | .97683 | .90333 |
| .85 | Nonprivate | 1.00000 | .95124 | .77944 |

Minimum private configuration coverage .98 at beta=.3,
.97 at beta=.85. Empirical coverage not a proof; the theorem
gives at least 95% under assumptions. Even the nonprivate
same-test baseline is mostly full-domain: weak identification
and conservative public proxy/test design matter, not only
privacy. This is not an optimal-testing lower bound
(XREV-007). The JSON is generated locally by the script;
the tables above record the executed run. No public data,
multi-lag simultaneous inference, alternative stronger
conditional proxy, adaptive selection or production
numerical certification performed.

## 6. Generality and next directions

Flag for cross-cutting reviewer: the exact Gaussian profile
identity works for any linear constraint P on a latent
moment vector with known covariance; useful for noisy
IV/GMM, contrast fitting and constrained sufficient
statistics, with separate sampling validity. A deterministic
working Gaussian mean restriction is not a sampling likelihood.
The predictable-score identity is a more model-specific
result: adjacent innovation differences can be regrouped into
predictable instrument differences plus boundaries, allowing
a sharper inference proxy than a generic bounded-cluster
score. This could apply to temporal IV and differenced
martingale scores; not transferable to arbitrary cluster
sampling or private nonlocal nuisance elimination.

Next: system GMM with justified initial-condition restrictions;
joint level/difference moment sensitivity; public data
validation and more informative inference (e.g. model-justified
increment bounds, exact sampling diagnostics), before another
covariance sweep. No production changes.
