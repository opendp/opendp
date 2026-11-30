# Stage B/C common fixtures and nonprivate reference

2026-11-29. TASK-001 Stage A scoped stopping criterion met in STAGE_A_LIKELIHOOD.md. This follow-up publishes callable Stage B/C fixtures and independent conditional Gaussian references for TASK-004/006/009, not a duplicate covariance-estimator benchmark. No new private likelihood guarantee or private experiment in this checkpoint.

## Coordination

At iteration start inspected ASSIGNMENTS.md blob 0bc6447c3e84f9c68ffc3b88f7a1e74f5c1262d1, CONNECTIONS.md blob 29176b057b5f100553d4217f6fc73fc9f68c8da3, SUGGESTIONS.md blob 9c86b72125785d9025ab141234179d42e5df9b77, parent README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5. Second assignment review narrows TASK-001 to matched Stage A comparison with independent reference, explicit blockers and paired uncertainty; previous checkpoint fulfills this scoped criterion, including all 48 rows (24 replicates). Await coordinator's recorded disposition. No edits to ledger. TASK-002/003/005 completed in their stated restricted scopes; TASK-009 lead random-slopes and identification worker compression, not validation. Provide exact fixture instead of duplicating estimator work.

Inspected random-slopes TASK_002.md blob 9988cf12467850d024f87f9cc718772497a295d6, varying-coefficients HIERARCHICAL_MEAN.md fe7ed5c68368f4b38f1f1fbb8086d07690057928, compression MATRIX_MOMENTS.md 2b37e55897032b0a2d9854571dad9610cefcd8cf, irregular STAGE_C_PILOT.md db2b6f6896264a655d638956acb1b5e7b79b0277. The integrated varying mean with two literal public basis columns differs from our primary B clipping contract; do not transfer its exact sensitivity without checking actual domain. Scalar known-mean random-loading identification/score results are not yet full multirow Stage B. Irregular worker has variable occupancy and oracle/pilot evidence; do not rerun its covariance study.

- ALG-027 adopted as a population warning: even residual scores confound a mean error along a loading with covariance to second order. The exact shared fixtures permit known-mean, independent imposed pilot shift, and same-data private pilot comparisons, which are statistically distinct. No implication that conditional same-data residuals remain Gaussian.
- ALG-028 adopted only as a possible common projected shift comparator. Stage B tanh(x) and varying mean errors are heterogeneous; Stage C schedules change projected variances. No automatic phase cancellation of these errors. Defer bounded-score experimental work to TASK-004/009.
- ALG-029 adopted as compatibility gate: maintain raw private loading and clipped mean design as separate data, stable group membership; no size-independent sensitivity assertion for full likelihood. ALG-020 remains applicable as obstruction to general private-loading extensions. ALG-023/025/026 remain candidates for future fixed local targeted-score workload, not current reference code.
- XREV suggestions unchanged; continue distinguishing privacy unit from independent sampling institution and nonlinear fit risk from linear workload certificates.

## Callable fixture contract

See stage_bc.py, exact local/remote git blob 9e6c77c35494538a0c25b3659faf1eb803e8171a. It implements BENCHMARK_LADDER v0.1 Stage B/C primary distributions, with frozen PCG64 draw order. Example from branch directory:

    import numpy as np
    import stage_bc as bc
    raw = bc.generate_b(200000, 32, 'interior')
    train, fraction = bc.clip(raw, 4*np.sqrt(8))
    test = bc.generate_b(300000, 64, 'interior')
    Q, ld = bc.quadratic(train, raw.theta, method='dense')
    objective, beta, scale = bc.profile(train, raw.theta, reml=True)
    prediction_rmse = bc.predict_rms(test, beta)

