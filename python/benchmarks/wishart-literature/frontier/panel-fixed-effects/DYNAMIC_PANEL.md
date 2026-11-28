# Dynamic panels: shared lag differences and exact sensitivity

Checkpoint 2026-11-28. Scalar dynamic panel with public T>=3 calendar
periods, complete bounded trajectories |y_t|<=R unless specified,
whole-person addition/removal. Time indices 0,...,T-1. Ideal Gaussian
arithmetic; no production API. This is not event replacement, nor
a privacy proof for clipping or selecting trajectories that displace
other users.

## Review coordination

Re-read SUGGESTIONS.md and REVIEW_FRONTIER.md, fifth pass; no new
identifiers beyond XREV-011. Reviewed the sibling time-series moment
README and parent gaussian-iv-gmm/README. XREV-001: exact diagonal
workload optimum below, not arbitrary covariance optimum. XREV-002:
now relevant, but its golden-ratio amplification is for scalar lag
event replacement; here whole-person addition and first differences
yield a different sharp factor-three amplification. XREV-003:
explicit slack proof below, not merely zero at contacts. XREV-004,
XREV-006: no PSD repair of this indefinite IV cross-moment; bounded
ratio reconstruction is a heuristic. XREV-005, XREV-007: no new
inference guarantee; the benchmark separates coefficient perturbation
from population parameter error and records identification strength.
XREV-008: share bounded cross-moment output algebra, not row-additive
sensitivity after temporal expansion. XREV-009: amplification
retains or improves existing coordinate precision (not an unchanged
marginal extension); shared endpoint encoding changes covariance.
XREV-010: candidate scores reconstruct affinely, but statistical
validity and actual noise-law correction still needed. XREV-011:
protected-unit scores sum over overlapping equations before outer
products; see section 5. No changes to other branches.

## 1. Scalar Arellano-Bond moment workload

Model y_it=alpha_i+beta*y_i,t-1+epsilon_it. First differencing
removes alpha_i but does not make lagged differences exogenous.
For l>=2 use moment E[y_i,t-l*(Delta y_it-beta Delta y_i,t-1)]=0,
when the innovations are sequentially mean zero with respect to
past levels (including initial conditions). The standard reference
is Arellano and Bond (1991), doi:10.2307/2297968. Collapsing
instruments by lag is a statistical choice, not just an encoding:
see Roodman (2009), doi:10.1111/j.1468-0084.2008.00542.x.
It drops some moment restrictions and can reduce instrument
proliferation. No assumption that system GMM's extra level
instruments are valid; those require additional restrictions.

For each trajectory and l=2,...,L<=T-1, define n_l=T-l,

    A_l = sum_{s=0}^{n_l-1} y_s (y_{s+l-1}-y_{s+l-2})
    B_l = sum_{s=0}^{n_l-1} y_s (y_{s+l}-y_{s+l-1}).

The score per cluster is B-beta A. Aggregate A and B over persons.
No nuisance estimate or nonlocal projection needed. Identity-weight
GMM minimizes ||B-beta A||^2; the experiment restricts beta to [0,1].
Other weights, regressors, time effects and system GMM need separate
analysis. Bounded-domain clipping of an unbounded model may destroy
the moment restrictions; the experiment generates bounded outcomes
directly instead.

Each absolute coordinate is <=2 R^2 n_l, and alternating trajectories
y_s=(-1)^s R attain all magnitudes simultaneously, with A_l=-B_l.
Therefore for nonnegative diagonal weights on A and B, the exact
squared sensitivity is 4 R^4 sum_l n_l^2 (w_A,l+w_B,l).
For isotropic release it is 8 R^4 sum_l n_l^2, order T^3 for all
lags and order T^2 for a fixed finite lag set. In particular the
overlap does not reduce this worst-case bound. This is independent
of number of people. Dividing moments by n_l changes noise units
and the identity-weight objective; it is not free statistical gain.

For beta>=0 the exact direct score norm sensitivity is
2 R^2 (1+beta) sqrt(sum_l n_l^2) by the same simultaneous witness.
A direct candidate-specific release is a useful alternative, but
cannot be reused for arbitrary candidates at no additional cost.

## 2. Free sum-direction precision

Let D_l=B_l-A_l and S_l=B_l+A_l. In each equation write
a=y_{s+l}, b=y_{s+l-1}, c=y_{s+l-2}. The convex quadratic
(a-2b+c)^2+3(a-c)^2 is at most 16R^2 on the cube: evaluate
its vertices. Multiplying by y_s^2<=R^2 and applying Cauchy
to the vector sum of n_l terms gives

    D_l^2+3 S_l^2 <= 16 R^4 n_l^2.

Hence q(A,B)=sum_l (D_l^2+3 S_l^2)/2 has the same exact
threshold 8 R^4 sum n_l^2 as the isotropic q0=sum(A_l^2+B_l^2).
All alternating trajectories attain it. At unchanged privacy
scale, contract noise in the orthonormal sum direction by sqrt(3)
and keep the difference noise unchanged. This covariance dominates
isotropic in PSD order, not necessarily its unchanged nonlinear
GMM estimator. No global Pareto certificate: simultaneous contacts
do not span the entire joint query space.

