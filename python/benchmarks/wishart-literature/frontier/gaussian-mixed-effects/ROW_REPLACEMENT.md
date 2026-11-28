# Fixed-membership row replacement and structured contribution bounds

Research checkpoint, 2026-11-28. All sensitivity arguments are in exact real
arithmetic. The protected unit can replace rows in fixed public group slots;
group membership, size and count do not change. This is not add/remove
individual privacy with private group sizes, or the earlier whole-group
Frobenius-clipped domain. Independently bound every row z=(x,y) by ||z||<=R.
For separate unit feature and scalar response bounds R=sqrt(2). The extremizer
below is feasible in that product domain.

## Exact joint sensitivity of one row change

Let m>=2, a=1/m, v be the mean of the other m-1 rows. Let h be the
midpoint and delta the difference of the old and new row, and c=(1-a)v+a*h
the midpoint of the two group means. Write L(v)=v delta^T+delta v^T.
The differences of the normalized moments W and B from README.md satisfy

    Delta W = a L((1-a)(h-v))
    Delta B_zz = a L(c)
    Delta B_z1 = a delta
    Delta B_11 = 0.

For delta!=0 let t=||delta||/(2R) in [0,1], and normalize h,v by R.
Use coordinates parallel/perpendicular to delta and M=I+ee^T for unit
parallel vector e. Then ||L(Rv)||_F²=8R^4*t²*v^T M v. In normalized
coordinates, ||v||<=1, |h_parallel|<=1-t, ||h||²<=1-t², so
h^T M h<=2(1-t). Put s=||v_perp||. We have v^T M v<=2-s² and
|h^T M v|<=2(1-t)+sqrt(1-t²)*s.

Divide the sum of the two quadratic-block squared differences by
8R^4*a²*(1-a)². It is t² times

    ||h-v||_M² + ||v+k h||_M²,   k=a/(1-a) in [0,1].

This is convex in k. For k=0 the expression before multiplying by t²
is bounded by

    4-2s²+6(1-t)+2sqrt(1-t²)*s
    <=4+6(1-t)+(1-t²)/2 <=4+7(1-t).

For k=1 it is 2||h||_M²+2||v||_M²<=4+4(1-t), also below the same
bound. Thus the normalized expression is at most t²(11-7t)<=4
(monotone on [0,1]). The two symmetric between first-moment blocks
contribute 2a²||delta||²=8a²R²*t². The squared sensitivity is exactly

    S_m² = [32R^4(1-1/m)²+8R²]/m².

Attainment: choose all rows equal to R times a unit direction and replace
one by its antipode. h=0, t=1, and v is the unit parallel direction after
normalization. For R=sqrt(2), choose unit x and y=1 in each unchanged row
and change both signs in one row. This also works when d=1. A zero
replacement difference is trivial. R must be positive. A separate
whole-group bound of 18 (for separate unit feature/response row bounds)
can be used as a cap even for many replacements in a group; it is a valid
upper bound in every positive feature dimension, exact for d>=2.

## Additional raw Gram information at unchanged sensitivity

The normalized raw second moment T=W+B_zz has change a L(h) (h in
original units), so its squared change is at most
16a²R^4*t²(1-t). The quadratic part of the above sensitivity bound has
slack at least 8a²R^4*(1-a)²*(1-t), since

    4-t²(11-7t)=(1-t)(4+4t-7t²)>=(1-t).

The linear part has slack 8a²R²*(1-t²)>=16a²R²*t²*(1-t).
Hence adding gamma*||Delta T||² preserves exact S_m² for

    gamma=(1-1/m)²/2+1/R².

The old extremizer still attains it, since its raw Gram is unchanged.
This is sufficient gamma, not a maximality proof. The two identical
symmetric coordinate spaces W and B_zz have information matrix
[[1+gamma,gamma],[gamma,1+gamma]] relative to independent svec noise.
Decode by scaling their orthonormal sum by 1/sqrt(1+2gamma) and leaving
their difference alone. Between first moments remain isotropic; public
count is never noised. The covariance contracts in PSD order, without
sampling additional redundant coordinates. Under separate unit bounds,
total Gram noise variance is reduced by 1-1/(1+2gamma) (55.6% at m=2,
66.7% in the limit). This does not imply uniform improvement of every
nonlinear statistical loss.

## L0/L1/Linf across groups and public classes