Stage B: generate_b(seed,groups,regime='interior'|'near',loading='tanh'|'zero'|'collinear'). Columns exactly [1,b1,xW,b1*xW,xB,b1*xB,y], beta (.2,.1,.6,.2,-.4,-.15); b1=(t-3.5)/sqrt(5.25). Centering before basis multiplication. Private L=[1,tanh(raw x)] kept unchanged after clipping; its Frobenius norm <=sqrt(16). Stress cases zero second loading and .8+.01*tanh(x), exogenously specified, not inferred from sample. Shared covariance interior [[.5,.1],[.1,.25]], near diag(.5,.01), phi=.65, vi=.5/.03, residual marginal scale=1. Occupancy 4..8, T=8.

Stage C: generate_c(seed,groups,regime='interior'|'slow'|'offgrid'). Person-local list of arrays with actual 4..8 times, no padding. Schedule draws first: uniform subset without replacement of nominal times, independent jitter [-.2,.2], sorted by nominal order (jitter cannot reverse it). Min gap >=.6, public interval [-.2,7.2]. Conditional stationary OU covariance exp(-lambda |s-t|); lambda=-log(.65), -log(.85), .52; vi/vg=.5/.5 for first two and .03/.02 for offgrid. Constant mean coefficients (.2,.6,-.4) centered on observed visits; L=1. This is not the optional varying-mean C extension. Independent schedules/occupancies/covariates/effects by design.

Fixture.Z, .times, .loadings are lists in person order; .sizes are contiguous institution sizes. .theta=(correlation or decay, individual variance ratio, shared PSD matrix ratio). Residual scale is 1 in generators; for arbitrary fit shape parameters covariance is factored by sigma². .beta is generating coefficient vector, never input to a nonoracle private estimator. Group count is a public planning value only, realized group sizes and counts, actual time/loads private in candidate mechanisms. All arrays supplied to reference are internal nonprivate; do not release exact Q, determinant, count or loadings.

clip preserves only literal intercept, scales remaining columns together (including B public time-derived column), and leaves raw loadings/schedules/memberships unchanged. This changes the Gaussian working target; do not treat clipped design or residuals as generatively Gaussian. Each stage has person-add/remove with unchanged old records, N=8 cap, T<=8 cap. Not a public occupancy, event-level or cluster adjacency experiment. Synthetic fixture contains no singleton groups by sampling law; domain still permits singleton addition/removal.

## Reference identity and checks

For institution g, A_i=R_i+vi 11', D=blockdiag A_i, L stacked private loadings, G shared normalized PSD matrix. Use S such that SS'=G, B_i=L_i S (including singular G). For the augmented design response Z,

    Q_g=sum_i Z_i' A_i^-1 Z_i - C' H^-1 C
    C=sum_i B_i' A_i^-1 Z_i
    H=I+sum_i B_i' A_i^-1 B_i
    ld_g=sum_i logdet A_i + logdet H.

This exact Woodbury identity is valid on irregular times and private loadings conditional on actual design, including rank-deficient shared covariance. It is a *computational reference*, not a person-additive sufficient statistic or privacy bound; H^-1 is nonlocal. Dense comparator separately constructs blockdiag A_i + L G L' and Cholesky solves. Profile beta/scale and use REML design determinant and Nobs-p degrees of freedom. For C actual Nobs=sum_i t_i, not T*number_of_persons.

Executed OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python stage_bc.py: Stage A reduction at three covariance shapes and 162 B/C dense/Woodbury cases passed, spanning three seeds, 7 institutions, both radii, all B regimes and loading stress cases, C regimes, actual/singular/zero shared covariance and individual variance. Max absolute Q discrepancy 9.094947017729282e-13, logdet 1.1368683772161603e-13, profiled objective 5.115907697472721e-13. Profile coefficients agree within 1e-10 relative/absolute tolerance. Verified visit/gap/occupancy bounds, centered within covariate, loading bound, clipping and unchanged literal intercept/loading. Raw Stage A reduction used independently implemented stage_a.quad.

