# Minimal quadratic score workloads and direct first moments

Checkpoint 2026-11-28. Follow-up to MULTI_SCORE.md. Whole-person
addition/removal; public row norm R and visit cap r, one private person
per group. Normalize G by L=r R^2. Ideal real arithmetic. No production API.

## Review coordination

Read statistical-mechanism-review/SUGGESTIONS.md, REVIEW_FRONTIER.md and
LIBRARY_DESIGN.md (fifth pass). XREV-001: the dimension lower bounds
here concern exact affine reconstruction, not workload covariance
optimality. XREV-002: dynamic panels still outstanding. XREV-003: a
new spanning-contact certificate for direct count/selected columns.
XREV-004 and XREV-006: no reconstruction optimization; retain
unrepaired evaluation statistics. XREV-005 and XREV-007: previous
inference dispositions retained; no new coverage/identification
experiment here. XREV-008: panel can share the output encoding of a
bounded Gram, not its row-additive stability proof. XREV-009: direct
deficit precision below is a linear encoding; it changes the old
marginal and is NOT a fixed-marginal extension. For the projected
quadratic experiment the retained marginal is exactly the original
one, so no new extension proof needed. XREV-010: affine inference
algebra is the same as other models (see section 5), but conditional
error or independent cluster assumptions are not shared. XREV-011:
concrete minimal score representation and stability handoff below.
No edits to other branches; do not let the coordination dictate the
independent model research.

## 1. Minimal polynomial spaces for fixed and varying directions

Rotate to public orthonormal selected directions e_1,...,e_k in p=d+1
augmented coordinates. Let W=G[:, :k]=[X;Y], X symmetric k-by-k,
Y q-by-k, q=p-k. There are m=kp-k(k-1)/2 distinct coordinates.
The count plus all first scores requires 1+m coordinates. Consider
all candidate b=(-beta,1) with beta varying over an open set; the
same homogeneous polynomial spans result as for b arbitrary in R^p
because the affine hyperplane b_p=1 spans homogeneous polynomials
of any fixed degree in b. For the squares, separate two workloads.

(A) Fixed directions only: for each j retain (e_j^T G b)^2 for all b.
Their degree-two span consists exactly of monomials involving two
entries in column j, union over j. Polarizing b shows every such
monomial is needed. Two distinct columns share only G_ij, so the
only duplicates are G_ij^2 for each unordered pair of columns.
Quadratic dimension is

    D_fixed = k*binom(p+1,2) - binom(k,2).

(B) All directions in their span, or all cross-products of the k
scores at a COMMON candidate b. Equivalent by polarization in a:
span of (a^T W^T b)^2 for a in R^k. The quadratic dimension is

    D_joint = binom(m+1,2) - binom(k,2)*binom(q,2).

Proof decompose the quadratic polynomial space into X^2, XY, Y^2
pieces. Vary the scaling of b_X,b_Y to isolate the three pieces.
For X^2, the linear score coefficient on symmetric X is sym(a b_X^T).
If a quadratic form on Sym(k) vanishes at every such coefficient,
it vanishes at rank-one uu^T and at uu^T-vv^T (choose a=u+v and
b_X=u-v). Polarization forces its bilinear form to vanish on every
pair of rank-one matrices; these span Sym(k). Thus the entire X^2
piece is needed.

For XY, fix an output row of Y. An annihilating coefficient tensor
T_ij,l has symmetry in i,j (the X indices); vanishing for every
a,b_X implies antisymmetry in i,l. These symmetries force zero:
T_ij,l=-T_lj,i=-T_jl,i=T_il,j=T_li,j=-T_ji,l=-T_ij,l.
Hence the entire mixed space is needed.

For Y^2 the coefficient is a tensor product b_Y tensor a.
Squaring and polarizing a and b_Y independently gives precisely
Sym^2(R^q) tensor Sym^2(R^k). The orthogonal complement consists of
the antisymmetric-antisymmetric component, with dimension
binom(q,2)*binom(k,2); concretely these are differences of the two
products in 2-by-2 minors of Y. They are not needed in a same-b
score product. This proves the formula. If the workload requires
cross-products at DIFFERENT candidate parameters, all quadratic
products can be recovered by varying a,b independently in each
factor, so the full lift may be necessary.

These are true lower bounds on the number of independent coordinates
in an additive representation permitting exact affine reconstruction
of the specified polynomials, including count. They do not bound
arbitrary nonlinear encodings or approximate inference. The lower
bound applies on the actual within-person domain with r>=3, arbitrary
Euclidean bounded rows and unrestricted targets. Proof: any small
rank-two PSD Gram is realized with three centered rows (use a
two-column orthonormal basis orthogonal to 1, multiply by a
square-root factor, scale small enough to satisfy the row bound).
A polynomial of degree<=2 in G vanishing on this domain has all
homogeneous parts zero by scaling; the quadratic part vanishes
on rank-one matrices and their sufficiently small pairwise sums.
Polarization then forces it to vanish everywhere because rank-one
matrices span the symmetric space. Applying this to the selected
column linear image proves independence even without full-dimensional
interior of the actual attainable Gram set. Singleton groups
contribute G=0 and do not identify the score. Additional domain
constraints can change the dimension.

