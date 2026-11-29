# Library design frontier

2026-11-28. Reviewer role revised at user direction: prioritize cross-branch synthesis, collaboration, and minimizing eventual production complexity. This is an architectural assessment, not an API specification or implementation assignment. No new experiment in this pass.

## 1. Start with the existing OpenDP composition model

Production-oriented evidence inspected:
- wishart-literature-benchmarks f8f11a21cf879499f1197b40c73f939349f72bdb: python/src/opendp/extras/numpy/_make_np_moments/__init__.py (_bounded_rows, _gaussian_moment_sensitivity, _make_gaussian_pca_moments, make_private_np_moments); research frontier/multivariate-encoding/native.py.
- regression-structured-wishart 38db4dfb2eb316295e98ba183259fc25d45b0c92: python/src/opendp/extras/sklearn/linear_model2/_make_private_linear_regression/__init__.py (normalization, Gram query, solver and spectral floors).
- joint-agg-moments 1556d06541a978e19c8fe71ce5216151c0d3ae7f: rust/src/measurements/make_private_lazyframe/group_by/workload.rs (materialized private aggregate leaves, deduplication, shared count, deterministic reconstruction). This is a separate experimental branch, not assumed merged.

The native multivariate adapter already has the appropriate shape: clamp public bounded blocks, encode joint statistic in a transformation with an L2 stability map, use the existing Gaussian measurement with calibrated scale, and decode by postprocessing. The adapter currently uses private constructor helpers and idealized-numerics, not a certified production moment implementation. Nothing in the reviewed geometry requires a new noise mechanism for each model, a universal likelihood compiler, or a generic statistical-query runtime.

A useful working decomposition (not a new set of classes):

    bounded input space
      -> stable contribution/aggregate representation
      -> encoded vector or matrix with certified stability
      -> existing noise measurement
      -> affine decoding (if needed)
      -> model-specific reconstruction / inference

Joint information designs are ordinarily linear coordinate changes before a standard isotropic Gaussian measurement. If the raw statistics are q, encode E q, and certify ||E delta q|| <= S over attainable changes, the existing vector L2 Gaussian applies. A full dense factorization of an arbitrary precision matrix is not required: use direct scaling, traces/contrasts, compact basis maps or small block transforms when analytical. Under exact arithmetic and fixed scale sigma, a linear decode L has covariance sigma² L L^T on its image. This observation is design guidance, not a claim that floating-point encoding or any particular OpenDP sampler implements the ideal real Gaussian law exactly.

Separate mathematically reversible linear decoding from nonlinear repair (clipped count, PSD projection, regularized inversion). The existing PCA decoder already combines affine decoding with count/energy clipping; that is fine for point fitting, but a future inference consumer must retain access to the appropriate raw released linear coordinates. Do not expose intermediate private data. Do not change existing PCA API merely to anticipate inference.

## 2. Candidate shared operations, ordered by evidence

### A. Bounded block quadratic statistics — strongest near-term candidate

The common structure across PCA, OLS, multioutput regression, IV, weighted least squares, fixed-effects scatter and mixed effects is a Gram or selected Gram blocks, with public separately bounded inputs. Important differences: which cross blocks are needed, which constants are public, and whether the Gram is additive by row, group, or a nonlocal statistic with a distinct sensitivity proof.

Prefer one compact internal representation for the common dense feature/response Gram case, initially motivated by existing PCA/regression stack and the native multivariate adapter. Normalize feature and response blocks separately, use isometric symmetric coordinates only for symmetric blocks, and do not encode structural zero or public count coordinates. Include count, mean, response energy or inference blocks only when requested by a concrete consumer. A Gram for multioutput OLS should not necessarily include the entire response Gram if only coefficients are requested; a covariance/inference consumer can justify it.

Block trace/deficit/contrast designs belong to the encoding and calibration, not to each estimator's solver. Fixed-size replacement and unknown-size addition need distinct certificates; a fixed-size symmetric-distance domain admits pairs of row edits, not a replacement at distance one. Never equate an abstract replacement bound with an OpenDP distance convention without the domain map. Avoid a universal switchboard of optional statistics/weights: factor only the representation and common proofs when they remove code across real consumers. Compare the total diff to the existing PCA/regression baseline.

Fixed effects and mixed effects may reuse the *output representation* and Gaussian release/reconstruction helpers. They must not reuse a row-additive Gram stability proof for nuisance-profiled scatter. Time-series overlapping events similarly need their own stability proof. Keep protected unit/contribution transformations explicit.

