# TASK-001: Stage A full grid comparison and scalar residual likelihood

2026-11-29. Research-only ideal Gaussian experiment. Stage A minimum stopping criterion now met: common tested generator/reference, independent dense and partial external check, seven comparable private estimators, paired component/prediction loss and decomposition. TASK-001 remains active in the algebra ledger; request review of this milestone and extend B/C when admissible candidates and assignment priorities warrant. Do not interpret this as full completion of every requested validation item.

## Coordination at iteration start

- ASSIGNMENTS.md blob c9ee8559296339627959969252829bd611e423ac: TASK-001 accepted/active in first progress review, no new redirection. That review predates STAGE_A.md; this checkpoint supplies the requested executed common comparison. No changes to ledger.
- CONNECTIONS.md blob aeddcf9f5eff2debcd2856de5214d7ab78d62b30: new ALG-025 adopted as a comparison principle for a *fixed linear* local target, not as equivalence for nonlinear anchor likelihood fits or adaptive residual estimators. ALG-026 deferred for a future public-reference local score contrast with a complete change set or safe upper bound; a sampled contact set alone is not a calibration. ALG-023 remains a promising alternative for weak covariance identification, not implemented here. ALG-024 adopted as the comparison framework. ALG-020 still limits Stage B private-loading full likelihood.
- SUGGESTIONS.md blob 9c86b72125785d9025ab141234179d42e5df9b77 unchanged. XREV-004/006 advanced by same-release reconstruction comparison; XREV-007 by off-grid/boundary diagnostics; XREV-026 by physical radii. Parent README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5 unchanged.

## Reproduction and scope

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python stage_a_likelihood.py --reps 24
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python check_external.py

First command actually executed successfully in local runtime, NumPy 2.3.5, SciPy 1.17.0; JSON strict nulls for absent covariance estimates. Verified local git hashes of stage_a.py (a8131f7f43c41eb408909b380e5e7d488005b88d) and stage_a_likelihood.py (99137d31f88111b25e1aed11e00de6c22d8d1b7f) match remote branch blobs. All 48 Stage A configuration rows, 24 paired replicates per row (192 distinct training datasets, repeated at two radii and three budgets, 1152 dataset/budget/radius instances, 8064 private estimator evaluations including two alternative repairs of the same release). Full proposed 64 replicates not executed. A0/A1/A2/A3, G=32/256, R=2.5 or 4 sqrt(8), rho=.1,1,10. Same frozen draw order, train/test seeds and physical domain as BENCHMARK_LADDER.md. Independent 64 test institutions per replicate. Separate deterministic SeedSequence([400000+j,k]) streams for methods, reused across budgets/configurations; common pilot for both scalar residual methods, common noisy matrices/counts for both full likelihood repairs. Thus comparisons use paired datasets, not common noise across every method. This is a new run, not combining numbers from earlier scripts. Runtime timings printed by script are diagnostic only: shared precomputation excluded and design-only repair time incremental, so not a fair total wall-clock comparison.

Seven alternatives: pooled OLS, split OLS, compact joint moments, split pilot + scalar compact moments, full anchor/dyadic-ramp ML (augmented floor), same full release with design-only repair, split pilot + scalar anchor/dyadic-ramp ML. No slope refit after estimating covariance. Primary 50/50 budget split for both residual methods; all others use full rho. Different fit methods can have different public phi/variance grids: compact uses finer phi grid and continuous nonnegative marginal variance estimates; likelihood uses 80 candidate shapes, with residual scale profiled. No oracle covariance information used by any private candidate. No honest coverage, private GLS refit, or second budget split in this execution. Exact count ramps not compared here (previous JOINT_LIKELIHOOD.md used another fixture); small occupancy cap and prior results motivate using dyadic ramps.

## Conditional scalar likelihood privacy contract

