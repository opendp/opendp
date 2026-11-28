# Exact directional cluster-score compression

Checkpoint 2026-11-28. Follow-up to CLUSTER_INFERENCE.md. Entire-person
addition/removal, public row norm and visit caps; independent-person
sampling for the inference statements, ideal Gaussian arithmetic. No
production API. Distinguish a private user's rows from a sampling cluster.

## Review coordination

Re-read SUGGESTIONS.md and REVIEW_FRONTIER.md on statistical-mechanism-review
(fourth pass). XREV-001: earlier contrast workload optima retained, no
claim that the following covariance optimizes interval width. XREV-002:
deferred to dynamic panels. XREV-003: apply the existing unit-ball
count-energy deficit, with a new *exact* ball representation; contacts
now certify maximality for even visit caps. XREV-004/XREV-006: no repair of
the evaluation release; finite-sample correction uses its full Gaussian
covariance, not PSD-repaired sufficient statistics. XREV-005: affine
reconstruction allows independent pilot/fold reuse if the conditional
null remains justified; no pilot experiment yet. XREV-007: include the
same honest tests on exact nonprivate moments to isolate the marginal
effect of privacy from conservatism and identification. This is not a
Neyman-Pearson lower bound or an optimal parametric experiment. In the
weak-design simulations even nonprivate intervals are wide; that does
not prove an unavoidable lower bound for all honest tests. No edits
to review or other branches.

## 1. Exact geometry of a normalized Gram column

Let the augmented within-person Gram G_i of (X,y) have p=d+1 columns,
G_i PSD, tr G_i<=L=rmax R^2 for bounded rows ||z||<=R. Assume L>0.
For any fixed public unit vector a in R^p (e.g. a score direction in
feature space augmented with a zero response coordinate), define

    U=G_i a/L, h=2 U-a.

Then ||U||^2<=a^T U: use (G_i/L)^2 <= G_i/L, which follows from
PSD and the trace bound. Equivalently ||h||<=1. Conversely every h in
the unit ball is attainable in the PSD trace-bounded domain:
U=(a+h)/2; if U=0 use G=0, otherwise a^T U>0 and choose

    G/L = U U^T / (a^T U).

This is rank one and has trace<=1. For even public visit cap, every
such G is realized by half the rows z and half -z with suitable
direction and magnitude <=R. The per-person within-centering does
not alter these rows. Thus the exact attainable h set is the entire
unit ball on that panel domain. Odd visit cap: safe upper bound,
not asserted sharp. Restricted feature/response or occupancy domains
may give a smaller attainable set.

For candidate b=(-beta,1), the normalized directional cluster score is

    s_i(beta) = a^T G_i b/L = (a^T b+h_i^T b)/2.

This is affine in h_i. The exact per-score range (even cap) has
center a^T b/2 and width ||b||; its absolute bound is
(|a^T b|+||b||)/2. The normalization L is public, not estimated from
observed cluster sizes. The score null is still a sampling-model
condition, not a consequence of the deterministic ball identity.

## 2. Exact compression for affine candidate families

Suppose candidate b belongs to a public affine space b0+range(V)
and let J have orthonormal columns spanning b0 and range(V). Define
u_i=J^T h_i, dimension k<=rank(V)+1. Orthogonal projection preserves
the unit-ball bound and its image is exactly the unit k-ball when
the full h-ball is attainable. Release

    N=sum 1, S=sum u_i, M=sum u_i u_i^T.

With v=(1,0,-svec(I_k)), information H=(2rho/3)(I+2 vv^T) from
CLUSTER_INFERENCE is valid and covariance-Pareto maximal on the
exact ball: zero and every unit vector saturate; opposite unit
vectors isolate the first moment; after removing count, the rank-one
matrices span Sym(k). This says nothing about workload optimality.

At candidate b=J w, set c=a^T b/2 and l=w/2. Then

    sum s_i = c N + l^T S,
    sum s_i^2 = c^2 N + 2c l^T S + l^T M l.

