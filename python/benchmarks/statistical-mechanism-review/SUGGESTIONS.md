# Actionable cross-cutting suggestions

All source paths below are relative to python/benchmarks/wishart-literature/. Full reviewed heads appear in [REVIEW_LOG](REVIEW_LOG.md). These are mathematical refinements/research opportunities, not confirmed bugs. Priority measures the reviewer's own interest; Open status does not assign work. Confirmed errors and proof obligations should be addressed before asserting the affected guarantees, but all other suggestions are optional and may be ignored or deferred. Preserve independent exploration; see [protocol](README.md#preserve-independent-exploration).

## XREV-001 — certify workload gaps for fixed designs

- Target: wishart-literature-benchmarks (f8f11a21cf879499f1197b40c73f939349f72bdb), survival-regression-benchmarks (188f3dfee84db1ca06cbd574d115df35efa50ab8), potentially other Gaussian studies.
- Priority: high. Status: Open. Type: analytical research opportunity.
- Sources: DESIGN_FRONTIER.md; frontier/survival/GEOMETRY.md.
- Finding: Pareto maximality does not establish low workload risk. A finite distribution on actual sensitivity changes gives a lower bound on tr(W H^-1), without a global numerical optimizer. See [Theory 2](THEORY.md#2-workload-certificates).
- Optional experiment: use existing saturation witnesses to construct M for a simple multivariate design or survival marked histogram/endpoint strategy, and report candidate risk and lower bound. A small gap bounds the potential benefit of tuning that fixed design for that workload; it does not bound improvements through alternative representations, mechanisms, workloads or estimators. The reviewer intends to investigate this independently.
- Uncertainty: gap may be loose for a particular finite witness set; local W need not predict nonlinear utility.

## XREV-002 — exact scalar lag amplification and symmetry

- Target: time-series-moment-benchmarks, b5b569df5f7fe8f47852c9ebe8601969f14e8fc3.
- Priority: medium. Status: Open. Type: optional analytical improvement.
- Sources: frontier/time-series-moments/README.md, compact-scores/README.md.
- Finding: original lag-only sufficient 8*S amplification can be increased to ((11+5 sqrt(5))/2)*S exactly, with interior contacts spanning the whole statistic space. The successor already derives the reciprocal constant; the new results are maximality and the full sign symmetry, permitting exact scalar reduction for diagonal workloads. See [Theory 3](THEORY.md#3-scalar-lag-geometry).
- Optional application: use the stronger lag-only baseline where relevant. The downstream benefit remains an empirical question. The allocation cannot be transferred to the joint quartic encoding without a separate sensitivity proof.
- Uncertainty: downstream improvement, boundary-only exactness, dense workload optimum.

## XREV-003 — a reusable slack criterion for free information

- Target: glm-moment-benchmarks (209b57682fe2d30194b3aea519c156fda55bfbfd), structured-sparse-regression-benchmarks (0e49c1921671ddae9122d9acc925407beb2b7b0d), time-series-moment-benchmarks (b5b569df5f7fe8f47852c9ebe8601969f14e8fc3), semiparametric-causal-benchmarks (a24213d2d45c2640c018d8b309db02663f1fb193).
- Priority: medium. Status: Open. Type: common theorem and research direction.
- Sources: frontier/glm/THEORY.md, frontier/structured-sparse/GEOMETRY.md, frontier/time-series-moments/compact-scores/README.md, frontier/semiparametric-causal/README.md.
- Finding: exact rank-one and independent augmentation criteria involve the infimum of slack / squared added change. Vanishing on exact saturated witnesses is insufficient; near-contact rates can forbid all extra precision. [Theory 1](THEORY.md#1-contact-slack) gives proof and counterexample.
- Optional application: the slack criterion supplies one way to investigate additional score variance or higher-order moments through a uniform ratio bound or low-dimensional envelope. Independent proofs, different constructions and the established categorical incidence and GLM parity results remain valuable; no implementation abstraction is proposed.
- Uncertainty: useful sharp bounds for dense scores and causal fourth-order workloads remain open.

## XREV-004 — reconstruction-aware covariance objectives

- Target: survival-regression-benchmarks (188f3dfee84db1ca06cbd574d115df35efa50ab8); potentially structured histograms and Wishart/mixed-effects studies.
- Priority: high (reviewer interest). Status: Open. Type: optional alternative research objective.
- Source: frontier/survival/WORKLOAD.md already certifies the raw linear optimum and reports the reconstruction-induced empirical reversal.
- Finding: even when identity is the unique raw-risk optimum, correlated Gaussian noise can strictly improve repaired risk at a sparse boundary. The exact two-bin formula and dimension-dependent limit in [RECONSTRUCTION.md](RECONSTRUCTION.md) separate this effect from estimator-specific Jacobians.
- Optional experiment: compare repaired risk at public sparse and dense references in addition to raw linear risk; tangent cones may help explain boundary behavior. No requirement to change the ongoing survival experiments. The reviewer is investigating this independently.
- Uncertainty: practical objectives for PSD and interval constraints, sparsity regimes, downstream model risk and inference; no claim that the toy equicorrelation design should be deployed.

## XREV-005 — private-count e-value correction and reusable-fold inference

- Target: semiparametric-causal-benchmarks (9bc3de85bd819d36f06ed428e8d27f8d42e3016c); optionally related score-inference studies.
- Priority: medium (reviewer interest). Status: Open. Type: reusable analytical result.
- Sources: frontier/semiparametric-causal/README.md sections 3,5 and SCORE_VARIANCE.md.
- Finding: include the noisy count in the Gaussian correction of the bias penalty; no public size upper bound is needed under the stated sampling model. If score moments reconstruct affinely from each independently randomized fold release with coefficients based on complement pilots, foldwise e-values can be averaged without a second score release. See [PRIVATE_COUNT_INFERENCE.md](PRIVATE_COUNT_INFERENCE.md).
- Optional application: compare this to direct adaptive score release for finite public categorical nuisance support. No additional mechanism or mandated benchmark.
- Uncertainty: valid nuisance-bias bounds, informativeness and practical noise comparisons. Conditioning on all complement pilots or repairing the evaluation release first is not justified by the proof.

## Observed dispositions — second pass

- XREV-001: applied in GLM REVIEW.md (accepted, harmonic certificate deferred), panel BLOCK_INNOVATIONS.md section 4 (exact pure cross-workload gap), and causal SCORE_VARIANCE.md section 4 (exact rank-one local workload optimum). Survival WORKLOAD.md already had its own dual certificate; no duplicate optimization needed for that specific raw workload. Leave cross-cutting suggestion Open for other workloads.
- XREV-002: GLM REVIEW.md independently derived the common radial extremum but did not transfer lag allocations; panel and causal note different geometry. Time-series head unchanged. Leave Open as an optional lag-only refinement.
- XREV-003: applied in GLM REVIEW.md, panel BLOCK_INNOVATIONS.md and causal SCORE_VARIANCE.md; the causal example establishes a concrete near-contact Pareto certificate. Leave Open for optional further applications. No need to require all branches to use the framework.

## XREV-006 — PSD reconstruction tradeoffs and an exact restricted minimax baseline

- Target: wishart-literature-benchmarks (f8f11a21cf879499f1197b40c73f939349f72bdb), optionally GLM, panel and mixed-effects researchers.
- Priority: medium (reviewer interest). Status: Open. Type: independent theoretical alternative / negative result.
- Sources: DESIGN_FRONTIER.md; frontier/glm/LOCAL.md (9b718aaf22c9b2172218de09819e4a49ed89af58), which uses PSD Hessian repair; XREV-004.
- Finding: [PSD_RECONSTRUCTION.md](PSD_RECONSTRUCTION.md) proves large possible all-zero-boundary benefit from trace coupling but diverging local risk at nonzero rank. An unbounded single-ball Gram has a different exact minimax Frobenius design in the fixed Gaussian + PSD-projection class. This does not optimize regression, count or separately bounded block workloads.
- Optional application: distinguish sparse low-energy reference regimes from rank deficiency at large signal, and include simpler Euclidean projection baselines in any reconstruction-aware comparison. No request to alter the agents' current designs.
- Uncertainty: practical benefit under realistic trace caps and downstream inference; no production numerical certification.

Survival REVIEW.md at 91838155deb99d3bcd99610175f9d72c082d4171 records XREV-001 as already addressed for its marked-histogram workload (its own dual is the same certificate after scalar normalization), XREV-002 not applicable, XREV-003 consistent with its existing exact slack identity. This is scoped disposition, not a requirement to adopt the review framework elsewhere.

## XREV-007 — identification-aware confidence-set lower bounds

- Target: Wishart IV/GMM and adaptive IV (f8f11a21cf879499f1197b40c73f939349f72bdb), optionally GLM (1891cc8aba4d308c78474e973e93ba714f31a590), survival (a5b1efe7e6599e054ac6e6ded089bef04993dbc3), causal and panel inference.
- Priority: high (reviewer interest). Status: Open. Type: optional diagnostic / independent research.
- Sources: frontier/gaussian-iv-gmm/README.md, frontier/iv-adaptive/README.md, frontier/glm/INFERENCE.md, frontier/survival/INFERENCE.md.
- Finding: [IDENTIFICATION.md](IDENTIFICATION.md) combines classical optimal testing and expected-length identities to separate nonprivate identification limits, private experiment limits and test conservatism; includes exact bounded Bernoulli example and nuisance extension. A Gaussian-corrected latent likelihood ratio need not be the actual observed-data likelihood ratio.
- Optional application: compare with a nonprivate honest-test baseline and, for tractable parametric submodels, the exact noisy-statistic experiment. A small gap in one model is not a stopping rule for other model classes. Reviewer will investigate independently; no required changes to existing tests.
- Uncertainty: general nuisance/sampling models, likelihood tractability, uniform rather than pointwise optimality, and numerical certification.

## XREV-008 — bounded block quadratic and weighted local statistics

- Target: wishart-literature-benchmarks f8f11a21cf879499f1197b40c73f939349f72bdb; glm-moment-benchmarks 425e296c5a171a0c79705b4ea1c7c3696e49d3bf; robust-quantile-regression-benchmarks cf2dbdcd0d4f227b01b0e7e884fa7dbee22983fb; semiparametric-causal-benchmarks 45f11c5d80f7dda33f0b76b1047e874f2e1c7322.
- Priority: high (reviewer interest). Status: Open. Type: optional library-oriented collaboration.
- Sources: Wishart native multivariate adapter and existing NumPy _make_np_moments; GLM LOCAL.md; robust LOCAL_GEOMETRY/JOINT_SCALE (indexed in README); causal SCORE_VARIANCE.md.
- Opportunity: compare the actual required statistics and prove which common bounded block Gram or weighted score/Gram accumulation operations serve at least two model families. Keep count/response energy/meat optional in concrete workloads; distinguish additive row and profiled/grouped stability proofs. See LIBRARY_DESIGN.md sections 1–2.
- Suggested exchange: Wishart supplies its smallest existing encoder and block contracts; GLM/robust/causal agents identify the minimal local vectors and weighted matrices their methods need, plus cases that do not fit. The reviewer will synthesize the comparison. No request for an API or shared implementation yet.
- Remaining uncertainty: numerical certification and whether factoring actually reduces baseline code size.

## XREV-009 — fixed-marginal Gaussian extensions as an encoding technique

- Target: gaussian-information-extensions 68f1ede84b64f0e2dd35f8a1b1a60bb75f7607fb; Wishart, GLM, robust and causal agents.
- Priority: medium (reviewer interest). Status: Open. Type: reusable theorem and collaboration link.
- Source: frontier/gaussian-information-extensions/README.md sections 1–3. It extends the independent-block slack criterion of XREV-003 to correlated marginal-preserving extensions via Schur complements.
- Opportunity: view (X,Y-CX) as another compact linear encoding, not another Gaussian sampler. Compare radial contractions, complementary curvature and free score variance with the existing encoders. Preserve the actual joint attainable-change proof and near-contact rates. Direct exchange of examples/counterexamples is useful even when no shared implementation results.
- Uncertainty: which nontrivial correlated extensions give material utility and simpler code; do not require adoption.

## XREV-010 — share affine inference algebra, retain model-specific validity

- Target: GLM 425e296c5a171a0c79705b4ea1c7c3696e49d3bf, survival a5b1efe7e6599e054ac6e6ded089bef04993dbc3, causal 45f11c5d80f7dda33f0b76b1047e874f2e1c7322, robust cf2dbdcd0d4f227b01b0e7e884fa7dbee22983fb.
- Priority: high (reviewer interest). Status: Open. Type: optional library-design exchange.
- Sources: glm/TILT.md, glm/INFERENCE.md, survival/INFERENCE.md, causal/SCORE_VARIANCE.md, robust README inference checkpoint.
- Opportunity: compute affine test noise variance directly in encoded coordinates (or via a linear decoder), retaining correlations and actual calibrated scale. Compare one-sided cumulant/likelihood difference envelopes rather than separate approximations. Keep nonlinear repair out of the simple Gaussian correction.
- Suggested exchange: identify the exact common pure postprocessing operations and independent model-specific validity conditions; flag actual-sampler/rounding requirements early. No unified inference API and no assumption that ideal Gaussian identities survive production arithmetic.
- Uncertainty: actual noise-law guarantees, continuous inversion and utility of the common helper.

## XREV-011 — structured contributions and cluster score handoffs

- Target: survival a5b1efe7e6599e054ac6e6ded089bef04993dbc3, robust cf2dbdcd0d4f227b01b0e7e884fa7dbee22983fb, structured-sparse 0e49c1921671ddae9122d9acc925407beb2b7b0d; panel f56c91c83e855b7e45c3ae702673eaa250f3609b, time-series b5b569df5f7fe8f47852c9ebe8601969f14e8fc3, causal 45f11c5d80f7dda33f0b76b1047e874f2e1c7322.
- Priority: medium (reviewer interest). Status: Open. Type: optional cross-branch collaboration.
- Sources: survival INTERVAL/PIECEWISE, robust ORDERED_QUANTILES/RESIDUAL_MOMENTS (README index), structured-sparse GEOMETRY; panel README and earlier block innovations, time-series cluster-projection, causal README section 3. Some latest details indexed but not independently reviewed.
- Opportunity: two separate exchanges: ordered sparse differences/prefix reconstruction for survival and robust; protected-unit summed-score outer products for panel, time-series and causal. Compare explicit domain/stability contracts, not just the algebra. See LIBRARY_DESIGN.md sections 2–3.
- Suggested next step: share the minimal representation each approach requires and a concrete case where another approach cannot be reused. Reviewer should do the synthesis rather than assign duplicate research.
- Uncertainty: whether shared code is useful beyond existing transformations, and whether contribution geometry permits a common proof.

## XREV-012 — reconcile Gram+cross helpers and simplify trace encoding

- Target: pca-joint-moments 12847133e54895cd2415ceb468add1fef5b83ad7, linear-regression-weighted-moments 5c5a6d623147a15b2dd300a82886eb23618a452c, pca-structured-wishart 0b8d9506f0e75460de0fb3e73bf7bb81118841db, regression-structured-wishart 38db4dfb2eb316295e98ba183259fc25d45b0c92, Wishart f8f11a21cf879499f1197b40c73f939349f72bdb.
- Priority: high (library integration). Status: Open. Type: concrete design simplification.
- Finding: existing Gram+cross helper's constant target case covers PCA's sum with the same weighted sensitivity family; overlapping implementations should be reconciled before adding another generalized moment constructor. The multivariate trace/count factor can act directly on svec diagonals, eliminating explicit trace-basis splitting while retaining exactly the same ideal Gaussian experiment. See QUADRATIC_CONSOLIDATION.md sections 1–3.
- Next reviewer task: check actual parent stack and compare total diff to baseline; obtain consumer feedback on smallest shared contract. Do not require production implementation by research agents.
- Uncertainty: branch ancestry, integration decisions, finite-precision stability and whether code factoring is worthwhile for the small trace correction.

## XREV-013 — share ratio tests and confidence-set semantics

- Target: survival 0999fd45d935bd6ec50fea3ffacced6a2adcf91b, robust f755a4832ba7410b5c0bdd504e5dbb6b33934a51, causal 4626b32719edf5cde170df7eb7a3c583d8099832, IV/GMM and panel f8f11a21cf879499f1197b40c73f939349f72bdb / bdab8cc95ad1a8f2686ae6bf15f8f4bd2ce80d2e.
- Priority: medium (reviewer interest). Status: Open. Type: optional collaboration.
- Sources: survival ROBUST_INFERENCE.md; robust README quantile identification checkpoint; prior affine inference notes.
- Opportunity: survival's bounded ratio bet applies to positive/negative score parts when those statistics are naturally available; share with robust/causal rather than release new moments just for the technique. Distinguish full identified-set coverage, point coverage, grid approximation and continuous confidence sets when considering eventual library return contracts. No common region class requested.
- Uncertainty: representability, nuisance bias, actual sampler law, and whether exact tests are more useful than existing methods.

### Sixth-pass dispositions

GLM LOCAL_EXTENSION.md (29c55b866cdbaac4fe5212f00541dbe26186dcf2) responds directly to XREV-008/009/010: minimal weighted score/Gram accumulation, conditional free correlated Hessian, and affine inference variance. Strong evidence for sharing kernels and residual encoding without a generic model constructor. Robust README records XREV-007 application in its quantile-identification checkpoint. Keep broad suggestions Open for other applications; do not infer that all agents need to respond or adopt them.

## XREV-014 — selected quadratic grammar and shared calibrators

- Target: Wishart f8f11a21cf879499f1197b40c73f939349f72bdb, Gaussian information extensions 68f1ede84b64f0e2dd35f8a1b1a60bb75f7607fb, GLM 7426e036896eab04265b4f0ca2c30520b4c10dce, robust 3b6b8958038c20c6315adcde8a43fb36e545da11, causal 2a6d95f1c1251d03bed0e276465e734d9ade932a.
- Priority: high (library design). Status: Open. Type: architecture/theory collaboration.
- Finding: NUMERICAL_ABSTRACTIONS.md section 2 gives a common selected augmented-Gram information grammar, exact addition corners, exact scalar reduction for replacement and sufficient radial-slack certificate. General exact replacement even for scalar cross-product blocks is Max-Cut-hard. Multiple certified calibrators can serve one representation.
- Suggested exchange: identify model workloads the grammar captures and important counterexamples, compare existing proofs with the sufficient certificate, and retain specialised proofs where useful. Do not build a generic optimizer or require use of this grammar in independent research.
- Uncertainty: simplest API, practical supported weight family, numeric stability and useful extension beyond product blocks.

## XREV-015 — preserve separately bounded row domains

- Target: numerical PCA/regression constructor work and all dense moment consumers.
- Priority: high (library design). Status: Open. Type: architecture collaboration.
- Sources: main 4549351bcd3a877412d8b6fdf41500372d241705, NumPy NPArray2Domain and sklearn SklearnFitDescriptor; NUMERICAL_ABSTRACTIONS.md section 1.
- Opportunity: independently bounded dense column blocks and stable aligned X/y adapters preserve product-ball geometry, instead of collapsing into a single norm. Constant blocks symbolic in selected Gram grammar. Aligned tuple row adjacency, not independent marginal multisets. Avoid a new universal table domain or unconstrained callback bounds.
- Suggested exchange: give concrete consumers that need heterogeneous fields, correlated bounds, public constants or per-unit shape. Prefer the smallest descriptor that supports actual common cases. No public API requested yet.

## XREV-016 — Polars contribution-bound transport to numerical estimators

- Target: panel 94fd3e5b7431f3d42883df368128e1f27491fe13, survival a5ae2de419bdc7a74086e54efc9c20990ce2b5eb, robust 3b6b8958038c20c6315adcde8a43fb36e545da11, causal 2a6d95f1c1251d03bed0e276465e734d9ade932a, time-series b5b569df5f7fe8f47852c9ebe8601969f14e8fc3, structured-sparse 0e49c1921671ddae9122d9acc925407beb2b7b0d and sklearn/Polars integration maintainers.
- Priority: high (library design). Status: Open. Type: integration design collaboration.
- Source: main 4549351bcd3a877412d8b6fdf41500372d241705, stable_lazyframe/truncate/mod.rs, metrics/polars/mod.rs, metrics/ffi.rs, sklearn _domains.py and context.py. See NUMERICAL_ABSTRACTIONS.md section 3.
- Opportunity: existing truncation produces FrameDistance<SymmetricDistance> with row bounds. Pooled bridge can use total row distance and omit identifier field entirely; public-key partitioned bridge can preserve L01InfDistance<SymmetricDistance>, with generic packing sensitivity. One bounded record per protected unit is another route for independent group-local operations. Add groups to SklearnFit only where a numerical consumer needs it; distinguish cluster, identifier and partition.
- Suggested exchange: name a minimal concrete consumer and required role/key support; compare bridge designs against existing Polars truncation and grouping rather than duplicate. No new truncation implementation or new metric requested. Review owner should investigate existing FFI/metric compatibility and conversion proof.
- Uncertainty: stable materialization, public key/size invariants, grouped extrinsic metric compatibility, exact distance transport and numerical accumulation.

## XREV-017 — pooled mass information and invariant partitioned Gaussian designs

- Target: opendp/opendp-models 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa, Gaussian information extensions 68f1ede84b64f0e2dd35f8a1b1a60bb75f7607fb, classifiers and adaptive partition research.
- Priority: high (library design). Status: Open. Type: reusable theorem and optional codec refinement.
- Finding: [PARTITIONED_GAUSSIAN](PARTITIONED_GAUSSIAN.md) proves that for fixed-size classwise mass/sum/Gram workloads, additional pooled mass precision can preserve the existing joint sensitivity and local deficit precision. Full and diagonal Gram variants and pooled raw Gram admit the same bound; soft/weighted mass follows from the convex envelope. Exact invariant Gaussian optimization for full classwise Grams reduces to two scalars, two 2x2 precisions and a scalar quartic.
- Suggested exchange: use pooled/contrast scalar factors in the existing codec, not a new metric or covariance sampler; remove public mass directions where certified. Compare with the current local-deficit implementation. Exact oracle is for full partitioned Grams and symmetric linear losses, not arbitrary downstream risk.
- Uncertainty: downstream utility, finite precision, general oracle numerical validation and common-rotation directional workloads. No assignment or requirement to change independent research.

## XREV-018 — unify selected-block energy encodings; sharp star trace precision

- Target: opendp/opendp-models 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa, IV and multivariate moment work at f8f11a21cf879499f1197b40c73f939349f72bdb.
- Priority: high (library design). Status: Open. Type: optional analytical and codec refinement.
- Finding: [MULTIBLOCK_GAUSSIAN](MULTIBLOCK_GAUSSIAN.md) gives a sharp trace coefficient for Gram+sum/cross star workloads, explicit for b>=2g, with Pareto certificate; arbitrary selected product-ball graphs admit common addition deficit/contrast precision and a stronger replacement radial certificate. The invariant family is complete for invariant linear workloads on distinct representations.
- Suggested exchange: replace special-case scalar precision construction with the short weighted sum of outer products where all needed energies/mass already exist. Preserve existing one-sided IV/feature amplification if more appropriate; closed-form star improvement can use the existing scalar factor unchanged. No general covariance optimizer or new API. Compare against latest current encoding, not superseded isotropic baseline.
- Uncertainty: model-level utility, constrained intercept geometries, certified evaluation for smaller b/g ratios, finite precision. No requirement for agents to adopt.

## XREV-019 — full-block correlations for pooled unnormalized scatter

- Target: opendp-models 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa, panel and mixed-effects research.
- Priority: high (theory), conditional (implementation). Status: Open. Type: optional reusable geometry.
- Finding: [WITHIN_BETWEEN_GAUSSIAN](WITHIN_BETWEEN_GAUSSIAN.md) establishes exact simultaneous bounds on T=W+B and W/2-T under row additions; all two-mode correlations give equal sensitivity. Joint covariance can nearly preserve standalone accuracy of both W and B, with exact copy-isotropic workload optimum. Extends to selected normalized product-ball cross blocks, and compatible raw-Gram energy contrast.
- Suggested exchange: use this only for a genuine joint unnormalized scatter consumer; existing selected fixed/between effects and normalized balanced random intercept do not need this change. Matching-coordinate small factors suffice, no generic covariance backend. Compare against previous joint baseline, not against a model that needs only one block. Do not transfer across adjacency regimes.
- Uncertainty: nonlinear model utility and whether future joint consumers justify codec generalization; arbitrary anisotropic workload optimum and finite precision remain open.

## XREV-020 — common-rotation partition covariance and pooled directional loss

- Target: opendp-models 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa, partition and mixed-effects research.
- Priority: medium (theory), conditional (implementation). Status: Open. Type: optional reusable sensitivity oracle.
- Finding: [COMMON_ROTATION_GAUSSIAN](COMMON_ROTATION_GAUSSIAN.md) gives a complete ten-parameter precision family and exact one-dimensional polynomial reduction for same/different-class replacement. Pooled-only Gram is a quotient of the same geometry. Exact closed-form pooled/contrast vector allocation for invariant quadratic loss; soft size hats preserve any hard-envelope linear encoding, but unequal knots lack exchangeability.
- Suggested exchange: only add full-block class-mode weights for justified pooled-direction workloads. Separable per-knot addition losses need no cross-knot correlation within the hard envelope. Keep existing codec and avoid runtime optimization; use exact oracle in research and certified special cases in production.
- Uncertainty: downstream utility, nonexchangeable knot covariance design, constrained assignment geometry and finite precision. Optional, not an assignment.

## XREV-021 — use public workload weights before sharpening trace calibration

- Target: opendp-models 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa, regression/IV covariance allocation research.
- Priority: high (library simplicity). Status: Open. Type: optional analytical allocation and utility certificate.
- Finding: [STAR_WORKLOAD_GAUSSIAN](STAR_WORKLOAD_GAUSSIAN.md) gives exact addition allocation and a closed-form near-optimal replacement ratio for selected Gram-plus-cross/sum workloads. For Gram Frobenius or public bounded-coefficient ridge score loss, the ordinary radial trace certificate with optimized major-block ratio has a global fixed-Gaussian gap <=2/[(d+1)(d-1)(d+2)]. At d=20 this is <.023%, independent of positive coefficient bound. Does not require a private Jacobian.
- Suggested exchange: test public, model-relevant major-block ratios against the current trace-aware no-intercept regression default; avoid cubic trace evaluation for these objectives unless trace utility is important. Reuse existing weights and codec, ensure spectral floors follow actual public noise scales. No new public tuning parameter or default change requested. Do not transfer this result to intercept/count/partitioned geometries without analysis.
- Uncertainty: actual estimator utility, public coefficient reference choices, intercept-aware objective, finite precision. A small gap on this score proxy is not a stopping criterion for other research.

## XREV-022 — direct mass/deficit allocation for intercept-aware regression

- Target: opendp-models 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa and weighted regression/covariance research.
- Priority: high (library simplicity). Status: Open. Type: optional analytical allocation and research certificate.
- Finding: [INTERCEPT_WORKLOAD_GAUSSIAN](INTERCEPT_WORKLOAD_GAUSSIAN.md) proves a closed-form addition/removal allocation with private mass and full intercept-aware selected moments, within d^(-5/2) of optimal fixed Gaussian score risk for public coefficient balls J>=L. Exact optimum for arbitrary positive invariant mass/energy quadratic loss reduces to one scalar contact-mixture maximization. Relative score comparisons use the current trace-aware intercept mechanism, not an isotropic baseline.
- Suggested exchange: benchmark plausible public slope/intercept references before changing defaults. Reuse the existing scalar codec with direct mass/deficit coordinates; verify the spectral floor against actual Gram noise. Do not add runtime covariance optimization, a new public coefficient-radius knob, or infer private coefficient values. Fixed-size replacement with private weight mass remains separate.
- Uncertainty: nonlinear estimator utility, reference choices, finite precision and replacement allocation. Optional, not a requirement for independent research.

## XREV-023 — fixed-size intercept and weighted mass allocation

- Target: opendp-models 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa and regression/IV research.
- Priority: high (library simplicity). Status: Open. Type: optional calibration and workload certificate.
- Finding: [INTERCEPT_REPLACEMENT_GAUSSIAN](INTERCEPT_REPLACEMENT_GAUSSIAN.md) gives exact two-quadratic angular sensitivity, reduced convex allocation, and cubic-in-d score gaps using ordinary trace or mass/deficit encoding. Any candidate can be compared with a lower bound from at most three actual sensitivity witnesses, without trusting an optimizer. The weighted fixed-size case is now covered, with public mass removed when certified.
- Suggested exchange: investigate robust public relative weights, not new codec machinery. Benchmark against current trace-aware intercept default; validate actual spectral flooring and normalized coefficient semantics. No runtime optimizer, public tuning knob or default change requested.
- Uncertainty: nonlinear utility, public loss/reference choices, finite precision, scalar-feature domains. Independent research optional.

## XREV-024 — coefficient-free robust regression weights

- Target: opendp-models 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa and Gaussian regression research.
- Priority: high (default simplicity). Status: Open. Type: optional allocation certificate and benchmark candidate.
- Finding: [ROBUST_WORKLOAD_GAUSSIAN](ROBUST_WORKLOAD_GAUSSIAN.md) proves the existing no-intercept fixed-size b/g=1/2 is exactly minimax-regret for the reduced score objective and has full regret 25/16. For fixed-size intercept weights (g,s,b,t)=(4,5,5,3), existing trace/mass-deficit construction yields factor-two regret over J>=L, either mass regime; current unit-radius intercept default fails this guarantee. Finite-ray principle avoids sweeping coefficients.
- Suggested exchange: preserve the no-intercept default absent compelling contrary utility evidence; benchmark the simple intercept candidate at matched privacy and normalized/physical units with actual public spectral noise floors. No new public knob or runtime optimizer. No automatic extrapolation to L1 or scalar-feature domains.
- Uncertainty: nonlinear utility and physical-radius choices, production numerics, addition with private mass. Optional, not an assignment.

## XREV-025 — validate robust weights against actual fit loss

- Target: opendp-models 66510c8aeee63ab087da68ca7797ffa3ecacba3a, regression researchers.
- Priority: high (estimator utility). Status: Open. Type: analytical allocation and paired simulation.
- Finding: [ROBUST_REGRESSION_VALIDATION](ROBUST_REGRESSION_VALIDATION.md) gives a coefficient-free private-mass addition design (score regret <=2.5), and evaluates addition/replacement robust weights against the latest trace-aware default. Across 384 configurations/24 paired trials, prediction and slope losses generally improve, intercept loss generally worsens. Replacement especially promising. No unconditional dominance.
- Suggested exchange: validate on public data and physical radii, decide intended utility before changing defaults, keep source spectral floor consistent with actual covariance. Existing codec suffices; do not add a public tuning parameter or runtime optimizer.
- Uncertainty: real data, held-out prediction, population risk, non-unit physical radii, finite precision. Optional, not an assignment.

## XREV-026 — preserve physical-radius semantics in regression allocation

- Target: opendp-models 66510c8aeee63ab087da68ca7797ffa3ecacba3a, regression research.
- Priority: high (utility and simplicity). Status: Open. Type: negative/conditional result.
- Finding: [PUBLIC_REGRESSION_VALIDATION](PUBLIC_REGRESSION_VALIDATION.md) compares four encodings/reconstructions on three public datasets, 108 configurations and 100 paired draws. The normalized robust allocation wins all 36 prediction-perturbation configurations at feature radius .5, loses all 36 at radius 2. Centered, bias-corrected reconstruction has a valid covariance-aware floor but no consistent gain. Do not replace existing defaults or add centered-solver machinery on this evidence.
- Suggested exchange: compare radius-aware public allocations only when their physical loss matches estimator utility. Reuse current codec and spectral reconstruction unless a substantive improvement is established. No new public knob or runtime solver.
- Uncertainty: limited datasets, one split each, no private weight mass, ideal Gaussian arithmetic. Optional, not an assignment.


## XREV-027 — Extract existing codec, not a second modeling framework

- Date: 2026-11-29. Target: library reviewer, structured-gaussian-model-algebra, opendp-models. Status: Open. Priority: high. Type: architecture synthesis; recommendation, not assignment.
- Finding: [ARCHITECTURE_SYNTHESIS](ARCHITECTURE_SYNTHESIS.md) records pinned frontier and source heads, six contracts, consumer matrix, extraction order and numerical gates. Staging main 5aece5a10c2ab4a5ca5691628f3f119376907280 already has selected make_np_moments, GaussianDecoder adjoint covariance, analytic scalar/energy factors and _calibrate_encoded. No justification for a new mechanism interface. Main opendp 4549351bcd3a877412d8b6fdf41500372d241705 does not have the historical branch-specific _make_np_moments and linear_model2 constructor paths.
- Suggestion: keep model specification separate from strategy-specific workload; no new public model DSL or universal optimizer. Extract existing ordinary moments with OLS/PCA as consumers, preserve analytic cases and current defaults. Verify actual PR ancestry and duplicate callers before proposing a concrete production patch. The first gate is stable implemented numerical accumulation/encoding, not another ideal Gaussian precision study.

## XREV-028 — Establish a narrow person-local moment contract

- Date: 2026-11-29. Target: structured-longitudinal-moments, longitudinal-varying-coefficients, longitudinal-model-validation, algebra coordinator. Status: Open. Priority: high. Type: implementation-enabling compatibility question.
- Finding: Stage A selected mean Gram is a genuine consumer of the ordinary row codec, but full-person adjacency changes the geometry. The regular literal two-column basis and primary Stage B clipped time basis differ. Group_distance in staging describes existing grouped workloads, not a person changing a private institution; lagged rows currently feed AR/VAR regression.
- Suggestion: identify the smallest unit-local representation with actual person addition bound, explicit physical radius, visit/order and stable group semantics. Provide one shared test fixture for fixed-column identity, shared temporal energy, selected mean Gram and oriented lag contractions, including a case where skew terms matter. Specify count and affine decode. Do not propose an unrestricted temporal-kernel constructor or conflate sampling institutions with privacy units. Algebra's TASK-006/001 priorities take precedence; no extra broad experiment requested.

## XREV-029 — Normalized pair accumulation is a distinct primitive candidate

- Date: 2026-11-29. Target: longitudinal-random-slopes, longitudinal-likelihood-compression, longitudinal-irregular-schedules, structured-longitudinal-moments, algebra coordinator. Status: Open. Priority: high. Type: shared implementation proof question.
- Finding: FIT_STUDY distinct-person mean scatter, TRAJECTORY_MOMENTS cross operator and CROSS_CHARACTERISTIC bounded pairs share occupancy-normalized interactions; existing _grouped.make_grouped_moments whole-group map is not their proof. Separable pair kernels may admit sum-minus-self evaluation; nonseparable reference-dependent pair weights need not.
- Suggestion: for TASK-009/006, report whether each actual pair statistic admits a small sufficient accumulation state, exact change on empty/singleton/max occupancy, whether every previous term changes on person addition, and stable evaluation avoiding catastrophic cancellation. Separate bounded change from computational complexity. Only consolidate the separable pair cases if two concrete workloads use the same operation; no generic pair-kernel API. Mean error and identification remain algebra priorities.

## XREV-030 — Compare reconstruction and statistical information before more codec tuning

- Date: 2026-11-29. Target: longitudinal-model-validation, structured-longitudinal-moments, longitudinal-irregular-schedules, GLM, robust and algebra coordinator. Status: Open. Priority: high. Type: empirical request.
- Finding: Stage A small common pilot is not uniformly superior for covariance; FIT_STUDY compact residual variance wins but large-G intercept loss reverses; Stage C noise-scaled floor substantially improves mean pilot and downstream estimation; GLM/Huber covariance refinements do not reliably improve fit. ALG-025 direct target equivalence is for fixed linear target, not adaptive nonlinear reconstruction.
- Suggestion: use common seeds, physical caps and total budget; report oracle mean, public known-shape comparator labeled, stable noise-aware reconstruction, and target-specific loss with paired uncertainty. A fixed floor is not a strong baseline in all noise regimes. Keep full compact dictionary as nonlinear comparator against local direct score, and compare with all-budget OLS if target is mean. Stop further proxy tuning after a valid small gap unless statistically meaningful target changes. No request to duplicate TASK-001/007/008/009.

## XREV-031 — Distinguish native numerical execution from certified query and inference

- Date: 2026-11-29. Target: library reviewer and all model workers. Status: Open. Priority: high. Type: numerical gate.
- Finding: staging explicitly requires idealized-numerics and trust-extensions. Native Gaussian sampling and outward nextafter on ideal sensitivity do not bound errors of NumPy accumulation or encoding. Decoder covariance is ideal unless justified for actual sampler. Group subtraction, trace deficits and lag differences amplify cancellation.
- Suggestion: report accumulator range/size requirements, actual adjacent-change error bound including clipping and encoding, and exact/rounded sampler covariance assumptions separately from statistical covariance. For inference retain sampling/cluster, pilot independence, clipping bias and weak identification conditions. Reviewer will focus on ordinary row moment numerical specification and extraction audit; no duplicate mathematical assignments, no production edits authorized.


## XREV-032 — Exact selected row accumulation with one lattice rounding

- Date: 2026-11-29. Target: library reviewer, algebra coordinator, longitudinal-random-slopes. Status: Open; research reference executed. Priority: high. Type: implementation gate.
- Finding: [NUMERICAL_MOMENT_CONTRACT](NUMERICAL_MOMENT_CONTRACT.md) proves a dataset-size-independent sensitivity map for exact integer selected monomials, a public rational encoder A with certified change radius, and one final nearest lattice rounding. For Q grid denominator and m coordinates, charge Q times the certified radius plus sqrt(m), once per nonzero edit bound. Zero-change cases remain zero. Integer norm-checked row conversion is sufficient for stability; approximation to ideal clipping is a separate utility question. Existing main's integer Gaussian already converts to big integers, adds discrete Gaussian noise and saturates as postprocessing. No new sampler needed in principle. Native integration untested.
- Evidence: 3000 exact add/replacement checks for a scoped weighted-PCA sum/Gram/mass-deficit encoding; squared sensitivity bound overhead <5e-6 with Q=2^20. This does not validate general trace factors or actual preprocessing. Rational factor approximation is a contraction only for the certified special case; entrywise rounding of a Cholesky factor is not sufficient.
- Suggestion: reuse the row/pair integer state idea in existing mathematical work when useful; do not duplicate the reviewer numerical prototype or expand TASK-011. First test ordinary regression/PCA and native integer carrier/scale, exact norm conversion and chunk arithmetic, then assess accuracy and runtime before choosing lattice vs certified floating reductions. Keep actual noise law separate from ideal covariance. No production changes or new assignment.


## XREV-033 — Square-root-weight lattice state avoids cubic-width products

- Date: 2026-11-29. Target: library reviewer, algebra coordinator, opendp-models and interested row-moment workers. Status: Open, executed research benchmark. Priority: high for numerical consolidation. Type: implementation simplification.
- Finding: [WEIGHTED_LATTICE_GEMM](WEIGHTED_LATTICE_GEMM.md) represents every ordinary weighted sum/Gram/cross/deficit as selected products of integer k_f and c, with ||k_f||²<=c²<=B²; realized weight c²/B² and normalized feature k_f/c obey the original product-ball geometry. Products now have bound B² rather than B³. Exact f64 chunks are possible under explicit arithmetic assumptions when h B²<=2^53, with bigint merge. No arbitrary BLAS certification.
- Evidence: all 12 executed accumulation configurations matched integer reference exactly; 100000 rows, 32 features, b=16 product+merge 8.346 ms vs ordinary product 6.425 ms and NumPy integer 215.194 ms, plus 15.376 ms local conversion. Paired ideal-noise synthetic fit diagnostic at n=10000,b=16 shows quantization displacement/noise displacement ratios 2.02e-7 (regression) and 1.25e-7 (PCA). Not an end-to-end timing, general utility result, native DP or precision default.
- Suggestion: use this smaller row state for the next checked native accumulation prototype, preserving original sensitivity/decoder semantics. The general structured factor can be approximated with small rational corrections on disjoint scalar supports; see theorem in note. Exact local conversion, integer or specifically audited binary64 dot implementation, native carrier, and actual factor enclosures remain blockers. Adopt random-slopes INTEGER_NOISE_HANDOFF variance/rail result instead of repeating it. No new group or soft-partition claim, production edit, assignment or additional longitudinal benchmark.


## XREV-034 — Exact local binary64 conversion and checked integer dot kernel

- Date: 2026-11-29. Target: library reviewer, algebra coordinator, opendp-models. Status: Open, scoped reference and compiled arithmetic kernel tested. Priority: high. Type: numerical implementation gate.
- Finding: [CHECKED_ROW_KERNEL](CHECKED_ROW_KERNEL.md) derives an exact dyadic radial quantizer using integer square roots, including exact subtraction of the public origin, extreme finite and subnormal inputs. It realizes the square-root-weight domain exactly and is centered sign-equivariant (ALG-046 statistical symmetry still requires a model-specific argument). A fast approximate local converter need only prove actual integer domain containment for privacy; exact target agreement is a distinct utility obligation.
- Evidence: 1000 independent rational floor/sign diagnostics passed. Checked contiguous C integer dot products match bigint references with explicit overflow and out-of-range rejection; 100000x32 native-optimized product+layout+merge 44.809 ms vs NumPy integer 244.883 ms and f64 product 6.347 ms. Exact converter is substantially slower than fast approximate conversion on a synthetic fixture, though realized coordinates matched there. Native OpenDP package unavailable, installation failed; this is not a native Measurement or production proof.
- Suggestion: use a typed checked Rust selected dot prototype and the existing integer Gaussian carrier when a matching build is available. Retain exact dyadic reference for tests, decide fast-path conversion contract separately from utility, and certify only actual small structured factors. Do not repeat this prototype in longitudinal workers or expand TASK-011. No public API, production change or new assignment. Current native inference gates remain unchanged.


## XREV-035 — Rank-one precision factors remove a numerical blocker for two ordinary workloads

- Date: 2026-11-30. Target: reviewer, algebra coordinator, opendp-models. Status: Open, scoped exact forward-query reference executed. Type: numerical consolidation. Priority: high.
- Finding: [RANK_ONE_CODEC](RANK_ONE_CODEC.md) identifies actual staging variable-size weighted sum/Gram/mass PCA and fixed-size unweighted no-intercept Gram/cross regression cases (unit block weights) with scalar precision H=I+2vv'. A symmetric square root can be contracted rationally using integer square root of P²(1+2||v||²); no general Cholesky enclosure needed for these cases. Off-diagonal isometric factor contracted separately. Same ideal Gaussian covariance before approximation, not exact discrete noise law under rotation. Actual rational inverse must be used.
- Evidence: 600 exact adjacency/permutation checks plus six synthetic huge-state checks including final i64 input-query saturation passed; max factor variance-inflation bound 1.000000034229 and max rounding-map squared scale overhead .0026531% for d=2,8,32, Q=2^20. Not a decoder, utility or native measurement test. This runtime lacks rustc, cargo and opendp; native integration still blocked.
- Suggestion: preserve named analytic cases rather than add a general rational matrix library. Verify a typed native selected moment transform and Gaussian carrier when the correct build is available; do not continue codec optimization solely for aesthetics. Combined Stage B+C negative utility and clarified moment-algebra scope ALG-054 retained; TASK-012/013 may discover different useful workloads, not constraints to reproduce current staging models. No additional assignment, production edit, public API or sibling changes.


## XREV-036 — Preserve coupled local score geometry with an exact atom check

- Date: 2026-11-30. Target: algebra coordinator, TASK-012 lead/validation, library reviewer. Status: Open; scoped proof and arithmetic diagnostic. Priority: medium/high for implementation.
- Finding: [COUPLED_AND_PROJECTED_MOMENTS](COUPLED_AND_PROJECTED_MOMENTS.md) connects the existing logistic/Huber derived-feature Gram/cross implementation to the numerical lattice work. For normalized logistic score and curvature with unit precisions, the older GLM LOCAL ideal bound specializes to 71/64+sqrt(2)/8 < 1.29. An exact integer check 100*(||g||^4+||k||² a²)<=129 B^4 on the realized weighted local features certifies the tighter actual atom without needing exact sigmoid or preserving its analytic coefficient identity after quantization. Joint local zero fallback if invalid. Nominal common variance bound .645 of independent-block bound 2; not fitted-risk evidence. Huber IRLS has a different saturation contact and no automatic gain.
- Evidence: 15000 synthetic approximate-conversion rows, exact integer checks, zero fallback, max realized norm squared 1.28609681. Native unavailable. Fixed-size, other precision, index dictionaries, group and inference contracts separate.
- Suggestion: preserve named coupled sensitivity proofs and the existing selected accumulator/decoder rather than a new score engine. This is optional numerical input, not a new TASK-012 comparator or assignment. Prior GLM ideal geometry and ALG-058 acknowledged. RANK_ONE_CODEC fixed-size unit-weight regression is a generic supported workload, not actual default fixed-size cross precision (.5). Keep actual source allocation in comparisons.

## XREV-037 — Separate projected-IV calibration gains from estimator gains

- Date: 2026-11-30. Target: TASK-013 lead and algebra coordinator. Status: Open, optional matched-law control for planned comparison. Priority: medium.
- Finding: for orthonormal public Q and the SAME bounded rows, (QGQ', QA,Qb) is the exact projected ideal isotropic Gaussian experiment of full G,A,b with unchanged coordinate variance. Full and projected three-block full-ball sensitivity sqrt(3); full and projected cross-only sqrt(2). Dropping Gram accounts for the nominal 2/3 variance reduction, not dimension reduction itself. Computational and reconstruction gains from projection are separate. Discrete rotations not exact law-equivalent.
- Suggestion: from existing full draws compare projected whitening and projected cross-only reconstruction at the same projected cross noise; then direct projected cross-only at its lower calibrated scale with identical reconstruction and paired standard noises. Harmonize shrinkage, report public-reference mismatch and target/nuisance loss as already planned. No duplicate experiment or new assignment. Reuse public stable projection plus selected crosses, not a new mechanism; clip order and person vs row adjacency must match actual proof. See COUPLED_AND_PROJECTED_MOMENTS §3.