### B. Pilot-local weighted score and Gram blocks — next shared candidate

GLM LOCAL.md, robust LOCAL_GEOMETRY/JOINT_SCALE, and causal residual moment work all feature local statistics built from scalar or bounded-vector functions of one row and fixed pilot parameters. A useful scalar pattern is

    score = sum a_i x_i
    bread = sum b_i x_i x_i^T
    meat  = sum a_i² x_i x_i^T

with a_i,b_i in a model-specific jointly attainable set. GLM a,b depend on the conditional mean and its derivative, Huber on residual clipping and its inlier indicator. Robust and GLM branches should exchange concrete formulas: do the same small number of weighted vector/Gram kernels suffice, including cross blocks for scale parameters? Use the existing normalized Gram code where possible. The natural shared kernel is deterministic weighted accumulation on already bounded data; joint sensitivity/calibration remains tied to the actual coefficient pair and domain. The meat is NOT automatically a population covariance, nor the correct meat for a cluster: a cluster uses outer products of summed scores.

Do not build an arbitrary score callback constructor that trusts the caller's asserted bounds; preserve the OpenDP domain/metric guarantee or mark internal research assumptions. In local methods the pilot must be public or privately released with conditional privacy accounting. A pilot may be valid for privacy but not independent for inference; do not encode this difference as an implicit assumption in a utility routine.

A score-only direct update, score+curvature, or weighted least-squares release can be much smaller than a complete moment basis. Retain the direct methods as alternatives; a common representation is not a mandate to use all blocks.

### C. Structured additive workloads — share linear strategies, not a universal sparse engine

Structured categorical regression (GEOMETRY.md), survival (GEOMETRY.md, INTERVAL.md, PIECEWISE.md), robust ordered quantiles/residual moments and categorical causal folds all reduce to public index sets, bounded contributions and linear workload reconstruction. Histogram, prefix/difference, and dyadic tree maps are recurring. Their exact sensitivity still depends on whether a person contributes one category, several endpoints, overlapping intervals or nested scores. The same strategy matrix does not mean the same privacy map. Use public support/dictionaries; observed support is not free.

Potential useful shared operation is a small set of public linear transforms over a fixed ordered/indexed aggregate vector, with deterministic reconstruction. Before adding a new hierarchy constructor, compare existing OpenDP histogram/grouping capabilities and whether a plain aggregate plus explicit deterministic transform suffices. No general sparse workload compiler or runtime SDP solver. Polars aggregate sharing already solves a distinct problem: materialize identical private leaf outputs once and reconstruct deterministic ratios and derived quantities. Do not transplant its AST machinery into NumPy. Conversely, do not force the dense Gaussian moment encoding into general Polars expressions. Reuse the principle, not necessarily code across Rust/NumPy.

### D. Affine Gaussian inference — share the algebra, not the statistical theorem

GLM INFERENCE/TILT, survival INFERENCE, causal SCORE_VARIANCE and the review PRIVATE_COUNT_INFERENCE all evaluate affine statistics of the same noisy vector. In ideal Gaussian arithmetic, a certified latent log e-value c+l^T q gives

    log_e = c + l^T decoded - Var(l^T noise)/2.

If the release is encoded with independent coordinate Gaussian noise and a linear decode L, compute variance as sigma²||L^T l||². This handles correlated score, count, exposure and energy without materializing a dense covariance matrix; coefficients can also be written directly in encoded coordinates. For small block designs keep the block coefficients, not a new matrix algebra subsystem. A common pure postprocessing helper might eventually evaluate affine forms, actual release variances and fixed mixtures stably. It must not claim statistical validity for an arbitrary caller-supplied score or nuisance bound.

Crucial production gate: exact Gaussian MGF and tail identities require the *actual* privacy noise law. A certified DP sampler/stability map is not by itself a certificate of the ideal inferential noise law. Rounding, discretization, correlated decoding, or idealized floating-point arithmetic must be accounted for or replaced by a justified conservative MGF/tail bound. Inspect the actual sampler and numeric path before promising finite-sample coverage. The noise scale used must be the calibrated scale, not a nominal rho-based calculation. The current native adapter explicitly rescales its floor using the actual calibrated scale; preserve this distinction. A pure evaluation helper need not carry a privacy proof, but model-specific constructor inference guarantees must establish these assumptions.