The same unrepaired Gaussian release supports every candidate in
the affine family. For unrestricted beta, k=p; hence the representation
has 1+p+p(p+1)/2 = O(d^2) coordinates, versus 1+m+m(m+1)/2 =
O(d^4) with m=p(p+1)/2 for the full svec Gram lift. For a one-parameter
model with public remaining coefficients, k<=2, only six coordinates.
This is not general inference for one coefficient of an unrestricted
regression: unknown nuisance coefficients must still be tested/projected
or handled with an appropriate independent pilot/bias argument.

For an affine family b0+V theta with b0 independent of the columns of
V and theta ranging over an open set in its parameter space, k=rank(V)+1.
In the exact-ball case, the affine-linear reconstruction dimension
1+k+k(k+1)/2 is minimal for retaining count, all scores and all
squared scores: count plus score polynomials span all affine
functions, and the outer products w w^T of coefficient vectors
span Sym(k). The latter follows by the vanishing-polynomial argument:
a homogeneous quadratic form vanishing on every point of an affine
hyperplane not passing through zero vanishes identically, since
its coefficients in theta (including constant and linear terms)
are all zero. Constant, linear and quadratic monomials are
independent on a ball with interior. Thus any additive representation
allowing affine recovery of all these polynomials must have at
least this many independent coordinates (on arbitrary private
counts). This is not a lower bound for arbitrary nonlinear encodings,
approximation, a fixed finite candidate list, or inference procedures.

An independent pilot can choose a and J before the evaluation release.
Conditional on the pilot, the same mechanism and Gaussian correction
hold, if the conditional score null remains true. For example a pilot
may choose a direction for a correctly specified linear moment model.
If it fixes unknown nuisance coefficients at estimates, a bias term
or valid projected test is needed. Choosing a or J from the same
evaluation sample without separate statistical analysis is not
justified by adaptive DP composition alone. One fixed candidate
needs only k=1 and three coordinates, but cannot invert a continuum
of candidates without sufficient information or a new private release.
Pilot selection and its sample/budget cost are not benchmarked here.

## 3. Exact finite-sample test on a scalar submodel

Specialize to known remaining coefficients zero and beta=theta e1,
a=e1, b=e_y-theta e1, theta in [-1,1]. Define A=G_11/L,
B=G_1y/L. The two-dimensional projected shifted ball has coordinates
(2A-1,2B). Release and reconstruct the six moments
(N,sum A,sum B,sum A^2,sum AB,sum B^2). Score is B-theta A.
Its exact range width sqrt(1+theta^2) yields Hoeffding variance
proxy (1+theta^2)/4 per cluster under the mean-zero null.

Let Sigma be the actual Gaussian covariance of the six reconstructed
moments and N_U a one-sided upper confidence bound on true N from
the noisy count (failure .01). With e=(0,-theta,1,0,0,0), accept theta if

    (Btilde-theta Atilde)^2 <=
      2 log(2/.04) [N_U*(1+theta^2)/4 + e^T Sigma e].

Here Atilde,Btilde denote sums, not individual values. Conditional
on count and independent mean-zero bounded scores, Hoeffding plus
Gaussian noise gives the tail bound at true theta with N in place
of N_U. The count upper bound and tail event combine by union bound;
no conditioning on the observed N_U. The acceptance inequality is
quadratic and can be inverted continuously; the implementation
uses a conservative cell-wise polynomial lower bound and returns
the hull of retained cells. The variance-adaptive comparator
uses the previous Gaussian-corrected e-value mixture on the same
six moments, with uniform absolute score bound (sqrt(2)+1)/2.
Its exponent is quartic in theta and is enclosed cell-wise as
in CLUSTER_INFERENCE.md. Both give >=95% coverage in ideal arithmetic,
conditional on the stipulated independent cluster/count model.
No directed-rounding certification. Empty sets are represented as
empty. Not a confidence interval for a fitted nuisance coefficient.

