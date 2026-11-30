# TASK-001: common Stage A execution, checkpoint 1

2026-11-29. TASK-001 active / in progress, P0. Generator and independent structured-reference check now implemented and executed; reduced common comparison complete. Do not mark full assignment complete: anchor/ramp integration, larger replicate count, second radius, A2, rho=10, additional misspecified references, reconstruction comparison and inference remain outstanding.

## Coordination at iteration start

- ASSIGNMENTS.md blob c41f6288796a83314388b084afe27f8cd7c3e58a unchanged; TASK-001 remains active. Preserve priority of common fixture rather than additional scalar-weight optimization.
- CONNECTIONS.md blob 3c6be1a61ab15fa13fe4b26b36eef90a733ca435, new ALG-022 through ALG-024. ALG-022 adopted as limit on future approximate workload releases, not a nonlinear estimator lower bound. ALG-023 adopted as a candidate for targeted residual score compression after a pilot; local design/count nuisance, pilot dependence and clipping need explicit analysis before transferring information-preservation claims. Not implemented in current three-lag moment estimator. ALG-024 adopted: keep statistical model, representation, stability, encoding and inference separate. Current residual-pilot comparison tests one integrated strategy, not an optimality or inference claim.
- SUGGESTIONS.md blob 9c86b72125785d9025ab141234179d42e5df9b77 unchanged; XREV-007/010 advanced through continuous and grid reference comparison, projected-gradient and paired-loss diagnostics (not honest confidence intervals). Parent README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5 unchanged.

## Reproducible fixture

stage_a.py is self-contained Python/NumPy/SciPy (tested NumPy 2.3.5, SciPy 1.17.0). Public generator function generate(seed, g, theta) returns array (persons,8,4), columns intercept, within, between, response, and contiguous group sizes in {4,...,8}. PCG64 draw order is frozen in the code: sizes, person covariate means, visit deviations, group effects, person effects, residual innovations. Even zero variance components consume their draws. This is a Stage A contract other workers can import, with their own additional public basis/loadings/schedule code for B/C; do not assume random draws of an independently written generator match.

Actually executed:
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python stage_a.py --reps 6 --regimes A0 A1 A3

12 configuration rows, six paired replicates, 36 unique training datasets, 72 dataset/budget pairs, 288 private fits across four methods. Same dataset seeds across budgets and regimes; same noise seed at different budgets, distinct draws across methods. 64 independent test institutions per dataset seed with same generating regime; fixed conditional mean prediction on raw covariates, including intercept. Only radius 4 sqrt(8) and rho=.1,1, rather than full ladder. A 24-replicate attempt was terminated by the execution timeout after six of eight requested rows; those partial results are not used in the complete table or summary. The full smoke subset remains to be rerun. Script outputs strict JSON, null for absent covariance values. Runtime does not have Rscript, so external nlme check is outstanding.

Dense block Cholesky vs Woodbury quadratic, logdet and profile ML/REML checked at four public shapes (zero components, interior, off-grid, negative correlation) on both raw and clipped data, including unequal occupancies; quadratic/determinant rtol and atol 1e-10. Both pass. Intercept unchanged and clipped norms within public bound. 30,000 isometric noise samples: svec diagonal empirical covariance entries 1.01396516,.99430605,1.00116108; full covariance within .03 of identity. Diagnostics only, no certified arithmetic. Dense size-bin and time Gram stats are exclusively internal nonprivate reference. All continuous reference fits use three public starts, bounded shape ratios and profile scale; no global optimizer certificate. One of six raw ML fits in A1 G=256 reported unsuccessful status, and restricted AR-only fits failed status in 2/6 A1 G=256 and 1/6 A3 G=256. Retained; maximum projected-gradient diagnostic approximately .003 (finite differences, unscaled objective). Grid status is a discrete enumeration, not a KKT check.

## Privacy and estimands

Four private methods: full-budget pooled and split OLS; full-budget compact covariance moments; half-budget split regression then half-budget scalar residual covariance moments. All use common physical R, person add/remove, actual private realized count/occupancy. No true count in estimators; only nonprivate reference uses count. Group IDs remain unchanged for old persons. Full/selected Gram radius R² from Frobenius or orthogonal energy partition. Compact lag kernels Frobenius-orthonormal, joint radius R²; normalized cross-person scatter radius <=3R² by the parent FIT_STUDY proof; person/group counts radius sqrt(2). Allocate .4/.4/.2 of compact stage rho. For the second stage fix prior private pilot b; compute e=y-Xb on already bounded person trajectory, clip e to norm R, then use same bounds in scalar dimension. Conditional calibration holds for every pilot output (even inaccurate coefficients), so rho/2+rho/2=rho. This is a six-scalar residual release (three lag values, cross-person scalar and two counts); full compact has 4 isometric 4x4 symmetric blocks and two counts = 42 coordinates. First split release has a 2x2 and 3x3 Gram = 9 coordinates; joint pipeline total 15. No dimension-independent utility guarantee. Residual clipping has an explicit changed working moment objective; no assumption of unbiasedness. The slope pilot is retained as final slope. Gaussian floor twice physical Gram SD, public phi grid [-.9,.95] step .05, nonnegative residual and intercept variance least squares and shared component clipped to [0,total]. Same-data pilot dependence is allowed for privacy, not independent for inference.

