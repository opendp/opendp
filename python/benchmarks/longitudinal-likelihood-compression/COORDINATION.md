# Research coordination and reusable results index

2026-11-29. User-requested coordination protocol. This file is an index and checkpoint ledger, not a shared implementation roadmap.

At the start of each substantial research iteration, read the current (assignment channel first):
- structured-gaussian-model-algebra: python/benchmarks/structured-gaussian-model-algebra/ASSIGNMENTS.md.
- statistical-mechanism-review: python/benchmarks/statistical-mechanism-review/SUGGESTIONS.md.
- structured-gaussian-model-algebra: python/benchmarks/structured-gaussian-model-algebra/CONNECTIONS.md.
- structured-longitudinal-moments: latest relevant checkpoint(s), starting from its README and inspecting branch changes as needed.

Record source revisions, new relevant permanent identifiers and dispositions (adopted, generalized, disproved, deferred, inapplicable) in the new research checkpoint or this ledger, with explicit assumptions and evidence. If a channel is unavailable, record that and retry at the next iteration. Revisit earlier entries when new evidence changes their status. Treat CONNECTIONS and SUGGESTIONS as research leads. Under the user's later delegation, active assignments targeting this branch in ASSIGNMENTS.md are research priorities, not optional suggestions. Record assignment ID, status, progress, evidence, and completion or proposed revision in each relevant checkpoint. Preserve productive independent work unless explicitly redirected; challenge invalid assumptions, duplication or inferior directions with evidence in this branch. Do not edit the coordinator's assignment/event log. Do not modify other branches or require sibling convergence. Flag broadly reusable results and their scope explicitly for synthesis/review agents. No production abstractions, issues or PRs.

## Initial coordination pass

Read SUGGESTIONS.md blob 9c86b72125785d9025ab141234179d42e5df9b77 (through XREV-026), CONNECTIONS.md blob 1560a7ff4cfccbc10ecd611a7ff15e88c4b526e6 (ALG-001–009), parent README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5 (FIT_STUDY remains the latest indexed estimator checkpoint). Both communication channels are available.

| Identifier | Disposition | Scope / rationale |
|---|---|---|
| ALG-001 | Deferred for unequal designs; adopt as common-design comparator | Exact two-ball innovation radius is useful for known-shape GLS. Unequal-design group means are coupled to private information matrices and need their own attainable-change proof; do not assume independent full balls. |
| ALG-002 | Deferred | Trace-copy rank-one oracle applies to additive trajectory kernel moments under the stated precision ordering, not automatically to nonlinear group scatter increments. |
| ALG-003 | Adopted as approximation principle, not as privacy calibration | Positive residual/mean split in UNEQUAL_INFORMATION uses the PSD approximation principle; its nonadditive group sensitivity is separately derived. |
| ALG-004 | Adopted as representation boundary | Sym(r) tensor Sym(d) projection is valid for common maps acting identically on augmented columns, not for arbitrary feature-specific temporal maps. Directed terms must be retained for the latter. |
| ALG-005 | Adopted | Functional workload rank is the correct broader perspective for scalar group-size determinant functions; group summaries are nonadditive in persons. Exact linear rank says nothing about DP utility. |
| ALG-006 | Adopted as a boundary | Two covariance parameters need not give a small exact dictionary. Supports approximate spectral/shape approaches rather than extrapolating common-schedule exact span. No new lower bound established here. |
| ALG-007 | Already independently derived; adopted as comparator | README section 4 has the same relative PSD series argument and Chebyshev refinement. No claim of new synthesis result or privacy calibration. Spectral anchors are preferable for common U and common A, while unequal designs need a different stability analysis. |
| ALG-008 | Adopted as warning | Global operator bounds alone do not certify person-level sensitivity of crossed-effect workloads. Fixed-slot counterexample is not automatically a variable-size likelihood counterexample. |
| ALG-009 | Adopted, investigation ongoing | SPECTRAL_ANCHORS scalar oracle experiment and parent's FIT_STUDY motivate selected covariance scores and private pilot GLS. Full matched-budget comparison remains open. |
| XREV-001 | Adopted | README gives scalar determinant workload gap certificate; future quadratic workload comparison needs actual change witnesses. |
| XREV-003/009 | Deferred | No free extra precision claim; near-contact and cross-block bounds not established for nonlinear group summaries. |
| XREV-004/006/007/010 | Adopted as evaluation criteria | Count-consistent reconstruction and scalar oracle diagnostics completed; actual noisy-statistic likelihood, weak identification and repair-aware risk remain open. |
| XREV-008/011/014 | Adopted as scope distinction | Ordered ramps and selected quadratic moments can share accumulation concepts; nonadditive group means require model-specific calibration. Generic quadratic grammar does not settle this case. |
| XREV-015/016 | Deferred | Preserve heterogeneous blocks and whole-person contribution semantics in future design. No integration work requested on this branch. |
| XREV-019/020 | Deferred for this geometry | Pooled unnormalized scatter and exchangeable partition correlations are relevant comparators but not established for regularized anchors or nonexchangeable smooth matrix-shape classes. |
| XREV-021 | Adopted as priority principle only | Compare public workload weights and actual fit loss before fine trace optimization; the cited star-workload gap is not a theorem for hierarchical anchors. |
| XREV-022–026 | Inapplicable as quantitative guarantees; relevant evaluation caution | Intercept/mass and fixed-size regression score regrets assume different domains/changes. Physical-radius semantics and matched loss remain important for any future comparison. |