## 4. Executed checks and numerical study

Run OPENBLAS_NUM_THREADS=1 python score_compression.py (NumPy 2.3.5,
SciPy 1.17.0). Seed 9204: 1200 geometry checks (600 reverse
constructions and 600 actual centered cluster Gram checks).
Seed 58281: d=2,8,24, nominal n=50,200,800, rho=.5,2,
two within-design strengths .05,.45, 200 replicates each.
36 configurations, 7200 simulated datasets, 21600 private releases
and 57600 intervals including exact nonprivate comparators.
Actual counts sampled independently from half to one and a half
nominal n. Each person has two antipodal bounded rows +/-z with
x1=sqrt(strength), other features zero, y=.3*x1+epsilon where
epsilon=+/- .3 equiprobably. No clipping is needed. The target scalar
theta=.3 with remaining coefficients known zero. This is a deliberately
simple within-person sampling experiment, not a multivariate regression
fit or realistic longitudinal dataset.

Compare full Gram lift, full shifted-column lift, and projected
two-coordinate lift, all using the same rho and deficit precision
with their respective normalized vector spaces. Compute the exact
marginal covariance of the six moments; simulate those marginals
rather than materializing full lifted matrices. Common data and
standard normals across strategies, no numerical jitter. Nonprivate
same-test baseline (zero noise covariance) included for XREV-007.
Two tests, 200 conservative inversion cells on [-1,1]. Means across
36 configurations:

| Release | Concentration width | Variance-e width | Variance-e full range | Score noise variance ratio | Squared-score noise variance ratio |
|---|---:|---:|---:|---:|---:|
| Nonprivate | 1.28957 | .98467 | .21153 | 0 | 0 |
| Full Gram lift | 1.30370 | 1.00295 | .22736 | 1 | 1 |
| Shifted column | 1.29961 | .98935 | .21222 | .49637 | .27931 |
| Two-coordinate | 1.29884 | .98885 | .21222 | .48910 | .23907 |

Noise ratios are medians at the true theta=.3, not uniform
covariance dominance over all possible reconstructed workloads.
All methods had 100% observed coverage, including the nonprivate
comparators, not a claim of 100% guaranteed coverage. The theorem
guarantees 95% under stated assumptions, and these tests are
conservative. At strength .05 and n=50 every variance-e interval
was full range, even without privacy noise. At strength .45 and
n=800 the mean width was .1375 nonprivate, .1388 full lift, .1380
two-coordinate. Removing nearly three quarters of the squared-score
noise did not make the tests substantially more informative in this
regime. Weak within-design strength and conservative testing can
dominate privacy noise; this comparison does NOT separate those
two effects or establish a fundamental identification lower bound.
An optimal honest-test lower bound or more realistic nuisance model
would be a separate study.

The dimension reduction, unlike the interval gain, is substantial:
for d=24, full lift 53301 coordinates, shifted column 351, scalar
affine submodel 6. JSON is generated locally by the script; recorded
summary above comes from the executed run.

## 5. Generality and remaining directions

The shifted-ball identity is independent of panel structure. It
applies to any additive PSD trace-bounded group Gram and linear
directional score, including local hierarchical regression, some
GMM scores encoded by PSD moments, and public-design nuisance
profiles with a proved trace bound. The affine-family projection
and polynomial dimension lower bound generalize to arbitrary
bounded score coefficient vectors with a full-dimensional attainable
projected set. Flagged for cross-cutting review. Do not apply to a
generic indefinite cross-moment without proving its attainable set.

Next: multiple directions and joint inference with unknown nuisance,
pilot-dependent score/bias comparisons, and exact private-experiment
testing diagnostics (XREV-007) where tractable. Dynamic panels,
sampling clusters larger than a privacy unit, and real-data validation
remain open. No production changes.
