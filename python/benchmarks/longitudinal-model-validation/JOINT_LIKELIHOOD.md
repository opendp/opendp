# Joint hierarchical likelihood: matched anchor/ramp and regression comparison

Research only, ideal Gaussian zCDP, one person add/remove, common public observation schedule. Follow-up to ALIGNMENT.md, OPTIMAL_WEIGHTS.md and ADAPTIVE_WEIGHTS.md. No production changes.

## Coordination at iteration start

- statistical-mechanism-review/SUGGESTIONS.md blob 9c86b72125785d9025ab141234179d42e5df9b77 unchanged.
- structured-gaussian-model-algebra/CONNECTIONS.md blob ce6dad22ae043988d1758fef017613bf734b6468, new ALG-014/015/016.
- structured-longitudinal-moments/README.md blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5 unchanged; read parent's fit_study.py blob 75bfb377a82496af164b6b1385655e2d99e99a9f and likelihood-compression/ramp_fit.py blob 94dbfb8539161d06fb435daa53dea2ec8639a649.
- ALG-014 deferred for trace-copy optimization: independent-unit density rounding cannot directly round interacting institutional scatter or preserve fixed intercept.
- ALG-015 adopted as future domain option, not as sharp calibration here: independently bounded feature blocks differ from this experiment's combined nonconstant clipping plus fixed intercept. Embedded-person scatter changes are excluded from the product-ball theorem.
- ALG-016 adopted as motivation for conditional local covariance-score pilots; not a transfer of a tree stability bound. ALG-009 now advanced through direct matched likelihood experiment. XREV-004/006 adopted via comparing augmented-Gram and design-only repair. XREV-007 boundary investigation begins with zero variance configurations but identification study remains incomplete; XREV-010 use actual linear decoded noise scale before nonlinear repair. XREV-026 two physical radii. No other branch edits.

## Design and calibration

Reproduce from this directory:
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python joint_likelihood.py 24

Actually executed with NumPy 2.3.5 and SciPy 1.17.0. 12 data configurations x 24 replicates (288 datasets), each reused at rho=.1,1,10 (36 configuration rows, 864 dataset/budget pairs, 6,912 private fits including eight separate alternatives). Seeds 130000+j and 140000+j. Common matrix noise across all likelihood encodings and repairs; independent compact and direct noises on the same datasets; common seeds across configurations. Public T=8, cap N=8, group sizes uniformly 4..8, groups 32/256, radius 2.5 or 4 sqrt(T), intercept preserved, other columns jointly clipped. Within/between coefficients .6/-.4, intercept .2, residual marginal variance 1. Covariance regimes (phi, individual, institutional) = (0,0,0), (.65,.5,.5), (.85,.1,0). Mean clipping fraction range .00239 to .28995. Unknown-covariance likelihood searches public grid phi=-.4,0,.35,.65,.85 and both variance ratios 0,.1,.5,1 (80 candidates), profiling residual scale. Truth is on this coarse grid in all cases, favoring shape recovery and hiding fine identification problems.

Use parent six orthonormal individual kernels and 12 anchors (zero + 11 positive) with <=3% noiseless relative PSD error. Public difference-copy quadratic radius squared .8540840365974774 in normalized trajectory units, computed via parent endpoint/interior scalar quadratic certificate for N=8. Upper bound for restricted intercept domain, not sharpness claim. 40% rho individual kernels (squared radius 1), 40% difference anchors, 20% scalar workload. Histogram comparator independently releases size histogram and person count (joint squared sensitivity <=3); use same noisy person count for individual determinant term and profile degrees of freedom. Ramp comparators independently release exact unit-width or dyadic size ramps [0,1,2,4,8] (squared sensitivity 1); derive count by summation and determinant by piecewise secants. No extra count release. Exact and dyadic ramps use same matrix noise and paired scalar Gaussian draws. No count projection. Parent size-class matrices used only in internal exact reference, never in released statistic.

All likelihood methods use actual nominal fixed-candidate decoded isometric matrix noise SD from individual and anchor noise; compare augmented Gram eigenvalue floor at SD*(sqrt(2D)+sqrt(-2 log(.05))) to same design-block floor plus a positive residual floor. Neither repair is a calibrated statistical or numerical theorem. REML includes design logdet and correct residual degrees of freedom; the private repaired estimator is a heuristic, not actual observed-noisy-statistic likelihood. Compare compact covariance moment method from validation.py, pooled OLS and orthogonal split OLS, each at full same rho. Split within and between blocks share sensitivity one through energy partition. These are separate alternative mechanisms, not simultaneous releases. All use corrected isometric Gaussian draws. No external software, native DP, held-out prediction or coverage in this iteration.

