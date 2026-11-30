# Incremental review log

2026-11-28 initial pass. Exact heads observed; subsequent passes should compare against these, not reread unchanged material. "Reviewed" below means the specified documents, not the entire branch or its code.

| Branch | Head observed | Material inspected / status |
|---|---|---|
| wishart-literature-benchmarks | f8f11a21cf879499f1197b40c73f939349f72bdb | DESIGN_FRONTIER.md, gaussian-mixed-effects/MAJORIZATION.md; initial foundation review; underlying proofs and code not comprehensively reviewed |
| time-series-moment-benchmarks | b5b569df5f7fe8f47852c9ebe8601969f14e8fc3 | time-series-moments/README.md, coordinate-scores/README.md, compact-scores/README.md; sharpened lag-only result |
| glm-moment-benchmarks | 209b57682fe2d30194b3aea519c156fda55bfbfd | glm/THEORY.md initial excerpt; parity, slack and dimension; remaining harmonic/weighted studies pending |
| survival-regression-benchmarks | 188f3dfee84db1ca06cbd574d115df35efa50ab8 | survival/GEOMETRY.md initial excerpt; endpoints and saturation; workload and interval studies pending |
| structured-sparse-regression-benchmarks | 0e49c1921671ddae9122d9acc925407beb2b7b0d | structured-sparse/GEOMETRY.md initial excerpt; quotient, categorical incidence; contrasts pending |
| semiparametric-causal-benchmarks | a24213d2d45c2640c018d8b309db02663f1fb193 | semiparametric-causal/README.md initial excerpt; nuisance remainder, fold accounting, deficit geometry; remaining sections pending |
| panel-fixed-effects-benchmarks | 432d8745f09a60a346b4fe87db825d11d1d6921e | head only; not reviewed |
| robust-quantile-regression-benchmarks | f8f11a21cf879499f1197b40c73f939349f72bdb | same observed head as Wishart; no separate content reviewed |

Weighted-survey-regression-benchmarks and generalized-mixed-effects-benchmarks were not returned in the initial benchmark branch search; existence not conclusively checked. Literature pointers in THEORY.md. No numerical benchmarks or native integration tests run; initial results are analytical. No changes to other branches. Review branch starts from main (4549351bcd3a877412d8b6fdf41500372d241705) to keep independent notes isolated from evolving research stacks.

## Second pass — 2026-11-28

| Branch | Head observed | Changes / coverage |
|---|---|---|
| glm-moment-benchmarks | 216970fa1db5a624c68ab61407aaff23d4ff2a35 | REVIEW.md reviewed; sharp trace boundary and radial generalization; harmonic/weighted revisions not reviewed |
| panel-fixed-effects-benchmarks | d226cc8bb0ade9ee31e12ed0767529a572f9c7ee | README.md and BLOCK_INNOVATIONS.md reviewed; explicit user-block formula and local workload gap; benchmark code not reviewed |
| semiparametric-causal-benchmarks | 9bc3de85bd819d36f06ed428e8d27f8d42e3016c | README.md relevant sections and SCORE_VARIANCE.md reviewed; latest reuse.mjs identified, not inspected; added inference note |
| robust-quantile-regression-benchmarks | 92ef739fdb84e8c69be3bff4a87c475d439b5e72 | python/benchmarks/robust-quantile-regression/README.md reviewed; local_comparison.py identified, not inspected |
| survival-regression-benchmarks | 188f3dfee84db1ca06cbd574d115df35efa50ab8 | unchanged head; WORKLOAD.md newly reviewed, existing certificate and tree/GLS reversal |
| wishart-literature-benchmarks | f8f11a21cf879499f1197b40c73f939349f72bdb | unchanged; no additional review |
| time-series-moment-benchmarks | b5b569df5f7fe8f47852c9ebe8601969f14e8fc3 | unchanged; no additional review |
| structured-sparse-regression-benchmarks | 0e49c1921671ddae9122d9acc925407beb2b7b0d | unchanged; no additional review |

Direct ref checks for weighted-survey-regression-benchmarks and generalized-mixed-effects-benchmarks returned 404; not available under those names at this checkpoint. No confirmed mathematical defects found in reviewed material. Added two analytical notes; one independently checked by 500,000 paired simulated Gaussian draws, no native tests. No other branch modified.

