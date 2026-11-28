# Gaussian geometry of partially profiled panel moments

Checkpoint 2026-11-28. Follow-up to [PERSON_ADDITION](PERSON_ADDITION.md).
Entire-person addition/removal; each person has at most one row per period,
public time universe t, rows ||z||<=R. Ideal arithmetic. No production API.

## Review coordination

Re-read SUGGESTIONS.md and REVIEW_FRONTIER.md on statistical-mechanism-review.
XREV-001: prior exact pure-cross-moment gap retained; no general workload
optimality asserted here. XREV-002: deferred to dynamic panels.
XREV-003: applied below via explicit uniform slack inequalities (not just
vanishing at contacts). XREV-004: relevant; benchmark reports raw Gram,
PSD-repaired Gram, profiled Gram and slope risk separately, with identical
repair across strategies. This is not an optimization of repaired risk or
a controlled boundary experiment. XREV-005: deferred; private-count
correction for e-values requires a sampling/bias model and affine score
reconstruction, not the nonlinear repaired Schur complement used here.
No edits to review or other branches.

## 1. Exact block identities and improved joint calibration

Let C=I-11^T/r, E select r distinct time periods, and
G=[Z,E]^T C [Z,E]=[[A,B],[B^T,L]]. Work in the public orthonormal time
contrast space of dimension t-1. Since EE^T=I_r, C is idempotent,

    L^2=L, tr L=r-1, ||L||_F^2=r-1,
    B B^T=A, ||B||_F^2=tr A.

Thus for nonnegative weights wA,wB,wL,

    q(G)=wA||A||_F^2+2wB||B||_F^2+wL||L||_F^2
        <= wA r^2 R^4+2wB r R^2+wL(r-1).

The factor two is the full symmetric cross-block Frobenius convention.
The r=1 contribution is identically zero. For r>=2 the bound is
monotone in r, so use the public visit cap rmax, not observed size.
For even rmax the bound is exact simultaneously for all nonnegative
weights: half the rows are +R e and half -R e for a common unit vector.
Odd rmax remains an upper envelope, not a proved exact sensitivity.
In particular isotropic squared sensitivity S_r^2=r^2 R^4+2r R^2+r-1,
instead of (rR^2+r-1)^2 from the earlier trace bound. At R=1,
the old/new variance ratio approaches four as r increases.

The identities hold per contribution, NOT for their pooled sum
(e.g. summed L is a Laplacian, no longer a projection). More generally
the same result holds for any public partial-isometry nuisance rows E
with EE^T=I on each group and a fixed orthogonal local residual projection
C, with rank(C) replacing r-1 and tr(Z^T C Z)<=rR^2. This may apply
to hierarchical local regression, orthogonal local basis elimination
and other structured moment designs. If E is not a partial isometry,
the identities must be replaced by certified operator bounds. Flagged
for cross-cutting review.

## 2. Free precision for time-occupancy contrasts

Assume rmax=t>=3 and positive R. Let k=t-1, and split L in the time
contrast coordinates into trace and traceless parts,

    L0=L-(tr L)/k I_k.
    ||L0||_F^2=(r-1)(t-r)/(t-1).

Define S_t^2 as above. The baseline slack is at least

    S_t^2-S_r^2=(t-r)[(t+r)R^4+2R^2+1]

for r>=2, with r=1 zero contribution. For 2<=r<t the ratio of
this slack to ||L0||^2 is
(t-1)[(t+r)R^4+2R^2+1]/(r-1), decreasing with r. Consequently

    eta=(t-1)/(t-2) * [(2t-1)R^4+2R^2+1]

is sufficient in q(G)=||G||_F^2+eta||L0||_F^2 at threshold S_t^2.
For r=t, L0=0; this is a uniform slack proof, not inference from
zero at contacts. For t=2 there is no traceless space. When t is
even the baseline is sharp. Eta is tight for this particular
envelope when t-1 is even, by the collinear witness of section 1,
but for odd t the baseline threshold itself need not be sharp.
No general Pareto maximality claim for this time amplification.
For rmax<t, maximal contributions need not have L0=0; do not
transfer this amplification.

Gaussian precision is (2rho/S_t^2)(I+eta Pi_traceless_time);
equivalently keep isotropic svec noise elsewhere and contract the
traceless time noise by 1/sqrt(1+eta). It retains the entire original
Gaussian experiment in PSD covariance order. It need not uniformly
improve repaired or downstream risk. In particular, time-contrast
noise may not be the dominant source of slope perturbation.

