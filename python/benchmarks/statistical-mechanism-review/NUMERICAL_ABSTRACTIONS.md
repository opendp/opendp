# Refining numerical domains, moment grammar and contribution metrics

2026-11-28. User-directed design study. Refines LIBRARY_DESIGN and QUADRATIC_CONSOLIDATION; supersedes the earlier suggestion that only a narrow Gram+cross helper should be investigated. Aim: generalize the transformation and its proof where possible, not proliferate model-specific constructors. No production edits or new experiments. The proposed syntax is conceptual, not a commitment to public API.

## 1. Represent the domain geometry, not the estimator

Existing source at main 4549351bcd3a877412d8b6fdf41500372d241705:
- python/src/opendp/extras/numpy/__init__.py: NPArray2Domain has a single row norm, p, origin, size, num_columns, nan, categorical cardinalities and dtype. _sscp_domain describes a Gram with latent row metadata.
- python/src/opendp/extras/sklearn/_domains.py: SklearnFit and SklearnFitDescriptor have aligned X and optional y. Membership checks field domains and common row count. This is already a product carrier, not a single Euclidean ball.
- python/src/opendp/extras/sklearn/_estimator.py: fit constructs SklearnFit(X,y); constructors receive domain, metric, d_in,d_out.
- python/src/opendp/context.py: domain_of infers X/y descriptors, unit_of maps identifiers to Polars metrics and sequence contribution bounds to FrameDistance.

A useful new domain capability is a product of independently bounded row blocks, including scalar blocks. Treat the input as a multiset of *aligned tuples*, not the product of separately unordered datasets. For example, exchanging labels between features can change cross-products even though both marginal multisets are identical. Alignment is a semantic part of symmetric row distance.

Candidate representations:
1. For homogeneous dense numerical arrays, extend the row-norm descriptor to allow a public disjoint column partition with one bound per block. Existing single norm is a special case. Keep dtype, dimensions and size in the existing descriptor. This avoids a second general numerical container when all blocks have the same dtype.
2. For heterogeneous aligned inputs, retain SklearnFit for the sklearn interface; consider an internal generic aligned block descriptor only when a second non-sklearn consumer needs it. A stable adapter can pack numeric X/y into the dense block domain. It must preserve paired rows, public dimensions and finite bound invariants; casts/normalization are not automatically exact.
3. Constant coordinates can be symbolic in the moment grammar, not physical private feature columns. Public constants and public size should be removed from the noisy statistic when their values are exact. A bounded categorical scalar is not an arbitrary numerical ball; retain the support if useful.

Prefer (1) plus adapters for the initial dense moments. Do not make SklearnFit into a universal table type or introduce arbitrary constraint predicates. No need to reimplement Polars clipping/truncation for mixed data. A domain's fixed size or max length must be genuinely public or enforced by a proved stable transform, not inferred from a private count. Product-ball bounds are sufficient but not exact for dependent derived blocks: a score and curvature formed from the same row often require a model-specific joint envelope. Such envelopes should not become untrusted callback claims.

## 2. A restricted grammar with one general sensitivity theorem

Normalize each independently bounded row block z_i to ||z_i||<=1; public physical units are restored by affine decoding. Let d_i be the width. Treat a sum and a private count as cross-products with a symbolic constant 1. Select blocks of an augmented Gram, with no duplicate/public/structural-zero entries. A useful Gaussian information grammar is:

- vector sums with nonnegative weights s_i;
- isometric traceless Gram coordinates with nonnegative weights g_i;
- rectangular cross-products with nonnegative weights w_ij (i<j), in ordinary Frobenius coordinates;
- a small PSD information form B on raw block energies and optionally private count.

Weights here are precisions, not scale parameters. Full Gram with weight g_i is recovered by assigning g_i/d_i to raw energy in B; no need for distinct full-Gram/trace-aware constructors. For d_i=1 the traceless part is empty. Deficits and energy contrasts are simply linear forms on this small scalar vector. A zero-weight block is omitted, not a request for infinite noise. B can be factored on its actual image; output only the encoded coordinates, with a fixed public dimension and L2 distance. The encoding can be diagonal corrections in ordinary svec coordinates as in QUADRATIC_CONSOLIDATION, or redundant scalar squares plus GLS if actually simpler. This is a statistic grammar, not a new expression AST or sampler.

### Addition/removal: exact corner theorem

Let u_i=||z_i||² in [0,1]. For a single addition, the exact squared encoded norm is

    f(u)=sum_i [s_i u_i + g_i (1-1/d_i) u_i²]
         + sum_{i<j} w_ij u_i u_j + [u;1]^T B [u;1].