## Third pass — 2026-11-28

| Branch | Head observed | Coverage |
|---|---|---|
| survival-regression-benchmarks | 91838155deb99d3bcd99610175f9d72c082d4171 | REVIEW.md reviewed; exposure/optimization changes identified, not independently reviewed |
| glm-moment-benchmarks | 9b718aaf22c9b2172218de09819e4a49ed89af58 | LOCAL.md inspected; radius/harmonic changes and code not fully reviewed |
| panel-fixed-effects-benchmarks | 0099f6775c2656b60160cc334f5970b83c1a6b3d | README index and file list inspected; FIXED_OCCUPANCY and PERSON_ADDITION not yet reviewed |
| robust-quantile-regression-benchmarks | 15900eb8cc842b512c5c8af0ba24b0c9705001e2 | head and residual_moments.py identified; no substantive review of new code |
| semiparametric-causal-benchmarks | 58cc320ddc636f08965f554a91d2a8f1b41901c0 | head and ate.mjs identified; no substantive review of new code |
| wishart-literature-benchmarks | f8f11a21cf879499f1197b40c73f939349f72bdb | unchanged |
| time-series-moment-benchmarks | b5b569df5f7fe8f47852c9ebe8601969f14e8fc3 | unchanged |
| structured-sparse-regression-benchmarks | 0e49c1921671ddae9122d9acc925407beb2b7b0d | unchanged |

Weighted survey and generalized mixed-effects branch refs again returned 404. Added independent PSD reconstruction theory and 20,000 paired draws per dimension (36 cells); reran previous two-bin check with 500,000 paired draws and reproduced the recorded results. No native tests, no other branch modified, no confirmed defects in reviewed material. Literature connection to statistical dimension and trace-aware private covariance cited in note. Prioritize substantive independent research, not catching every moving head.

## Fourth pass — 2026-11-28

| Branch | Head observed | Coverage |
|---|---|---|
| glm-moment-benchmarks | 1891cc8aba4d308c78474e973e93ba714f31a590 | INFERENCE.md inspected; new Poisson work and implementation not reviewed |
| survival-regression-benchmarks | a5b1efe7e6599e054ac6e6ded089bef04993dbc3 | INFERENCE.md inspected; other new notes and code not reviewed |
| panel-fixed-effects-benchmarks | 8a3b79ac37b00ef90207d66f00e569a2d420a64f | head and cohort-time checkpoint title observed, no further review |
| robust-quantile-regression-benchmarks | aebde70dc887c2668b10ff3e97979713474a733e | head and joint scale checkpoint title observed, no further review |
| semiparametric-causal-benchmarks | c484c25c0ceadf1646c2ca0e8ebcd87c1939cbe2 | head and inference refinement title observed, code not reviewed |
| wishart-literature-benchmarks | f8f11a21cf879499f1197b40c73f939349f72bdb | unchanged; gaussian-iv-gmm and iv-adaptive README inference sections newly reviewed |
| time-series-moment-benchmarks | b5b569df5f7fe8f47852c9ebe8601969f14e8fc3 | unchanged |
| structured-sparse-regression-benchmarks | 0e49c1921671ddae9122d9acc925407beb2b7b0d | unchanged |

Weighted survey and generalized mixed-effects refs again returned 404. Executed bounded Bernoulli confidence-length calculations, eight configurations, no simulation or native integration. Re-executed previous PSD reconstruction and two-bin experiments; values matched recorded precision. No confirmed mathematical defects found in inspected material. Per user direction, append a new commit for this and future research passes rather than amending; this exception applies only to the review branch. No sibling branches modified.

## Fifth pass — 2026-11-28

User revised reviewer mission: library design, cross-branch generalizations and facilitating collaboration, with independent experiments secondary. New commit per pass remains the workflow.

