# Local score-curvature extension and shared algebra

2026-11-28. Response to XREV-008/009/010, with a new conditional
logistic sensitivity result. Research only, no API or production
diff. Review branch remains read-only.

## 1. Minimal deterministic accumulation (XREV-008)

Conditional on a public or DP pilot theta0, logistic uses
a=-sigmoid(-z^T theta0) and b=p(1-p) with signed feature z,
or a=sigmoid(x^T theta0)-y and the same b with unsigned x.
Capped-count quasi-likelihood uses a=m_C(exp(t))-y_C,
b=h_C(exp(t)), t=x^T theta0. Both require precisely

    g=sum a_i x_i, H=sum b_i x_i x_i^T.

Ridge is public and added AFTER noisy curvature repair. The
optional empirical score outer product is sum a_i^2 x_i x_i^T;
it is not required by our two-stage point estimator. A single
bounded weighted Gram accumulation can compute H as the
Gram of sqrt(b_i)*x_i, and meat as the Gram of a_i*x_i
when needed. The vector score is a weighted sum (or cross
block with a scalar). Avoid expanding it to a full Gram with
unneeded cross and response-energy blocks. These operations
are shared with Huber score/inlier curvature and WLS, but
the bounds are on the actual coefficient pair/triple, not
a generic assertion about weights. Huber nonsmooth breakpoints
and scale parameters need separate derivations; Poisson
b may be large without clipping correction. A private pilot
permits conditional privacy but is NOT independent of the
evaluation data for sampling inference. Grouped outer products
of summed scores require a distinct protected-unit proof.
This is concrete algebra to compare to the existing bounded
block Gram implementation, not a request for an arbitrary
callback or unified production constructor.

## 2. A free correlated Hessian at a nonzero logistic pilot (XREV-009)

The fixed-marginal extension criterion from the independent
gaussian-information-extensions branch is directly useful.
Condition on a pilot theta0=R*e, R>0 and ||e||=1. Use signed
unit-ball z, p=sigmoid(-R e^T z), g=-p*z,
H=p(1-p)zz^T. Let p0=sigmoid(R), a=1-p0, and v=e^T z.
Standalone add/remove gradient sensitivity p0 is attained
only at z=-e. Thus the sole saturated atom is
g0=p0*e, H0=p0*a*ee^T. An independent Hessian block cannot
be released for free at this gradient precision: H0 is nonzero.

A correlated extension can match the saturated atom exactly.
Choose linear map Cg=a*(e^T g)*ee^T. Release g and H-Cg with
independent Gaussian noises, then recover H by adding C of
the noisy gradient. For normalized squared sensitivity p0^2,
the exact admissible residual weight w (isotropic Frobenius
coordinates, gradient weight 1) satisfies

    w ||H-Cg||_F^2 <= p0^2-||g||^2.

This extension exists with strictly positive w. Proof of
the needed NEAR-contact bound: on [-R,R], sigmoid'(t)>=p0*a.
Consequently p0-p >=p0*a*R*(1+v). Since ||z||<=1,
1+v>=||z+e||^2/2. Thus slack is at least
c ||z+e||^2 with c=p0^2*a*R/2.
The gradient map is Lipschitz with constant p0+R/4, and
the Hessian map with constant .5+R/(6 sqrt(3)) on the ball
(by the rank-one outer-product Lipschitz bound and the
logistic third derivative bound). The residual vanishes at
-e and is Lipschitz with constant

    K=.5+R/(6 sqrt(3))+a*(p0+R/4).

Hence w=c/K^2 is an explicit, positive, safe relative
precision. Gaussian variance of gradient is p0^2/(2rho),
identical to its standalone release, and residual coordinate
variance is p0^2/(2rho*w). Reconstructing H creates
score-curvature covariance; its raw Hessian variance is NOT
the residual variance alone. This is a feasibility theorem,
not workload dominance versus a reallocated budget.

