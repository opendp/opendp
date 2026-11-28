# Stable nuisance elimination II: sharp time bound and user blocks

Checkpoint 2026-11-28. Follow-up to [README](README.md). Ideal arithmetic,
add/remove adjacency, bounded target rows. No production abstraction.

## Review coordination

Read statistical-mechanism-review/SUGGESTIONS.md, REVIEW_FRONTIER.md and
THEORY.md at the 2026-11-28 checkpoint. No panel-specific suggestions yet.
Dispositions:

- XREV-001: applicable; section 4 gives an exact workload gap for the
  cross-moment workload, illustrating why Pareto maximality alone does
  not settle utility. Full nonlinear regression comparisons remain open.
- XREV-002: not directly applicable to static within-group profiling.
  Revisit for dynamic panels, with separate temporal adjacency and
  nuisance elimination analysis; no transfer of the lag constant claimed.
- XREV-003: useful general criterion, but no additional proof needed for
  existing Pareto maximality because saturated contacts span. In fact
  count cannot be appended as independent positive-precision information
  while preserving the entire existing saturated one-row scatter
  experiment: at every contact the count change is one, violating the
  slack criterion. Joint count+scatter uses a changed calibration,
  not a free independent count. Future auxiliary group score moments
  require their actual joint change space and near-contact analysis.

Continue independent panel research. Do not modify the review branch.

## 1. Sharp bounded-period sensitivity for multigraphs

The prior bound kappa<=4t^2 for at most t periods is sharp as a supremum
if parallel rows are permitted. Construct a bipartite path of length
l=2t-1 using t nodes on each side, with k parallel edges at every step.
The new edge connects opposite endpoints. Electrical flow divides equally
among each bundle, so ||v||_1=l and h=l/k. Thus

    kappa=4t^2/(1+(2t-1)/k) -> 4t^2.

All target rows may attain the required signed extremes independently.
The full product-ball rank-one sensitivity closure for a one-row addition
is therefore exactly the one-way geometry with normalization 4t^2,
not merely a safe envelope. This gives a sharp isotropic sensitivity
and transfers the prior normalized Gaussian covariance dominance proof.
No claim of sharpness on the smaller domain of simple graphs, or
on a domain with bounded parallel multiplicity.

For T added rows the generic telescoping sensitivity is T times the
one-row bound, valid since all intermediate designs preserve the public
period bound (and other domain invariants must also be checked). For a
user who can add T parallel endpoint rows, the same worst-case bound
is a supremum: each is added to a graph with k copies of the old path
edges and at most T-1 parallel shortcuts. As k tends to infinity with
T fixed, shortcut flow tends to zero, all innovations approach 2t R
in the same target direction. If duplicate user-period observations are
disallowed, the construction is not admissible; user-level geometry
then needs separate bounds.

## 2. Exact block addition, including rank changes

Let A,Z be old nuisance and target matrices and F,Y the r added rows.
Let A^+ be the Moore-Penrose inverse, N=I-A^+ A the projection onto
the old nuisance null space, and C have orthonormal columns spanning
ker((F N)^T) in R^r. Define V=F A^+ and E=C^T(Y-V Z). Then

    Delta Q = E^T (I+C^T V V^T C)^-1 E.

The expression is zero when C has no columns. Proof: for each target
contrast u, expand the old least-squares objective around A^+ Zu.
Minimize over the old null directions first: the new residual is
projected onto ker((F N)^T). Minimize the remaining strictly convex
quadratic on range(A^T) by completing the square (or Woodbury).
Polarization yields the displayed matrix identity. Its rank is at most
r-rank(F N); this is the increase in residual degrees of freedom.
New rank directions may absorb some, but not all, added rows.

Equivalently concatenate target rows X=[Z;Y], set
D=[-V,I_r], and

    P = D^T C (C^T D D^T C)^-1 C^T D,
    Delta Q = X^T P X.