Omit the final 1 and its row/column for no count. Each expression is convex in each u_i separately (the diagonal of PSD B is nonnegative), so a maximum occurs on {0,1}^k by sequential endpoint replacement. All corners are attainable on the independent product-ball domain, including scalar blocks. Thus enumeration gives exact calibration for any finite k. This covers the main multiblock energy-deficit/contrast designs, PCA, OLS, IV and many selected moment workloads. For an outer product domain with additional relations it remains an upper bound; do not claim sharpness without attainment. Higher powers with independently weighted monomial tensor blocks also yield nonnegative monomials in u_i and hence admit corner maximization; arbitrary scalar polynomial couplings need a separate argument. The practical library need not implement tensors simply because the theorem extends.

### Replacement: exact reduced problem and a simple fast certificate

For old/new rows, let u_i=||z_i||², v_i=||z'_i||², t_i=<z_i,z'_i>, delta_i=u_i-v_i. Define B_e as the energy principal block of B, and C=B_e-diag(g_i/d_i). The exact squared change is

    F = sum_i [s_i(u_i+v_i-2t_i)+g_i(u_i²+v_i²-2t_i²)]
        + sum_{i<j} w_ij(u_i u_j+v_i v_j-2t_i t_j)
        + delta^T C delta.

Count cancels. Constraints: 0<=u_i,v_i<=1, t_i²<=u_i v_i, with equality required for d_i=1. For d_i>=2 all these scalar triples are attainable independently by constructing two vectors in that block. This gives exact dimension-independent reduction; a general numeric optimizer is NOT a privacy certificate.

Useful common sufficient certificate: set

    D_i = g_i + s_i + (1/2) sum_{j!=i} w_ij.

If C <= diag(D) in PSD order, the radial terms satisfy

    F <= 2 sum_i(s_i+g_i) + 2 sum_{i<j} w_ij
         - 2 sum_i(s_i t_i + g_i t_i²)
         - 2 sum_{i<j} w_ij t_i t_j.

Proof: u_i²+v_i²+delta_i²<=2 and u_i+v_i+delta_i²<=2 on the unit square. By 2ab<=a²+b², u_i u_j+v_i v_j <= 2-(delta_i²+delta_j²)/2. Substitute, then cancel the resulting radial slack against delta^T C delta. Maximize the remaining quadratic over t in [-1,1]^k. If all d_i>=2 and the PSD condition holds, this bound is exact: take u_i=v_i=1 and realize the maximizing t_i in each block. With scalar blocks it is safe but may be loose; exact scalar replacement formulas can remain special calibration helpers. This condition is sufficient, not necessary (e.g. stronger energy contrasts may exploit angular slack).

For k=1 the remaining quadratic has a closed-form clipped vertex optimum; for k=2 a maximum can be found by enumerating the boundary stationary points/corners and any interior stationary point (degenerate stationary sets can be handled via the boundary). For a finite small supported family one can use explicit analytical cases or outward-certified bounds. Do not implement a general nonlinear optimizer; arbitrary large k exact replacement is intrinsically difficult, as below. If a candidate violates the sufficient condition, use a conservative proved bound, a stronger family-specific theorem, or reject that encoding; do not accept an uncertified sensitivity assertion. A trivial safe fallback is twice the addition sensitivity on the same row domain (even if the count coordinate is public, it can be omitted). Whether such a fallback is useful is an estimator-specific utility question. Existing tight scalar formulas should not regress just to achieve one constructor.

### Exact optimization barrier already in the restricted grammar

Take k scalar blocks x_i in [-1,1], select only weighted cross-products x_i x_j on edges of an arbitrary weighted graph, and use replacement. The squared change sum w_ij (x_i x_j-x'_i x'_j)^2 is separately convex in each of the 2k scalar coordinates, so a maximum occurs at x,x' in {-1,1}^k. Put h_i=x_i x'_i. Edge change squared is 4 if h_i != h_j, zero otherwise; all h are attainable. Exact squared sensitivity is four times maximum weighted cut. Consequently an exact general replacement optimizer for an arbitrarily large grammar is NP-hard even with this simple diagonal precision and scalar blocks. The reduction does not preclude efficient closed forms for the small block counts or particular graph structures actually needed.

Architectural consequence: one grammar/representation can support several certified calibrators. There should be no need for 23 distinct transformation constructors, but there also need not be one exact algorithm for arbitrary weights. Start with a small set of certificates (addition corners, replacement radial-slack condition, existing scalar special case), and extend when real workloads justify it. Avoid general runtime SDP, root finding without enclosure, or symbolic simplification engines. Distinguish the selected statistic from its calibrated linear encoding.

### Other norms

