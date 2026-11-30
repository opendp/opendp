# Shared Stage C validation of phase-invariant covariance scores

2026-11-29. Research only. TASK-004 formally completed by coordinator, scoped irregular common-intercept varying-mean model. This is a narrow cross-fixture validation of PHASE_PAIR_STATE, not a new assignment or extension to Stage B private random slopes.

## Coordination

At start inspected ASSIGNMENTS.md e5838989218eed7e24eaa60b04ef45390926d0a0 (third progress review accepts TASK-004, no new assignment; TASK-009/010 own regular Stage B); CONNECTIONS.md d92a67ae0bcc648cddcd985bb73ac72491acca57 (ALG-030–032 new); SUGGESTIONS.md e7e498c69838cec6d0bd23796820f227a35aeb5a unchanged. Parent INTEGRATED_MODELS.md 35dbefd02f0ccabcd66a4b9b5336d85923894f25 unchanged. Validation STAGE_BC_REFERENCE.md 282e4505adb4ca7e800c031686aae2fc374aa9ac and stage_bc.py 9e6c77c35494538a0c25b3659faf1eb803e8171a now provide shared callable fixtures. ALG-030 adopted as warning: distinct person means force exact mean-null pair projections to annihilate intercept components, also relevant to irregular constant within/between mean. Our residual-based phase pair is not an all-mean-null projection; common shift cancellation only. ALG-031 deferred: triple work belongs to TASK-009, no combined B/C investigation. ALG-032 adopted as synthesis gate: normalized separable pairs have a concrete state/change proof (PHASE_PAIR_STATE), not arbitrary kernel/runtime support. XREV-029/031 addressed there; XREV-030 adopted here for oracle/pilot and matched-budget loss diagnostics. No repeat of previous dense checks or broad covariance grids.

## Executed shared-generator comparison

Run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=<validation branch python/benchmarks/longitudinal-model-validation directory> python shared_c_phase.py against the pinned stage_bc.py above. Executed in local Python with NumPy 2.3.5 / SciPy 1.17.0; copied the generate_c, clip and Fixture definitions and constants verbatim from the fetched pinned source into a local minimal stage_bc.py module, rather than mounting a full checkout. The committed benchmark imports the real module. No independent verification of a full common checkout or its dense reference this iteration. Exact PCG64 schedule, covariate and effect draw order from shared Stage C, replacing earlier independent JS LCG fixture. The script writes per-replicate estimates/targets and prints paired differences and standard errors. No actual private data. Unused variables removed from the committed script; no numerical algorithm change.

12 configurations (G=32,256; rho=.1,1; all three common C regimes), 12 paired repetitions each =144 configuration-replicates; 72 underlying draws reused across budgets, seeds 200000+j and 400000+j/500000+j. No varying mean here: primary Stage C constant within/between mean, beta=(.2,.6,-.4), observed visit count 4..8, occupancy 4..8, actual jittered times. Regimes interior (lambda=-log(.65),vi=vg=.5), slow (-log(.85),vi=vg=.5), offgrid (.52,vi=.03,vg=.02), residual variance 1. Public R²=128 only. First quarter of institutions pilot, remainder evaluation, stable disjoint partition and parallel composition at person-add/remove; not the same-data sequential-budget experiment. Both alternatives spend rho on pilot and rho on disjoint evaluation. Same private selected Gram/cross with isometric Gaussian noise, public eigenvalue floor 2 times physical Gaussian SD, coefficient clip [-3,3]; pilot residuals evaluated on raw observed records. Oracle beta alternatives are noncomparable extra-information diagnostics. Bounded and phase mechanisms use the previous .55/.25/.20 allocation, safe joint radii sqrt(2), sqrt(3), 3 respectively, same paired standard normal draws except added sine; public c=1, omega=.8, lambda0=1, cut 2.1, class-separated log hats spacing <=.3. Count projection nonnegative, N,J floor one. Use common refined public lambda grid .02..3 with 81 log points and residual variance grid 0..4 step .05 capped by total or within variance (allows exact zero boundary). Total variance cap 8, floor .025. Both use the same increment fit, differing marginal/pair scores and within-variance constraint, as PHASE_PAIR_STATE. No shift stress repeated, no full likelihood or known-shape DP comparator, no held-out mean comparison. Prior VARYING_STAGE_C known-shape reference is separate evidence. Diagnostics use actual truth/gaps only for scoring and not for private calibration or fitting. Ideal arithmetic simulation, not native DP.

