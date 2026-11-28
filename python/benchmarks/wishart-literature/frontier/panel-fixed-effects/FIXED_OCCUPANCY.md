# Fixed public occupancy: exact replacement geometry

Checkpoint 2026-11-28. Follow-up to [block innovations](BLOCK_INNOVATIONS.md).
Fixed public nuisance design A (including its occupancy), independent target
row bounds ||z_i||<=R, replacement of one target row without changing its
nuisance row. Ideal arithmetic. In particular, replacing private group
labels or moving an observation between periods is NOT covered.

## Review coordination

Re-read statistical-mechanism-review/SUGGESTIONS.md and REVIEW_FRONTIER.md.
No new entries or panel-specific requests at this checkpoint. XREV-001 was
addressed in BLOCK_INNOVATIONS.md; broader workload optimization is deferred
until the representation and adjacency are settled. XREV-002 remains
deferred to dynamic panels. XREV-003 has a new concrete application below:
a near-contact obstruction for pooled within scatter alone, contrasting with
the parent's joint within/between augmentation. The result does not require
a numerical optimization. No changes to the review branch.

## 1. Exact Frobenius sensitivity for any fixed intercept-containing design

Write P=I-AA^+, Q=Z^T P Z. Fix the changed row i, p=P_ii, and
ell=sum_{j != i}|P_ij|. If p=0, projection identities give P e_i=0 and the
increment is identically zero. Otherwise assume 1 is in col(A); then
P1=0 and ell>=p. Let L=ell/p>=1. Put

    mu=-(1/p) sum_{j != i} P_ij z_j.

The exact difference on replacing z' by z is

    Delta Q=p[(z-mu)(z-mu)^T-(z'-mu)(z'-mu)^T].

The attainable mu set is exactly the ball of radius L R: align the
unchanged target rows with signs of the coefficients, with any common
magnitude up to R. This is a conditional prediction influence set, not
a fitted mean constrained to the raw target ball when L>1.

The sharp result is

    sup ||Delta Q||_F = 4 R^2 ell.

Proof. Normalize by R and write z=h+s e, z'=h-s e with unit e,
0<=s<=1. Let a=|h_parallel|, b=||h_perp||. The two endpoint constraints
imply a<=1-s, b^2<=1-(s+a)^2. Write w=-mu/R, ||w||<=L, and
c=||w_perp||. Use the norm M=I+ee^T. Then

    ||h+w||_M^2
      <= 2a^2+b^2+2L^2-c^2+4La+2bc
      <= 2L^2+2a^2+2b^2+4La
      <= 2L^2+2(1-s^2)+4(L-s)a
      <= 2(L+1-s)^2.

The last inequality uses L>=1>=s and a<=1-s. Since the difference
is 2 p R^2 s [e(h+w)^T+(h+w)e^T], its squared Frobenius norm is at
most 16 p^2 R^4 s^2(L+1-s)^2. Now s(L+1-s)<=L because
L-s(L+1-s)=(1-s)(L-s)>=0. Attain equality with z=-z'=R e and
w=L e. This works also in dimension one, and for separate feature
and response bounds using an aligned direction attaining the outer
ball radius R=sqrt(Rx^2+Ry^2). No need for a bound on nuisance dimension
or on condition number. For a fixed public design take max_i ell_i;
if the design itself is private a public domain-wide envelope is needed.

The intercept condition can be replaced by the weaker ell>=p for the
changed row. Without that condition do not apply the formula: e.g.
P=I gives ell=0 and nonzero raw-Gram replacement sensitivity.

## 2. Graph interpretation and comparison to private occupancy

Delete row i from the fixed design and apply the old single-row
innovation identity. If deletion decreases nuisance rank, the row
is a bridge in the graph case, p=0. Otherwise with old prediction
influence v and h=||v||_2^2, the new projection is the padded old
projection plus the normalized rank-one contrast (-v,1). Thus

    p=1/(1+h), ell=||v||_1/(1+h).

Compare single-row replacement and addition at the same nuisance
incidence (and same target ball):

    replacement = 4 R^2 ||v||_1/(1+h)
    addition    = R^2 (1+||v||_1)^2/(1+h).

The ratio is <=1, by (1+L)^2>=4L. Both are exact for intercept-containing
designs; their equality requires L=1. Do not generally expect
replacement to have smaller sensitivity than addition for other queries.

For two-way bipartite incidence, ||v||_1<=2t-1 by the electrical path
decomposition if at most t time levels. Therefore

    replacement <=4 R^2(2t-1).