Nonprivate references: raw continuous ML/REML, clipped continuous ML/REML, clipped grid ML, raw AR-only ML. The latter is deliberately misspecified under shared effects. Report component-specific errors and fixed-mean test loss in JSON. Do not compare full-budget mean-only estimator to joint-output mechanism as though identical utility targets; it is a strong mean-only comparator.

## Complete smoke-run results

Two-slope RMSE (within, between Euclidean error), six replicates per row:

|Regime|Groups|rho|Raw ML|Pooled OLS|Split OLS|Compact|Residual pilot|
|---|---:|---:|---:|---:|---:|---:|---:|
|A0|32|.1|.0441|.2567|.1710|.6199|.3922|
|A0|32|1|.0441|.0943|.0766|.4389|.1299|
|A0|256|.1|.0108|.0352|.0227|.1432|.0485|
|A0|256|1|.0108|.0171|.0125|.0483|.0206|
|A1|32|.1|.0853|.3046|.1751|.6213|.3757|
|A1|32|1|.0853|.1446|.1053|.4441|.1418|
|A1|256|.1|.0195|.0395|.0342|.1482|.0572|
|A1|256|1|.0195|.0327|.0322|.0596|.0373|
|A3|32|.1|.0604|.2729|.1679|.6192|.3846|
|A3|32|1|.0604|.1093|.0807|.4463|.1279|
|A3|256|.1|.0154|.0344|.0194|.1427|.0504|
|A3|256|1|.0154|.0185|.0135|.0489|.0236|

Residual pilot improves coefficient RMSE over compact in every row, but loses to split OLS in every row (budget tradeoff). For A1, 256 institutions, rho=1, paired pilot-minus-split slope MSE difference .0003572 (MC SE .0002276); not a strong statistical superiority/inferiority claim with six draws. Fixed-mean prediction RMSE in that row: pooled .0614, split .0606, compact .0866, pilot .0619. Mean clipping fractions .0024-.0118; residual clipping at most .0003.

Covariance RMSE (phi, sigma², vi, vg), selected rows:

|Regime|Groups|rho|Compact|Residual pilot|
|---|---:|---:|---|---|
|A0|256|1|(.041,.042,.012,.000)|(.035,.055,.007,.018)|
|A1|32|1|(.644,.767,.460,.411)|(.490,.566,.455,.613)|
|A1|256|1|(.141,.647,.412,.262)|(.189,.623,.377,.305)|
|A3|256|1|(.037,.058,.032,.020)|(.097,.068,.046,.074)|

The six-scalar residual release does NOT uniformly improve covariance estimation despite reducing coordinate count and improving slope pilot. In the off-grid weak variance setting A3 at larger sample size, it worsens all four covariance RMSEs at rho=1. Need a stronger residual workload/calibration and matched full likelihood comparator before selecting estimator. A0 shared-variance RMSE zero for compact in one row reflects boundary projection on six draws, not a general inference claim.

## Decomposition and remaining tasks

Maximum across rows RMS per coordinate (intercept, within, between, phi, sigma², vi, vg): clipping shift raw to clipped ML = (.00111,.00027,.00755,.00066,.00368,.00816,.00843); grid shift clipped continuous to clipped grid = (.00475,.00229,.00674,.13786,.26072,.06410,.09526). Coarse discretization has material covariance effects even in this favorable low-clipping fixture. Max covariance RMS shifts (phi,sigma²,vi,vg): nonprivate fitted pilot minus oracle-beta residual moments (.0204,.0415,.0456,.0396); private pilot minus nonprivate fitted pilot, both noiseless covariance (.0791,.0936,.1993,.0392); second-stage noise+repair shift (1.0114,1.2335,.9272,.7250). These are maxima across different rows and not additive components. Residual clipping is held in all pilot comparisons, its separate bias not yet isolated. Need explicit boundary mass/curvature and repeated noise, systematic reconstruction comparisons. Current pilot uses scalar lag moments, not yet scalar anchor likelihood or efficient local covariance score.

**Reusable result:** a stage-conditioned scalar residual workload can have dimension independent of mean feature count, with valid fixed-radius calibration regardless of pilot quality. However reducing dimension alone does not ensure superior covariance risk: covariance identification, residual radius and budget fraction remain decisive. This is an empirical counterpoint to a purely dimensional argument, not an information-theoretic impossibility. Candidate for ALG-023: use actual joint sampling plus Gaussian covariance and nuisance-projected local score information to design a new conditional residual workload rather than tuning determinant ramps.

Next: execute common anchor/ramp and scalar residual anchor likelihood on the same seed fixture; include A2, full prescribed budgets/radii and more replicates; external package cross-check if available. B/C fixture implementation remains pending. No native OpenDP, finite-precision certification, other branch edits, PRs or issues.
