# Cross-cutting review and sharp quadratic trace amplification

Reviewed 2026-11-28: statistical-mechanism-review SUGGESTIONS.md blob
1611d7fdbd7c1579db871df8ad16a8498bb78048 and REVIEW_FRONTIER.md blob
74e80a14bd969875076d4c1d74e8e444129fdfe7, plus THEORY.md sections 1–3.
The review is supplementary, not the GLM research roadmap.

## Dispositions

- XREV-001 (workload gaps): valid. WEIGHTED.md already uses a
  single-constraint Cauchy-Schwarz bound for the degree-diagonal
  family. The review's contact-distribution matrix lower bound extends
  it to correlated harmonic designs, and is applicable even to a
  singular workload. HARMONIC.md has no such lower bound for its
  eight-parameter candidate; defer until radius-robust workload
  objectives are established. Pareto maximality is not workload
  optimality; neither the earlier diagonal certificate nor the
  theorem below is a certificate for arbitrary estimator risk.
- XREV-003 (contact slack): valid. The original parity and deficit
  results in THEORY.md prove uniform inequalities, not just vanishing
  on exact contacts; no correction to those bounds required.
  Adopt the ratio viewpoint for the new exact trace result below.
  Near-contact rates must still be checked for each augmentation.
- XREV-002 (scalar lag amplification): not a direct GLM prescription.
  Different adjacency and statistic. But the scalar extremum below
  has the same golden-ratio constant, after normalization; this is a
  genuine shared mathematical subproblem. Do not transfer the lag
  allocation or its spanning-contact argument without deriving the
  GLM geometry independently.

## Sharp quadratic trace amplification, preserving the signed score

Binary logistic loss separates into the signed linear term and an
even function, so the quadratic approximate objective can be recovered
from the sum of signed features z=(2y-1)x and raw Gram sum. Assume
||x||<=1, both labels allowed, one fixed-size replacement, d>=2.
Normalize the signed first-moment precision to 1; calibrate all
precisions at the end by rho/2, so squared Mahalanobis sensitivity
4 becomes 2 rho. Decompose xx^T into

    B(x)=xx^T - ||x||^2 I/d,
    E(x)=||x||^2.

Use independent isotropic traceless-block precision q and scalar raw
energy precision t (not precision on E/sqrt(d)). Let

    C=(11+5 sqrt(5))/8 = 2.7725424859...

The exact feasible region retaining standalone first-moment noise is

    0 <= q <= 1/2,  0 <= t <= C - (1-1/d) q.

Boundary zeros correspond to omitting a block. For positive blocks the
normalized Gaussian covariance is (2/rho) times the inverse precision.

Proof: write row radii r,s and absolute cosine c in [0,1]. The signed
first moment may take the angle with either sign; worst case is the
negative cosine. The weighted squared difference is

    F(r,s,c) = r^2+s^2+2 r s c
       + q[(1-1/d)(r^4+s^4)-2r^2 s^2(c^2-1/d)]
       + t(r^2-s^2)^2.

If q>1/2, r=s=1 and c just below 1 violate F<=4, regardless of t:
the derivative at c=1 is 2-4q<0. This is a near-contact obstruction,
not visible merely from the antipodal equality. If q<=1/2, then
dF/dc=2rs(1-2qrs c)>=0, so the worst case is c=1. It remains to bound

    (r+s)^2 + [q(1-1/d)+t](r^2-s^2)^2 <= 4.

Put a=r+s and b=|r-s|. For fixed a, b<=min(a,2-a), and this
bound is attainable. For 0<a<=1 the ratio a^2 b^2/(4-a^2)
is maximized at b=a and increases to 1/3. For 1<=a<2 the
maximal ratio is a^2(2-a)/(2+a). Its derivative changes from
positive to negative at a=sqrt(5)-1, by solving
a^2+2a-4=0. The maximal ratio on the whole domain is
8/(11+5 sqrt(5)), attained with r=1, s=sqrt(5)-2 (or vice
versa). The a=2 contact has zero energy difference and obeys
the constraint separately. This establishes necessity and sufficiency.

At maximal traceless precision q=1/2 the trace precision is
t*=C-(1-1/d)/2. A degree-isotropic Gram release with the same
traceless precision has raw energy precision t_iso=q/d. The new
raw-energy precision ratio is

    t*/t_iso = 1 + d(2C-1).

For d=2,3,8,32 the ratios are about 10.09,14.64,37.36,146.44.
These are precision gains for the energy statistic only, not gains
in regression error. The trace coordinate has only one degree of
freedom; the overall effect on score variance may be small at large d.

