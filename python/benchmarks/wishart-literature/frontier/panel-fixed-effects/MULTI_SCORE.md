# Joint directional score geometry and projected nuisance inference

Checkpoint 2026-11-28. Follow-up to SCORE_COMPRESSION.md. Ideal Gaussian
arithmetic; whole-person addition/removal, public visit and row norm caps.
Normalize each group Gram by L=rmax R^2>0, so G>=0 and tr(G)<=1 below.
The even-cap domain realizes every rank-one trace-bounded Gram via
antipodal rows. General PSD trace-ball arguments may be relaxations
for actual higher-rank panel Grams. No production code.

## Review coordination

Re-read SUGGESTIONS.md and REVIEW_FRONTIER.md on statistical-mechanism-review
(fourth pass). No new entries since SCORE_COMPRESSION. XREV-001: no claim
that the enclosing-ball design optimizes the linear workload; its
minimum enclosing radius is exact only for the specified metric.
XREV-002: deferred to dynamic panels. XREV-003: explicit slack ratio
for cross-block precision, below. XREV-004/XREV-006: no PSD repair of
evaluation releases; conditional tests use affine noise covariance.
XREV-005: pilot choices of directions would require conditional null
and independent evaluation; not benchmarked here. XREV-007: compare
nonprivate and private projected tests, and distinguish weaker
mean-zero model from a stronger conditional-error model. Neither is a
point-optimal honest-test lower bound. No edits to other branches.

## 1. Exact PSD completion geometry

Let A be p-by-k with orthonormal columns, and rotate to coordinates
where A is the first k basis vectors. Write the selected columns

    W=G A=[X;Y], X k-by-k, Y (p-k)-by-k.

The exact image of the PSD trace-unit ball is characterized by

    X=X^T>=0, Y=Y X^+ X,
    tr(X)+tr(Y X^+ Y^T)<=1.

Necessity follows from the generalized Schur complement: for a PSD
completion with lower diagonal block Z, ker(X) subset ker(Y), and
Z>=Y X^+ Y^T. Sufficiency uses Z=Y X^+ Y^T. The minimum-rank completion
has rank rank(X); actual panel Gram rank and per-row constraints may
restrict this image further. For k=1 this is the shifted ball from
SCORE_COMPRESSION. For k>1 the ball below is not the exact image.
In particular, neither a product of independent shifted balls nor a
spectral norm constraint alone captures the joint trace budget.

For a linear functional <D,W>, the support function of this image is

    max(0, lambda_max(sym(D A^T))).

The proof is spectral optimization of tr(G sym(D A^T)) on the PSD
trace ball. The extremizer is zero or rank one, hence this support
function also holds for the actual even-cap panel domain. Thus the
convex hull of the actual attainable selected columns equals the PSD
completion region. This does NOT imply equality of the attainable
quadratic lifts: lifting does not commute with taking convex hulls.

## 2. Minimum enclosing Frobenius ball and slack

Use the rectangular Frobenius inner product, counting entries of X
with its usual isometric svec convention and entries of Y once (not
the weight two of a full symmetric Gram). By symmetry under
O(k) x O(p-k), averaging any candidate center over the group cannot
increase its maximum squared distance to the attainable region.
The averaged center is c A. The maximum squared distance is attained
at zero or a rank-one trace-one Gram, by convexity and the PSD
spectral decomposition. For G=u u^T with ||u||=1, let
t=||A^T u||^2. Then

    ||W-c A||_F^2 = (1-2c)t + k c^2.

At G=0 the squared distance is k c^2. Rank one in range(A)
attains t=1. Minimizing max(k c^2,1-2c+k c^2) over c gives

    k=1: c=1/2, radius^2=1/4;
    k>=2: c=1/k, radius^2=1-1/k.

This is the exact minimum-radius enclosing ball for the chosen metric
and even-cap domain, including k=p. It does not optimize arbitrary
ellipsoids or noise on the lifted query.

For k>2 the squared-radius slack on rank-one G is
(1-2/k)(1-t). The squared cross-block norm is ||Y||^2=t(1-t).
Thus

    ||W-c A||^2 + gamma ||Y||^2 <= radius^2,
    gamma=1-2/k.

The proof extends to all PSD trace-bounded G because the left side
is convex in G and the zero/rank-one extreme points suffice. At zero
it is <= radius^2. For p>k the coefficient is maximal at this fixed
center and radius: take t approaching 1 from below, with ratio of
slack to ||Y||^2 approaching gamma. This is a near-contact proof
of the particular linear-coordinate metric improvement, not an
optimality or maximality theorem for the final lifted Gaussian.
For k=1,2 use gamma=0. For p=k the cross block is absent.

In orthonormal rectangular coordinates let h be the vector of
W-cA with Y multiplied by sqrt(1+gamma), then divide by the radius.
Now ||h||<=1. Its dimension is

    m = p k - k(k-1)/2.