Given a prior private slope/intercept vector b, compute e_i=y_i-X_i b on each already clipped trajectory and clip e_i to norm R. This transformation is person-local for every possible b. No existing person's records, group ID, schedule or loading changes on addition. Scalar normalized e_i/R obeys the same unit Frobenius radius as full augmented Z_i/R, so use six orthonormal individual kernels, 12 difference anchors (three isometric temporal block coordinates per anchor), four dyadic ramp counts. Individual block radius squared <=1; difference-copy radius squared <=.8540840365974774 on public occupancy cap N=8, from parent scalar quadratic maximization on unrestricted projected balls. For scalar residuals the aligned endpoint contacts remain feasible on the relaxed domain, not necessarily on actual clipped design/response residual image. Ramp radius squared 1. Allocate .4/.4/.2 of each likelihood-stage rho. Counts sum to the private noisy person count, used consistently for determinant and profile scale. All private noise is isometric symmetric Gaussian, normalized matrix entries converted to physical scale in fitted variance. Conditional privacy composition costs rho/2+rho/2=rho. The residual fit has no coefficient search and no design Gram determinant (conditional working ML, not REML after a same-data pilot). Clipping and fixing pilot mean changes the statistical objective; no exact observed noisy-data likelihood or inference assertion.

Release dimensions (isometric coordinates before any affine redundancy elimination): full 6*10+12*3*10+4=424; scalar 6+36+4=46, plus 9 pilot Gram coordinates =>55. Compact joint 42, scalar moment pilot 9+6=15. The scalar anchor scheme trades more covariance coordinates for a much smaller workload than full likelihood. Only the covariance-stage dimension is independent of the mean feature count. Reference-only exact-size matrices never released.

Floor is candidate-dependent nominal Gaussian SD times sqrt(2d)+sqrt(-2 log(.05)), where d=4 full or 1 scalar. Compare full augmented repair with design-only floor + residual floor. These are heuristics; candidate selection and clipping mean decoded noise SD is not the conditional distribution of the selected estimate. No finite-precision guarantees.

## Independent reference checks

Repeated Stage A dense Cholesky and svec covariance checks. All 80 candidate full quadratics/determinants on the test dataset matched exact reference and 3% noiseless relative PSD bounds passed. Dyadic counts sum to exact person count before noise. Separate scalar dense Cholesky test at all 80 shapes: largest absolute difference 3.2862601528904634e-14, all relative bounds passed. Gaussian svec diagonal empirical variances 1.01396516,.99430605,1.00116108 (30,000 draws), full covariance within .03 of identity.

External cross-check executed with statsmodels 0.14.6 MixedLM, independent residuals phi=0, seed 234510, 32 unequal-size institutions, true individual/shared variance .5. Fit institutional intercept and person variance component via vc_formula; compare both ML and REML with our independent Woodbury objective constrained to phi=0. Both optimizers reported success, all six fitted parameters (three fixed coefficients, residual variance, individual and institutional variance) agreed: maximum absolute difference ML 1.02812e-5, REML 1.34137e-5. Tested tolerance rtol=.002, atol=.0002. The original external call passed an unsupported gtol keyword (statsmodels warned it had no effect); check_external.py omits it. Rscript unavailable, so no external joint AR(1) check. Dense validation covers arbitrary AR shapes internally. Continuous raw/clipped ML/REML and off-grid comparisons already executed on reduced subset in STAGE_A.md; current full 48-row run uses exact grid references, not continuous references for all rows. At A3 phi=.52 grid cannot represent truth (minimum gap .13). Raw grid-reference loss includes grid misspecification, not pure sampling error.

## Results

Median across 48 configuration-level RMSE ratios (not pooled risk); random RMSE is Euclidean error of individual and shared variance. Slope RMSE is Euclidean error of within/between coefficient, excluding intercept. Prediction includes intercept and uses true fixed-effect conditional mean on fresh raw test covariates, not noisy outcome or BLUP.

|Method|Slope / split OLS|Wins vs split OLS|Random variance / compact|Wins vs compact|Prediction / split OLS|
|---|---:|---:|---:|---:|---:|
|Pooled OLS|.996|25|NA|NA|.996|
|Split OLS|1|—|NA|NA|1|
|Compact joint|1.998|0|1|—|1.699|
|Pilot moments|.988|26|.973|29|.992|
|Full anchor|4.499|0|.729|34|4.388|
|Full anchor design repair|3.937|0|.754|35|3.850|
|Pilot anchor|.988|26|.663|36|.992|

The two pilot methods have exactly identical slopes and predictions by construction. Their occasional wins over all-budget split OLS reflect independent mechanism draws and floor/bias interactions, not additional mean information or proof half-budget is superior. Across 48 configurations, scalar anchor beats scalar moment pilot on joint random variance 36/48, median RMSE ratio .6648, and on phi, residual variance, individual variance, shared variance in 38,28,48,22 rows respectively. Full design repair improves slope RMSE versus full augmented in 32/48, median ratio .933; still no wins over split OLS. Covariance and mean objectives should remain distinct.

