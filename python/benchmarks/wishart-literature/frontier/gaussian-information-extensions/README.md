# Fixed-marginal Gaussian information extensions

Checkpoint 2026-11-28. Cross-branch research, based on
wishart-literature-benchmarks at f8f11a21cf879499f1197b40c73f939349f72bdb.
No production API, no new numerical mechanism, no claim of literature novelty.

## Resume here

The central result is an exact criterion for adding a workload while
preserving the marginal Gaussian experiment of an existing workload.
It separates linear compatibility on saturated changes from the rate
at which the residual vanishes near saturation. Finite polytopes admit
a complete finite certificate; continuous change sets do not in general.
A radial tensor-contraction example has an analytically optimal correlated
extension under both addition/removal and replacement. This is a theorem
about fixed covariances, not adaptive releases or downstream risk.

## Background and relation to existing research

Reviewed the parent DESIGN_FRONTIER.md (including the mixed-effects
full-triple majorization and saturation checkpoints), time-series main,
unequal-trajectory, coordinate-scores, compact-scores, and
cluster-projection notes, GLM THEORY.md, structured-sparse GEOMETRY.md
and README, and survival README. The sibling heads at this review are
b5b569df, 2ed26a6e, 0e49c192, and a1340bdd respectively. Do not repeat
their model-specific sensitivity, likelihood, and inference experiments.