The joint normalized ball is a safe relaxation. The single-direction
ball is exact for k=1; do not transfer the earlier spanning-contact
Pareto certificate to k>1. The lifted statistic
sum(1,h,hh^T) admits the same unit-ball count-energy deficit
precision as SCORE_COMPRESSION, using squared sensitivity 3.
One joint release supports any a in range(A) and any candidate b:
a^T G b is affine in h, so its square and any cross-products of
these scores reconstruct affinely. Shared count and duplicated
symmetric entries are retained once.

The dimension is 1+m+m(m+1)/2, O(k^2 p^2) for fixed k. If k grows
like p this becomes quartic again. Separate directional lifts may
use fewer coordinates for just the individual directional variances,
but cannot reconstruct their cross-products and require composition.
Exact minimal polynomial spaces for multiple directions remain open;
do not conflate the full joint lift with the minimum representation.
A first-moment-only release can be smaller still when inference does
not need squared scores.

## 3. Analytic comparison at equal rho

Use p=k+1, b=(-.3/sqrt(k) repeated k times,1), basis directions a_j.
Compare full joint lift, with and without Y amplification, against
k separate single-column shifted-ball lifts each at rho/k. Each
separate score uses its own noisy count and column; fusing redundant
observations might improve that baseline, not benchmarked in this
variance calculation. The marginal variance for an affine score
f(h)=c+l^T h or its square follows by mapping its coefficient vector
in (1,h,hh^T) through the full deficit covariance

    Sigma=3/(2rho)*(I-2vv^T/(1+2(1+m))),
    v=(1,0,-svec(I_m)).

No empirical noise estimation needed; these are floating-point
evaluations of exact algebraic variance formulas. Mean ratio across
directions (all equivalent here) to separate directional mechanisms:

| k | Joint score | Joint squared score | Amplified score | Amplified squared score |
|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 1 |
| 2 | .965812 | 1.867933 | .965812 | 1.867933 |
| 4 | .715487 | 2.129495 | .490067 | 1.001095 |
| 8 | .417873 | 1.468664 | .247446 | .515132 |
| 16 | .224214 | .834361 | .124358 | .256678 |

Joint release may be worse on squared-score risk at small k even
though it supports a richer workload. The amplified mechanism is
promising for larger k in this specific reference; no uniform
covariance dominance over separate mechanisms claimed. As k grows,
joint lift dimension and computational cost may dominate.

## 4. Unknown nuisance: honest joint testing and projection

For b=(-beta,1), assume beta in a public compact set and E[a_j^T G b]=0
at the true beta conditional on the independent-person sampling/count
model. Score range width is exactly ||b|| for each unit a_j by the
single-column shifted-ball theorem. Define U_j=sum_i G_i a_j and
let V_j be the marginal Gaussian covariance of its noisy estimate.
With a one-sided upper bound N_U on N (failure alpha_N), accept
a candidate beta for direction j when

    |b^T U_j_tilde|^2 <= 2 log(2/alpha_j)
        [N_U ||b||^2/4 + b^T V_j b].

Hoeffding plus independent Gaussian noise conditional on count,
followed by a union bound for N_U, proves that the intersection
over k directions has coverage >=1-alpha_N-sum alpha_j.
No independence across direction tests required. Project the
joint accepted set onto the coefficient of interest; unknown
nuisance coefficients are not plugged in as if known. The
projection can be disconnected or full range; report its hull
conservatively. If the actual model parameter is not in the public
set, this guarantee does not apply.

A stronger sampling model may be far more useful. For normalized
within Gram G_i=X_i^T C_i X_i/L in the feature block and score
a_j^T X_i^T C_i epsilon_i/L, suppose conditional on the entire
public/private realized design and count the cluster errors are
independent, centered and sigma-subgaussian in every linear
direction, i.e. E exp(v^T epsilon_i | design)<=exp(sigma^2||v||^2/2).
Then the conditional sampling variance proxy of the directional
score sum is (sigma^2/L) sum_i a_j^T G_i a_j, since C_i^2=C_i.
This is not implied by arbitrary within-person dependence or
mean zero of the unconditional cluster score. The subgaussian
condition can be relaxed to a justified bound on the relevant
projected error directions. For the simulated two antipodal
rows, normalized Gram z z^T and epsilon a signed scalar of
magnitude .2 give proxy .04 sum_i G_i,jj directly (do not apply
an independent-row error assumption to the antipodal pair).
Obtain one-sided upper bounds A_j,U on the noisy diagonal
sums, each with Gaussian failure alpha_Aj; use the relevant
public multiplier times A_j,U instead of the Hoeffding proxy.
At the true beta, conditional score+Gaussian tail holds with
the true design proxy; union bound replaces it with its noisy
upper bound. No conditioning on the noisy upper bound, and no
privacy cost beyond the released moments. If clipping changes
the conditional mean/error model, prove a new model or bias
bound. No plug-in residual variance estimate assumed known.