The same selected statistic may be useful for Gaussian, Laplace and Wishart mechanisms, but L2 isometric encoding and its squared-change proof do not establish L1 or nuclear sensitivity. A complete normalized augmented Gram with nuclear distance has the simple rank-one norm and triangle bounds; use a matrix transformation for that case. Arbitrary selected blocks/weights do not inherit a nuclear proof. The grammar need not support every output metric initially; share accumulation where natural, preserve separate metric-specific proofs. At the aggregate boundary prefer a numerical matrix norm or Lp metric rather than a latent-row metric with undocumented provenance. Main's NPSSCPDomain + symmetric metric intentionally retains row metadata for existing eigenvalue/eigenvector machinery; don't silently change that legacy contract. New moment encodings can map directly from row distance to actual numerical L2 distance without that intermediate representation.

## 3. Grouping: preserve the bounds from Polars, don't reimplement truncation

At main 4549351bcd3a877412d8b6fdf41500372d241705:
- rust/src/transformations/make_stable_lazyframe/truncate/mod.rs implements a stable conversion FrameDistance<SymmetricIdDistance> -> FrameDistance<SymmetricDistance>. truncate_id_bound converts identifier counts into row counts per group and number of affected groups using recognized truncation bounds. The prior plan, key lineage and output grouping expression materialization are already accounted for.
- rust/src/metrics/polars/mod.rs: Bounds::get_bound resolves a requested grouping, with per_group inferred from coarser groupings and num_groups from grouping cover. Empty grouping gives one group. The existing FrameDistance distance value is a collection of L0/Linf bounds indexed by Polars expressions, NOT explicitly an L1 field. A bound on the empty grouping supplies total row edits. If unavailable, use the product of valid L0 and Linf bounds for the selected partition or reject if not finite. Do not duplicate the inference algorithm in Python.
- rust/src/metrics/ffi.rs exposes l01inf_distance(symmetric_distance()) (L0/L1/Linf over partition-level row distances). The l02inf FFI in this snapshot supports AbsoluteDistance, not the analogous symmetric metric. This is a useful existing metric, but compatibility with a new extrinsic grouped numerical domain and distance transport must still be checked.

This suggests two minimal bridges, neither requires new truncation:

A. Pooled numerical estimator: stable Polars plan produces FrameDistance<SymmetricDistance>. Resolve total row bound for empty grouping, or a finite derived total bound from a known partition. Materialize selected numerical fields together into aligned rows and map to SymmetricDistance with that total. Identifiers need not be in SklearnFit at all if no downstream operation uses them. Preserve multiset semantics, row alignment, bounds and relevant public size/length; do not infer a private sample count from collected data. Materialization must be internal to a stable transformation, not a public release of the preprocessed frame. This immediately enables user-level protection for existing pooled row-stable estimators without modifying each estimator's metric support.

B. Partitioned estimator: select ONE requested public grouping at the conversion boundary. Resolve L0/Linf and total L1 row edits using the existing Bounds resolver. Materialize into a public-key-indexed collection of aligned numerical datasets (including empty partitions), with L01InfDistance<SymmetricDistance>. A flat SklearnFit(groups=...) can be a convenient frontend carrier, but a partitioned representation makes the metric's partition semantics explicit without a new metric storing Polars expressions. The grouping key is not necessarily the privacy identifier. Restrict initial support to public key universe / fixed ordering or another existing mechanism for privatizing keys. No observed key enumeration as a release. Materialize all fields from the same plan and snapshot, no arbitrary callbacks. Need to verify extrinsic domain/metric compatibility and FFI distance types; this is a proposed bridge, not existing implementation.

For per-partition additive encoded statistic with one-edit L2 sensitivity S, let k_g be the row symmetric distances. Then

    ||joint_change||² <= S² sum_g k_g²
       <= S² min(L0 Linf², L1 Linf).

For integers the packing bound is q Linf² + r², T=min(L1,L0 Linf), q=T//Linf, r=T mod Linf, with zero handled separately. This is a generic lifting of per-partition stability, not a separate regression theorem. It is tight as a norm bound under the packed contribution geometry when aligned changes and enough partitions are attainable. Pooled outputs cannot use the sum-of-squares gain: changes can align and the safe bound is S*T. If each partition has public equal occupancy in both neighbors, a per-replacement certificate can use floor(k_g/2); do not apply this merely because total dataset size is fixed. A row moving from one group to another is two edits in the combined grouped domain, not a within-group replacement. Joint strategies mixing groups (e.g. hierarchies) need a separate transformed-output sensitivity bound.

