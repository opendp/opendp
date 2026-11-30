# Longitudinal model validation

**Numerical correction:** The original symmetric Gaussian helper had excess off-diagonal variance. The theoretical results are unchanged, but the empirical tables below are historical and require reruns with the corrected helper. See [ALIGNMENT.md](ALIGNMENT.md) for the correction and newly executed results.

Checkpoint 2026-11-29. Branched from structured-longitudinal-moments. Read parent README, PERSON_HIERARCHY, ANCHOR_DIFFERENCES and FIT_STUDY, and statistical-mechanism-review REVIEW_FRONTIER and SUGGESTIONS. The parent already compared anchor encodings and compact moments; this independent pilot extends to an intercept, distinct within/between coefficients, continuous nonprivate ML/REML, and adaptive feasible GLS. No production code, PRs or issues.

## Reproduction

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python validation.py --trials 12

Executed NumPy/SciPy script. Twelve configurations times twelve replicates, reusing datasets across privacy budgets. Public T=8, group sizes independently uniform 4..8, cap 8, trajectory bound 4 sqrt(T), coefficient vector (.2,.6,-.4), residual marginal variance 1. Person add/remove, including membership of a single institution. Preserve intercept and radially clip other columns together. All private methods use the same total ideal zCDP rho and radius; oracle has additional public information. No actual OpenDP calls or finite precision certification.

## Reference and calibration

Use exact Woodbury quadratic and determinant, with internal dense temporal moments stratified by group size ONLY as a nonreleased computational reference. This is not a proposal to release dense temporal Grams or size-bin matrices. Profile residual scale and slopes; REML adds log det(X' Vshape^-1 X) and uses N-p residual degrees of freedom. Continuous bounded multistart optimization allows zero variances. Dense inverse and determinant cross-check passed at 1e-10 tolerance. This verifies algebra, not global optimizer optimality; no external statistical software cross-check yet.

OLS and known-shape GLS release one symmetric Gram with isometric Gaussian noise. For GLS use the parent's conservative person-addition bound R²(||A^-1||op + ||v||²/a max D_add). Compact method uses three orthonormal lag kernels (joint radius R²), cross-person scatter (3R²) and person/group counts (sqrt(2)), at .4/.4/.2 budget fractions. Its private slope comes from lag-zero Gram; nonnegative residual moment fitting uses a public phi grid. Feasible GLS uses half rho for compact pilot and half for conditional known-shape GLS; covariance ratios clipped to [0,20], residual scale denominator floored at .05. Adaptive composition holds in ideal arithmetic. Every slope estimator uses a public eigenvalue floor of twice the Gram noise SD. The known-shape baseline is not an equal-public-information estimator. Compact lag-zero normalization costs sqrt(T) relative to direct Gram; tuning this allocation is a clear next experiment.

## Executed results

Slope RMSE is sqrt(mean squared Euclidean error of within/between coefficients), excludes intercept. ML/REML fit clipped data. Same seeds across rho, so rows are not independent. 12 replicates per row, no inferential uncertainty summaries yet.

| Groups | phi | vi=vg | rho | ML | REML | OLS | Compact | Feasible GLS | Oracle GLS |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|32|0|0|.1|.045|.045|.503|.638|.754|.450|
|32|0|0|1|.045|.045|.137|.627|.522|.130|
|32|0|0|10|.045|.045|.066|.167|.164|.059|
|32|.65|.5|.1|.086|.086|.543|.641|.737|.789|
|32|.65|.5|1|.086|.086|.174|.607|.708|.513|
|32|.65|.5|10|.086|.086|.111|.176|.646|.480|
|256|0|0|.1|.016|.016|.041|.196|.355|.045|
|256|0|0|1|.016|.016|.019|.057|.033|.017|
|256|0|0|10|.016|.016|.016|.023|.016|.014|
|256|.65|.5|.1|.017|.017|.044|.194|.611|.462|
|256|.65|.5|1|.017|.017|.023|.058|.442|.366|
|256|.65|.5|10|.017|.017|.020|.026|.162|.118|

One of twelve datasets in 256-group zero-variance setting reported unsuccessful optimization (repeated over rho); retained, not silently dropped. Mean clipping rates .22-.26% under independence, 1.34-1.35% with dependence. At 256 groups, phi=.65, vi=vg=.5, rho=1, covariance RMSE (phi,residual variance,individual variance,group variance) REML (.009,.032,.050,.034), compact (.177,.517,.401,.193). At rho=10 compact (.085,.318,.226,.152). At 32 groups and rho=.1 compact (1.455,.883,.959,.739).

Negative result: feasible GLS does not improve OLS in this pilot (one rounded tie). Even true-shape GLS is much worse with dependence under this calibration. Do not interpret as intrinsic impossibility: the inverse covariance norm and triangle-bound shared scatter cost amplify noise; clipping and spectral flooring also matter. Pilot slope quality contaminates residual covariance estimates. Stronger direct selected-block calibration and shrinkage toward identity should be tried before discarding private GLS. Parent anchor methods are not rerun in this pilot.

## Next experiments

- Compare parent anchored likelihood on identical within/between designs; add within-only fixed effect (compare within slope only), random-intercept-only and AR-only fits. Separate slopes and intercept in reporting.
- Add raw-data ML/REML to separate clipping and sampling, exact noiseless compressed and anchor approximation before noise, repeated mechanism draws per dataset, reconstruction variants. Add held-out new-person and new-institution prediction and explicit coverage targets.
- Public covariance shrinkage or budget-aware pilot chosen on independent synthetic training scenarios. Optimize selected block sensitivities and avoid normalization penalty for lag-zero workload. Compare independent noise and matched paired noise using confidence intervals for paired differences.
- Sweep T, d, covariate correlations, institution size, bounds and near-zero components. Include exogeneity failures and random slopes, and check KKT conditions at boundary. Cross-check with R nlme for grouped correlation structures.
- Candidate real data (not yet downloaded or verified): public-use longitudinal education datasets with school identifiers and repeated scores, and the nlme Orthodont dataset for a single-level sanity check (not a full institutional hierarchy benchmark). Check license, identifiers, common schedule and group counts before use. No real-data generalization claim.
- Inspect sibling checkpoints as they appear; compare on equal person-level budgets and avoid event-level comparisons.

This is a first reproducible diagnostic, not a comprehensive statistical study, nor a recommended implementation path.
