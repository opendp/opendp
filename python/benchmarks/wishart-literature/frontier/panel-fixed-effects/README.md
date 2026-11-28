# Panel fixed effects: stable nuisance elimination

Research checkpoint 2026-11-28. Parent: wishart-literature-benchmarks,
especially [USER_ADDITION](../gaussian-mixed-effects/USER_ADDITION.md),
[UNBOUNDED](../gaussian-mixed-effects/UNBOUNDED.md) and
[MAJORIZATION](../gaussian-mixed-effects/MAJORIZATION.md). No production
API or floating-point privacy guarantee. All Gaussian coordinates below
use isometric svec (off-diagonal entries multiplied by sqrt(2)).
Adjacency adds/removes a protected user's rows, with unchanged other
rows and keys. Contribution caps must hold on both neighbors; truncation
that displaces other users is not covered.

Latest follow-up: [block innovations, sharp period bound and review dispositions](BLOCK_INNOVATIONS.md).

Newer checkpoint: [fixed occupancy replacement and contact slack](FIXED_OCCUPANCY.md).

Latest checkpoint: [entire-person addition, exact spectral sensitivity and compressed time Gram](PERSON_ADDITION.md).

Latest geometry checkpoint: [sharp block sensitivity, time contrast amplification and balanced count encoding](PARTIAL_GEOMETRY.md).

Latest event-study checkpoint: [cohort-time contrasts and optimal Gaussian workloads](EVENT_STUDY.md).

Latest inference checkpoint: [cluster-level score moments and finite-sample cohort inference](CLUSTER_INFERENCE.md).

Latest score-compression checkpoint: [exact shifted-ball directional score geometry and inference diagnostics](SCORE_COMPRESSION.md).

Latest joint-score checkpoint: [selected-column PSD geometry and unknown-nuisance inference](MULTI_SCORE.md).

Latest polynomial checkpoint: [minimal quadratic score workloads and direct first moments](POLYNOMIAL_SUBSPACE.md).

Latest dynamic-panel checkpoint: [shared lag differences and exact sensitivity](DYNAMIC_PANEL.md).

Latest dynamic inference checkpoint: [noise-aware GMM and predictable-score inference](NOISE_AWARE_GMM.md).

## 1. One-way fixed effects: exact joint sensitivity geometry

For each group let Z comprise bounded rows z=(x,y). Eliminate its
intercept and pool W=sum Z^T(I-11^T/n)Z. Empty groups contribute zero.
A new row produces n/(n+1)(z-mu)(z-mu)^T, zero for n=0. With positive
weights w and existing total mass m, the formula is wm/(m+w)
(z-mu_w)(z-mu_w)^T. These follow by completing the square. Global
intercept is already in the group span, so do not append a constant
coordinate to W or claim identification of a global intercept; an
explicit reference convention and separate moments would be required.

Suppose ||x||<=Rx and |y|<=Ry, both positive. Put D=diag(Rx I,Ry),
U= D^-1 W D^-1/4. Every single-row addition changes U by uu^T,
where ||u_x||<=1 and |u_y|<=1 (absorb sqrt(n/(n+1))). Conversely
every such rank-one matrix is approached by n copies of -Du and
one new row Du as n tends to infinity. Thus this is the exact closure
of the addition sensitivity set, with its negative for removal.
No public group size or group count needed.

In particular the sharp isotropic svec sensitivity of W is
4(Rx^2+Ry^2). For U it is 2. A covariance-dominating improvement over
the normalized isotropic Gaussian is to use information quadratic form

    q(M)=||M||_F^2+3*(tr(M_xx)-M_yy)^2.

On a rank-one addition let a=||u_x||^2,b=u_y^2. Then q=(a+b)^2+
3(a-b)^2 <=4 by convexity and the four corners of [0,1]^2.
The information H=(2 rho/4) times q gives rho-zCDP. It increases
precision in the block energy contrast without worsening any linear
moment variance. All three nonzero norm corners saturate; their rank-one
matrices span the symmetric query space (pure x, pure y, and signed
cross terms). Consequently no nonzero PSD information increment is
possible at this design: covariance-Pareto maximal, not uniquely optimal.

If the total row count N is needed, the joint closure for one row is
(1,uu^T). Use the parent augmented energy-deficit idea directly. The exact saturated form is

    q_joint(c,M)=||M||_F^2+c^2
      +(tr(M_xx)-M_yy)^2
      +2*(c-tr(M_xx))^2+2*(c-M_yy)^2.

All four corner values equal 5. Convexity in a,b proves sensitivity
squared 5; the normalized isotropic count+Gram baseline also has
squared sensitivity 5. The additional squares are PSD and the four
corner families span the count-plus-matrix space (zero isolates count).
This is another covariance-Pareto maximal design. Use information
(2 rho/5) q_joint. The count is private, not a count of groups or
residual degrees of freedom.