C. Protected-unit aggregate route: when the statistical method requires within-user trajectories or cluster score outer products, group by the privacy identifier and make one bounded record per unit before forgetting the identifier. Symmetric distance over the resulting multiset counts unit changes. This is valid for independently computed per-unit functions with an appropriate domain and bounded output; it is not valid for arbitrary cross-user fixed effects. It may yield a stronger contribution geometry than flattening and multiplying a row bound. For entire-user arrays that retain order, use a public within-user temporal convention; no ordering guarantee is supplied by the outer symmetric metric.

### Should SklearnFit have groups?

Yes, when a numerical consumer actually needs a grouping key (grouped releases, fixed/mixed effects, group splits or cluster variance). Add an optional aligned domain field and preserve it through rowwise transforms and inference; update fit/context domain inference only if exposing that interface. Do not automatically interpret it as a privacy identifier or assume grouping is public. A field alone cannot supply L0/Linf bounds. In the common case where grouping is only needed for contribution truncation, the pooled bridge above is smaller and avoids extending SklearnFit entirely.

If a direct non-Polars grouped-input API is needed later, represent the actual keyed partition metric or unit grouping rather than duplicate FrameDistance's expression lineage engine. Statistical cluster, privacy identifier and output partition may differ; one generic groups field cannot silently play all three roles. Prefer an explicit selected role in each transformation rather than an expandable set of metadata flags. Support multiple group labels only if needed by concrete multiway consumers.

## 4. Other layers: minimize new abstractions

- Public linear strategies: a fixed linear transform of additive aggregate contributions can be part of the same encoded transformation. For ordered histogram/interval/prefix strategies use the known public sparse map and certify its actual contribution geometry; arbitrary dense strategy with black-box sensitivity is not sufficient. Reuse Polars aggregate planning for tabular queries where appropriate, do not introduce a parallel AST compiler.
- Nonlocal statistics: within-unit scatter, overlapping temporal scores, nuisance-profiled Gram need stable preprocessing or separate stability certificates; once represented as bounded contributions, the selected-moment encoding can be reused. It is not enough that the final expression looks quadratic.
- Pilot-dependent statistics: conditional on a private pilot, compute bounded derived features/coefficients and use the same grammar if their product geometry is adequate. If exact dependence matters (e.g. logistic score/curvature), keep the special joint sensitivity theorem, not a separate sampler or a new grammar. Protect actual pilot privacy through existing adaptive composition; sampling validity is a different proof.
- Inference: preserve the actual affine coefficients of the released statistic and the calibrated noise law. Point fit may apply nonlinear repair after affine decoding; no inference covariance should be inferred from a repaired matrix. A generic covariance metadata class is not yet justified; evaluate affine variances directly from encoding and calibrated scale when a certified distributional guarantee exists.
- Finite precision: the exact real-arithmetic bounds here are not production stability maps. Shared certified accumulation/rounding errors, bounded sample lengths (including per-group bounds when necessary), output overflow/infallibility, and outward calibration are common gates. Polars Margin.max_length explicitly exists for float sum error. Do not use realized private length to tighten noise. Reuse the existing numerical error machinery rather than separate per-model ad hoc nextafter calls. This pass does not certify BLAS or casts.

## 5. Proposed coordination questions

1. Wishart/PCA/regression and Gaussian information-extension agents: map existing encoders into selected Gram blocks + scalar energy form; identify any important information design outside the grammar, and show whether its omission is costly. Compare existing tight replacement proofs with the radial-slack certificate rather than requiring all designs to satisfy it.
2. GLM/robust/causal: identify which local score and curvature blocks need coupled domain constraints beyond product balls; preserve model-specific certificates. A separate generic weighted-statistic constructor may be unnecessary if stable derived feature maps + joint moment grammar suffice.
3. Polars/grouping, panel/time-series/survival/structured-sparse: distinguish pooled bridge, public-key partitioned bridge and per-unit grouped records. Identify one real numerical consumer for each needed bridge, using existing Bound and L01InfDistance semantics. Ask maintainers of the Polars truncation work where the smallest stable conversion fits. No new identifier metric proposed until actual missing functionality is established.
4. Prioritize a proof/design specification and review against existing code before writing a general constructor. Keep the original agents' exploration independent; proposals are collaboration opportunities. No extra benchmarking requested except where a concrete design tradeoff requires evidence.

Decision: pursue a small selected-moment grammar and product-row domain capability with a common sensitivity reduction, alongside reuse of Polars contribution-bound transport. Do not commit to public names, API signatures, an arbitrary grammar, or a universal exact optimizer. Start with the actual PCA/regression overlap and a single pooled Polars bridge; group-aware and higher-degree extensions should be justified by consumers. No implementation or numeric certification undertaken.