## 3. Complete balanced panel: count-only and a saturated deficit

For public complete occupancy, every person contributes L=I_k
and the pooled L=m I_k. Retain only the scalar c=sqrt(k)*m,
an isometric coordinate; all traceless time directions are public
zero and must not receive noise. (This is not valid with arbitrary
missingness.) Put M=t R^2, and for a single contribution a=tr A/M
in [0,1]. The baseline q<=M^2 a^2+2M a+k with threshold
S_t^2=M^2+2M+k. The deficit d0=m-tr(A)/M is linear and for
one contribution d0=1-a. Its available slack is at least

    (1-a)[M^2(1+a)+2M] >= (M^2+2M)(1-a)^2.

Thus add gamma*d0^2 to the precision quadratic with gamma=M^2+2M.
At a=0 (all rows equal) and a=1 (balanced antipodal rows for even t),
the improved bound saturates. Those contacts span the count,
symmetric A and full B coordinate spaces: a=0 isolates count;
opposite antipodal target sign flips isolate B, and balanced
sign vectors span the time contrast space since swapping a
positive and negative sign produces a multiple of e_i-e_j.
Their outer products in the target unit direction span Sym(d)
after subtracting count and B. Therefore the improved information
matrix is covariance-Pareto maximal for even t. Not necessarily
optimal for any particular workload. Gamma is also maximal for
this independent deficit augmentation, by a=0.

In coordinates with Frobenius inner product on the full matrix
but restricting time block to scalar identity, let v have blocks
-I_d/M, 0, I_k/k. Then d0=<v,G>. Sample baseline standard svec
Gaussian in the restricted subspace, then contract its component
along v by 1/sqrt(1+gamma||v||^2); multiply by S_t/sqrt(2rho).
No redundant extra random sample is needed. Count and target
trace noise become correlated. For odd t the calibration remains
valid but the even-t saturation proof does not apply.

## 4. Numerical verification and comparative utility

Executed geometry_check.py with NumPy, one BLAS thread: 2340
random or aligned contribution checks over t=2,3,4,8,16,32,
d=1,2,5 and all r, including even-size equality, projection and
cross-block identities, time amplification and count deficit
inequalities. Four additional envelope equality checks. This is
not a floating-point privacy certification.

Executed geometry_benchmark.py, seed 89307, 20 paired replicates,
t=4,8,16,32, m=100,500, rho=.5,2, complete or arbitrary missingness.
640 synthetic data sets, 2240 ideal Gaussian fits, three target
coordinates with unit row clipping. All strategies share data and
base standard Gaussian draws; the only variation is calibration
or projection onto known coordinate space. All use the same PSD
repair, time ridge 1, target slope ridge 1, slope norm cap 3.
Reference fit on exact unregularized-nuisance reduced Gram, with
the same target fit. No private occupancy tuning. Metrics are
empirical perturbation, not population or held-out risk.
The random generator uses r>=2 and uniformly sampled distinct
periods; the privacy bound also covers singletons.

Median per-configuration MSE ratio relative to improved isotropic
(tight) strategy, separately for each mode:

| Mode / strategy | Raw Gram | Raw time | Repaired Gram | Profiled Gram | Coefficients | Coefficient wins /16 |
|---|---:|---:|---:|---:|---:|---:|
| Complete / previous trace bound | 2.8789 | 2.8789 | 2.6268 | 2.5226 | 2.4381 | 0 |
| Complete / count only | .4058 | .0269 | .4058 | .9546 | .9725 | 10 |
| Complete / count deficit | .3953 | .0060 | .3950 | .9135 | .9409 | 13 |
| Missing / previous trace bound | 2.8789 | 2.8789 | 2.5724 | 2.1286 | 1.9187 | 0 |
| Missing / time amplification | .4296 | .0554 | .4323 | .9818 | .9864 | 11 |

The sharp calibration is the most important improvement for slopes;
count/contrast geometry dramatically improves nuisance-block accuracy
but only modestly improves slopes in these references. This is
consistent with a workload bottleneck, not proof of its cause. The
raw-to-repaired ranking did not reverse in these median summaries.
No uniform downstream dominance or optimality. More difficult weak
identification and time-effect workloads may behave differently.
The scripts generate full per-configuration JSON locally; summary
above is the recorded run, not the full JSON archive.

Next: event-study workloads using the additive encoding, sparse
two-visit edge coordinates, real panel data, and cluster inference.
Do not prematurely generalize covariance abstractions.