For a user with L0,L1,Linf, T=min(L1,L0*Linf). Each added row has the
same sensitivity set. Triangle inequality in the information norm
bounds the pooled release by T times the one-row bound, exactly as a
supremum when T rows can be added in allowed groups with arbitrarily
many antipodal existing rows. Thus scale information by 1/T^2.
For separately released public group blocks, packing gives squared
multiplier q*Linf^2+s^2 (q=floor(T/Linf), s=T mod Linf), not applicable
to the pooled release. With bounded weights w<=wmax use total
weight bound B<=wmax*T; mass plus U has the same normalized geometry
since the per-row pair is w(1,uu^T). Joint row count and weight mass
are distinct queries. Group creation/deletion is covered by the zero
increment; group count change <=min(L0,T), but do not assume this
maximizer coincides with the scatter maximum. If one user's entire
groups are disjoint from all other users, a stronger bound holds:
W_added is PSD with trace <=T R^2, sharp for even group sizes
with antipodal rows; use centered group contributions rather than
the arbitrary-existing-group bound. For public finite sizes the
parent concave allocation gives sharper envelopes.

## 2. General nuisance design: exact innovation identity

Let A be n by p (common public coordinate universe, rows may be
private), Z n by d, Q=Z^T(I-AA^+)Z. For a new row (a^T,z^T), put
H=A^TA, B=H^+ A^T Z. If a is in range(H), define

    v=A H^+ a, h=||v||_2^2=a^T H^+ a,
    Delta Q=(z-B^T a)(z-B^T a)^T/(1+h).

For proof, for every target contrast u, minimize
||Zu-Ab||^2+(z^Tu-a^Tb)^2. Complete the square around the old least
squares solution, optimizing over range(H); the residual increment
is (z^Tu-a^T Bu)^2/(1+h). Polarization gives the matrix identity.
If a is outside range(H), a null(H) direction fits the added row at
zero cost, so Delta Q=0. This includes new isolated nuisance levels.
The Gram increment is always PSD, even at rank changes. It is NOT
uniformly bounded just because the raw rows are bounded.

For fixed old and new nuisance rows, with independently bounded
||z_i||<=R, the exact Frobenius sensitivity over target rows is

    R^2 * kappa(A,a), kappa=(1+||v||_1)^2/(1+||v||_2^2)

in the rank-preserving case; zero otherwise. Triangle inequality is
attained by choosing all old rows opposite to the signed influence
weights and the new row in the same fixed unit direction. Separate
feature/response balls give the exact same product-ball rank-one
geometry as above, with normalization by kappa instead of 4. A public
uniform bound K on kappa over all allowed adjacent incidence patterns
suffices, independent of nuisance dimension. Computing kappa on the
observed private design and using it as a noise scale is not a
privacy proof. A fixed public design does not automatically make
row addition/removal public: occupancy may change the projection.
For fixed slots and replacement, derive a different sensitivity
identity including the cross term with the existing residual.

A leverage cap alone fails: n identical nuisance rows give h=1/n
but a different design with diffuse signs can have ||v||_1 of order
sqrt(n) at constant h. Cauchy gives kappa<=(1+sqrt(n*h))^2/(1+h)
<=n+1; the next section attains the latter bound exactly. The
correct invariant is a normalized L1 prediction influence, not just
leverage or the spectral conditioning of H.

## 3. Two-way fixed effects: cycles and positive results

Orient the bipartite incidence rows a=e_i-e_j (change signs of
one set of effects). H is the graph Laplacian. For a row joining
different connected components, a is outside range(H): increment
zero. For endpoints in the same component, v is the unit electrical
flow between them, h is the effective resistance. Hence

    kappa=(1+ total absolute electrical flow)^2/(1+resistance).

**Counterexample.** Take an odd-length path of n edges, then add
the missing edge connecting its endpoints, forming an even bipartite
cycle. On the path choose z_i= +/- R in one common direction,
with signs opposing the unit flow; on the new edge choose +R.
The old graph is a forest so Q=0. The unique flow traverses each
edge, h=n, ||v||_1=n. Therefore the new reduced Gram has eigenvalue
(n+1)R^2. This saturates the universal n+1 bound. Sparsity (degree
at most two), bounded raw rows, and PSD rank-one increments do not
prevent linear sensitivity growth. The obstruction is the long
cycle contrast, not the number of regression features.

**Bounded time axis.** The electrical flow can be oriented from
higher to lower potential, so it has no directed cycle. By conservation
it decomposes into simple source-to-sink paths with nonnegative
weights summing to one. With at most t vertices on the smaller
bipartition, any such path between opposite partitions uses at most
2t-1 edges. Thus ||v||_1<=2t-1 and kappa<=4t^2, irrespective of
the number of individuals, missing periods, parallel edges, or
private memberships, provided t is a public domain bound. This bound is sharp on the multigraph domain; see the follow-up for proof.
For complete bipartite incidence with one row per pair, a direct
solution gives ||v||_1=1+2(m-1)(t-1)/(mt)<3 for an existing pair,
so kappa<=16. This bound for adding a parallel edge is valid only
on the specified complete old design; arbitrary unbalanced panels
need a domain-wide bound. More generally any public bound on the
maximum length of a simple path between possible added endpoints
bounds the flow L1. Graph diameter alone is not that bound.

