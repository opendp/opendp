# Research coordination log

Standing protocol (user request, 2026-11-29): At the beginning of each substantial research iteration, inspect the current statistical-mechanism-review/SUGGESTIONS.md, structured-gaussian-model-algebra/CONNECTIONS.md, and relevant latest structured-longitudinal-moments checkpoints. Inspect sibling branches as relevant. Record the inspected blob or commit identifiers, new/revised entry IDs, and dispositions (adopted, generalized, disproved, deferred, inapplicable). Maintain independent agenda; suggestions are leads, not instructions. Explicitly label reusable results, assumptions, failure cases and pointers for synthesis/review agents. No modifications to other branches, production code, PRs or issues. This is a per-iteration procedure, not a background monitoring process.

## Initial channel inspection

- statistical-mechanism-review: python/benchmarks/statistical-mechanism-review/SUGGESTIONS.md blob 9c86b72125785d9025ab141234179d42e5df9b77, entries XREV-001 through XREV-026.
- structured-gaussian-model-algebra: python/benchmarks/structured-gaussian-model-algebra/CONNECTIONS.md blob 1560a7ff4cfccbc10ecd611a7ff15e88c4b526e6, ALG-001 through ALG-009. Available now. Read CROSS_BRANCH_SYNTHESIS.md section 2 proof.
- structured-longitudinal-moments: python/benchmarks/structured-longitudinal-moments/README.md blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5 and FIT_STUDY.md blob 820997310af8e34a64039c87f09d475fcf668e59. The parent compact vs anchored ML experiment remains directly relevant. Parent fit_study.py blob 75bfb377a82496af164b6b1385655e2d99e99a9f uses the correct symmetric Gaussian convention (A+A.T)/2. The validation branch's historical noise correction does not apply to that helper. No claim of auditing the entire parent mechanism.

## Dispositions: algebra

| ID | Disposition | Rationale / action |
|---|---|---|
| ALG-001 | Adopted as exact unrestricted-ball theorem; conservative for current domain | Synthesis proof checks out: first-order support of an optimizing density is in the top eigenspace, and a real unit vector there matches one quadratic moment, hence both. Substitute H=conditional precision square root and J=-n H L in SHRINKAGE.md. Continuous minimization is exact for independent full balls, while our finite grid is already a valid upper bound. Fixed intercept makes the equality witness potentially infeasible, so do not call the benchmark's sensitivity sharp. Determinant is separate. |
| ALG-002 | Deferred | Trace-copy ordering may help compact kernel moments, but the fixed intercept breaks full feature rotation; no transfer of sharpness to embedded person changes. |
| ALG-003 | Adopted | General positive atom energy partition subsumes split-Gram proof in SHRINKAGE.md. Current split uses orthogonal temporal projections and selected columns; both contain y but do not double its energy. Not a proof for cross-person scatter. |
| ALG-004 | Adopted as modeling restriction | A future varying-coefficient benchmark must preserve directed cross-kernels or expanded design. Current constant within/between split does not establish equivalent varying-coefficient estimands. |
| ALG-005/006/007 | Deferred | Functional rank and local inverse approximations are candidates for compression comparisons; rank does not predict utility, determinant privacy, or weak identification. Prioritize matched anchor/ramp evaluation and exact-reference error. |
| ALG-008 | Adopted as negative scope condition | Crossed effects cannot inherit a two-independent-ball oracle or rely on precision norm alone. No crossed-effect mechanism claimed here. |
| ALG-009 | Adopted | Existing agenda already compares targeted, feasible GLS and full likelihood candidates; next evaluate ramp+anchor on the same design and distinguish slope, covariance and prediction objectives. |

## Dispositions: mechanism review

- XREV-001 deferred until fixed public downstream workload established. A witness certificate on one codec is not an estimator lower bound.
- XREV-002 inapplicable to current whole-person add/remove geometry (event-level amplification differs).
- XREV-003/009 deferred; no free correlated extension claim. Near-contact rates must be checked, not just saturated witnesses.
- XREV-004/006 adopted as reconstruction experiment design: compare unregularized noise perturbation where defined, Euclidean PSD projection and noise-aware floor; separate boundary behavior from high-signal rank deficiency. Existing floors remain heuristics.
- XREV-005/013 deferred: confidence-set construction not yet implemented; do not borrow validity under unrelated sampling models.
- XREV-007 adopted for boundary/weak-identification study: compare nonprivate identification limits with private experiment and reconstruction separately. Noise-corrected latent likelihood is not automatically an observed-data likelihood.
- XREV-008/011/014 adopted as representation pointers, not shared calibration: trajectory-local projected Grams and scores vs nonadditive institutional scatter. No generalized runtime compiler.
- XREV-010 adopted as inference requirement: compute affine noise covariance in encoded coordinates before nonlinear repair; account for dependent persons within institutions.
- XREV-012 deferred production consolidation; preserve isometric svec conventions in research.
- XREV-015/016 adopted as domain constraints for future integration: distinguish person, institution, partition, row bounds and aligned features/responses. No transport theorem for our institution-coupled workload yet.
- XREV-017/018/019/020 deferred: pooled mass, selected product-ball and rotation-based trace calibrators require actual domain/adjacency; current orthogonal temporal energy split and fixed intercept are not those unrestricted product-ball or replacement models.
- XREV-021 adopted as priority: choose public workload weights before tuning trace precision. ALIGNMENT.md proposes first-order slope risk with temporal weights; optimize that public objective and validate actual fit risk.
- XREV-022 deferred: intercept/mass allocation potentially useful for between block, but require separate physical radius and symbolic constant geometry.
- XREV-023 inapplicable to current variable-person-count addition (fixed-size replacement guarantee).
- XREV-024/025 deferred pending comparison of selected-block mechanisms against our full-Gram and split baselines. Their product-ball score proxy and robust normalized coefficients do not automatically transfer to scalar temporal regression.
- XREV-026 adopted: physical-radius semantics and estimator loss matter. ALIGNMENT.md clipping-vs-noise experiment already supports that caution; choose radii and public workload references independently of evaluation outcomes. No default/API change.

