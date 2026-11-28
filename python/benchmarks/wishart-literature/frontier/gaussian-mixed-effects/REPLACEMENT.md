# Balanced random-intercept models with public group count

Checkpoint 2026-11-28. This is an ideal-arithmetic research study, not a
production measurement. Same group contribution bounds and balanced model
as [README.md](README.md), but one entire group is replaced and the group
count N is public. Group sizes are public and equal, m>=2. Row replacement
within a group is a distinct problem; do not use these bounds as tight
row-level calibration.

## Replacement sensitivity and complementary energies

Write e=(u_W,v_W,u_B,v_B), with nonnegative feature and response energy
pairs each summing to at most one. For a single group, ||W||_F²+||B||_F²
is bounded by f(e)=(u_W+v_W)²+(1+u_B+v_B)². Both matrices are PSD, so for
any two groups the squared change of the joint Gram is at most f(e)+f(e').
The intercept count cancels exactly. Adding scalar information K>=0 in
raw energy coordinates bounds the squared change by

    f(e)+f(e')+(e-e')^T K (e-e').

This is convex on the product of four 2-simplexes, hence its maximum is
attained at a pair of the nine energy vertices (81 pairs). Let

    T = [[1,0,1,0],[0,1,0,1]]
    D = [[1,-1,0,0],[0,0,1,-1]]
    K = diag(2,2,0,0) + 4 T^T T + (1/2) D^T D.

K is positive definite by construction (T and the within coordinates
jointly span the space). Evaluating the 81 pairs gives maximum 18; the
maximum over the second vertex is 18 for each of the nine first vertices.
The simpler K without the D term also has bound 18. For d>=2 the bound is
attained: both groups are constant unit feature vectors in orthogonal
directions, with opposite unit scalar responses. W=W'=0, and their
augmented between vectors are orthogonal with squared norms 3. Their
energies coincide, so their added information difference vanishes. For d=1
18 remains a valid upper bound; tightness is not claimed. For a symmetric
edit metric and fixed group count, a replacement corresponds to two edits.
Calibrate using the number of replacements implied by the input distance.

The addition-optimal K from the prior study uses contrast precision 1,
not 1/2. It is not valid at squared replacement sensitivity 18: one group
has feature energy entirely within and response energy entirely between;
the other swaps those allocations. Use rank-one unit contrasts and unit
constant means. Joint Gram change squared is 8 (within difference 2,
between difference 6); the added within energies contribute 4 and the two
contrasts 8, making 20. Total energy differences vanish. This is a
mathematical counterexample to reusing that calibration, not a defect in a
production API.

Use orthonormal scalar coordinates (E_Wx/sqrt(d),E_Wy,E_Bx/sqrt(d),E_By).
With L=diag(sqrt(d),1,sqrt(d),1), H=I+L K L. Noise covariance is
18 H^-1/(2 rho), with independent isotropic covariance 18 I/(2 rho) on
all other orthonormal moment coordinates. Public count is restored, not
noised. H dominates I, so the covariance improves in PSD order. Unlike the
addition case, the convex upper bound discards Gram overlap and the
saturated upper-bound pairs need not be saturated actual changes. No
Pareto-maximality proof for replacement is claimed.

## Simulation

Run `python replacement.py` from this directory. Reuses study.py data,
moments, noise, perturbation and profile-grid solver. Uses centered PSD
projection of the between covariance before the shared solver, preserving
public count and noisy first moments in exact arithmetic; the shared solver
then reapplies PSD projection (minor roundoff possible). The solver remains
a heuristic with conservative regularization and fixed ratio grid. Each
strategy uses the same solver and same public count. No covariance-tail
claim after PSD projection.

Seed 729143, same 144-configuration grid as the addition study, 8 paired
replicates; 1,152 datasets, 3,456 private fits. 900 sampled bounded group
pairs reused for each of the three strategies, plus an attainment check
and exact finite corner-bound checks. The synthetic oracle is the same
nonprivate profile-grid solver. The recorded MSE ratios are against generic
joint Gram perturbation at the same privacy allowance and adjacency.

| Metric | Total + within energies | + half-weight contrasts |
|---|---:|---:|
| Prediction | .9948 | .9928 |
| Slopes | .9979 | .9979 |
| Intercept | .9992 | 1.0028 |
| Within variance | .5553 | .5380 |
| Random-intercept variance | .8188 | .8002 |
| Total variance | .6778 | .6620 |

The contrast mechanism improves within variance in 132/144, random
intercept variance in 116/144, total variance in 131/144. The corresponding
90th-percentile MSE ratios are .939,1.172,.944. Covariance improvement does
not imply universal improvement for nonlinear reconstruction. The simpler
energy-only candidate remains competitive. See replacement-results.json
for per-configuration losses and aggregate statistics.

## Next structural step: unequal group sizes

For public exact size classes m, separately aggregate W_m and B_m using
per-group normalization by m. For a Gaussian random-intercept model let
r_m=1+m*tau²/sigma². The joint negative twice log likelihood, up to
constants, is

    sum_m [N_m*m*log(sigma²) + N_m*log(r_m)
           + m*(R_Wm + R_Bm/r_m)/sigma²].

The fixed-effect normal equations use weights m and m/r_m. This is an
exact finite sufficient-statistic representation for the balanced-within-
class model, not a claim that merging different size classes is exact.
With group addition/removal and disjoint class coordinates the squared
joint sensitivity is the maximum class sensitivity (9 for identical
normalized bounds/calibrations), not the sum. Fixed public per-class
counts permit within-class replacement calibration above. A replacement
across classes has disjoint contribution differences; with the addition
calibration it has squared sensitivity at most 18, but class counts are
then not fixed. For other designs, bound each allowed class transition
explicitly. No experiment for unequal sizes, random slopes or individual
row adjacency was run in this checkpoint. Many distinct sizes can make
this representation expensive; investigate pooling or public approximation
with explicit likelihood error before introducing a new estimator API.

Native multivariate integration passed on commit 70e50b5 in audit Actions
run 46186947925. No production changes in this mixed-effects study.