For one fixed lag and beta=1 the score lies entirely in the
difference direction, hence this enhancement does not reduce
its variance. For beta near 1 the sum-direction gain is small.
The experiment reports a negative result for coefficient error
when many instruments are retained.

## 3. Shared lag sums and boundary corrections

For complete trajectories define B_l also at l=1. Then

    E_l=y_{T-l}(y_{T-1}-y_{T-2}),
    A_l=B_{l-1}-E_l.

This shares interior products between adjacent lag coordinates.
One candidate encoding is (B_1,...,B_L,E_2,...,E_L), with
2L-1 coordinates. It has one redundant coordinate for the target
workload. A minimal strategy is

    (A_2, B_2,...,B_L, E_3,...,E_L),

with 2L-2 coordinates, the SAME dimension as direct collapsed
A,B. Its benefit is a different sensitivity shape, not a reduction
in collapsed dimension. Each E_l bounded by 2R^2 instead of
2R^2 n_l, with all coordinate bounds attained on an alternating
trajectory. For each strategy the diagonal precision constraints
are therefore exact. For public linear workload weights a_j>0 on
encoded coordinate noise variances and absolute bounds b_j,
the exact diagonal optimum is

    sigma_j^2=b_j/sqrt(a_j) * sum_i b_i sqrt(a_i)/(2rho).

Proof: constraint sum b_j^2/sigma_j^2<=2rho; Cauchy-Schwarz
gives equality at displayed allocation. For total score variance
at public beta_ref, direct weights beta_ref^2 for A, one for B.
In minimal strategy A_2 weight beta_ref^2, B_2..B_{L-1}
weight 1+beta_ref^2, B_L weight 1, E_3..E_L weight beta_ref^2.
This is an optimum only in the fixed strategy's independent-noise
class, not a certificate for arbitrary correlated precision
or the coefficient MSE. The strategy induces correlation in
decoded adjacent score coordinates, which matters for GMM weighting.

For uncollapsed instruments, write P_{s,t}=y_s (y_t-y_{t-1})
for 0<=s<t<=T-1. Every required product is either P_{s,t}
or P_{s,t-1} with t>=s+2. Their union is the triangle except P_{T-2,T-1},
which neither workload uses (no later equation). The separate
naive release has (T-1)(T-2) entries. The shared triangle has
T(T-1)/2-1 coordinates, strictly fewer for T>=4; equal for T=3. Each bound is 2R^2, simultaneously
attained, giving exact squared sensitivity 4R^4 times the
number of retained products. Triangle products are linearly
independent as quadratic polynomials (each fixed s is a
triangular difference transform of monomials y_s y_t,
including y_s^2). The actual required collapsed A,B are
independent as well: on diagonal l of P, B_l sums the
whole diagonal, A_{l+1} sums all but its last entry;
where both exist the diagonal has at least two terms.
Thus no further linear dimension reduction of unrestricted
collapsed moments, absent extra domain constraints.

## 4. Missingness and adjacency

Use actual calendar differences; never silently treat the previous
observed date as the previous period. Eligibility for an equation
at (t,l) requires observed t,t-1,t-2,t-l. The direct A,B and
sum/difference sensitivity proofs still hold by summing only
eligible equations (same mask in both coordinates). If at most
r observations per person, the number of eligible equations for
each lag is <=min(T-l,max(0,r-2)) (each t is at least the third
observed time). For l>=3 a further safe bound r-3 holds because
t-l is a distinct earlier observation. These are safe count
envelopes, not simultaneous extremal occupancy certificates.
The endpoint-only identity fails with arbitrary missingness:
shifting an eligible equation by one period shifts its
eligibility mask, and internal holes can introduce corrections.
A mask-specific linear strategy needs an explicit sensitivity
proof. Do not apply the complete-panel endpoint mechanism to
arbitrary missingness, and do not infer statistical exogeneity
conditional on arbitrary outcome-dependent eligibility.

Row-event addition/removal is another different adjacency.
At fixed lag, a newly occupied calendar period can enter as
instrument, current, previous or second-previous value, affecting
at most four eligible equations. Some roles coincide at l=2.
Thus a safe per-coordinate bound for row add/remove is 8R^2
per lag with no displacement and fixed calendar policy; sharper
joint geometry requires separate analysis. Insertion into a
sorted observed-time sequence is a different transformation.
The time-series sibling's event-replacement result does not
automatically transfer to either domain.

## 5. Cluster inference and identification handoff

