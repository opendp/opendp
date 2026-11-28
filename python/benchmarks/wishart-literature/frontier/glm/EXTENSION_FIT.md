# Fixed-marginal curvature: interval calibration and fitted risk

2026-11-28. Follow-up to LOCAL_EXTENSION.md. Ideal Gaussian arithmetic,
add/remove unit-ball rows, binary logistic regression, public normalizer
N, public ridge and parameter ball. No production API or certified
numeric path. This study isolates the second-stage release rather than
benchmarking every competing GLM method again.

## 1. A transverse residualization

Condition on a nonzero pilot R0*e, with unit e and R0>0. Write
z=v*e+w with w orthogonal to e, p=sigmoid(-R0*v), b=1-p,
p0=sigmoid(R0), a=1-p0. The raw score and curvature are
g=-p*z, H=p*b*z*z^T. At the sole saturated record z=-e,
the score is p0*e and H=p0*a*e*e^T.

For any public scalar gamma define the linear map

    C_gamma(g)=a*(e^T g)*ee^T
               +gamma*(e*g_perp^T+g_perp*e^T).

Both gamma=0 (axial, from LOCAL_EXTENSION.md) and gamma=a
(transverse-corrected) match the saturated record. In the decomposition
R e + e-perpendicular, the squared residual norm is exactly

    ||H-C_gamma(g)||_F^2 =
      p^2 [v^2*(b*v+a)^2
           +2*(b*v+gamma)^2*||w||^2+b^2*||w||^4].

For fixed v this is nondecreasing in ||w||, while the slack
p0^2-p^2*(v^2+||w||^2) is nonincreasing. Thus the worst
ratio is on the unit sphere, attainable in d>=2 for every
v in [-1,1]. The resulting M_gamma is the supremum of the
ratio of these two expressions. For d=1 the bound remains safe.
The row z=-e has zero residual, handled separately.

When gamma=a, the transverse coefficient b*v+gamma is zero at
v=-1. This cancels the first-order variation along tangent
directions at the saturated unit record, because the tangential
variation of g is -p0*w and that of H is -p0*a*(e*w^T+w*e^T).
The residual has a higher-order zero there; this is a concrete
example of the near-contact issue in XREV-003 and XREV-009.
The choice gamma=a is not a theorem of global optimality for C,
let alone of optimality over anisotropic residual precision.

## 2. Explicit interval envelope, including the contact

Let u=1+v in [0,2]. Define

    E(u)=expm1(R0*u)/u, E(0)=R0,
    D(u)=a*p*E(u)=(p0-p)/u.

The identity p0/p=1+a*expm1(R0*u) allows the ratio on the sphere
to be written continuously through u=0 as

    [v^2*u*(b-D)^2 + 2*(b*v+gamma)^2*(2-u)
        +b^2*u*(2-u)^2]
        / [a*E(u)*(2+a*expm1(R0*u))].

Indeed the original numerator after dividing out p^2 and u
uses b*v+a=u*(b-D) and 1-v^2=u*(2-u). The denominator after
dividing out p^2 and u is as above. At u=0 the limit is
2*(gamma-a)^2/(a*R0); for gamma=0 this recovers 2a/R0,
and for gamma=a it is zero. The expression avoids dividing by
a near-zero slack in the numerical calibration.

Use 2048 equal intervals [l,h] on [0,2]. Since p decreases,
b increases and E increases, on each interval

    p in [p(h),p(l)], b in [b(l),b(h)],
    D in [a*p(h)*E(l),a*p(l)*E(h)].

Bound |b-D| by the larger endpoint difference, |b*v+gamma|
by the maximum absolute value at the four rectangle corners,
v^2 by its endpoint maximum, u by h, 2-u by 2-l and b
by b(h). All terms are nonnegative. Divide the resulting
numerator upper bound by a*E(l)*(2+a*expm1(R0*l)), a positive
denominator lower bound. Take the maximum over intervals.
This is a global upper bound on M_gamma in real arithmetic,
not the grid maximum. The code uses ordinary double precision
rather than outward rounding; it is NOT a certified DP calibration.

Conditional second-stage release with budget rho_s:

    g_noisy = g + Z, Var(Z coordinate)=p0^2/(2*rho_s)
    (H-C_gamma(g))_noisy = H-C_gamma(g)+W,
    Var(W isometric coordinate)=p0^2*M_upper/(2*rho_s).

Decode H_noisy=H+C_gamma(Z)+W. All noises independent in the
encoded coordinates. The marginal gradient variance is exactly
the standalone Gaussian variance. This does not mean the raw
Hessian variance is only Var(W), nor does it imply covariance
dominance relative to a joint release that reallocates precision.
The benchmark uses the algebraically equivalent decoded sampling
formula, not explicit encoded accumulation. At pilot norms below
1e-6, fall back to the ordinary joint release as a public function
of the already private pilot.

For a fixed update vector v_update, the noise of the local
linearized score is

    (I + C_gamma(.) v_update) Z + W v_update.

Its exact covariance includes the first term's cross terms.
Reducing M_gamma need not minimize this workload or a subsequent
PSD-repaired trust-region solve. This is why the two maps are
tested rather than chosen by residual variance alone.

## 3. Reproduction and numerical sensitivity checks

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python extension_fit.py 12

Uses existing local.py (joint calibration, symmetric Gaussian
sampling, constrained numerical optimizer). Independent dense
grid of 100001 points and 100000 random ball points per map
and pilot radius, one million inequality evaluations in total.
Random directions use clipped Gaussian vectors multiplied by
random radii; not uniform ball samples and not a substitute
for the proof. All checks passed.