| Branch | Head observed | Coverage |
|---|---|---|
| wishart-literature-benchmarks | f8f11a21cf879499f1197b40c73f939349f72bdb | NumPy _make_np_moments and multivariate-encoding/native.py inspected |
| regression-structured-wishart | 38db4dfb2eb316295e98ba183259fc25d45b0c92 | regression constructor excerpt inspected |
| pca-structured-wishart | 0b8d9506f0e75460de0fb3e73bf7bb81118841db | head and changed paths only |
| certified-wishart | 20c4aa0b2a116984b2d8c6d62f54103280c64294 | head and changed paths only |
| joint-agg-moments | 1556d06541a978e19c8fe71ce5216151c0d3ae7f | group_by/workload.rs excerpt inspected; experimental branch |
| gaussian-information-extensions | 68f1ede84b64f0e2dd35f8a1b1a60bb75f7607fb | newly discovered, README sections 1–3 inspected |
| glm-moment-benchmarks | 425e296c5a171a0c79705b4ea1c7c3696e49d3bf | TILT.md inspected; earlier LOCAL/INFERENCE findings reused |
| robust-quantile-regression-benchmarks | cf2dbdcd0d4f227b01b0e7e884fa7dbee22983fb | README checkpoint index and prior geometry inspected; linked new proofs not individually reviewed |
| panel-fixed-effects-benchmarks | f56c91c83e855b7e45c3ae702673eaa250f3609b | README excerpt and cluster checkpoint title inspected; new detailed proof not reviewed |
| semiparametric-causal-benchmarks | 45f11c5d80f7dda33f0b76b1047e874f2e1c7322 | head and joint.mjs title observed; reuse earlier reviewed notes |
| survival-regression-benchmarks | a5b1efe7e6599e054ac6e6ded089bef04993dbc3 | unchanged; reuse earlier reviewed notes |
| time-series-moment-benchmarks | b5b569df5f7fe8f47852c9ebe8601969f14e8fc3 | unchanged |
| structured-sparse-regression-benchmarks | 0e49c1921671ddae9122d9acc925407beb2b7b0d | unchanged |

Weighted survey and generalized mixed-effects refs still 404. Some earlier sklearn file paths were absent at the Wishart head; used explicit regression-structured-wishart reference instead. Added LIBRARY_DESIGN and XREV-008–011. No experiments, native tests, production code or sibling branch changes. No comprehensive audit of implementation/numerics; design directions provisional. No confirmed mathematical defect asserted.

## Sixth pass — 2026-11-28

| Branch | Head observed | Coverage |
|---|---|---|
| pca-joint-moments | 12847133e54895cd2415ceb468add1fef5b83ad7 | NumPy _make_np_moments and PCA constructor excerpt inspected |
| linear-regression-weighted-moments | 5c5a6d623147a15b2dd300a82886eb23618a452c | NumPy _make_np_moments and regression constructor inspected |
| pca-structured-wishart | 0b8d9506f0e75460de0fb3e73bf7bb81118841db | decomposition2 trace-aware Gaussian path inspected |
| regression-structured-wishart | 38db4dfb2eb316295e98ba183259fc25d45b0c92 | NumPy Wishart moment helper inspected; prior regression excerpt reused |
| wishart-literature-benchmarks | f8f11a21cf879499f1197b40c73f939349f72bdb | multivariate encoding.py inspected; prior native adapter and NumPy notes reused |
| glm-moment-benchmarks | 29c55b866cdbaac4fe5212f00541dbe26186dcf2 | LOCAL_EXTENSION.md excerpt inspected; XREV-008/009/010 response |
| survival-regression-benchmarks | 0999fd45d935bd6ec50fea3ffacced6a2adcf91b | ROBUST_INFERENCE.md excerpt inspected |
| robust-quantile-regression-benchmarks | f755a4832ba7410b5c0bdd504e5dbb6b33934a51 | README checkpoint index inspected; detailed quantile-identification proof not independently reviewed |
| panel-fixed-effects-benchmarks | bdab8cc95ad1a8f2686ae6bf15f8f4bd2ce80d2e | head/title only |
| semiparametric-causal-benchmarks | 4626b32719edf5cde170df7eb7a3c583d8099832 | head/title only |
| gaussian-information-extensions | 68f1ede84b64f0e2dd35f8a1b1a60bb75f7607fb | unchanged |
| time-series-moment-benchmarks | b5b569df5f7fe8f47852c9ebe8601969f14e8fc3 | unchanged |
| structured-sparse-regression-benchmarks | 0e49c1921671ddae9122d9acc925407beb2b7b0d | unchanged |