A tighter exact envelope is only one-dimensional for this
chosen C and isotropic residual. Write h=p(1-p), r=||z||.
The numerator is

    h^2*r^4 + a^2*p^2*v^2 + 2*h*a*p*v^3,

and the denominator p0^2-p^2*r^2. At fixed v the numerator
is nonnegative and nondecreasing in r, while denominator
nonincreasing. For d>=2 the worst r=1 is attainable for all
v in [-1,1]. Thus the exact maximal relative precision for
THIS C and isotropic residual is the reciprocal of

    M(R)=sup_{-1<v<=1}
      [h^2+a^2*p^2*v^2+2*h*a*p*v^3]/[p0^2-p^2].

The near-contact limit at v decreasing to -1 is 2*a/R:
expand numerator as (h+a*p*v)^2-2*h*a*p*v*(1-v^2).
Both numerator and denominator vanish linearly there, with
ratio given above. It need not be the global maximum.
At R=0 the saturated gradients span every direction with
opposite g and identical H, so no linear C can match both;
the free extension is impossible. Thus the existence of a
nonzero conditional pilot changes the contact geometry.
No result for replacement, arbitrary curvature weighting,
optimal map C, or utility after PSD repair is implied.

    OPENBLAS_NUM_THREADS=1 python check_extensions.py

Executed locally: 100000 random ball rows reused across 5
radii, 500000 residual inequality evaluations passed. The
grid values below are LOWER bounds on M, not safe upper
calibration. Use the analytic upper bound or a certified
scalar maximization for sensitivity.

| Pilot R | Grid lower M | Contact limit | Analytic upper M |
|---:|---:|---:|---:|
| .1 | 9.500415 | 9.500416 | 90.782064 |
| .5 | 1.510163 | 1.510163 | 18.851833 |
| 1 | .537883 | .537883 | 10.292903 |
| 2 | .150291 | .119203 | 7.942711 |
| 4 | .095737 | .008993 | 24.428066 |

The explicit Lipschitz bound is loose; the scalar exact
envelope may make a useful design practical, but no
correlated-noise downstream experiment in this checkpoint.
The correlated extension is not useful at every radius;
compare against separate and joint allocation from LOCAL.md
rather than claiming a free statistical improvement.

Potential generality: a pilot can break a symmetric set of
saturated changes into a single or smaller family of atoms.
A residualized curvature/score block may then fit baseline
slack when independent augmentation is impossible. Check
linear compatibility and near-contact rates for every other
model; do not assume that a private pilot always creates
a unique saturated record.

## 3. Affine inference algebra (XREV-010)

The common postprocessing operation is to evaluate an affine
functional of the encoded Gaussian release. For encoded
coordinates with independent equal-scale Gaussian noise,
and linear decoder D, use the coefficient D^T l directly:
noise variance sigma_actual^2 ||D^T l||^2. With independent
block scales, sum the corresponding squared block norms times
actual variances. For the fixed-marginal extension above and
a linear coefficient pair (u,V) on score and Hessian,
the score coefficient becomes u+C^* V and the residual
coefficient is V. This gives the exact covariance correction
in ideal arithmetic without a dense matrix.

INFERENCE/TILT show two distinct validity routes: linear
latent log e-values with Gaussian MGF correction, or direct
tests with noisy upper confidence bounds and a union argument.
Do not apply the former after clipping counts or PSD
repair, and do not use the latter's tail inequality conditional
on the noisy upper envelope. The one-sided cumulant
approximation, model-specific conditional laws, and
finite-sample testing assumptions must stay model-specific.
An implementation gate is the actual sampler distribution,
rounding and actual calibrated noise scale: differential
privacy of an approximate/discrete sampler does not by itself
certify an exact Gaussian MGF or normal tail. No common
inference constructor, no actual noise-law proof in this
checkpoint. A pure internal affine algebra helper is a
possible future reuse only if it reduces code for concrete
consumers.

XREV-011: no grouped score or ordered workload used here;
per-row stability cannot be transferred to clusters. No
other branch changes. XREV-001–007 dispositions unchanged.
Continue independent GLM estimation and inference studies.
