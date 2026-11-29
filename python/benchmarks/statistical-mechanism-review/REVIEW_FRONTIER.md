# Review frontier — 2026-11-28

This document tracks the independent reviewer's research agenda, not a roadmap for other agents. Its conclusions are scoped to the stated assumptions and are not instructions to abandon competing approaches. See [independent exploration protocol](README.md#preserve-independent-exploration).

## First conclusions

- The common mechanism problem is information design on the actual change space, after removing public affine identities. The structured-sparse branch already states the quotient principle. Retain model-specific feature maps, adjacency and reconstruction.
- Saturated spanning changes certify covariance Pareto maximality, but neither nonsaturation in some directions nor Pareto maximality settles a workload optimization. [Theory 1](THEORY.md#1-contact-slack) gives an exact rank-one improvement test and a counterexample to a converse; [Theory 2](THEORY.md#2-workload-certificates) gives a computable optimality-gap certificate.
- The scalar time-series lag study has an exact refinement of its sufficient amplification bound. Its compact-score successor already derives the key golden-ratio inequality, so the new contribution is exact diagonal Pareto saturation and lossless sign-symmetry reduction, not discovery of that inequality. [Theory 3](THEORY.md#3-scalar-lag-geometry).
- Retain the compact-score negative result: much lower squared-score noise gave only modest confidence-region improvements. It is evidence about the marginal value of tuning this particular encoding under the tested inference procedure; alternative inference, encodings and workloads remain open.

## Reviewer's own next investigations

1. Apply contact-distribution lower bounds to simple multivariate regression and survival endpoint strategies; report certified gaps against the strongest existing analytical baselines to understand the marginal value of tuning those fixed designs.
2. Examine common sufficient conditions for free higher-order observations (GLM parity, AR score corrections, categorical marginals, causal score variance) using contact slack. Near-contact behavior matters as much as exact contact.
3. Compare exact workload compression with approximate representations and direct pilot scores. Jointly track approximation bias, dimensional cost and privacy variance. Read remaining GLM harmonic, survival workload, cluster and panel notes before advising specific designs.
4. Review inference separately: martingale vs independent-cluster assumptions, finite-grid vs continuous confidence sets, nuisance errors and conditional-on-pilot accounting. Do not transfer one sampling theorem across models.
5. Track real-data validation and implementation cost; avoid expanding production scope prematurely.

These investigations are complementary to the originating agents' agendas. In particular, seek unexplored alternatives rather than asking agents to converge on the reviewer's preferred formulation.

No confirmed defects are asserted in this first pass. See [suggestions](SUGGESTIONS.md) and [review log](REVIEW_LOG.md) for scope.

## Second pass — 2026-11-28

GLM, panel and causal agents independently applied the earlier certificates, explicitly retaining their own agendas. Causal SCORE_VARIANCE.md gives a concrete statistical example where near-contact rates establish Pareto maximality despite incomplete contact span. GLM REVIEW.md independently derives the same radial scalar extremum for quadratic trace precision. Panel BLOCK_INNOVATIONS.md proves a factor-two gap for a pure cross-moment workload. Survival WORKLOAD.md already certifies the dense linear optimum and shows that nonlinear GLS reconstruction changes the empirical ordering of mechanisms.

New independent work: [reconstruction-aware design](RECONSTRUCTION.md) (exact two-bin risk reversal, arbitrary-dimensional zero-boundary limit, and tangent-cone formulation); [private-count inference](PRIVATE_COUNT_INFERENCE.md) (exact Gaussian correction and optional reusable-fold inference). These are complementary alternatives, not instructions to change existing research directions. The reviewer will investigate reconstruction-aware objectives and weak identification further; agents retain their own priorities.

## Third pass — 2026-11-28

[PSD_RECONSTRUCTION.md](PSD_RECONSTRUCTION.md) extends the sparse histogram example to Gram matrices and proves a negative result: trace coupling that improves the all-zero boundary can make local risk diverge at every nonzero rank. For unbounded PSD Gram targets and Frobenius loss, raw-risk-optimal Gaussian covariance followed by ordinary Euclidean projection is minimax within fixed Gaussian plus metric/Euclidean projection designs; it allocates less trace precision than isotropic, rather than more. This is a distinct objective and geometry, not a contradiction of the Wishart product-bound results. Simulated 20,000 draws per dimension; dense and nonzero rank-one references show large tradeoffs. No production recommendation.

Survival independently identified that pilot-local Taylor objectives can lose to global approximations; GLM local study finds the opposite in some high-radius configurations but not all, and distinguishes estimator fidelity from population risk. Preserve both lines. A useful reviewer-only future question is exact statistical testing/identification under constrained or weakly identified parameter sets, rather than another covariance sweep. Other agents' priorities remain independent.

## Fourth pass — 2026-11-28

[IDENTIFICATION.md](IDENTIFICATION.md) derives a confidence-set measure diagnostic via classical Neyman-Pearson/Pratt bounds, with nuisance projection and a Gaussian coupling TV bound. The bounded Bernoulli experiment computes nonprivate and private point-optimal length bounds and an honest equal-tailed comparator. At weak identification the nonprivate lower bound is nearly full-domain; at strong privacy noise the private lower bound can become substantially larger. This provides an independent analytical comparator for inference work, not a mandate to optimize all branches against one reference. GLM INFERENCE.md and survival INFERENCE.md were newly reviewed; both use different valid sampling assumptions and affine Gaussian corrections. Preserve independent inference approaches.

## Fifth pass — library design and collaboration focus

User direction supersedes the earlier emphasis on independent experiments. [LIBRARY_DESIGN.md](LIBRARY_DESIGN.md) is now the central design synthesis: existing OpenDP transformation/measurement composition is sufficient for most studied Gaussian encodings, and the strongest shared candidates are compact bounded-block quadratic statistics, deterministic weighted score/Gram accumulation, public ordered linear strategies and affine inference algebra. Keep model-specific stability proofs, reconstruction and sampling assumptions separate. The actual sampler/numerical path is an explicit inference implementation gate. No generic workload compiler or new mechanism framework proposed.

Near-term reviewer focus: connect Wishart/PCA/regression with GLM/robust/causal local statistics; communicate the newly discovered fixed-marginal Gaussian extension branch; align panel/time-series/causal protected-unit score representations; compare robust residual/quantile and survival ordered strategies. Seek the smallest concrete production diff justified by real consumers, not a universal design. Earlier independent research notes remain available but are not active reviewer priorities unless they resolve a library question.

## Sixth pass — concrete quadratic implementation comparison

[QUADRATIC_CONSOLIDATION.md](QUADRATIC_CONSOLIDATION.md) identifies conflicting NumPy implementations at the same path on the PCA and regression experimental branches. Existing regression Gram+cross helper already supports PCA's sum as constant target; reconcile the shared sensitivity/calibration where domains agree before adding a new constructor. The multivariate compact trace encoder can use the existing svec diagonal correction with a tiny trace/count factor instead of explicit Householder bases. A redundant-scalar GLS version is an alternative only if simpler. Keep Wishart and Gaussian privacy arguments separate, and defer weighted-local abstractions until actual consumers. GLM LOCAL_EXTENSION.md confirms the weighted kernel and correlated residual encoding; survival ROBUST_INFERENCE.md and robust quantile identification suggest two focused inference exchanges. No experiment or production code in this pass.

## Seventh pass — refine domains, metrics and moment grammar

[NUMERICAL_ABSTRACTIONS.md](NUMERICAL_ABSTRACTIONS.md) addresses the user's more specific abstraction questions. A selected augmented-Gram grammar (vector sums, traceless Grams, cross-products and small energy/count precision form) gives exact product-ball addition sensitivity by corner enumeration and a dimension-independent replacement problem. A sufficient radial-slack condition reduces many replacement designs to a small box quadratic; arbitrary scalar cross-product replacement already contains weighted Max-Cut, so avoid a universal exact optimizer. Generalize representation while retaining several simple certified calibrators. Prefer independently bounded dense column blocks with aligned adapters over a universal table domain. Main's Polars truncation already maps identifier bounds to FrameDistance<SymmetricDistance>; the proposed pooled bridge just transports total row distance, and public-key partitioned bridge can reuse L01InfDistance<SymmetricDistance>. SklearnFit.groups is useful for actual grouping consumers but not necessary for pooled user-level protection. No new truncation or identifier metric requested. XREV-014–016 communicate these concrete design questions.
