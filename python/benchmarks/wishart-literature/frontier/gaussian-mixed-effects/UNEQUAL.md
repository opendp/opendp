# Unequal group sizes: soft size classes

Research checkpoint, 2026-11-28. Group add/remove adjacency, public integer size support [2,32] in the experiment, private group counts. Same separate normalized group Frobenius bounds as README.md. Idealized arithmetic only.

## Interpolation and sensitivity

For W_g,B_g as in README.md, the profiled Gaussian random-intercept likelihood uses weights m and f(m)=m/(1+lambda*m), where lambda=tau²/sigma². The log determinant contributes log(1+lambda*m) per group, and the log sigma² coefficient is the total number of rows. For consecutive public positive size knots a,b and a<=m<=b, use nonnegative hat weights w_a=(b-m)/(b-a), w_b=1-w_a. Aggregate the normalized group moments into both knots with these weights. Apply the same weights to the full strengthened encoding (including its redundant scalar observations). The squared contribution norm is at most 9*(w_a²+w_b²)<=9. This remains exact at a knot where the saturated contribution is attainable. No adaptive knot choice. Group replacement has the generic upper bound 36 by the triangle inequality; this is not a sharp replacement calibration. Public fixed counts by size are not assumed.

Since a*w_a+b*w_b=m, both the within-group matrix sum weighted by m and total row count are reproduced exactly before noise. The group count is also exact in the sum of the knot counts. The between-group quadratic weight and log determinant are interpolated. Direct subtraction gives

    f(m)-I f(m) = lambda*(m-a)*(b-m) / [(1+lambda*a)*(1+lambda*b)*(1+lambda*m)].

Divide by f(m). Maximize lambda/[(1+lambda*a)*(1+lambda*b)] over lambda>=0 at lambda=1/sqrt(a*b), with value 1/(sqrt(a)+sqrt(b))². Maximize (m-a)*(b-m)/m at m=sqrt(a*b), with value (sqrt(b)-sqrt(a))². Hence 0<=relative error<=((sqrt(b)-sqrt(a))/(sqrt(b)+sqrt(a)))², uniformly in lambda. Because B_g is PSD, the interpolated between quadratic matrix is bounded in PSD order between (1-relative bound) times the exact matrix and the exact matrix. The same holds for residual quadratic forms.

For g(m)=log(1+lambda*m), the secant gap is nonnegative by concavity. Its derivative with respect to lambda is the nonnegative f secant gap, so it is bounded by the limit log(m)-I log(m). Its maximum occurs at the logarithmic mean h=(b-a)/log(b/a), yielding log(h/a)-(h-a)/(b-a)*log(b/a). Ratio 2 gives bounds .0294373 and .0596601 per group, ratio 1.5 gives .0102051 and .0205035, ratio sqrt(2) gives .0074697 and .0149892. Integer rounding of knots requires evaluating actual adjacent ratios. These are likelihood approximations, not parameter accuracy guarantees; weak identification or boundary variance components can amplify the error. At fixed parameters the approximate negative twice log likelihood is no larger than the exact one (and the gap is bounded by the sum of log gaps and relative between residual error divided by sigma²).

## Experiment

Run `python unequal.py` in this directory with NumPy and threadpoolctl, reusing study.py. Seed 90817, 48 configurations (N=128,512,2048; d=2,8; rho=.25,2; tau=.05,.2; uniform vs inverse-size group size probabilities and size-dependent within variation), six paired replicates, 288 datasets and 1152 private fits. Fixed shared slope per dataset, independently group-norm-clipped features and response. Public support 2..32; 31 exact size blocks, 5 nearest-log-bin blocks (2,4,8,16,32), 5 interpolated blocks, 9 interpolated blocks (2,3,4,6,8,11,16,23,32). All four use independent per-knot saturated Gaussian noise at squared sensitivity 9; paired noise by matching knot index across mechanisms. Validation checks nonnegative partition weights, exact interpolation of m, contraction, and sampled uniform analytical bounds. No production measurement.

Reconstruction: project noisy knot counts onto nonnegative simplex with total equal to max(1,sum noisy counts). Replace the noisy count coordinates with projected counts. Combine within/between matrices for each public ratio on a 49-point grid (zero plus .002..128 geometrically spaced). PSD-project the aggregate augmented matrix, then apply a common conservative isotropic spectral floor formula using the *pre-projection* noise bound for that knot scheme. This is heuristic, not a tail certificate after count/PSD projection; it is not an exact ML/REML solver. Nonprivate oracle uses exact size classes and same ratio grid without noise or noise-dependent regularization. Prediction loss uses empirical design, not held-out data. Approximation-only MSE compares noise-free compressed fits to the same oracle, independently of privacy noise.

Median per-configuration MSE ratios versus exact private size blocks:

| Metric | Hard 5 | Soft 5 | Soft 9 |
|---|---:|---:|---:|
| Prediction | .4612 | .4731 | .5906 |
| Within variance | .1792 | .1788 | .2686 |
| Random-intercept variance | .5264 | .6396 | .6380 |
| Total variance | .2483 | .2307 | .3122 |

Soft 5 wins 46,44,33,42 of 48 configurations respectively. Median approximation-only MSE for hard 5 vs soft 5 is 6.008e-7 vs 1.109e-9 (prediction), 6.394e-9 vs 1.440e-10 (within variance), 4.140e-8 vs 2.128e-11 (random intercept variance), 3.240e-8 vs 2.422e-10 (total variance). Hard binning remains competitive at this noise level despite larger approximation error. Soft 5 is preferable on structural grounds, not universally lower MSE. Nine knots are not worth the extra noise here. Larger N/higher rho may change the balance. Results in unequal-results.json.

## Next steps

The within-group weighted aggregate is exact and does not intrinsically need a separate matrix per knot. Investigate directly encoding a single pooled within matrix alongside between-group knot blocks, preserving useful scalar information without a dense redundant encoding. This can reduce accumulation of noise proportional to squared knot sizes. Derive the joint sensitivity and compare against this saturated baseline before adopting. Evaluate more principled likelihood/REML reconstruction, variance-component boundary behavior, public real grouped datasets, and row-level privacy separately. Random slopes have matrix-valued group covariance weights, so this scalar size interpolation is not a sufficient representation for arbitrary random-slope designs. No production code changes.