## 2. Rank-one exception: exactly two visits

At most two distinct visits implies rank(G)<=1, so write G=v v^T
with ||v||<=1. Conversely all such G attainable by antipodal rows
for r=2. The first scores are quadratic in v, squared scores quartic.
For fixed basis directions the quartic monomials are those containing
v_j^2 for at least one selected j; the dimension is again D_fixed
(overlaps are v_i^2 v_j^2 only). For arbitrary directions and
same-b cross-products the quartics have at least two selected
indices (with multiplicity); all such monomials are recovered by
polarizing (a^T v)^2 and (b^T v)^2. Dimension

    D_rank1 = binom(k+3,4) + q*binom(k+2,3)
              + binom(q+1,2)*binom(k+1,2).

Degrees zero, two and four in v are linearly independent on the
unit ball, proving minimality of count plus selected linear Gram
plus this quartic space. Do not use this exception for r>=3.

One direct isometric encoding in this case uses projections of
v tensor v and v tensor v tensor v tensor v onto the respective
selected monomial subspaces, with full symmetric-tensor Frobenius
metric. Sign ambiguity of v cancels in both even powers. They
can also be computed from G without an eigensolver by symmetrizing
products G_ij G_lm with the multiplicity weights. With count,
squared sensitivity <=1+||v||^4+||v||^8<=3, attained at a unit
v in the selected subspace for either workload. This is an
alternative valid ideal mechanism, not an evaluated utility
comparison. A squared score coefficient sym(a tensor a tensor
b tensor b) has squared norm
(||a||^4||b||^4+4||a||^2||b||^2(a^T b)^2+(a^T b)^4)/6.
For orthogonal unit a,b this is 1/6 vs 1/4 for the unshifted
full Gram lift's squared score coefficient. The noise difference
assumes equal isotropic scale and does not compare the stronger
shifted-column covariance or optimally weighted mechanisms.

## 3. Exact projection of the existing Gaussian experiment

The linear coordinate centering and nonsingular block rescaling
in MULTI_SCORE preserve polynomial spans after including all
linear coordinates. Let Q be the orthogonal projector, in those
normalized isometric coordinates, onto the required quadratic
coefficient space. Release (N,sum h,sum Q(h h^T)). Orthogonal
projection is nonexpansive. The trace functional is retained in
both fixed and joint workloads: each normalized coordinate square
is in a fixed-column polynomial space up to lower-order terms.
Thus the count-energy deficit covariance from MULTI_SCORE has
its special vector v=(1,0,-I) wholly in the retained space.
Restricting its precision to this subspace, with unchanged
calibration, yields exactly the marginal of the full lift on
all retained coordinates. Every supported affine statistic has
the SAME Gaussian variance and cross-covariance as before,
not an improvement in accuracy simply from dropping coordinates.
No PSD repair here. This is a dimension/accumulation saving;
the sensitivity could admit further model-specific improvements.
No dense projector needed for these explicit monomial spaces:
retain required entries in isometric coordinates, and for
the two Y products in each minor retain their normalized sum
instead of the orthogonal difference. A general workload
compiler or generic tensor production primitive is not justified.

Including count and linear coordinates, examples:

| p | k | Full lift | Joint same-b | Fixed directions | Joint rank-one |
|---:|---:|---:|---:|---:|---:|
| 25 | 1 | 351 | 351 | 351 | 351 |
| 25 | 2 | 1275 | 1022 | 699 | 975 |
| 25 | 8 | 15051 | 11243 | 2745 | 8051 |
| 25 | 24 | 52975 | 52975 | 7849 | 20775 |
| 65 | 8 | 121771 | 77083 | 17625 | 67171 |
| 65 | 64 | 2301585 | 2301585 | 137409 | 816465 |

With k proportional to p, fixed directions reduce quartic to
cubic scaling, but common-b cross-products still require quartic
scaling. When q<=1 there is no common-b compression at all for
r>=3. This negative result is important for unrestricted cluster
sandwich inference: an exact additive lift supporting arbitrary
candidate coefficients is intrinsically large in this class.
For a fixed private pilot beta, all score products can instead be
released from the k-dimensional bounded cluster score evaluated
at that pilot; this cannot reconstruct arbitrary candidates.
Statistical validity with unknown nuisance requires a separate
pilot-bias or sample splitting argument.

