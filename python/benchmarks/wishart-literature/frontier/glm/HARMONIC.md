# Harmonic information blocks for quartic logistic regression

Checkpoint 2026-11-28. Research only. The problem here is Gaussian information
design for the polynomial likelihood's pointwise score, not a benchmark of
private estimators. No production API or certified privacy numerics.

## Rotational reduction

Use the signed first moment and even symmetric feature tensors of degrees 2
and 4 with the Frobenius inner product, unit row bound and replacement
adjacency. For d>=2, write a row as r*u with unit u (arbitrary at r=0).
Orthogonal trace decompositions of the tensors give harmonic degrees 0, 2, 4.
Their unnormalized zonal kernels, for c=u dot v, are

    H0(c)=1
    H2(c)=c^2-1/d
    H4(c)=c^4-6*c^2/(d+4)+3/((d+2)*(d+4)).

These are the inner products of the orthogonal traceless projections of the
rank-one degree-0, degree-2 and degree-4 unit tensors. For instance, removing
traces from u^4 gives H4; the two identities
c^2=H2+1/d and c^4=H4+6*H2/(d+4)+3/(d*(d+2)) follow. Equivalently the
kernels follow by the orthogonal decomposition into spherical harmonics and
matching the leading coefficients of the traceless projections.

Represent each original tensor in the corresponding orthonormal subspaces:
degree 2 has scalar amplitude r^2/sqrt(d) and harmonic-2 amplitude r^2;
degree 4 has scalar amplitude r^4 sqrt(3/(d*(d+2))), harmonic-2 amplitude
r^4 sqrt(6/(d+4)), and harmonic-4 amplitude r^4. In each harmonic block the
amplitudes multiply the same canonical direction feature with kernel H_l.
The matching kernel identities prove this is an isometry on each original
symmetric tensor (rank-one tensors span it).

A general O(d)-invariant precision consists of a scalar for degree 1,
a symmetric 2x2 scalar-harmonic block, a symmetric 2x2 degree-2-harmonic
multiplicity block tensored with identity, and a scalar for degree 4
harmonics. Only **eight real parameters** instead of a dense precision
matrix over O(d^4) coordinates. Distinct harmonic degrees are inequivalent
irreducible real orthogonal representations; each invariant symmetric
operator has the stated multiplicity structure, including for O(2).

There is a stronger justification than parameter economy: for the minimax
pointwise score variance over directions at a fixed public radius, a
rotation-invariant precision is sufficient without loss in infimum.
The feasible set v^T P v<=1 for all row differences is rotation invariant
and convex. The loss tr(J(theta) P^-1 J(theta)^T) is convex in positive
definite P (matrix inverse is operator convex). Taking the supremum over
theta on the sphere preserves convexity and rotation invariance. Haar
averaging a feasible P is feasible and cannot increase this objective,
by Jensen. Thus this eight-parameter family contains a minimizer whenever
one exists, or approximates the infimum otherwise. This does not apply to
non-invariant workloads unless the objective is also symmetrized. It does
not show the numerical optimizer found the infimum. Optimizing at the
boundary radius alone need not control smaller radii when cross-degree
noise correlations can cancel there or elsewhere.

## Exact sensitivity reduction

For each harmonic l and multiplicity component i, write the amplitude
as s_i*r^k_i with scale s_i from above. For radii r,t and |cosine| c,
the row-difference Gram matrix in the block has entries

    G_ij = s_i*s_j [
        (r^(k_i+k_j)+t^(k_i+k_j))*H_l(1)
        -(r^k_i*t^k_j+t^k_i*r^k_j)*H_l(c)].

The signed degree-1 block has squared difference r^2+t^2+2*r*t*c:
the sign of the cosine can be chosen to maximize this term without
changing any even degree. The precision-weighted squared sensitivity
is the maximum over [0,1]^3 of this linear term times w1 plus
sum_l tr(P_l G_l). Every triple is attainable for d>=2. Unlike the
degree-isotropic case, it is not justified to maximize on the sphere
alone: different harmonic weights and correlations do not preserve
the tensor-lifting contraction argument.

The exact constraint is a polynomial of degree at most (8,8,4) in
(r,t,c). For any dimension, sensitivity design is a convex problem
over eight parameters with three scalar nuisance variables. The
same argument generalizes to higher degrees by using one precision
matrix per harmonic multiplicity; the number of precision parameters
depends on maximum degree, not d. Representation of the released
tensor itself still grows combinatorially.

## Score variance

