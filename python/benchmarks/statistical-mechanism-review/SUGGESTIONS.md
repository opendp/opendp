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