The multigraph construction in BLOCK_INNOVATIONS.md attains this
as a supremum, since L=2t-1 and h=(2t-1)/k tends to zero.
In contrast, private occupancy addition has sharp bound 4R^2 t^2.
The difference is cancellation of the common predicted target square.
This is a separate domain/adjacency model, not a way to use the cheaper
calibration for arbitrary private occupancy. On a single public
complete m by t panel (one observation per pair),

    P=(I_m-11^T/m) tensor (I_t-11^T/t),
    ell=3(1-1/m)(1-1/t),
    replacement=12 R^2(1-1/m)(1-1/t).

The three off-diagonal categories (same person, same period, neither)
each contribute p to ell. Formula for m,t>=2; if either is one,
P=0 and sensitivity is zero. No privacy cost for the public design.
For public fixed slots with multiple changed rows, telescope across the
allowed slots. A tighter simultaneous replacement result would need
cross interactions; the single-row identity does not prove it.

## 3. XREV-003: free raw Gram can fail despite vanishing at contacts

Consider the pooled profiled scatter Q alone, with its isotropic
information calibrated at the exact per-row sensitivity above, and the
redundant/additional raw Gram T=Z^T Z. We ask if

    ||Delta Q||_F^2+gamma ||Delta T||_F^2 <= 16 p^2 R^4 L^2

can hold at positive gamma (retaining the old precision). At antipodal
contacts Delta T=0. This is not sufficient.

For L=1, d>=2 and R>0, choose orthonormal e,f and normalized midpoint
h=b f with b=sqrt(1-s^2), endpoints h +/- s e, and w=s e+b f.
This w is attainable from unchanged rows (its norm is one). Direct
calculation gives

    ||Delta Q||_F^2=16 p^2 R^4 s^2(2-s^2),
    ||Delta T||_F^2=8 R^4 s^2(1-s^2),
    slack / ||Delta T||_F^2=2 p^2 (1-s^2)/s^2 -> 0.

Thus no positive gamma works, even though all exact sensitivity
contacts have zero raw-Gram change: the bound in section 1 is strict
for s<1, so every nontrivial contact is antipodal. This applies to
ordinary one-way within scatter (L=1), with Euclidean row bounds,
including fixed-size public groups with at least two rows. If the
global bound is strictly larger than this row's bound, this row alone
does not give a global obstruction; e.g. a largest group in a finite
one-way design attains the global sensitivity. Not a statement about
all correlated designs, or about separate feature/response bounds
for the near-contact construction.

This does not contradict gaussian-mixed-effects/ROW_REPLACEMENT.md:
that result protects both within and between moment blocks jointly,
with different slack. It is an example of how eliminating a nuisance
block can remove the slack needed to retain auxiliary information.

Conversely, for L>1 the proof gives a positive sufficient gamma:
since ||Delta T||_F^2<=16 R^4 s^2(1-s) and the scatter slack is at least

    16 p^2 R^4 (1-s)(L-s)[L+s(L+1-s)]
       >=16 p^2 R^4 (1-s)(L-1)L,

gamma=p^2 L(L-1) suffices at the row-specific exact sensitivity.
Not necessarily maximal. For a finite fixed public design with all
nonzero rows having L>1, the minimum of these positive gamma values
works (zero-projection rows require a separate raw-Gram bound, or
use global slack). For example in a nondegenerate complete panel
L=3 for every row, so gamma=6p^2 is valid at the global sensitivity.
The raw Gram is a genuinely different query, not a linear function of
Q, and this says nothing about its statistical value. At p=0 the raw
Gram can still change; no zero-noise release of it is implied.

## 4. Scope and follow-up

The exact replacement result is potentially useful for every fixed
public linear nuisance design containing an intercept, e.g. spline
nuisance regression and public-design partially linear models. It is
not restricted to incidence matrices. The replacement sensitivity
uses off-diagonal L1 mass of the residual projection; addition uses
normalized L1 prediction influence squared. The contrast between
these invariants and the free-information obstruction may be useful
to the cross-cutting reviewer.

Numerical checks in replacement_check.py: 400 generated fixed public
designs (skip zero-projection rows, otherwise test random changes and
attaining antipodal witnesses), 12 complete-panel formulas, 16 parallel
path formulas, 500 randomized block additions including rank changes.
Executed in NumPy with single BLAS thread; random maximum ratio
0.670242924172636 (not used to certify sensitivity). No finite-precision
privacy claim. Exact near-contact formulas are analytical.

Next: realistic simple graphs with one row per person-period; entire
person addition after unit-effect profiling; compare additive and
profiled releases under public domain certificates; real panel data.
No production changes or comparative model-utility claims.
