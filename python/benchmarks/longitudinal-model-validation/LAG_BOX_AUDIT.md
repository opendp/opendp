# Stage B box-constrained lag reconstruction audit

2026-11-29. Research-only same-release postprocessing check, requested in sixth coordination review. TASK-010 formally completed (scoped); TASK-011 accepted for validation execution after parent specification. No new Stage B mechanism or change to historical benchmark.

## Coordination at iteration start

- ASSIGNMENTS.md blob 39cc043fa33df8d42a7f4754ea1d6a40695d376d. Sixth review accepts TASK-010 and requests small exact lag-box correction/impact check, without reopening assignment. TASK-011 P0 is sequential: structured-longitudinal-moments lead specification/review, validation fixture and small paired execution AFTER spec. Parent has not yet published combined-model specification; compare branch against algebra returns ACCUMULATION_REVIEW.md, INTEGRATED_MODELS.md, STAGE_B_REVIEW.md only, including on recheck after audit. Do not duplicate parent specification or independently choose its combined gap/fixture contract.
- CONNECTIONS.md blob fe627ea6faa174d75a141a6dc3dce8804c274bb9, new ALG-033–040. ALG-033/034 relevant to scalar cluster inference, defer to TASK-007 owner; no same-data-pilot or general inference transfer. ALG-035 acknowledged as scoped completion and preservation of compact baseline. ALG-036 adopted as exact ordinary pair-scatter reshuffle, not a privacy calibration by itself. ALG-037 adopted for the future PSD cross-design block, not signed response pair atoms; ALG-038 deferred as optional noise-law comparison, no nonlinear fit dominance asserted. ALG-039/040 adopted as starting candidate for TASK-011 subject to parent-reviewed fixture/spec: actual variable visit count, two separated positive gap classes, private loading-difference moments and gap hats, selected conditional covariance equations before clipping, safe eight-block calibration. No exact finite linear gap dictionary claim for continuous rates. No new representation optimization needed.
- SUGGESTIONS.md blob e7e498c69838cec6d0bd23796820f227a35aeb5a unchanged through XREV-031. XREV-030 advanced by same-noisy-release reconstruction audit; XREV-031 unchanged, not a numerical DP proof.
- Parent STAGE_B_REVIEW.md blob baf02f819aaa610a896d7ea081b70234b3e465b3; INTEGRATED_MODELS.md blob 35dbefd02f0ccabcd66a4b9b5336d85923894f25. Compression STAGE_B_INTEGRATION.md blob 4e238b9d118188837ef9a5446a5103cc210d4535; algebra IRREGULAR_MATRIX_COMPOSITION.md blob 62395123526b007bb3ec59f1f226cfc631abe6fe. Parent review correctly identifies omission of upper edges in the historical heuristic; compression spec supplies exact enumeration. No mathematical conflict with earlier privacy proof.

## Exact small decoder

For fixed public phi, let f=(1,phi,phi^2), c the noisy corrected marginal lag vector in physical units. Minimize ||c-s f-v 1||^2 with both s,v in [0,4]. Include unconstrained minimizer only if feasible, then four edges:

- s=0 or 4: v=clip(mean(c-s f),0,4).
- v=0 or 4: s=clip(f'(c-v 1)/(f'f),0,4).

Choose lowest objective across candidates and original 75 phi grid points (-.9 to .95). Corners included; any constrained minimizer is interior or on one edge, and the full-rank interior solution or exact edge optimum suffices. This is exact for the stated public grid and squared loss in ideal arithmetic, not continuous optimal phi or a better statistical weighting. The old clipped heuristic can miss the optimum even at a fixed phi. The parent example c=(5,3,1) also has a difference when optimizing over the entire original phi grid: heuristic (s,phi,v)=(4,.35,.92307692), objective .63477456; exact (4,.4,.92), objective .5504. Keep this as a reconstruction-only test. No new privacy cost because both decoders use identical noisy input.

## Executed impact check

Reproduce in this directory:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python check_lag_box.py

Actually executed with NumPy 2.3.5, SciPy 1.17.0. Forty synthetic stress lag vectors, seed 281, independent scipy.optimize.lsq_linear box solve at all 75 grid points (3,000 fits), exact-enumeration objective agrees within rtol/atol 1e-9. Additional summary on those same stress vectors: 11/40 strictly improved objective compared with historical heuristic. For example c=(12.52005641,7.53519372,4.34588364) heuristic objective 25.79999992 vs exact 22.91039299. These arbitrary stress targets are not representative draws from the statistical fixture.

For empirical impact, reconstruct precisely the original 192 raw-private-pilot global dictionary releases (eight rows x24), same generators, actual physical R, mean and covariance budgets, seeds, noisy counts, ridge, shared covariance projection, lag grid and bounds. Only replace lag decoder; verify independently reproduced old estimate (including shared G) agrees with original fit_global to 1e-12. No separate mean or covariance noise draws for the alternatives. This is a paired simulation of two postprocessors, not two disclosures of private data. No need to rerun projected or bounded estimators, clipped-pilot or oracle variants. Old script untouched. Results: 0/192 parameter changes at 1e-9 threshold; 0/192 objective improvements at 1e-10 threshold. All three component paired MSE differences, SEs and parameter shift RMS are zero in all eight rows. Pooled descriptive RMSE unchanged:

| Component | Historical heuristic | Exact box enumeration |
|---|---:|---:|
| Residual variance | .66009376 | .66009376 |
| AR correlation | 1.02993761 | 1.02993761 |
| Individual variance | .48739479 | .48739479 |

Mean squared lag residual objective across draws is 2.59233056 for both. Shared covariance and mean estimates unchanged by construction. Therefore the upper-edge issue is real, but does not explain the global raw-pilot versus projected estimator utility differences in STAGE_B_COMPARISON. Use exact edge enumeration in future constrained fits; retain historical benchmark with its original explicit heuristic description. No assertion that corrected estimates always have smaller parameter error, even when objective improves.

## TASK-011 next gate

TASK-011 active; acceptance recorded, validation phase gated on parent's reviewed combined specification, not on new work by inactive workers. Existing stage_bc.py accepts list-valued variable-size observations and raw private loadings in its reference; its current person_shape selects OU by stage C label and AR otherwise, so extending the model must select OU explicitly even for rank-two shared covariance. Root-Woodbury can already use singular PSD G and actual visit counts. Preserve the combined fixed-intercept clipping and the raw private design for residual covariance; verify regular and common-loading statistical reductions without assuming identical releases. In execution use the parent's precise public gap regimes, class grids, caps, budget and candidate decoders; separate approximate gap response from identification, mean error and noise. Avoid premature choice of fixture or redoing parent algebra. No new B+C experiment in this checkpoint. No other branches or production code modified, no PR or issue.