Added QUADRATIC_CONSOLIDATION.md and XREV-012/013. No experiments or native tests. No production modifications. Branch ancestry and numerical implementation not yet audited, so consolidation stages are conditional. No confirmed mathematical defect asserted. No other branch modified.

## Seventh pass — 2026-11-28

User requested refining specific domain, metric and transformation abstractions, with attention to Polars truncation and a general moment grammar. Reopened main 4549351bcd3a877412d8b6fdf41500372d241705 sources: sklearn _domains/_estimator, context.py, NumPy domain and SSCP definitions, Polars Python Bound/Margin/truncation, Rust metrics/polars/mod.rs, metrics/ffi.rs, make_stable_lazyframe/mod.rs and truncate/mod.rs. Main _make_np_svec path absent; the symmetric-vector implementation is on experimental branches previously inspected. No source change. Heads observed (new research content not independently reviewed in this pass): GLM 7426e036896eab04265b4f0ca2c30520b4c10dce; survival a5ae2de419bdc7a74086e54efc9c20990ce2b5eb; robust 3b6b8958038c20c6315adcde8a43fb36e545da11; panel 94fd3e5b7431f3d42883df368128e1f27491fe13; causal 2a6d95f1c1251d03bed0e276465e734d9ade932a. Wishart, time-series, sparse and information-extension heads unchanged from sixth pass.

Added NUMERICAL_ABSTRACTIONS.md with design analysis, elementary sensitivity reduction/certificate and Max-Cut barrier; XREV-014–016. No experiment, tests, code, other branch modifications or claims of production numerical soundness. Proposed domain shape, bridge and grammar remain decisions for review; actual FFI and extrinsic-domain integration not implemented. No new commit amendment.

## Eighth pass — 2026-11-29

User requested research on symmetry-reduced elliptic Gaussian mechanisms. Reopened opendp-models main 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa _moments/__init__.py and gaussian.py; confirmed fixed-size partitions and local/pooled Gram deficit encoding now implemented, superseding the prior ce68c1e baseline. Reopened THEORY.md, gaussian-information-extensions README at 68f1ede84b64f0e2dd35f8a1b1a60bb75f7607fb and multivariate-encoding README at f8f11a21cf879499f1197b40c73f939349f72bdb. Added PARTITIONED_GAUSSIAN.md and XREV-017: pooled mass precision, maximality, symmetry-reduced oracle and codec design. 60,000 sampled soft-pair checks of the equal-weight design and exact corner checks passed; no native tests, oracle numerical validation or estimator benchmark. Literature abstracts verified, novelty not assessed. No production or sibling changes. This is a completed research checkpoint, not an intermediate API design.

## Ninth pass — 2026-11-29

Reopened opendp-models main 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa gaussian.py, existing IV and balanced mixed-effects notes at wishart-literature-benchmarks f8f11a21cf879499f1197b40c73f939349f72bdb and prior review notes. Added MULTIBLOCK_GAUSSIAN.md and XREV-018 with exact star trace amplification and contact certificate, common selected-block addition and replacement energy forms, and symmetry completeness. Executed 160,000 sampled star changes, 300,000 sampled prior partition quartic checks and deterministic binary-corner diagnostics (details in note). No native tests, model benchmarks, production code, or sibling branch changes. Completed research checkpoint; no intermediate API decisions committed.

## Tenth pass — 2026-11-29

Reopened opendp-models main 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa _moments/_grouped.py and panel/__init__.py, mixed-effects replacement, row replacement, user addition, unequal/unbounded notes at f8f11a21cf879499f1197b40c73f939349f72bdb. Added WITHIN_BETWEEN_GAUSSIAN.md and XREV-019 with exact two-mode unnormalized scatter covariance family, copy-isotropic optimum, product-ball selected extension and scope constraints. Executed 120,000 sampled common-ball/rectangular diagnostic checks, all passed, plus direct covariance evaluation. No native tests, model utility benchmarks, production changes or sibling modifications. Research checkpoint only.

## Eleventh pass — 2026-11-29

Reopened opendp-models main 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa gaussian.py; reused previously inspected unequal-group and partition notes. Added COMMON_ROTATION_GAUSSIAN.md and XREV-020: complete common-rotation family, exact polynomial oracle, closed-form pooled/contrast vector loss allocation and unequal-knot scope. Executed one million sampled changes across 500 randomized configurations and direct reconstruction checks (seed 1729; details in note). No native tests, model benchmarks, production edits, or other branch changes. Completed research checkpoint.