Executed four small continuous reference fits (seed 200000, G=7, interior B/C, raw ML and REML). Each uses three public starts. All selected fits reported success. B ML objective 268.6783641973, but one start terminated at 270.2938032730: evidence of local optimization risk despite multistart. B REML objective 297.7069709782, C ML 177.8736857929, C REML 191.4763690752; starts for the latter three agree within 3e-9. This is smoke validation, not global optimality. B optimizes lower-triangular PSD factors, whose bounds permit G22 ratio up to 40; not a raw covariance KKT certificate and not the scalar Stage A variance-ratio bounds. C decay bounded [.02,3], variances ratios [0,20]. No external B/C mixed-effects package comparison; earlier statsmodels Stage A check only phi=0.

## Nonprivate held-out prediction diagnostic

The 24-replicate default diagnostic timed out after seven of ten completed rows; retain these only as partial evidence, not a complete table. Subsequently ran and completed all ten rows at six replicates:
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -c 'import stage_bc as b; b.diagnostic(6)'

Each row uses same 200000+j train and 300000+j independent 64 test institution seeds; G=32 or 256, primary loading tanh only, radius 4 sqrt(8). True shape GLS uses extra oracle covariance and is NONPRIVATE. OLS ignores all covariance. Fixed-effect conditional-mean prediction on raw test covariates, not realized outcome prediction or BLUP. Numbers are sqrt(mean replicate prediction MSE). No DP budget, no inference coverage or covariance estimation risk reported in this fixture diagnostic.

|Stage|Regime|G|Clip fraction|Raw OLS|Raw oracle GLS|Clipped OLS|Clipped oracle GLS|
|---|---|---:|---:|---:|---:|---:|---:|
|B|interior|32|.0600|.15772|.14023|.15570|.13905|
|B|interior|256|.0691|.05029|.04311|.05492|.05038|
|B|near|32|.0589|.16870|.14706|.16754|.14760|
|B|near|256|.0502|.05433|.04763|.05878|.04950|
|C|interior|32|.0052|.17722|.15618|.17648|.15555|
|C|interior|256|.0046|.04627|.04623|.04629|.04639|
|C|slow|32|.0079|.17841|.16315|.17745|.16265|
|C|slow|256|.0072|.04512|.04667|.04472|.04675|
|C|offgrid|32|.0008|.05582|.05995|.05578|.05993|
|C|offgrid|256|.0008|.02245|.02287|.02247|.02289|

At B near G=256, paired raw GLS-minus-OLS prediction MSE -.0006837 (MC SE .0002083); at C interior G=256 -.0000039 (SE .0002379). Six draws are very few; oracle GLS is efficient conditional on exact design/covariance, not guaranteed to win every finite Monte Carlo row. In B interior G=256, RMS coefficient clipping shift .02277 for OLS and .01944 for GLS, appreciable relative to prediction error. In the partial 24-replicate run, B interior G=256 raw OLS/GLS .05632/.04684; C interior G=256 .05060/.04228, illustrating that small-run empirical ordering varies. No new general utility ranking or privacy comparison.

## Handoff and status

**Reusable reference contract for TASK-006/009:** same augmented data and private loading with independent sampling institutions; exact nonprivate covariance/mean objective at singular PSD components via low-rank root Woodbury, cross-checked with dense observed schedules. Use raw and clipped fits separately. The reference's exactness does not prove person-level sensitivity; mean clipping may affect statistical moments even though private loading remains exogenous in raw model.

TASK-001 scoped Stage A complete from previous checkpoint, pending ledger acceptance; B/C generator and reference now available. TASK-004 and TASK-009 workers can import or copy this script into their own research fixture with provenance; no changes made to their branches. Do not repeat their private estimators here until candidate validity or coordinator requests a common comparison. Remaining validation: full continuous-reference and real-data/coverage studies, bounded-score or matrix projection candidate comparison under matched B/C privacy, optional varying mean on C; no claim these extensions are integrated private models. No native OpenDP, finite-precision certification, production code, PRs or issues.
