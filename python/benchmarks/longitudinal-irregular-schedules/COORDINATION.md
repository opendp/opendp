# Research coordination and disposition log

2026-11-29. User-directed protocol for this branch only. At the beginning of each substantial iteration, inspect:
- statistical-mechanism-review: python/benchmarks/statistical-mechanism-review/SUGGESTIONS.md and REVIEW_FRONTIER.md;
- structured-gaussian-model-algebra: python/benchmarks/structured-gaussian-model-algebra/CONNECTIONS.md (if present);
- structured-longitudinal-moments: latest relevant checkpoints and file revisions.
Record source revisions, relevant entry IDs, and dispositions (adopted, generalized, disproved, deferred, inapplicable) in the iteration checkpoint or append here. Evaluate assumptions independently; a suggestion is not an instruction to change direction. Identify reusable mathematical results explicitly, with their conditions and limitations. Do not write to source or sibling branches. Checks occur at active research iterations, not as autonomous background work.

## Initial coordination check

Read the review channels (unchanged from REFERENCE_ENERGY.md): SUGGESTIONS.md blob 9c86b72125785d9025ab141234179d42e5df9b77; REVIEW_FRONTIER.md blob 4f34e3df49bf10bb902d6069d970e7c0518d2d18. CONNECTIONS.md is now available, blob 1560a7ff4cfccbc10ecd611a7ff15e88c4b526e6. Parent directory inspected; relevant checkpoints README.md 4ebd3b703a3d003642c1936ff490fd1314d5c5d5, TRAJECTORY_LAGS.md 410c277dcfc2475d6dd8775369ba167b2b05ecc7, PERSON_HIERARCHY.md d8ebfa96c1ebcb6374c8a2c94c8380dbd8a0e6a8, ANCHOR_DIFFERENCES.md 61db403903004b3fdacd23d862fca8357564c154, FIT_STUDY.md 820997310af8e34a64039c87f09d475fcf668e59. Reviewed relevant portions of the three latter notes. The parent's compact covariance-moment result reinforces the plan to prioritize covariance estimation separately from fixed-effect estimation; its common-schedule assumptions do not transfer directly.

| Entry | Disposition | Reason / next action |
|---|---|---|
| ALG-001 | Deferred | Independent-ball conditional innovation oracle may help irregular institutional random effects, but common-design sharpness requires rechecking under person-specific schedules and weighted mean/precision domains. |
| ALG-002 | Deferred | Fixed common observation kernels and combined Frobenius-ball symmetry are not the private irregular schedule domain. May use per-schedule envelopes, not assume a universal rank-one contact. |
| ALG-003 | Adopted and generalized | Positive copy-axis energy envelope fits both ordinary and reference-weighted OU edge hats. See reusable precision bound below. |
| ALG-004 | Adopted as constraint | Basis-expanded edge moments retain directed cross-feature contributions; do not symmetrize individual directed lag blocks prematurely. |
| ALG-005 | Adopted as interpretation | Existing infinite-gap lower bound is a linear workload rank obstruction, not a lower bound on nonlinear estimation. |
| ALG-006 | Deferred | Relevant to nugget/random-slope inverse families, not needed for explicit OU precision. Few parameters do not establish small span. |
| ALG-007 | Deferred comparator | Local Neumann expansion with spectral radius q is potentially useful for richer covariances. OU relative edge interpolation needs no common affine covariance pencil, so retain it. Private geometry requires a uniform spectral certificate. |
| ALG-008 | Adopted as caution | Institution coupling cannot be calibrated merely by an operator norm bound. Different observed-data adjacency from zero-imputed slots must be respected. |
| ALG-009 | Adopted | REFERENCE_ENERGY.md already separates approximation, noise and clipping; next benchmark selected covariance moments and private-pilot GLS. |
| XREV-002 | Inapplicable | Event replacement geometry not trajectory add/remove. |
| XREV-003 | Deferred | Slack/contact analysis after selecting useful workload. |
| XREV-008/014/015/016 | Adopted in scope | Bounded quadratic blocks and public caps; trajectory-preserving grouping required, not merely pooled row distance. |
| XREV-021/025/026 | Adopted | Physical-radius and estimator-specific utility matter; compare simple public allocations before adding optimizers. |
| XREV-010 | Deferred for inference | Affine Gaussian variance reconstruction is valid for fixed contrasts in ideal arithmetic, not for nonlinear clipped/fitted likelihood inference. |

## Reusable result for synthesis: pooled mass plus contrasts for positive energy partitions

A direct specialization of ALG-003, useful for reference-weighted OU edge hats and other PSD partitions. Suppose k output Gram blocks A_i are PSD per protected person and sum_i tr(A_i)<=V. With symmetric isometric coordinates and copy precision

    H=(1-t) I_k + t 11^T, 0<=t<1,

the per-person squared encoded norm is

    (1-t) sum_i ||A_i||_F^2 + t ||sum_i A_i||_F^2 <= V^2.

Both terms individually bounded by V^2 by PSD and trace energy. Thus joint add/remove calibration is unchanged relative to isotropic blocks; replacement squared sensitivity <=2V^2 by nonnegative encoded inner product (all H entries nonnegative). Equality of the addition bound needs a feasible one-block rank-one witness, e.g. a singleton OU trajectory if energy cap attainable. For scalar residual contrast v with decoder weights c, its ideal Gaussian variance is

    V^2 ||v||^4/(2 rho) *
    [ ||c_perp||^2/(1-t) + ||c_parallel||^2/(1+(k-1)t) ],

where c_parallel is projection onto span(1). Encode a normalized pooled Gram and orthogonal copy contrasts with two scalar precisions; no dense covariance needed. At reference lambda0 all decoder weights are one, so variance improves by factor 1+(k-1)t; pure contrasts worsen by factor 1/(1-t). No covariance dominance, no extra privacy budget, no universal benefit. At t=1 only pooled reference Gram survives, suitable only if the intended workload is exactly pooled. For expected squared scalar contrast loss under a PUBLIC workload distribution, put A=E||c_perp||², B=E||c_parallel||². If A,B>0, minimizing this certified variance over t in [0,1) gives

    t*=max(0, (sqrt((k-1)*B)-sqrt(A))/(sqrt((k-1)*B)+(k-1)*sqrt(A))).

Proof: differentiate the strictly convex objective A/(1-t)+B/(1+(k-1)t). If A=0,B>0 use pooled-only endpoint; if B=0 use t=0; k=1 no contrast. The same expression with expected ||v||^4-weighted A,B applies if public residual contrasts vary. This result optimizes only the two-eigenvalue precision family for a linear workload under the stated radius certificate; not actual fitted parameter risk, determinant/count noise, arbitrary feature precision, or coupled group scatter. Reference-weighted positive hat interpolation preserves the requisite energy partition. This is an analytical proposal; no simulation or novelty claim in this coordination pass. Compare with direct pooled regression, specialized covariance moments, and independent reference hats in future experiments.

## Independent priorities

Continue the compact irregular covariance-moment and pilot/direct GLS comparison, then local and shared random-effect stability; do not expand implementation or pursue generic dense optimizers merely because of synthesis suggestions. The new pooled/contrast precision is an optional small comparator, not a change to the research objective. No production changes or sibling modifications.