For general multiway incidence the innovation identity still holds,
but the electrical-flow path argument does not. Alternating
projections and sparse solvers are implementations of the same
profiled objective, not new sensitivity proofs; early stopping defines
a different statistic requiring separate analysis.

## 4. Regularization and other representations

With public lambda>0, Q_lambda=Z^TZ-Z^TA(H+lambda I)^-1 A^TZ
is the profiled ridge objective. The innovation formula holds for
every row with H+lambda I replacing H (no null-space case). This is
equivalent to adding public artificial nuisance-only rows sqrt(lambda)I.
It is PSD, but fixed lambda alone only yields
kappa <= (1+sqrt(n)*||A(H+lambda I)^-1 a||_2)^2/(1+h).
The operator singular-value bound gives ||v||_2<=||a||/(2 sqrt(lambda)).
This need not be dimension- or n-independent.

For a two-way graph of maximum degree D (public, counting multiplicity),
the row sums of the inverse of L+lambda I equal 1/lambda and the
inverse is entrywise nonnegative (discrete maximum principle). For
bounded edge targets, each node's forcing (A^TZ)_i has norm<=D R.
Thus each fitted node vector has norm<=D R/lambda; predicted edge
norm<=2D R/lambda and sensitivity <= R^2(1+2D/lambda)^2.
This bound is independent of the number of nodes but may be loose
and ridge changes the estimand. Degree restriction must not be
implemented by unanalysed displacement of others' rows.

Alternative: release full additive Gram of (z,a). For k one-hot
classifications ||a||^2=k, so isotropic svec sensitivity <=R^2+k
regardless of number of levels. Its noise dimension and nuisance
inversion error can nevertheless be enormous. Public sparse
coordinate support reduces noise/storage; releasing observed support
or category labels is not free. For a public set of possible pairs,
retain only structural nonzeros (diagonal within each classification,
cross-classification incidence blocks, z-by-level totals). Same
isometric sensitivity, no noise on structural zeros. PSD projection,
regularization and Schur elimination after release are postprocessing.
A separate alternative is fitting bounded nuisance coefficients
privately, then releasing residual moments with public residual
clamps using adaptive composition. A bounded-coefficient constrained
profile has bounded scalar objective change (R+||a|| B)^2, but the
profile need not be a quadratic form in target contrasts; do not
claim a Gram from it without proof.

## 5. Downstream research agenda

* DiD/event study: with public treatment-cohort/time dictionaries,
  include all contrast regressors and outcome in z, bound the full
  per-row feature vector, profile unit effects, and release one Gram
  supporting all linear contrasts of the same fitted model. TWFE
  heterogeneous-treatment estimands differ from cohort-specific
  estimands; sharing a release does not fix negative weights or
  identify absent cohorts. Cohort-time sufficient statistics and
  fixed-public aggregation weights are alternative workloads.
* Dynamic panel: a first-difference row touches two dates; insertion
  into consecutive observed-time order can delete one edge and add
  two, whereas a public calendar adjacency policy can add at most
  two. Lagged dependent variables introduce further overlapping
  contributions and endogeneity; privacy does not fix Nickell bias.
  Develop IV/GMM releases with explicitly bounded instruments and
  temporal contribution maps, using the time-series sibling.
* Cluster robust inference: residualizing Z is not sufficient for
  the sandwich meat. Cluster scores depend on private nuisance fit
  and estimated beta; scores can shift in unaffected clusters.
  For one-way FE with independent protected clusters, group-local
  polynomial score moments may be additive (up to fourth degree),
  with explicit group mass/score clipping. For overlapping effects,
  analyze cross-cluster influence or fit nuisance adaptively. No
  coverage guarantee yet; noisy bread and weak identification require
  separate treatment.

## References and scope

Jochmans and Weidner (2019), Fixed-Effect Regressions on Network Data,
Econometrica, https://doi.org/10.3982/ECTA14605 (network connectivity
and fixed-effect inference).
Correia (2016), A Feasible Estimator for Linear Models with Multi-Way
Fixed Effects, https://www.scorreia.com/research/hdfe.pdf (Laplacian
and alternating projection representations). The innovation formula is
standard least squares algebra; the privacy sensitivity conclusions
above are derived here, not claims of literature novelty.

Next: run paired Monte Carlo on balanced/unbalanced graph designs,
compare structured additive and profiled releases at equal rho with
explicit public domain certificates; sharpen the simple-graph bounded-time-axis
constant; examine user block sensitivity and fixed public occupancy, then
cohort/event study and cluster inference. Public panel datasets and
private adaptive nuisance fit are still outstanding.