Equivalently, starting from independent isotropic full-Gram precision
1/2, add a scalar energy (or radial deficit) with independent raw
precision C-1/2 = 2.272542... and fuse the redundant trace observations.
This sharpens THEORY.md's sufficient replacement deficit allocation
of 1/2 for j=1, by a factor of 4.545... . The new proof covers the
quadratic release specifically, not the full quartic release.

## Spanning contacts and covariance dominance

For every unit direction u, antipodal unit signed features have change
(2u,0,0), so span the first-moment space and saturate all above designs.
On the sloping boundary t=C-(1-1/d)q, the unequal radii r=1 and
s=sqrt(5)-2 with antipodal directions saturate as well. Their
quadratic-coordinate changes are proportional to
(uu^T-I/d,1). These span the joint traceless/trace space, since
rank-one symmetric matrices span Sym^2. Subtracting linear-only
contact combinations proves that the entire contact set spans the
statistic space. Hence every positive definite design on the
sloping boundary is covariance Pareto maximal among arbitrary
feasible Gaussian precisions, not merely invariant ones.
This is stronger than just maximal trace precision with other
blocks held fixed. It does not imply that one of these designs
minimizes a given workload over all feasible designs.

The q=1/2, t=t* design covariance-dominates the degree-isotropic
score-preserving baseline q=1/2, t=q/d, retaining the exact same
first-moment and traceless noise and strictly improving energy
precision. This is a particularly simple extension of the parent's
Gram trace amplification, requiring no quartic tensor or numerical
covariance optimization.

## Generalization: exact radial envelope inside the parity cone

For arbitrary even-degree isotropic tensor weights w_k with
sum k*w_k<=w_1, the worst signed cosine remains antipodal for
any fixed radii r,s. Indeed for c=|cosine|, the derivative of
the weighted difference is

    2 w_1 rs - 2 sum_even k*w_k (rs)^k c^(k-1) >= 0.

Adding any independent radial feature f(r) (scalar or vector with
precision K) does not change this angular derivative. Thus it is
necessary and sufficient to impose, for all r,s in [0,1],

    ||f(r)-f(s)||_K^2
       <= w_1[4-(r+s)^2] - sum_even w_k(r^k-s^k)^2.

This is an exact two-variable slack condition for radial
augmentations of the parity-preserving baseline. In particular,
any nonnegative scalar augmentation weights on polynomial radial
deficits can be optimized with a two-dimensional polynomial
envelope rather than the general three-variable harmonic problem.
Do not assume this reduction holds for arbitrary cross-degree
harmonic precision, feature-dependent weights, or replacement
of structured clusters.

Under addition/removal the quadratic encoding instead has exact
squared sensitivity 1+q(1-1/d)+t: the contribution norm is
r^2+[q(1-1/d)+t]r^4 and maximizes at r=1. Hence adding energy
or Gram blocks to standalone first-moment precision is not free
under addition/removal with that baseline. The earlier addition
deficit observations (which include private count) use a different
feature map; their sensitivity is not contradicted.

Potential generality for cross-cutting reviewer: the common radial
extremization over pairs with a bounded sum and difference occurs
both here and in lag amplification (XREV-002). More broadly,
canonical GLMs with a signed bounded linear response coefficient
and even polynomial feature terms satisfy the same cosine
monotonicity, since maximizing normalized response endpoints
for fixed radii permits magnitude-one equal endpoints and the
negative cosine. This includes any bounded-response GLM with
an even-degree-only approximation after the linear coefficient
is combined with the response. Higher odd powers or correlated
angular blocks need separate proofs. Other potential applications
are radial weighting and norm-deficit statistics in robust
regression and other bounded vector moment mechanisms; the
joint feature geometry must be checked rather than transferred.

## Reproduction

    python check_quadratic_trace.py

Executed locally: 16 designs (four dimensions and four traceless
weights), 1,600,000 sampled sensitivity evaluations passed, with
analytic contact equality and explicit violations outside both
boundary constraints. The random samples are a numerical sanity
check, not a proof or floating-point privacy certification. No
downstream estimator experiments or inference coverage in this
coordination checkpoint.

## Preserve independent exploration

Next GLM work remains radius-robust harmonic score/likelihood
design, actual paired downstream correlated-noise fits and stronger
private optimization baselines. The sharp quadratic trace design
should be a strong simple comparator, not a reason to abandon
Poisson, local likelihood releases or alternative mechanisms.
No public abstraction or review-branch edits.