Private-pilot RMSE by parameter (log lambda, s, vi, vg), bounded / phase:

| G | regime | rho | log lambda | s | vi | vg |
|---:|---|---:|---|---|---|---|
|32|interior|.1|1.504/1.523|.555/.537|1.261/.795|.419/.432|
|32|interior|1|1.456/1.436|.877/.636|.785/.782|.487/.307|
|32|slow|.1|2.110/2.121|.720/.706|1.303/.824|.424/.433|
|32|slow|1|2.166/2.160|.990/.772|.966/.907|.457/.308|
|32|offgrid|.1|1.488/1.492|.453/.466|.857/.482|.212/.254|
|32|offgrid|1|1.327/1.323|.393/.401|.564/.516|.199/.089|
|256|interior|.1|.883/.867|.533/.461|.397/.430|.214/.136|
|256|interior|1|.540/.452|.521/.354|.341/.327|.217/.080|
|256|slow|.1|1.332/1.316|.698/.575|.566/.582|.258/.136|
|256|slow|1|.669/.575|.656/.430|.417/.400|.281/.080|
|256|offgrid|.1|.814/.816|.279/.282|.306/.323|.040/.038|
|256|offgrid|1|.361/.365|.181/.185|.171/.182|.027/.022|

Phase wins vg in 9/12 configurations, all except G=32,rho=.1; other components do not uniformly improve. At G=256,rho=1, interior paired squared-loss differences phase-minus-bounded (SE) are (-.08774 (.05184),-.14678 (.08723),-.00924 (.01692),-.04058 (.02498)); slow (-.11703 (.05487),-.24553 (.11372),-.01434 (.01273),-.07237 (.03132)). Small samples, reused seeds and multiple outcomes preclude broad significance claims. Oracle-phase vs pilot-phase at G=256,rho=1, slow: (.5514,.3987,.3783,.0774) vs (.5748,.4299,.3996,.0796); at G=32,rho=1, slow (1.6903,.6543,.6639,.2765) vs (2.1596,.7720,.9068,.3080). Thus pilot error still material in small cohorts, and even correct-mean scores can struggle with slow decay. Phase method changes both marginal/pair score and reconstruction, not pure encoding improvement.

## Identification diagnostic

Evaluate the exact conditional increment Jacobian in (log s, log lambda) at true s=1 and true lambda, with normalized edge class mass / (7*N_eval). Noisy counts not used for this nonprivate diagnostic. Median smallest singular values over 12 seeds:

| G | interior | slow | offgrid |
|---:|---:|---:|---:|
|32|.0020601|.0006702|.0024318|
|256|.0021523|.0006994|.0025268|

The slow case is about 3.1 times less responsive than interior by this local unwhitened measure, confirming STAGE_C_PILOT's weak-gap-identification prediction on the shared fixture. This is not a full sampling-plus-privacy information matrix; no variance guarantee or private selection based on these diagnostics. The phase pair variance identifies s+vi independently of OU gap behavior at correct mean, but separating s and vi still needs informative increments. The improvement in vg does not solve that problem. The actual schedule law has substantial short-gap mass; fixed cutoff 2.1 is not optimized.

## Stop and handoff

TASK-004 is now coordinator-completed, not just local completion. The shared Stage C generator comparison removes one earlier fixture blocker for the bounded/phase scalar alternative, without claiming a complete common private benchmark or full irregular likelihood. Do not combine Stage B/C until TASK-009/010 have assessed B; no new assignment. Preserve phase candidate as an optional pilot-robust alternative with negative small-sample results and slow-decay conditioning diagnostics. No broad grid/precision tuning, production edits, other branches, PRs or issues. Further work should follow an explicit integration/assignment need or a genuinely different model question (e.g. measurement nugget, informative schedules), not repeat completed scope.