Reference checks: all 80 candidate quadratics and determinants on one synthetic dataset agree with validation.py's independently formulated exact Woodbury implementation; quadratic rtol/atol=1e-10, determinant default NumPy tolerance. Relative PSD inequalities pass for each candidate. Exact ramp decoder reproduces determinant, and both ramp totals equal person count. This is not a new dense full-covariance or global continuous-optimizer test. Raw and clipped exact grid ML, noiseless anchor ML and noiseless dyadic ML are included; previous continuous ML/REML references remain available but not rerun here. JSON emits NaN for unavailable covariance parameters of regression-only methods (Python JSON convention, not strict JSON).

## Results

Across 36 configuration-level means, slope RMSE is Euclidean error of within/between slopes; random-variance RMSE is Euclidean error of two random-intercept variances. Metrics are not pooled over parameter regimes; median ratios summarize configuration-level relative RMSE.

| Estimator | Median slope RMSE / pooled OLS | Wins vs OLS | Median random-variance RMSE / compact | Wins vs compact (random variance) |
|---|---:|---:|---:|---:|
| Histogram anchor ML | 4.579 | 0 | .711 | 30 |
| Exact ramp anchor ML | 4.579 | 0 | .705 | 30 |
| Dyadic ramp anchor ML | 4.579 | 0 | .705 | 30 |
| Dyadic ramp REML | 4.579 | 0 | .705 | 30 |
| Dyadic ramp, design-only repair ML | 3.383 | 0 | .721 | 27 |
| Compact covariance moments | 1.929 | 0 | 1 | — |
| Split OLS | .981 | 30 | — | — |

The anchor estimator wins 24/36 over compact on phi RMSE and 24/36 on residual variance RMSE for dyadic ML. All noiseless grid references select the exact generating phi in every configuration: discrete grid identification is unusually favorable and cannot support a continuous identification claim.

Example: 256 institutions, phi=.65, both random variances .5, radius 4 sqrt(T):

| rho | Pooled OLS slopes | Split OLS slopes | Compact slopes | Dyadic ML slopes | Design-repair ML slopes | Compact random variance | Dyadic ML random variance |
|---:|---:|---:|---:|---:|---:|---:|---:|
|.1|.0407|.0403|.1745|.3806|.3275|.5429|.3807|
|1|.0310|.0318|.0603|.3507|.3096|.4031|.3204|
|10|.0309|.0313|.0356|.1432|.1383|.1932|.1410|

At rho=1, dyadic-vs-split paired slope MSE difference has Monte Carlo SE .008425; the effect is large (approximately .122). These are exploratory comparisons, not simultaneous confidence statements.

Design-only repair improves slopes versus augmented floor in 28/36 rows, median RMSE ratio .860, but does not beat OLS in any configuration. The maximum configuration slope RMSE difference between exact and dyadic ramps was .000447; dyadic vs histogram .00723. Median residual RMSE ratio dyadic/histogram .991. This small public N and matrix-noise-dominated regime do not demonstrate substantial scalar-encoding utility; the compression sibling's larger N results remain relevant. Do not infer determinant compression is generally unimportant.

## Error decomposition and implications

Across configurations the maximum RMS shift per parameter (intercept, within slope, between slope, phi, residual variance, individual variance, institutional variance):
- clipping raw grid ML -> clipped grid ML: (.04175,.00490,.07326,0,.11024,.18172,.19469);
- anchor approximation on clipped data: (.000694,.000030,.005572,0,.010022,.090399,.072013);
- determinant dyadic approximation, with anchor matrix fixed: zero shift in all fitted parameters (same selected grid point on these data).

These are paired changes, not additive variance components. Anchor approximation can move variance ratios despite little slope distortion; a uniform relative quadratic bound does not imply small parameter error. Noise + reconstruction overwhelms the slope approximation effects here. The study does not separate noise from nonlinear repair as independent sources; comparison of two repairs on identical noisy matrices demonstrates the importance of reconstruction. The coarse grid and inclusion of truth limit the boundary study.

**Reusable finding for synthesis/review:** distinguish regression and covariance workloads. Even when the same likelihood is markedly inferior to targeted regression on coefficients, its variance estimates can be better than compact covariance moments. In this regime optimizing scalar determinant encoding has little slope effect relative to Gram repair. This is evidence against using coefficient error alone to reject an expressive likelihood workload, and against adopting full likelihood as the default slope estimator. It is not evidence of dominance over more efficient selected covariance scores.

Next: two-stage targeted covariance estimation after a private slope pilot, compare at matched total budget to full anchor/ramp and compact fits; use scalar residual moments with stable public clipping and actual conditional sensitivity. Consider a joint one-release slope+covariance codec only after establishing its utility. Add continuous-reference/weak-identification diagnostics, external software, public longitudinal data and coverage. No native OpenDP execution or finite precision certification; no edits to other branches, production code, PRs or issues.