The additive moment vector h_i=(A_i,B_i) is indefinite, not a
PSD Gram column. The selected-column shifted-ball proof from
SCORE_COMPRESSION does not apply. For cluster-robust GMM,
meat at beta is sum_i (B_i-beta A_i)(B_i-beta A_i)^T, not
a sum over individual equations. One can normalize h by its
certified bound, release its quadratic lift (including count
if needed), then reconstruct directional score squares affinely.
For a fixed pilot beta, a smaller direct score lift is possible.
Both require independent cluster or other justified sampling
assumptions; a pilot fixing an unknown parameter is not itself
a null-mean guarantee. Conditional-on-entire-trajectory-design
inference from MULTI_SCORE is generally inappropriate because
lagged instruments are functions of outcomes/innovations.
Use independent-person moments or a proved temporal martingale
argument. No iid equation-level standard errors. Shared algebra
for XREV-008/010/011: bounded vector, accumulate first and
outer-product moments, affine decode and compute actual Gaussian
score variance; retain separate temporal stability and sampling
proofs. This is also a concrete nonreuse example for the
PSD-column calibration.

For the generated model y_t=mu+delta_t, delta_0=0,
delta_t=beta delta_{t-1}+epsilon_t, independent centered
innovations variance sigma^2, E A_l =
-(1-beta) beta^{l-2} sum_{s=0}^{T-l-1} Var(delta_s).
This follows from conditioning future innovations on delta_s,
with Var(delta_s)=sigma^2(1-beta^{2s})/(1-beta^2). At fixed
T identification can weaken near beta=1, while sensitivity
does not shrink. The leading expected A moment at the
longest lag is zero in this specific initialization.
A noisy ratio can thus be unstable even with many valid
instruments. Private instrument selection must account for
selection (or use a public lag cap); no automatic improvement
from choosing all instruments.

## 6. Executed benchmark

Run OPENBLAS_NUM_THREADS=1 python dynamic_panel.py (NumPy).
Executed 21,544 trajectory/lag configurations (exhaustive
signed vertices plus 200 interior draws for T=3..10, all L)
checking shift identities, direct and amplified bounds, and
attainment. Seed 76912: 108 configurations, 100 replicates,
10,800 datasets, 64,800 private estimates. T=8,16,32;
L=2,6,T-1; N=100,500,2000; rho=.25,2; beta=.3,.85.
Random intercept mean uniform [-.3,.3], initial value equal
to that mean, independent Rademacher innovations +/- .1.
No clipping necessary, |y|<=1 by geometric series. True
difference moments valid. Scalar identity-weight GMM clipped
to public [0,1], exact same solver on nonprivate moments as
reference. Compare six ideal Gaussian mechanisms, same
data, partly paired Gaussian draws (direct trio shares draws,
compact pair shares draws, minimal uses independent draw).
Public reference beta_ref=.7 chosen for diagonal score-risk
allocations, no private pilot. Measures privacy perturbation
relative to the nonprivate sample estimate and population
parameter MSE; recorded summary focuses on perturbation.
No optimized GMM weight or inference.

Median configuration MSE ratios vs direct isotropic:

| Strategy | All | Wins/108 | p90 | One lag | All lags |
|---|---:|---:|---:|---:|---:|
| Direct diagonal | .99439 | 58 | 1.05697 | .9689 | 1.0016 |
| Direct sum amplification | 1.15583 | 43 | 1.39523 | .9621 | 1.3024 |
| Shared lag isotropic | 1.05167 | 43 | 1.36380 | 1.1378 | 1.0353 |
| Shared lag diagonal | .98411 | 60 | 1.19128 | 1.0772 | .9610 |
| Minimal shared diagonal | .94845 | 67 | 1.10720 | 1.0245 | .9455 |

Removing the redundant coordinate helps relative to the full
shared strategy, but the gain is modest and not universal.
Sum amplification is covariance-dominating for the release yet
worsens the unchanged identity-weight GMM estimate in many
all-lag configurations. This is evidence against using raw
covariance dominance as a sufficient justification for a
nonlinear estimator design. No claim about optimal reconstruction.
Full JSON is generated locally by the executed script.

At beta_ref=.7 and all lags, the exact minimal-strategy diagonal
score-variance optimum divided by the direct diagonal optimum is
.8603, .6768, .5929, .5534 for T=8,16,32,64 respectively (one lag:
ratio one). Thus improved linear risk is much larger than the
observed coefficient-risk gain. From the executed JSON, median
configuration population MSE for beta=.3 is .000532 nonprivate,
.08084 direct isotropic, .06349 minimal diagonal; for beta=.85
it is .001403, .43489, .43417 respectively. These are medians
of MSEs, not paired ratios. The near-unit-root setting is notably
harder for these mechanisms at the stated public bounds.

Potential generality: shared shifted-window cross-products with
boundary correction may apply to lagged IV, finite-difference
scores and temporal moment workloads, with explicit eligibility
masks. Exact simultaneous extrema and diagonal workload
allocation are reusable proof patterns, not transferable bounds.
Flagged for the cross-cutting reviewer.

Next: direct comparison to public lag-limited estimators and
noise-aware GMM weighting; system GMM additional assumptions
and shared level/difference moments; missingness-aware strategies;
cluster inference with identification diagnostics and a public
panel dataset. No production changes.