Do not unify score bounds, likelihood ratios, martingale assumptions, cluster inference, or continuous nuisance inversion into one statistical API prematurely. The statistical validity and estimand remain model-specific. Point fitting can proceed without inference machinery.

## 3. Cross-branch generalizations worth communicating now

1. Fixed-marginal correlated extensions: newly discovered gaussian-information-extensions 68f1ede84b64f0e2dd35f8a1b1a60bb75f7607fb gives a stronger criterion than XREV-003: encode (X, Y-CX) with independent noises. Exact preservation of the X marginal requires the residual's quadratic sensitivity to fit the existing slack. This is the same elementary encode/decode operation as deficit and complementary moments, even though the proofs differ. Exchange with GLM harmonic contractions, robust complementary curvature/meat, causal variance, and Wishart multivariate encoders. No generic optimizer needed.
2. Linear score/likelihood envelopes: survival INFERENCE.md and GLM TILT.md independently majorize a model-specific cumulant/hazard difference, not each likelihood term separately. This preserves cancellations and gives an affine lower bound on a latent log e-value. Share the one-sided-envelope technique and the encoded-coordinate variance calculation with robust and causal researchers. Statistical assumptions are not interchangeable.
3. Weighted Gram accumulation: compare GLM/robust/causal local formulas and the Wishart normalized block Gram before proposing new primitives. For grouped scores, compare panel CLUSTER checkpoint, time-series cluster projection and causal user-level inference; distinguish per-record and per-cluster moments. Potential sharing is the outer product of an explicitly bounded score vector after the correct stable group transformation.
4. Ordered public workloads: survival fractional endpoints and robust nested residual indicators both convert an interval or step function to sparse differences followed by prefix sums. Compare exact support/tie/endpoint conventions and contribution bounds with structured sparse categorical tables. This may justify reuse of the same public prefix/strategy transforms, not a shared risk model.
5. Nuisance elimination: panel block innovations and Wishart mixed-effects weighted within/between scatter use a related least-squares/Schur geometry. Share a derivation of the common residual contrast identity only if it simplifies the implementations. Preserve distinct sensitivity under private memberships, variable sizes, and changed whitening. A generic residualize transformation with a universal row stability map is invalid.

## 4. Questions that should determine what the library actually implements

- Does a construction serve at least two natural consumers without exposing specialized options to all of them?
- Is the common proof genuinely the same domain/adjacency theorem, or only a common algebraic reconstruction?
- Can the output remain compact? What are the actual accumulation, storage, solve and review costs, including dense versus structured data?
- Does it materially improve model utility relative to the strongest simpler direct mechanism? Negative results on local/global approximation and shared statistics are valuable.
- Does it have a sound finite-precision path using existing stable transformations and samplers? If not, distinguish research from implementation readiness.

Highest value now is the bounded dense block quadratic representation and its minimal extension to weighted local blocks, because they connect existing constructor work directly to multiple models. Structured ordered strategies and affine inference are candidates pending evidence about real implementation reuse. Generic tensor/harmonic optimizers, global likelihood compilers, generalized estimator registries and runtime workload optimization are not justified by current evidence. This is a deliberately provisional design judgment. Do not require agents to abandon model-specific exploration; solicit compact counterexamples and alternative designs.

No production code changes. No proposed public signatures. No new experimental run. The present source inspection is partial; inspect current branch stack and numerical implementations before making implementation decisions.

## 5. Concrete implementation follow-up

See [QUADRATIC_CONSOLIDATION.md](QUADRATIC_CONSOLIDATION.md) for the branch-specific overlap, simplified trace encoding and staged consolidation recommendation. It refines the broad candidates above: start with the existing Gram+cross helper rather than a new generalized bounded-block constructor. Preserve distinct domain and numerical guarantees. The next reviewer task is ancestry/diff assessment and actual noise-law inspection, not a new benchmark campaign.

## 6. Refined abstraction proposal

[NUMERICAL_ABSTRACTIONS.md](NUMERICAL_ABSTRACTIONS.md) develops the restricted selected-moment grammar and independently bounded row blocks. This refines section 2A and the earlier recommendation to avoid a configurable moment switchboard: a small grammar has a genuine common sensitivity theorem and need not introduce one transformation per model. Exact general replacement optimization is not required or tractable for arbitrary grammar size. It also identifies the existing Polars identifier-to-row truncation metric transition and a minimal pooled/partitioned numerical bridge. Prefer stable conversion over duplicating contribution bounding. Read this newer note before interpreting the earlier narrower consolidation proposal as the final design.