Let a protected unit replace r_g rows in fixed public group g, with
#affected groups<=L0, r_g<=Linf, sum r_g<=L1. The same row domain holds
at every intermediate dataset, so telescoping bounds one group's change
by r_g S_m (for either the isotropic or total-Gram encoded query). A
separate full-group cap for the augmented encoding is sqrt(18+8gamma)
under separate unit bounds: raw Gram is PSD with trace<=2, so its squared
replacement difference is at most 8. These are bounds for r_g>1, not
exact multi-row sensitivity; for large r_g they may be loose.

If all group moments are aggregated into the same block, changes can
align, so the bound is S_m*min(L1,L0*Linf), not S_m*sqrt(sum r_g²).
For Linf=1 the bound is attained by repeating the same extremizer in
all affected groups, assuming enough public slots. For disjoint class
coordinates, sum changes within each class, then combine in L2 across
classes. For common m and an additional public cap H on affected groups
per class, define T0=min(L1,L0*Linf), C=H*Linf. If enough classes exist,

    squared sensitivity <= S_m² * (floor(T0/C)*C² + (T0 mod C)²).

Use zero for T0=0; C must be positive otherwise. If finite K classes,
replace T0 by min(T0,K*C). This follows from convexity of the square
and concentrating the row-count allocation in full classes plus one
remainder. The class count envelope is exact given those count caps;
attainment as an actual moment change additionally requires feasible
row/group allocations and attaining group changes (e.g. Linf=1 and
sufficient groups in each class). With arbitrary sizes use max S_m over
the support for a simple safe bound, or use class-specific weights and
capacities. For exact size classes, common m across multiple classes
only occurs when there is another public partition key.

For soft size weights w_j(m), fixed group sizes mean that these weights
never change under adjacency. For each block j use
sum_g r_g S_mg w_j(m_g), then combine these nonnegative envelopes in L2.
No square-root scaling in L0 follows from interpolation alone; overlapping
weights and aligned changes must be included. The pooled within proposal
requires a separate joint weight analysis. The per-row result assumes
no group creation, deletion, size changes or relabeling; those need a
different contribution geometry. Do not confuse L0 of changed rows with
sparsity of the actual data, which was the assumption for the earlier
energy-polytope idea. Bounds must be public or enforced by appropriate
preprocessing/domain, not inferred from sensitive data for free.

## Reproduction and results

Run `python row_replacement.py` in this directory with NumPy and
threadpoolctl. Reuses `study.py` and `replacement.py` (fixed_fit), adding
explicit per-row clipping to the prior synthetic generator. Seed 53043,
144 configurations: g=32,128,512; m=4,16,64; d=2,8; rho=.25,2; within
share=.2,.8; tau=.05,.2. Eight paired trials; 1,152 synthetic datasets,
4,608 private fits. All use the same profile-grid reconstruction and
standard Gaussian draws; the exact-bound and free-Gram strategies also
use the same floor. Noise-free oracle is the same fixed-count solver
without noise or noise-dependent floor. Prediction is empirical design
perturbation. The group comparator uses squared bound 18 and isotropic
noise (not the earlier complementary-energy enhanced mechanism).
The triangle comparator uses min(18, [(sqrt(2)+4)^2 R^4+16 R^4+8 R²]/m²),
from bounding raw Gram and between Gram changes separately. This is a
simple analytical baseline, not a claim it is the best prior bound.
The validation checks 8,400 sampled pairs, 21 exact antipodal extremizers,
and exhaustive small integer class allocation envelopes. These checks
corroborate the proof, not certify floating-point implementation.

Median configuration MSE ratios:

| Metric | Exact / triangle | Total Gram / exact |
|---|---:|---:|
| Prediction | .7129 | .7508 |
| Slopes | .7101 | .7015 |
| Intercept | .7084 | .9966 |
| Within variance | .6589 | .7241 |
| Random-intercept variance | .6623 | .8723 |
| Total variance | .6347 | .5946 |

The latter improves slope MSE in 138/144, within variance in 131/144,
random-intercept variance in 86/144. Tail losses can increase (p90 ratio
1.268 for random-intercept variance). See row-replacement-results.json
for all configurations. Ideal Gaussian sampling and a heuristic PSD and
regularized profile-grid solver: no native mechanism, no inference
coverage claim, no guarantee for private sizes or random slopes.

## Next

Derive multi-row change geometry instead of telescoping when Linf is
large; exploit public class occupancy and size-specific capacity if
available. Derive variable-size user adjacency and direct pooled within
encoding; investigate reconstruction under row clipping, public grouped
observational datasets and random slopes. The extra raw Gram information
is a promising analytical default for fixed-membership row replacement.
No production code changes.