Other review entries do not materially change the current research direction; consult them again if their workload becomes relevant.

## Broadly reusable results for synthesis/review

Stable local identifiers (this branch only; not ALG or XREV assignments):

- LLC-001 — Integrated survival-count ramps (README sections 1–2). For integer group occupancies, public ramp intervals give exact one-hot person-add/remove changes, exact total counts, geometric interpolation of concave determinant correction and its first log-parameter derivative, and a simple Gaussian precision certificate. Applies to grouped scalar workloads with stable IDs and one added person, not arbitrary class reassignment or multi-group contribution. Exact integer ramps remove interpolation error.
- LLC-002 — Count-consistent profile likelihood reconstruction (SPECTRAL_ANCHORS sections 1–2). The same noisy person count must enter residual-scale profiling and the per-person determinant term for the algebraic cancellation. Applies to common observation count ML; REML and irregular counts require their own derivation. Matched synthetic results suggest substantial benefit; no privacy bug is asserted.
- LLC-003 — Shared scalar spectral anchors for rotating matrix covariance (SPECTRAL_ANCHORS section 3; independently derived by random-slopes branch). Common A and U give nH information, so scalar eigenvalue anchors and the public projected tensor dictionary suffice; singular covariance permitted. Parent anchor-only sensitivity applies to full projected balls, not arbitrary fixed designs. Determinant ramps serve all eigenvalues.
- LLC-004 — Positive unequal-design residual/mean split (UNEQUAL_INFORMATION sections 1–3). For group information H>0, exact W + M^T(Lambda+H^-1)^-1 M avoids relative PSD cancellation. Uniform Loewner comparison of H to nH_* gives a relative approximation for every PSD Lambda; scalar anchors then apply to the reference mean term. Nonlinear group-summary sensitivity is bounded independently of n under a per-person information floor and whitened norm cap. Individual covariance fixed or public reference; constants conservative.
- LLC-005 — Smooth matrix-information classes (UNEQUAL_INFORMATION section 4). If normalized group shape changes O(1/n) under person addition, Lipschitz partition-of-unity weights permit bounded changes of O(n) group tensors and ramp counts. Hard reassignment does not have this guarantee. Conditional finite construction; covering dimension and Lipschitz constant may make it impractical. Not numerically validated.

Next substantive iteration retains the existing agenda: rank-deficient individual trajectories, tighter sensitivity or a targeted private pilot, then matched estimator utility. Do not claim the uniform information-floor result extends to singular individual designs. No other branches modified.

## Delegated mathematical coordination — TASK-005 acknowledgment

2026-11-29. Checked ASSIGNMENTS.md blob c41f6288796a83314388b084afe27f8cd7c3e58a, CONNECTIONS.md (entries through ALG-024), SUGGESTIONS.md blob 9c86b72125785d9025ab141234179d42e5df9b77 (through XREV-026), and parent README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5. No new review entries or indexed parent checkpoint. Assignment event history confirms TASK-005 active, initially issued.

**TASK-005 — P0 — accepted, in progress (not complete).** The assignment redirects global likelihood compression toward stable statistical workload compression for matrix random effects. This is consistent with the next direction in JOINT_MOMENTS, so no objection or duplication concern at acknowledgment. Existing LLC-006 obstruction remains a boundary, not a population estimation lower bound. Defer determinant and anchor tuning unless the common TASK-001 benchmark demonstrates a relevant remaining bottleneck.

Plan and acceptance criteria:
1. Rank-two bounded private loadings, exogenous design and stable institutions; derive marginal and cross-person covariance estimating equations, including unknown residual variance, operator null space and quantitative weak identification. Start with known mean; distinguish clipping from population moment identities.
2. Identify the smallest exact design/response tensor dictionary after public identities, with person-add/remove sensitivity on the actual coupled domain. Compare public design vs private design tensor release; no implicit public membership.
3. Use ALG-023 to compare a public local-reference score compression against the full selected moment workload with actual calibration and noise amplification, not rank alone. Distinguish direct compressed query from postprocessing an already noisy release. Use matched total privacy, physical radii and public information.
4. Provide reproducible small numerical validation or matched pilot and explicitly report estimand, domain, privacy unit, clipping, uncertainty and numerical limits. A rigorous obstruction plus admissible alternative is an acceptable completion. Respect the 1.05 certified linear workload gap stopping rule only within its stated fixed-representation scope.
5. TASK-002 owns local score sensitivity for private random-effect loadings; avoid duplicating that investigation. TASK-006 owns integrated model composition. Use TASK-001 stage B fixture when available; initial rank-two derivation can proceed independently.

New connection dispositions: ALG-017/018/019 are not direct calibration theorems for interacting group moment changes (whole independent unit and coupled geometry restrictions). ALG-020 adopted as corroboration of LLC-006; ALG-021 updates the historical validation correction, inspect current corrected evidence before using it. ALG-022 adopted as a linear Gaussian adjacent-change lower-bound tool, complementary to the arbitrary-DP two-point accuracy obstruction. ALG-023 adopted as the local information compression comparator in TASK-005; rank alone insufficient and direct compressed-query calibration must be proven separately. ALG-024 adopted as the layer-separation framework; no end-to-end model proof inferred from it.

This is an acknowledgment and priority update, not a completed matrix theorem or numerical study. No direct inter-agent message or other-branch modification performed.
