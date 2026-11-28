# Radius-mixture harmonic design and paired logistic fits

Checkpoint 2026-11-28. Ideal Gaussian arithmetic, synthetic data only. Fixed
size replacement, all features in unit ball, binary labels, no intercept.
No production mechanism, certified numerics or public API.

## Public radius workloads

Keep polynomial coefficients fixed at the approximation for the entire
public domain [-R,R]. At parameter radius r, the harmonic workload matrix
entry in HARMONIC.md has radial factor r^(ki+kj-2). For a public radius
distribution, replace that factor by its corresponding moment. Uniform
radius on [0,R] gives R^(ki+kj-2)/(ki+kj-1). The same eight-parameter
convex precision problem optimizes this average, including correlations.
Haar averaging is sufficient without loss for uniform angular workloads
averaged over any public distribution of radii. Uniform radius is a
public design choice, NOT uniform volume of the parameter ball.

At fixed precision, the quartic score variance (apart from 1/(2rho n^2))
is exactly C0+C2*r^2+C4*r^4+C6*r^6. The linear signed block contributes
C0=d/(4*w1); cross-degree terms may have either sign. Thus its maximum
on [0,R] is obtained at endpoints or stationary points of the cubic in
r^2. This is pointwise variance, not expected supremum of the random
score or adaptive-estimator risk. The same principle generalizes to
any fixed finite polynomial degree. A true minimax-over-radius design
can use an epigraph and a one-variable separation oracle. The experiment
here uses the average objective, not the minimax objective.

## XREV-001: matrix contact-mixture certificate

The reviewer's lower bound is directly useful here. For normalized
precision P (v^T P v<=1), F(P)=tr(W P^-1), and any distribution on
attainable changes with second moment M, F(P)>=(tr sqrt(W^1/2 M W^1/2))^2.
Average both the workload and the witness mixture over rotations. If a
harmonic irreducible space has dimension h, its full workload block is
A/h tensor I_h, where A is the small workload matrix in HARMONIC.md.
Its full witness moment is G/h tensor I_h, with G the harmonic difference
Gram matrix averaged over the chosen radius/radius/cosine triples.
The trace of the square root on this full block equals
tr sqrt(A^1/2 G A^1/2); the multiplicity dimension cancels.
The signed degree-one term is sqrt((d/4)*G1). Sum these trace terms
and square. This is a lower bound over the full precision family,
not just the invariant family: W is the rotationally averaged
workload, and the rotated witnesses are actual attainable changes.

Choose candidate witnesses within .005 of the largest grid sensitivity
on a 21x21x41 grid. Nonnegative least squares fits the negative gradient
to their constraint vectors. Normalize nonnegative coefficients to
probabilities; off-diagonal entries of the constraint vectors carry
a factor two, which must be undone when forming G. Approximate KKT
matching is only a heuristic for finding a useful distribution, not
required for validity of the lower bound. Every witness is attainable
in d>=2, even if it is not an exact contact. The upper bound uses
Bernstein polynomial control coefficients after subdivision as in
HARMONIC.md. Both the upper and lower numerical evaluations lack
outward rounding; no certified numerical optimality claim.

## Sampling correlated noise

Use orthonormal monomial coordinates for T2 and T4. The contraction
C:Sym^4 -> Sym^2 is formed so C T4(x)=||x||^2 T2(x).
Take the scalar unit vector vec(I)/sqrt(d), an orthonormal complement
in Sym^2, lift both through C^T and normalize each column. Complete
the fourth-degree basis with null(C). The experiment checks orthogonality
and the matching lifted scalar/harmonic-2 coordinate identities on
random vectors. Each shared harmonic coordinate pair receives correlated
Gaussian noise with covariance (2rho P_l)^-1. Transform back to the
original monomial coordinates and optimize the noisy polynomial. This
actually samples the designed release, not a surrogate score perturbation.
The dense null-space construction is a small-dimension research adapter,
not an efficient tensor representation.

## Reproduction

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python radius.py 8
    OPENBLAS_NUM_THREADS=1 python check_radius.py

Executed with NumPy 2.3.5 and SciPy 1.17.0: 9 public design settings,
36 configurations (d=2,3,6; R=1,3,4; n=256,2048; rho=.2,1), 8
paired replicates each, total 288 datasets. The first script generates
radius-results.json with weights, 101-point variance profiles and
per-cell mean coefficient distance squared and test logistic loss.
The second script independently checks the polynomial profile against
the recorded values, evaluates the exact-in-real-arithmetic continuous
maximum and computes contact-mixture lower bounds. The compact tables
below are archived, not the full generated JSON. All polynomial
methods share standard normal draws in the orthogonal harmonic basis
and paired data. The quadratic uses its own degree-2 Chebyshev fit
and REVIEW.md's sharp trace-amplified score-preserving precision.
Exact reference is the nonprivate ball-constrained logistic fit with
public mean ridge .02. Features normal scaled by 1/sqrt(d) then radially
clipped, true parameter norm .8R, holdout 512. No real datasets, intercept,
unbounded counts, model misspecification or private radius selection.
The two-start polynomial optimizer checks feasibility, not global
optimality; noisy polynomials may be nonconvex.

All private comparisons are rho-zCDP for one replacement in ideal
arithmetic. The projected momentum comparator uses exact bounded
full-batch gradient sums, sensitivity 2, equally divided rho and public
L=.25+ridge. Projection of the extrapolated point and iterates keeps
them in the ball. It is a heuristic accelerated-gradient baseline,
not a claim of a proved optimal noisy acceleration rate. No selection
of iterations based on private data. Modern Gaussian OP remains absent.