| R0 | Axial grid lower | Axial interval upper | Cross grid lower | Cross interval upper |
|---:|---:|---:|---:|---:|
| .1 | 9.500416 | 9.512752 | 7.100248 | 7.111932 |
| .5 | 1.510163 | 1.512732 | .991579 | .993574 |
| 1 | .537883 | .539187 | .348107 | .348990 |
| 2 | .150291 | .150902 | .133936 | .134424 |
| 4 | .095737 | .096313 | .094007 | .094561 |

The upper/lower ratios are within .7% of one in these five settings.
This certifies a narrow envelope for these choices of C and isotropic
residual in ideal arithmetic, not the optimum over all C or precision
matrices. Interval calibration is evaluated at each private pilot.
For very large R0 the expm1 terms can overflow in ordinary floating
point; the experiment only uses R0<=4. No production arithmetic claim.

## 4. Paired downstream experiment

32 cells x 12 paired independent datasets = 384 trials. Seed 3191.
N=256,2048; d=3,8; R=1,4; rho=.1,1; mean ridge=.005,.02.
Unit radial Gaussian features, true coefficient norm .8R, Bernoulli
logistic responses, holdout 512. Actual n=N in simulation, but all
queries normalize by public N. Exact target is the numerical constrained
nonprivate ridge fit. No real datasets or intercept this round.

All alternatives share one private pilot from an exact score and
curvature release at zero, with .25 rho, optimized independent
joint precision at public trust radius R, PSD clipping, then adding
public ridge. The remaining .75 rho is used for one refinement,
conditional on the pilot, with trust radius R/2 for all three
Newton variants. Baseline joint uses local_weights from LOCAL.md,
optimizing pointwise isotropic independent score and curvature
precision at that radius; axial and cross use fixed-marginal
correlated releases with the interval upper bound. All use identical
standard Gaussian draws for the second stage (independent of pilot
noise), identical Euclidean PSD repair and numerical quadratic solve.
The gradient-only baseline uses the full second-stage budget for
the standalone gradient and a public smoothness step of 1/(.25+ridge)
projected to the parameter ball, not a trust-ball constrained Newton
step. Pilot-only spends only a quarter budget and is a diagnostic,
not a matched-budget alternative. Private candidates are alternatives,
not a jointly released rho-private menu.

Median over eight configuration means per (R,ridge) of squared
coefficient distance to the constrained nonprivate target:

| Method | R=1, ridge=.005 | R=1, ridge=.02 | R=4, ridge=.005 | R=4, ridge=.02 |
|---|---:|---:|---:|---:|
| Pilot only | .014647 | .007362 | .287154 | .034904 |
| Independent joint | .005390 | .002838 | .016678 | .006967 |
| Gradient only | .010931 | .004513 | .210613 | .021246 |
| Axial extension | .004806 | .002481 | .015869 | .005786 |
| Transverse extension | .004745 | .002399 | .016288 | .005886 |

Axial beats independent joint on coefficient fidelity in 32/32
cell means, median paired cell-mean risk ratio .892567. Cross beats
joint in 30/32, median ratio .886195. Cross beats axial in 16/32;
the sharper residual envelope does not systematically improve
downstream fits. Gradient only beats joint in 2/32. On distance to
the true generating coefficient, axial and cross each beat joint
in 24/32 cell means. On holdout logistic loss axial wins 26/32
and cross 24/32. Cell-mean pilot norms range .500 to 3.437;
the near-zero degeneracy is not extensively tested in downstream fits.
The effects are modest and exploratory; twelve repeats per cell,
no uncertainty intervals and no independent out-of-grid validation.
The comparisons do not show dominance across all privacy regimes,
models, objective functions or reconstruction methods. Full per-cell
output regenerates in extension-fit-results.json. The solvers are
numerical and check feasibility rather than certifying optimality.

## 5. Coordination and next investigations

Rechecked SUGGESTIONS.md (21b7b840...) and REVIEW_FRONTIER.md
(388161b1...) on statistical-mechanism-review; unchanged.
XREV-009 now has a paired downstream example with a simple explicit
C and no general dense covariance design. XREV-003 explains why
matching the saturated record alone was not sufficient; the higher
order transverse cancellation is useful but its lower residual risk
does not imply fitted-risk dominance. XREV-008 remains the same
minimal weighted score and Gram accumulation; the new map is just
a deterministic encoding/decoding of those statistics. XREV-004
and XREV-006 are relevant but this comparison deliberately holds
PSD reconstruction fixed. XREV-010 prior affine algebra stands.
XREV-001/002/005/007/011 retain prior scoped dispositions.

Potential generality: if a saturated atom is isolated by a pilot,
one can attempt to match both its value and its tangential derivative
by a linear residualization. This can improve the near-contact
rate or reduce the maximum residual sensitivity; first check actual
geometry and linear compatibility. Matching derivatives is not
necessary for a finite extension if slack decays only quadratically,
and does not guarantee a better global envelope or fitted risk.
The same elementary encoding can use existing vector Gaussian
measurements once the model-specific stability and numeric paths
are established. Do not turn this example into a general callback
constructor or covariance optimizer.

Further work on this particular geometry should be limited unless
a new downstream workload or simpler exact bound changes the
tradeoff. The more consequential outstanding questions are realistic
count data with public cap and ridge variation, censored-likelihood
efficiency, and identification-aware inference. Preserve independent
GLM exploration. No PRs, other branches, or production API changed.