For continuous candidate sets, the simulation uses rectangular cells
on [-1,1]^2. At cell midpoint b0 and coordinate halfwidth h,
a lower bound on absolute score is
max(0,|b0^T U_tilde|-h||U_tilde_feature||_1).
An upper bound on Gaussian variance is
b0^T V b0+2h|| (V b0)_feature ||_1+
h^2 sum |V_feature,feature|. Upper-bound ||b||^2 using maximum
absolute feature coefficients in the cell. Reject a cell only if
some direction has lower squared score exceeding its upper
threshold. The retained-cell union contains the exact acceptance
set, so projecting its hull is conservative in real arithmetic.
No directed rounding implemented. The conditional-design version
uses the same enclosure with the constant design proxy. It is not
merely inversion on a discrete parameter grid.

## 5. Executed verification and inference experiment

Run OPENBLAS_NUM_THREADS=1 python multi_score.py with NumPy and SciPy.
Executed in the current research environment. Seed 4308: 1300 random
PSD geometry cases (rank-one, higher rank, trace below/equal to one),
including k=1,2 and larger direction sets, plus radius-attaining
witnesses. Verified the ball, amplified inequality, range condition,
and completion trace when the sampled X condition number permits.
Numerical verification corroborates the exact proofs, not a privacy
certificate.

Seed 6428: 12 configurations, 200 replicates each (2400 datasets,
4800 private releases, 14400 intervals including nonprivate).
Nominal n=50,200,800; rho=.25,2; strength=.05,.35. Private random
count between half and one-and-half nominal n. Two antipodal rows
per person, z=(x1,x2,y), with independent Rademacher s1,s2,e:
x=sqrt(strength)*(s1,.6*s1+.4*s2), y=x^T(.3,-.2)+.2e.
All raw rows satisfy ||z||<=1 without clipping. Both regression
coefficients unknown to the inference procedure. Infer beta1 by
projection over beta2 in [-1,1]. Same data across strategies but
independent Gaussian draws. Split uses rho/2 per direction and
averages noisy counts; duplicate symmetric first moments are kept
separate. Joint uses full rho, one count and shared symmetric block.
Simulate exact first-moment marginals of the lifted releases, not
the full quadratic arrays. k=2 has no Y amplification. Compare
the same tests on exact nonprivate moments. 50x50 conservative
cells. For the bounded-score model use count failure .01 and
directional tail .02 each. Conditional model uses .005 diagonal
failure and .02 directional tail each. No e-value, adaptive pilot,
or first-moment-only optimized mechanism in this experiment.

Mean projected beta1 interval width and fraction full [-1,1]:

| Test / release | Width | Full range |
|---|---:|---:|
| Bounded-score / nonprivate | 1.94150 | .75375 |
| Bounded-score / split | 1.94253 | .75750 |
| Bounded-score / joint | 1.94245 | .76083 |
| Conditional-error / nonprivate | 1.36897 | .02917 |
| Conditional-error / split | 1.59387 | .31583 |
| Conditional-error / joint | 1.57555 | .29250 |

All observed coverage was 100%, not a claim of guaranteed 100%
coverage (theoretical target >=95%). For conditional test, strength
.35 and n=800 averaged over rho, widths were .7588 nonprivate,
.8593 split, .8518 joint. Weak strength .05 and n=800 widths
1.3317, 1.5771, 1.5679. The bounded-score test returned full range
even nonprivately at weak strength and n=800. The conditional
model materially improves information, but is stronger and the
result is not evidence against validity of the weaker model.
The remaining gap is not a fundamental lower bound; optimal tests,
better conditional proxies and smaller candidate-cell enclosures
may improve it. The JSON output is locally regenerable; recorded
summary above is from the executed run.

## 6. Generality and next steps

Flag for cross-cutting reviewer: PSD completion and support-function
characterizations apply to any PSD trace-bounded moment release,
not just panel scores. The centered selected-column ellipsoid
provides a dimension-dependent improvement for multi-direction
score workloads; the exact convex hull is useful for linear query
separation, but the lifted moment image needs a separate proof.
The conditional design proxy also extends to cluster-local
least squares with justified error-direction mgf bounds and
public normalization. It avoids estimating a noisy sandwich
matrix while treating unknown nuisance via joint inversion.

Next: exact reduced quadratic polynomial subspace for multiple
directions; direct first-moment vs lifted release for conditional
score tests; dynamic panels and realistic public panel datasets.
Pilot comparison, many-nuisance projection algorithms and exact
observed-private-experiment identification bounds remain open.