P is an orthogonal projection, since D D^T=I+V V^T and C has
orthonormal columns. Its image is the new residual contrast space
orthogonal to the old residual contrasts padded with zeros. Thus this
is a general innovation-space result, not specifically a graph theorem.
It applies to arbitrary linear nuisance profiles, fixed effects, some
GLS representations with a fixed public whitening convention, and
regularized least squares through artificial rows (artificial target
rows must remain fixed at zero when evaluating sensitivity). For GLS
whose whitening itself changes across datasets, a new argument is
needed. For nonlinear profiles it need not hold.

## 3. Exact scalar and spectral sensitivity; vector bounds

For fixed old/new nuisance designs, all actual target rows independently
bounded ||x_i||<=R, the exact scalar scatter increment (and exact maximum
operator norm in any positive target dimension) is

    R^2 max_{s in {-1,+1}^{n+r}} s^T P s.

Indeed for any target direction the projected row values are in [-R,R].
The convex quadratic maximizes at a hypercube vertex, attained by
collinear signed target rows. For r=1 this reduces to the earlier
normalized L1 influence formula. For arbitrary r, unlike r=1, the
increment need not be rank one. Do not identify the spectral bound
with the Frobenius bound.

A certified upper bound on Frobenius sensitivity is the maximum trace
increment with the dimension constraint relaxed:

    R^2 max tr(P K), K PSD, diag(K)<=1.

Here K is the Gram of the normalized target rows, with a rank bound
by target dimension dropped. This is a public SDP over a FIXED
incidence pair; it is not a data-dependent mechanism and cannot be
computed only on the private observed pattern to set a noise scale.
The sign optimum lower-bounds Frobenius sensitivity as well. The
Frobenius norm is also at most sqrt(rank(P)) times the spectral
bound. Compare either with the sum of certified one-row bounds.
Use of a relaxation requires certified upper bounds, not just solver
primal objective values.

This offers a potentially reusable formulation for simultaneous
user contributions across any linear nuisance family. For one-way
group-local additions P decomposes into independent group contrasts,
but the pooled matrix increments may align across groups. For two-way
graphs the new contrast space can contain several interacting cycles.
Graph-specific exact optimizations and efficient bounds are open.

## 4. XREV-001: exact pure cross-moment workload gap

Let b=2 rho and use the normalized single-row one-way query U from
README. In isometric svec, its feature-response coordinates are
sqrt(2)*u_x*u_y. Let P_c project onto those p coordinates and consider
the linear workload tr(P_c H^-1), e.g. a local slope perturbation
at beta=0 with isotropic known bread (estimated bread has zero first
derivative contribution at beta=0). The existing Pareto-maximal
information design H0=(b/4)q has cross-block precision b/4, giving
risk 4p/b.

For each feature basis direction e_i choose the rank-one witness
u=(e_i,1). Its cross-coordinate i equals sqrt(2). By Cauchy-Schwarz
and v^T H v<=b, the corresponding diagonal of H^-1 is >=2/b.
The witnesses are in the closure of actual changes. Summing gives
risk >=2p/b. This is attained as an infimum by

    H_epsilon=(1-epsilon)*(b/2)*P_c+epsilon*(b/4)*I,

since the maximum squared cross norm is 2 and full norm is at most 4.
As epsilon tends to zero the cross risk tends to 2p/b, while energy
noise diverges. Therefore the fixed-design workload gap is exactly 2
for H0. For the count+Gram Pareto design, cross risk 5p/b yields gap
2.5 by the same argument (use epsilon*(b/5)*I in the construction).
This is not a proposed complete regression mechanism. Identification,
nonzero beta, noisy bread, and finite-sample reconstruction can all
change the workload. It is a deliberately simple example where a
Pareto-maximal mechanism still permits substantial improvement in a
particular workload by sacrificing other directions. No optimization
of the general workload is claimed.

## Validation and next steps

Run python block_check.py in this directory. NumPy only. 500 randomized
block additions (including forced nuisance rank deficiency), 16
parallel-path instances. The original check.py also ran successfully:
six cycle closures and 300 randomized graph checks. These validate
algebra, not privacy under finite precision or comparative utility.
Next independent directions: fixed public occupancy replacement;
simple bipartite graph bounds; compare direct and additive releases
at equal rho on realistic balanced/unbalanced panels; user-level
block sensitivity when each person contributes one row per period.
No public dataset or full mechanism benchmark yet.