## Recorded results

Ratios harmonic/optimized diagonal for the same radius-mixture
objective and for continuous ball maximum (latter evaluated for the
mixture-optimal candidate and mixture-optimal diagonal baseline,
not independently minimax-optimized). Numerical upper/lower ratio
for the mixture harmonic design is also reported.

| d | R | Mixture ratio | Ball max ratio | Upper/lower |
|---:|---:|---:|---:|---:|
| 2 | 1 | .9606 | .8887 | 1.001823 |
| 2 | 3 | .7212 | .4798 | 1.002975 |
| 2 | 4 | .6237 | .3682 | 1.000972 |
| 3 | 1 | .9772 | .9266 | 1.000635 |
| 3 | 3 | .7988 | .5878 | 1.003996 |
| 3 | 4 | .7153 | .4851 | 1.002133 |
| 6 | 1 | .9909 | .9671 | 1.000623 |
| 6 | 3 | .8876 | .7444 | 1.004107 |
| 6 | 4 | .8330 | .6667 | 1.004016 |

These tight numerical gaps indicate little remaining precision tuning
benefit for the specific average workload: at most about .41% relative
improvement based on the computed bounds, subject to numerical error.
They do not bound improvements from a different workload, approximation
degree, representation, direct estimation or other mechanism.
The profile maxima agree with the displayed grid results to four
decimal places in these designs. Mixture design yields better average
score variance than boundary design within each family by construction
up to numerical optimizer error.

Median across configuration mean squared coefficient distances to
the nonprivate reference, NOT per-coordinate MSE:

| Method | R=1 | R=3 | R=4 |
|---|---:|---:|---:|
| Quartic diagonal boundary | .002207 | .003594 | .013279 |
| Quartic harmonic boundary | .002121 | .003033 | .011241 |
| Quartic diagonal mixture | .002261 | .003199 | .012241 |
| Quartic harmonic mixture | .002157 | .002858 | .010613 |
| Quadratic trace-amplified | .002099 | .049062 | .174144 |
| Projected momentum 10 | .011440 | .011669 | .019551 |
| Projected momentum 50 | .056914 | .058588 | .092337 |

Harmonic mixture improves over diagonal mixture in 33/36 cell means;
the median coefficient gains are modest compared to pointwise score
variance gains. At R=1 quadratic is slightly better by this metric;
at larger R its approximation bias matters. The 50-step comparator
performs worse than 10 because uniform budget division injects larger
per-step noise; this motivates averaging and better privacy schedules,
not the conclusion that optimization is intrinsically inferior.

Median held-out loss differences versus exact-objective reference
over 36 cell means: diagonal boundary -.000728, harmonic boundary
-.000788, diagonal mixture -.000728, harmonic mixture -.000804,
quadratic trace -.005145, momentum10 -.000017, momentum50 .002483.
These negative differences may reflect additional shrinkage or sampling
variation, not guaranteed improvement in population risk. In particular
quadratic's poor coefficient fidelity coexists with better predictive
loss in this setup; the choice of statistical target matters. Eight
repeats per cell, no uncertainty intervals, not a robust ranking.
No optimization against held-out private data.

## Addition/removal counterpart (analytical)

For the same joint harmonic feature vector, addition/removal uses one
row rather than differences. For radius r the normalized precision
sensitivity is exactly

    w1*r^2 + sum_l H_l(1) v_l(r)^T P_l v_l(r),
    v_l(r)_i = s_i*r^ki.

Maximize this univariate polynomial over [0,1]. Cross-degree terms
can be negative; do not assume it is increasing merely because each
P_l is PSD. In particular, a maximum at an interior radius is possible
for a scalar multiplicity precision with opposing radial components,
e.g. a dominant rank-one form proportional to (r^2-r^4)^2 plus
arbitrarily small positive precisions elsewhere. Bernstein or exact
polynomial root bounds apply without the three-variable replacement
geometry. An actual add/remove comparison should normalize by a public
reference size rather than the private realized count. This experiment
does not benchmark add/remove; prioritize it in subsequent work.

## Review coordination and independent next steps

Re-read SUGGESTIONS.md (1611d7f...) and REVIEW_FRONTIER.md (74e80a1...)
on the review branch; unchanged since REVIEW.md. XREV-001 now addressed
for the radius-mixture harmonic objective, via the rotational block
lower bound above. XREV-003 remains addressed by the prior contact
slack and exact radial envelope. XREV-002 remains only indirectly
related through the scalar extremum. No other branch changed.

Cross-model generality: for any finite polynomial feature map with
orthogonal-group symmetry, rotation-averaged workload and attainable
witness moments decompose into small harmonic multiplicity matrices.
The matrix square-root lower bound can be computed in those matrices
without materializing the full precision or workload. A finite set
of witness orbits yields a valid lower bound, regardless of whether
the orbits are exact contacts. This may apply to polynomial robust
losses, interaction features, spherical score moments and other
structured regression tasks. Each model must prove its actual
symmetry and attainable change space. No generic API is proposed.

The main GLM agenda should now move away from more precision tuning
for this workload. Investigate adaptive local likelihood releases
with stronger baselines, public degree selection and uniform
approximation/score bounds; compare add/remove geometry and Poisson,
then test noise-aware inference and observational data. These
independent questions are not settled by small workload gaps.