For polynomial coefficients a_k and parameter radius R, the workload
matrix within block l is

    W_ij = a_ki*a_kj*s_i*s_j*R^(ki+kj-2) *
        [ki*kj*H_l(1)+(d-1)*H_l'(1)].

To derive it, differentiate the radial amplitudes and take the inner
product of radial derivatives; each of d-1 orthogonal tangential
derivatives contributes H_l'(1) by differentiating the direction
kernel in both arguments. Summing gives the trace of the score
Jacobian product. The normalized precision objective is

    .25*d/w1 + sum_l tr(W_l P_l^-1).

Multiply by 1/(2*rho*n^2) for the actual mean-score noise variance.
The cross-degree entries of W can have negative sign (logistic
quadratic and quartic coefficients have opposite signs). Independent
degree weights cannot exploit the cancellations. The scalar block
workload even has rank one at fixed R. Very high precision ratios
or small eigenvalues can be acceptable for this single workload
but bad for other radii, inference, or reusable likelihood queries.

## Numerical calibration

A finite grid supplies constraints to SLSQP. This is only a design
heuristic. Afterward convert the complete sensitivity polynomial to
tensor-product Bernstein coordinates on the unit cube. The maximum
control coefficient is an upper bound in real arithmetic (nonnegative
basis functions summing to one). Subdivide using de Casteljau, bounding
each subbox, then scale the precision by the resulting global upper
bound if above one. This rescales every design, including the optimized
degree-diagonal comparator. No lower-bound optimality certificate for
the harmonic optimizer is claimed. The Bernstein method is rigorous
in real arithmetic, but the implementation evaluates coefficients in
floating point without outward rounding; it is not a certified
mechanism. The subdivision depth cap is safe in the ideal model
because even an unresolved leaf contributes its full upper bound.
This avoids treating a grid maximum as a global sensitivity bound.

## Results and reproduction

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python harmonic.py
    OPENBLAS_NUM_THREADS=1 python check_harmonic.py

Python with NumPy 2.3.5 and SciPy 1.17.0. The first command regenerates
harmonic-results.json containing 25 precision designs and bounds.
The second checks positive definiteness, objective derivatives, the
degree-isotropic kernel identity and sampled ball sensitivities, and
compares the optimized diagonal baseline to a single-constraint
Cauchy-Schwarz lower bound (see WEIGHTED.md).
All checks passed: 250,000 random radius/radius/cosine triples, largest
sampled normalized sensitivity .9993495204, maximum diagonal objective
upper/lower ratio 1.000174031. Random sampling is a sanity check, not
the calibration method. Some SLSQP termination codes need not certify
convergence; feasible candidates are recalibrated and independently
checked. Subdivision upper bounds before recalibration ranged up to
1.009532; all reported ratios include the full rescaling cost.

Pointwise score-noise variance ratio to optimized degree-isotropic
precision (lower is better), for quartic Chebyshev logistic:

| d | R=.5 | R=1 | R=2 | R=3 | R=4 |
|---:|---:|---:|---:|---:|---:|
| 2 | .97337 | .90233 | .69366 | .50719 | .39057 |
| 3 | .98635 | .94018 | .77257 | .61308 | .50195 |
| 6 | .99551 | .97275 | .87108 | .75898 | .67390 |
| 12 | .99829 | .98769 | .93053 | .86298 | .81048 |
| 30 | .99952 | .99534 | .97069 | .94028 | .91592 |

Improvements are substantial at low d and large R, but close to
negligible at high d and small R. These are deterministic workload
variance calculations, NOT downstream regression trials. The comparison
does not prove covariance dominance, uniform-over-radius improvement,
or optimality of the harmonic design. No noise was sampled or private
fit performed. The gains must survive adaptive evaluation and comparison
with strong private optimizers before considering implementation.

## Next discriminating checks

1. Change the objective to a public mixture or worst-case grid of
   parameter radii (including zero) and use covariance-aware likelihood
   and score workloads. At fixed R the scalar block is rank one and
   might overfit that workload. Check precision conditioning.
2. Construct explicit orthonormal contraction bases (degree-4 to degree-2
   trace and its adjoint, with harmonic projection) and sample correlated
   Gaussian noise for small dimensions. Compare held-out loss and
   coefficient error to optimized diagonal releases on paired datasets.
3. Extend the rotation-invariant model to Poisson, where the degree-1
   harmonic also occurs in degree 3 and labels enter the linear block
   independently. Need the endpoint response geometry and joint angular
   dependence; do not reuse the logistic sign reduction without proof.
4. Strong private optimization baselines, especially Gaussian objective
   perturbation and accelerated/averaged gradients, remain outstanding.
   No additional conclusions about relative estimator performance here.
5. Investigate compact direct workload representations and moment sketches
   only after checking whether useful harmonic improvements survive in
   regimes large enough for full-tensor storage to be a problem.

This is an internal precision-design result, not a proposal to expose
harmonic tensors or polynomial-moment abstractions in the library.