The Gaussian information-ellipsoid setting is standard; see Nikolov,
Talwar, Zhang, [The Geometry of Differential Privacy: the Sparse and
Approximate Cases](https://arxiv.org/abs/1212.0297), and Nikolov and Tang,
[General Gaussian Noise Mechanisms and Their Optimality for Unbiased
Mean Estimation](https://arxiv.org/abs/2301.13850). This checkpoint uses
their general setting, not a claim of a new general Gaussian mechanism.
Only the abstracts were reviewed here; a theorem-level comparison and
novelty assessment are outstanding.

## 1. Exact extension criterion

Work on the nonpublic query span; remove exact affine identities first.
Let X(D), Y(D) be two vector statistics, with actual neighboring change
set K = {(x,y)}. No assumption of additivity is necessary. Fix rho>0
and a feasible positive-definite baseline precision A on X. Write
s(x)=2*rho-x^T A x >= 0.

Every positive-definite joint Gaussian covariance with marginal
Sigma_X=A^-1 has a unique block representation

    noisy X = X + Z
    noisy Y = Y + C Z + W
    Z ~ N(0,A^-1), W ~ N(0,B^-1), independent
    Sigma = [[A^-1, A^-1 C^T],
             [C A^-1, C A^-1 C^T+B^-1]]

with B positive definite. This is the usual Schur complement of the
marginal covariance. The invertible change of coordinates (X,Y-CX)
gives independent noise. Its Gaussian Renyi divergence is alpha/2
times the squared precision norm of the change. Consequently the
joint release is rho-zCDP if and only if

    (y-Cx)^T B (y-Cx) <= s(x)     for all (x,y) in K.          (1)

This exactly preserves the standalone X noise, not merely its trace
or a selected contrast. It allows raw Y noise correlated with X.
It also allows simultaneous recovery of arbitrary linear combinations
with their actual covariance. It does not imply that an unchanged
nonlinear estimator improves.

For any proposed C, some positive-definite B exists if and only if
y=Cx at all s=0 and

    sup_{s(x)>0} ||y-Cx||^2/s(x) < infinity.                 (2)

Necessity follows from lambda_min(B)>0; sufficiency uses B=I/M for
any finite positive upper bound M on the supremum. If the residual
is identically zero, it is a redundant statistic on the change span
and can be removed. This criterion is invariant to a change of basis
in the supplemental workload.

Saturated changes impose linear equations on C. They are inconsistent
if some linear dependence among their x values is not also a dependence
among their y values. If their x values span the baseline coordinates,
they determine at most one C. This is distinct from the parent's
PSD-Pareto maximality test, which concerns improvements within one
existing workload.

## 2. Finite geometry and continuous obstruction

Suppose the closed convex hull of K is a polytope P with finitely many
vertices, and consider all vertices (not just samples of K). The
full quadratic information constraint is convex in (x,y), so feasibility
at vertices is necessary and sufficient. For fixed C the finite slack
ratio at nonsaturated vertices suffices by the same argument. Thus
there is some finite-noise positive-definite extension exactly when
the saturated vertices admit a consistent linear C. A polytope outer
bound yields only a sufficient result for K.

The corresponding continuous claim is false. An additive record
parametrized by t in [-1,1] can contribute x=1-t^4, y=t. Normalize
2*rho=1 and A=1. At the only saturated record t=0, C must be zero.
But y^2/s=t^2/(2t^4-t^8), diverging as t approaches zero. No positive
residual precision is feasible, despite polynomial contributions and
perfect compatibility at saturation. Even a smooth compact domain
does not suffice.

A useful sufficient continuous certificate is a quantitative error
bound. If for S={v in K:s(v)=0}, s(v)>=a*dist(v,S)^2, a>0,
and residual r(v)=y-Cx vanishes on S, then r is linear and
||r(v)||<=||[-C,I]||*dist(v,S), proving (2). For higher-order slack
vanishing, the residual must vanish at a matching rate. The distance
bound is sufficient, not necessary; one must also handle absence of
saturated changes (compact K with strict slack is trivial). The
polynomial counterexample explains why sampled saturation certificates
can be misleading.

## 3. Sharp correlated radial contraction

Public domain ||z||<=1, fixed preprocessing, X=sum z and
Y_k=sum ||z||^(2k) z for positive integer k. This is an exact trace
contraction of the degree-(2k+1) moment, not the full tensor. The
target is the sum of bounded records, not the mean of the unclipped
population. Count normalization is outside this result.

Let D=1 for add/remove, D=4 for replacement. Baseline precision
A=(2*rho/D) I is exactly calibrated in either case. Unit additions
or antipodal replacements saturate every direction and force C=I.
Thus independent raw Y_k noise cannot work at unchanged X precision.
Release X and Y_k-X with independent noises instead, then reconstruct
Y_k by adding the two releases.

Write f_k(r)=r(1-r^(2k)) and

    M_k=max_{0<=r<=1} r^2 (1-r^(2k))^2/(1-r^2)
       =max_{0<=u<=1} u (1-u) (1+u+...+u^(k-1))^2,

with endpoint limits zero. For addition, the slack ratio in normalized
coordinates is exactly M_k. All directions are possible at a maximizing
radius, so any feasible B satisfies B <= (2*rho/D) I/M_k in PSD order.
The upper bound is attainable.

For replacement, let r,s be old and new norms, c their cosine.
The normalized ratio is

    [f_k(r)^2+f_k(s)^2-2*f_k(r)*f_k(s)*c] /
    [4-r^2-s^2+2*r*s*c].

For fixed r,s, the maximum is at c=-1: the numerator is nonincreasing
and the denominator nondecreasing in c, and both are nonnegative.
Handle zero radii by continuity and saturated antipodes separately.
f_k is concave on [0,1] since it is r-r^(2k+1). Holding r+s=2h fixed,
f_k(r)+f_k(s)<=2*f_k(h), so the ratio is at most

    f_k(h)^2/(1-h^2) <= M_k.

Equal-radius opposite vectors attain the bound in every direction.
The proof also holds in dimension one. Hence the same relative
residual precision is exactly optimal for both adjacency definitions.
No replacement guarantee was inferred from the addition bound.

In particular M_1=1/4, achieved at r=1/sqrt(2). Put
sigma^2=D/(2*rho). The exact covariance-maximal fixed-marginal Gaussian
extension for k=1 is

    Cov(X_noise,Y_noise) = sigma^2 [[I,I],[I,1.25 I]].

Here Cov denotes the entire joint covariance (not just the cross block).
Its residual variance is sigma^2/4. More generally the bottom-right
block is (1+M_k)I. Since C is forced and B has an attainable PSD upper
bound, the resulting *joint covariance* is PSD-minimal among all
positive-definite Gaussian extensions with this fixed X marginal.
This is conditional covariance optimality, not optimality among designs
that sacrifice some X accuracy, biased estimators, or non-Gaussian
mechanisms.

This example identifies a useful distinction for the GLM sibling:
the full cubic tensor cannot be correlated away by a linear map of z
on the unit sphere when d>=2 (e.g. compare the basis directions and
their normalized sum), while its radial contraction can. No claim that
the radial contraction is sufficient for the cubic likelihood.

## 4. Transfer and limitations

* Structured sparse: categorical replacement can exploit a finite
  polytope of response endpoints. This criterion formalizes when a
  fixed-score design can add count or other moment directions; it
  does not replace the sibling's explicit contrast optimality proof.
* Survival: if the protected subject has exactly one marked exit atom
  and the histogram precision saturates all atoms, a new individual
  contribution with variation within an atom cannot satisfy y=Cx.
  Linear functions of the atom are redundant; extra within-atom
  covariate or exposure information needs a changed baseline or budget.
  This conclusion applies to that saturated histogram calibration,
  not automatically to an optimized tree, different strata, or a
  longitudinal subject.
* Time series: apply (1) to actual overlapping changes, not the
  separate affected window changes. Existing score corrections are
  examples with C=0 after constructing deficit coordinates. A new
  extension needs a bound on its own slack ratio. The trajectory
  length contrast generally trades off Gram accuracy, as its
  sibling note already emphasizes.
* Mixed effects: for user-level changes that aggregate multiple groups,
  the per-row saturation criterion does not automatically transfer.
  Derive the attainable joint change set using the L0/L1/Linf triple;
  convexity/majorization must be justified for the actual geometry.
* Inference: if a reconstructed exponent uses coefficients (a,b)
  on X,Y, its privacy variance is
  (a+C^T b)^T A^-1(a+C^T b)+b^T B^-1 b. Use the full covariance
  in Gaussian e-value corrections or other valid sampling arguments.
  This algebra does not establish a statistical coverage theorem.

## 5. Independent numerical diagnostic

The exact proof is primary. A deterministic NumPy check used an
independent 200,000 random triples (r,s,c) for each k, with seed
64719, compared to a 100001-point scalar radius grid. Results:

| k | scalar grid 1/M_k | random maximum ratio | scalar grid M_k |
|---|---:|---:|---:|
| 1 | 4.0000000 | .2488841 | .2500000 |
| 2 | 1.6137248 | .6143580 | .6196843 |
| 4 | .7103227 | 1.3973655 | 1.4078108 |

Random configurations underestimate the attained maximum, illustrating
why sampling alone is not a certificate. No DP noise was generated,
no statistical utility benchmark or coverage validation performed.
Reproduce (Python + NumPy):

```python
import numpy as np

rng = np.random.default_rng(64719)
for k in (1, 2, 4):
    grid = np.linspace(0, 1, 100001)[1:-1]
    m = np.max(grid**2 * (1-grid**(2*k))**2 / (1-grid**2))
    r = rng.uniform(0, 1, 200000)
    s = rng.uniform(0, 1, 200000)
    c = rng.uniform(-1, 1, 200000)
    a, b = r*(1-r**(2*k)), s*(1-s**(2*k))
    q = (a*a+b*b-2*a*b*c)/(4-r*r-s*s+2*r*s*c)
    print(k, 1/m, q.max(), m)
```

The grid and random checks are not outward-rounded numerical proofs.
For k>1 the exact scalar polynomial optimization, not the grid value,
defines the calibration.

## Next work, ordered

1. Derive the exact marginal-precision tradeoff when saturated linear
   constraints are inconsistent or near-saturation residuals obstruct
   extension; avoid arbitrary budget splitting. Seek simple formulas
   for finite atoms and radial/multiblock polynomial models.
2. Test an actual model workload where correlated residualization
   supplies new useful moments while preserving a strong baseline.
   Separate estimand, approximation bias, and privacy covariance.
   Compare paired independent validation configurations against
   reallocation, independent composition and adaptive mechanisms;
   include public data where feasible and report negative regimes.
3. Explore quantitative slack certificates for sums with structured
   contribution bounds and overlap. Do not reuse per-row bounds
   without proving their transfer. Seek analytic encodings, not
   runtime covariance optimization.
4. Compare theorem-level results with general Gaussian mechanism and
   matrix-mechanism literature; no novelty assertion at this checkpoint.

## Handoff and repository rules

Research ahead of implementation; prioritize Gaussian addition/removal,
analyze replacement separately; use actual geometry, dominance, full
contribution triple where available and justified majorization. Separate
exact bounds, certified upper bounds, conjectures, Pareto maximality,
workload optimality, privacy, estimands, bias, inference and numerics.
Compare strong one-shot, approximate, adaptive and iterative competitors
on matched privacy and targets. Use paired Monte Carlo, independent
validation, absolute errors, computational measurements and public
datasets where feasible. Ideal NumPy noise is not production DP.
Keep substantive nonduplicative tests; never subprocess.run in tests.
One amended development commit before human review, one new amended
commit after each human review. Keep stacked PRs independently reviewable;
do not open issues, open/undraft or edit PRs, or reply to comments in
opendp/opendp. Branch names without slashes, issue prefix where relevant.
If native integration uses opendp-audit, work on main, report only
substantive previously unreported/unfixed bugs; no canonical label
without permission. Prefer nondeprecated minimal implementation.
Retain negative results, limitations and resumable checkpoints; no
public API until the research supports a principled simple design.