## Twelfth pass — 2026-11-29

Reopened THEORY.md, PSD_RECONSTRUCTION.md, MULTIBLOCK_GAUSSIAN.md and opendp-models 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa gaussian.py, linear regression constructor and IV constructor. Added STAR_WORKLOAD_GAUSSIAN.md and XREV-021: closed-form exact addition allocation, angular lower bound and near-optimal replacement allocation, public ridge score objective and comparison to current trace-aware no-intercept default. Executed local NumPy/SciPy diagnostics of 500 configurations and 500,000 sampled feasible changes; reproducible code and results in note. No native tests, estimator benchmarks, production edits or sibling branch changes. Completed research checkpoint.

## Thirteenth pass — 2026-11-29

Reopened STAR_WORKLOAD_GAUSSIAN.md and current opendp-models 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa linear regression constructor; reused gaussian.py inspected at the same head. Added INTERCEPT_WORKLOAD_GAUSSIAN.md and XREV-022: private mass/deficit direct encoding, invariant intercept score proxy, global gap bound and exact scalar dual for addition/removal. Executed local NumPy/SciPy diagnostics on 500 configurations and 500,000 sampled contributions (seed 82915), all passed; reproducible code in note. No model benchmarks, native tests, production edits or sibling branch changes. Completed research checkpoint.

## Fourteenth pass — 2026-11-29

Reopened INTERCEPT_WORKLOAD_GAUSSIAN.md and opendp-models 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa regression constructor. Added INTERCEPT_REPLACEMENT_GAUSSIAN.md and XREV-023: exact angular replacement reduction, public/private mass near-optimality, candidate-independent witness lower bounds and comparisons with current trace-aware default. Executed 100 randomized configurations and 100,000 sampled changes, all sensitivity checks passed; numerical optimizer status non-success in 12 configurations, but rescaling and witness lower bounds yielded tight diagnostic gaps. No native tests, estimator benchmarks, production changes or sibling branch modifications. Completed research checkpoint.

## Fifteenth pass — 2026-11-29

Reopened STAR_WORKLOAD_GAUSSIAN.md and INTERCEPT_REPLACEMENT_GAUSSIAN.md; confirmed opendp-models main unchanged at 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa, reused exact-head constructor review. Added ROBUST_WORKLOAD_GAUSSIAN.md and XREV-024: finite-ray regret reduction, no-intercept default justification, factor-two intercept guarantee and numerical comparisons. Executed local NumPy/SciPy diagnostics: 2,000 dimension/mass configurations and 100,000 sampled changes, plus ten three-ray minimax numerical comparisons. All sampled bounds passed. No actual estimator fits, native tests, production edits or sibling changes. Research checkpoint only.

## Sixteenth pass — 2026-11-29

Refetched opendp-models 66510c8aeee63ab087da68ca7797ffa3ecacba3a gaussian.py, linear regression and quadratic solver; pooled mass and one-sided general energy support now present. Reopened ROBUST_WORKLOAD_GAUSSIAN. Added ROBUST_REGRESSION_VALIDATION.md, reproducible benchmark and XREV-025: coefficient-free addition score bound and paired nonlinear fit comparisons. Executed 10,000 dimension checks and 384 configurations with 24 paired trials (18,432 simulated private fits). Prediction/slopes typically improve, intercepts typically worsen; no default-change recommendation. No native tests, real data, production edits or sibling changes. Completed research checkpoint.

## Seventeenth pass — 2026-11-29

Confirmed opendp-models head 66510c8aeee63ab087da68ca7797ffa3ecacba3a unchanged; reopened prior robust benchmark. Added PUBLIC_REGRESSION_VALIDATION.md, reproducible public-data benchmark and XREV-026. Executed locally on diabetes/fair/statecrime, 108 configurations and 100 paired draws, 21,600 simulated releases and 43,200 fits. Radius stratification reverses normalized robust advantage; centered reconstruction does not consistently improve utility. No production changes, native tests, sibling modifications or finite-precision claims. Completed research checkpoint.