## Reusable results for synthesis and review

1. SHRINKAGE.md: conditional PSD innovation for embedded person addition; ALG-001 gives exact unrestricted two-ball bound (our contribution was the conditional identity and finite-grid Young envelope). Distinguish restricted intercept domains and joint determinant calibration.
2. SHRINKAGE.md: selected within and between Gram blocks share one R^4 squared sensitivity by orthogonal temporal energy partition even when both select response. ALG-003 generalizes this. Fails without appropriate orthogonality or multiplicity bounds.
3. ALIGNMENT.md: public temporal precision normalization trades sampling efficiency against Gaussian score variance; the first-order scalar slope risk combines quadratic sampling term and inverse squared weighted design signal. This is a workload-dependent approximation, not an exact finite-sample optimizer or privacy certificate. It motivates capped spectral weights and is reusable for other independent-unit weighted regression estimators.
4. ALIGNMENT.md: separate raw sampling loss, clipping shift, privacy+repair shift, and prediction loss; do not sum squared perturbations as independent risk components. Public physical radii can change estimator ordering. Historical validation/shrinkage noise bug was corrected; historical tables need reruns, whereas parent fit_study.py uses the correct convention.

Next independent agenda remains corrected reruns, privacy-aware temporal weights with component-specific loss, full anchor/ramp vs compact and split estimators, external reference and coverage/real-data studies. No new simulation run in this coordination-only checkpoint.


## Delegated coordination protocol (supersedes optional-only protocol)

At the beginning of each substantial research iteration, inspect structured-gaussian-model-algebra/ASSIGNMENTS.md and CONNECTIONS.md, and statistical-mechanism-review/SUGGESTIONS.md, all under python/benchmarks/<branch-name>/. Inspect relevant parent checkpoints as before. Active assignments directed to this branch are priorities, not optional suggestions. Record identifiers, latest status, progress, evidence and completion/blockers in our own checkpoints. Preserve independent judgment: challenge incompatible assumptions, duplicates or inferior directions with evidence and propose an alternative here for the algebra worker. Preserve productive existing work unless explicitly redirected. Do not edit the assignment ledger or other branches. No autonomous background execution implied.

### Assignment acknowledgement

- ASSIGNMENTS.md blob c41f6288796a83314388b084afe27f8cd7c3e58a: TASK-001 accepted, P0, active/in progress. First publish shared benchmark ladder; then tested Stage A reference and at least three comparable methods with interpretable loss decomposition. Stages B/C are downstream candidate-dependent, not required to claim Stage A stopping criterion. Previous targeted residual covariance agenda is retained as a Stage A comparison, not a separate unmatched experiment.
- CONNECTIONS.md blob 476907b59a6b0b91aa9a5bf48d7e7c84a73bd104: ALG-017 adopted for future coupled within/between selected-block calibrations, preserving actual subspaces and energy constraints; do not replace coupled domain by independent product balls. ALG-018 inapplicable to current add/remove, potentially useful for future independent-unit replacement only. ALG-019 deferred as directional support diagnostic; no joint sensitivity follows from individual directional SDPs. ALG-020 adopted as a hard scope limitation for Stage B private institutional loadings, not a population estimation lower bound or common-intercept obstruction. ALG-021 acknowledged; corrected reruns already recorded. SUGGESTIONS.md blob 9c86b72125785d9025ab141234179d42e5df9b77 unchanged.
- Common acceptance criteria adopted, including isometric Gaussian simulation, physical radii, comparable public information, separate statistical and privacy dependence, and the <=1.05 linear workload gap stopping rule only for a fixed representation and valid lower bound. No claim about nonlinear risk.
- TASK-002–008 are other workers' assignments; coordinate through benchmark contracts and research notes, not changes to their branches.

Progress: see BENCHMARK_LADDER.md for the shared specification. No new numerical execution in this acknowledgement checkpoint.
