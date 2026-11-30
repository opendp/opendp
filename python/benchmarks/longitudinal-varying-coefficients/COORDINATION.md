# Research coordination log

## Standing protocol (user direction, 2026-11-29)

At the beginning of each substantial iteration, inspect:
- statistical-mechanism-review: python/benchmarks/statistical-mechanism-review/SUGGESTIONS.md (and REVIEW_FRONTIER.md as useful).
- structured-gaussian-model-algebra: python/benchmarks/structured-gaussian-model-algebra/CONNECTIONS.md.
- structured-longitudinal-moments: python/benchmarks/structured-longitudinal-moments/README.md and relevant newly indexed checkpoints.

Record the observed refs or blob SHAs and new relevant IDs in the research checkpoint or append here. Give explicit dispositions: adopted, generalized, disproved (with proof), deferred, or inapplicable, with reasons and assumptions. Revisit deferred entries when relevant. Check parent changes without merging by default. Treat these as optional research leads; preserve independent agenda and verify proofs before transfer. Identify broadly reusable results explicitly, with assumptions, scope and pointers so other agents can find them. Do not modify other branches, open issues or PRs, or claim ongoing execution outside research iterations.

## Initial channel review, 2026-11-29

- Review SUGGESTIONS blob 9c86b72125785d9025ab141234179d42e5df9b77, XREV-001 through XREV-026. No newer IDs relative to selected-precision checkpoint.
- Algebra CONNECTIONS blob 1560a7ff4cfccbc10ecd611a7ff15e88c4b526e6, ALG-001 through ALG-009. File exists.
- Parent head 396a4ceffc2a78ce80bc4af450d9955b3cd96b82, unchanged since fork; README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5. FIT_STUDY remains latest indexed empirical checkpoint.

### Algebra dispositions

- ALG-002 — deferred for nonlocal symmetric kernel precision. Relevant for trace-copy amplification on unrestricted common feature balls. Actual within/between blocks have different temporal constraints and a constant column, so common rotation and sharp rank-one attainment cannot simply be imported. First isolate a within-only symmetric workload, then analyze mixed block calibration separately.
- ALG-003 — adopted as an organizing principle (already independently derived for diagonal products in README); selected Gram/cross precision in SELECTED_PRECISION section 1 is a related block-energy extension. Positive atoms alone do not certify signed directed lag products or cross-person scatter. Investigate centered constraints and occupancy-aware refinements.
- ALG-004 — adopted, independently recognized in README; maintain transpose-paired directed lags. Symmetric kernel-only compression is insufficient for varying coefficients in general.
- ALG-005 — adopted as a representation principle, not a privacy theorem. Product-space quotient is an explicit example; between/within constraints introduce additional linear identities.
- ALG-001 — deferred until embedded-person hierarchical GLS. Independent-ball attainability is not established for varying within/between designs.
- ALG-006 and ALG-007 — deferred until richer covariance and approximate GLS; exact inverse span can be large even when parameter dimension is small. Do not infer statistical utility from rank.
- ALG-008 — inapplicable to current independent-person pooled release; important warning for crossed institutional effects. No transfer of whole-unit sensitivity to interacting units.
- ALG-009 — adopted as an empirical gate: compare compact covariance scores and direct known/pilot GLS, rather than assuming likelihood compression is preferable. Existing direct known GLS result is only one comparator.

### Review dispositions

- XREV-001 — adopted in restricted copy-precision setting: exact trace-budget lower bound and square-root allocation in SELECTED_PRECISION section 2; broader coefficient-risk contact certificates deferred.
- XREV-004, XREV-006 — adopted as evaluation cautions; actual fit losses may disagree with Gram loss. General PSD projection result not transferred to spectral flooring.
- XREV-008, XREV-011, XREV-014, XREV-015 — adopted as representation guidance: selected blocks, separate bounded features, stable protected-unit transforms. Separate-ball sharp calibration and grouped score inference deferred.
- XREV-012, XREV-018 — deferred for trace-aware selected block geometry; current Fourier boost uses combined energy and copy leverage, not the independent product-ball star certificate.
- XREV-021, XREV-025, XREV-026 — adopted in experimental design: public workload weights, actual noise-scale floors, held-out prediction and physical scaling. Public datasets and varying physical radii still deferred.
- XREV-002, XREV-023, XREV-024 — inapplicable as stated to current combined-ball trajectory additions; event or fixed-size replacement is a different change space.
- XREV-003, XREV-009, XREV-019, XREV-020, XREV-022 — deferred until additional information/trace, hierarchy and intercept-aware geometry are investigated. No covariance dominance claimed by analogy.
- XREV-005, XREV-007, XREV-010, XREV-013 — deferred to inference after point-estimation and model validation.
- XREV-016, XREV-017 — not currently applicable to research-only independent trajectory estimators without partitioned classes or production Polars transport.

### Reusable results for synthesis and review

- VC-001: Exact basis-product quotient and oriented lag compression for polynomial, Fourier and fixed-degree spline families (README). Public common schedule; keep skew/transpose pairs for GLS. Random intercept outer-product correction can restore quadratic basis rank.
- VC-002: Exact finite leverage sensitivity oracle on unrestricted whole-trajectory combined Frobenius balls for diagonal kernel moments (README); public occupancy bounds are conservative under coupling.
- VC-003: Selected Gram and cross copy precisions can each have unit maximum leverage without composition penalty on a combined ball, because a^2+2ab <= (a+b)^2. Fourier projected-dense Gram can retain its covariance while cross precision increases K-fold (SELECTED_PRECISION section 1). Not a product-ball or replacement result.
- VC-004: Exact Fourier multiplication singular spectrum T*(K-|f|) and raw-Gram copy precision optimum proportional to sqrt(K-|f|) (SELECTED_PRECISION section 2). Assumes equally spaced cyclic public grid without aliasing and matched real sine/cosine weights. Raw-loss optimum need not minimize fitted risk.
- VC-005: Known-Q whitening block normalization with Lx=||sum_k D_k Q D_k||op and Ly=||Q||op (SELECTED_PRECISION section 3). Valid independent whole-person combined energy, not interacting institutions.
- VC-006: Centering and basis multiplication do not commute; constant within-between mode vanishes and between-between Fourier Gram has only one temporal mode (README; SELECTED_PRECISION section 5). Exact identities survive joint scalar person clipping, but do not imply a sharp privacy gain on their own.

No new experiment or theorem was executed in this coordination-only update; the above pointers and dispositions are research planning, not fresh validation.