|Regime|Pilot anchor wins vs pilot moments (random variance)|Median pilot-anchor / compact random RMSE|
|---|---:|---:|
|A0 independence|5/12|2.295|
|A1 hierarchical AR|12/12|.751|
|A2 high AR / zero shared|12/12|.482|
|A3 weak off-grid|7/12|.859|

At G=256, R=4 sqrt(8), rho=1:

|Regime|Compact random RMSE|Pilot moment random RMSE|Full anchor random RMSE|Pilot anchor random RMSE|Pilot anchor slope RMSE|Split OLS slope RMSE|
|---|---:|---:|---:|---:|---:|---:|
|A0|.0370|.0253|.2472|.2009|.0156|.0150|
|A1|.4197|.3977|.3526|.2735|.0343|.0352|
|A2|.4350|.4300|.3818|.2933|.0222|.0239|
|A3|.1317|.1289|.1529|.0651|.0197|.0202|

At A1 in this setting pilot-anchor vs compact random-variance paired MSE difference -.10137 (Monte Carlo SE .04149), exploratory, not simultaneous inference. Pilot-anchor vs compact phi/residual/individual/shared RMSE (.121,.214,.200,.186) vs (.174,.495,.351,.230). Held-out fixed-mean prediction pilot .0602 vs split .0606, full anchor .4231, compact .0765. At A0 same settings, scalar anchor chooses zero individual variance on all 24 draws but positive institutional variance on 7/24; shared variance RMSE .201 vs .011 for scalar moments. Across all A0 rows its positive shared component fraction .205 vs .156 for moments. Thus a strong overall average improvement conceals a serious boundary false-positive cost. Do not claim good covariance accuracy at independence or infer significance from zero-selection frequencies. A2 boundary selection and A3 discretization also merit study.

## Decomposition and limits

Clipping fraction .00181–.29073 across configurations, residual clip fraction <=.00218. Max across rows RMS per coordinate (intercept, within, between, phi, residual, individual, shared): raw grid-reference error (.15281,.02549,.06023,.14799,.25552,.08062,.15231); clipping shift (.03781,.00496,.07079,.06124,.11278,.14978,.12507); anchor+ramp approximation shift (.00190,.00083,.00236,.08660,.12316,.02276,.02276). Scalar covariance shift order (phi,residual,individual,shared): oracle-beta clipped residual exact grid vs truth (.14967,.25542,.15324,.18246), private-pilot noiseless residual exact vs oracle (.21115,.26968,.33519,.12702), approximation (.08660,.12321,.02276,.08434), covariance noise+repair (.85000,3.75945,.59489,.52423). These are coordinatewise maxima across rows, not additive variance components. Oracle-beta residual error includes grid and clipping; separate residual clipping shift not isolated. Prior continuous-reference experiment isolates grid shifts in a subset; likelihood distortion and actual covariance curvature still need finer diagnostics. Noise and repair not separated as independent losses. Paired MSE differences/SE and component-specific losses and zero fractions in script output, not coverage.

**Reusable result for synthesis/review (ALG-024/TASK-006):** conditional scalar residual likelihood can preserve a separate strong mean estimate and retain the compressed covariance likelihood family at feature-dimension-independent covariance cost; matched data show a material advantage over scalar lag moments when there is substantial dependence, but not under exact independence. A lower-dimensional selected workload alone is insufficient; workload identification, grid, residual radius, budget and repair govern the effect. The two-ball and atom results are not claims of sharpness under actual coupled clipping. This provides an empirically useful integrated Stage A candidate, not a universal estimator/default recommendation.

## Status and next work

TASK-001 Stage A minimum delivered; recommend algebra worker review and accept Stage A milestone. More replicates, full continuous reference across grid, additional misspecified references, complete AR external comparison, explicit weak identification curvature/coverage and real datasets remain outstanding. Stage B/C specifications published but generators/candidate fits not yet implemented here; coordinate with TASK-002–005 before claiming their admissibility. No further tuning of scalar determinant ramps or spectral weights justified by current matrix-noise/identification evidence. A future scalar covariance score study could use ALG-025/026 at a public reference, but should not displace B/C coordination or boundary validation. No other branch changes, native OpenDP execution, PRs or issues.