## 4. Direct first moments: a saturated Gaussian design

When conditional-error inference in MULTI_SCORE needs only the
count and selected Gram columns, do not pay for a quadratic lift.
For a contribution (c,X,Y) with c=1 define

    q(c,X,Y) = c^2 + ||X||_F^2 + 2||Y||_F^2
               + (c-tr X)^2.

For rank-one G=u u^T with ||u||=1, put t=||A^T u||^2.
Then q=1+t^2+2t(1-t)+(1-t)^2=2. At G=0 it is also 2.
By convexity and the spectral convex decomposition, q<=2
throughout the PSD trace ball. On the actual even-cap panel
domain all these contacts are attainable and span the count
plus selected column space (zero isolates count; rank-one
matrices span the linear image). Thus H=(2rho/2) q is
covariance-Pareto maximal. For odd cap safe, not claimed sharp.
This is a simple direct weighted selected Gram and deficit
encoding, not an extra mechanism or a full-workload optimum.

In orthonormal rectangular coordinates D=diag(1,I_X,2I_Y),
v=(1,-I_k,0), covariance is
(1/rho)(D^-1-D^-1 vv^T D^-1/(k+2)).
The exact directional-score variance for unit a in the selected
space and b=(b_X,b_Y) is

    [||sym(a b_X^T)||_F^2 + ||b_Y||^2/2
          - (a^T b_X)^2/(k+2)] / rho.

Compare with the previous amplified joint lift's marginal first
moments at p=k+1 and b=(-.3/sqrt(k) repeated k times,1).
Evaluated analytical score variance ratios direct/lifted:
k=1 1.293729, k=2 .682596, k=4 .677702, k=8 .672827,
k=16 .669914, k=32 .668336. For k=1 use the separate
shifted-ball count/first-moment experiment as a stronger
alternative: q=c^2+||2W-ca||^2<=2, rather than assuming
the new direct encoding dominates. Both are Pareto maximal;
the reference workload favors different directions. For k>=2
the direct representation saves about one third of variance
for this workload as well as all quadratic coordinates.
No new confidence-interval simulation or uniform utility claim.

## 5. Handoff to cross-cutting reviewer (XREV-008/010/011)

Concrete shared contract: given an explicitly stable, bounded
per-privacy-unit vector h with ||h||<=1, the additive
(1,h,hh^T) moments with deficit encoding have squared
addition sensitivity 3; first-only has squared bound 2.
For panel h can be a shifted Gram column, selected-column
ellipsoid, or a public affine projection thereof, with separate
proofs. For a fixed pilot and fixed candidate, h can instead be
a normalized vector of summed cluster scores. The same moment
output algebra can serve time-series and causal user-level
scores when they establish their own bounded contribution maps.
Do NOT compute per-row meat and then aggregate when the
sampling cluster requires (sum scores)(sum scores)^T:
two scores +1,-1 in one cluster have sum-of-squares 2 but
cluster meat 0. Nor can the same bound be used if a sampling
cluster spans multiple privacy users; adding a user changes
cross terms with existing users, and the cluster sum must
have its own bounded domain/stability proof. This is an explicit
nonreuse example for XREV-011. Nonlocal profiling in panel
cycles also defeats a row-additive stability proof.

For an affine score polynomial decoded as l^T D q, with
independent noise of actual scale sigma on encoded q,
Gaussian correction uses sigma^2 ||D^T l||^2, not a dense
covariance nor a repaired PSD statistic. This is exactly the
pure algebra in LIBRARY_DESIGN, and needs no panel-specific
implementation of the Gaussian. The sampler/rounding gate
remains: the ideal MGF correction requires an actual noise-law
MGF/tail guarantee, not merely a nominal privacy scale.
The cluster conditional mean/error model and nuisance
projection are separate validity obligations. No proposed
shared API or production changes.

## 6. Executed checks and next work

Executed polynomial_check.py in NumPy with one BLAS thread.
35 (p,k) configurations p=2..8; four exact modular polynomial
rank checks each (fixed/joint, unrestricted/rank-one), 140
total, all agree with the formulas. Over the prime 1009 these
give exact lower bounds on the real ranks; the analytic
upper bounds above establish equality. The basis vector/pair
sum evaluations span homogeneous quadratic coefficients in a,b.
2400 sampled PSD cases p=2,4,8,16, all k, including rank-one
trace-one saturation, passed direct metric checks. The variance
ratios in section 4 were evaluated by the same script. No
statistical coverage rerun or production numerical certification.

Next independent model work: dynamic panels (first differences,
lagged instruments and endogeneity), realistic public panel
datasets and larger sampling clusters. The polynomial result
puts a limit on further exact unrestricted-lift compression;
prefer targeted workloads or first-moment conditional inference
when justified rather than a generic tensor framework.
