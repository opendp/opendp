# Longitudinal research synthesis — pre-closure handoff

2026-11-29. TASK-011 parent specification accepted; common combined private execution remains the only open assignment. This is the mathematical and statistical consolidation record, conditional on that outstanding evidence, not closure of TASK-011 or a production design authorization. No additional benchmark, new model family, worker assignment, or change to declared comparison.

## 1. Pinned review and stopping state

- Parent b14d4a958a72efba01d3676945765e703bf6f6f5: GAP_INFORMATION_REVIEW, prior STAGE_BC_SPECIFICATION.
- Algebra 115902b554364f34c800bd0812e27dabd4786a31: ASSIGNMENTS e6f45db5516d4fa1794896db98c78179f71ab370, CONNECTIONS e5dafac343006ff7bba03a183356544c15c9bcca. Eighth review closes TASK-007; TASK-001–010 scoped completed. TASK-011 active, validation first missed cycle after specification; grace threshold three. Parent scoped responsibility complete. No transfer, no duplicate execution, no new family. ALG-045/046 inference results and ALG-047 synthesis adopted with stated scope.
- Validation d14e17777f658719b5629c23f4d8ae99d331e9d5: LAG_BOX_AUDIT; head checked twice this iteration, no combined results observed. Do not infer process state. Stage B historical reconstruction issue caused no change in 192 actual noisy fits.
- Compression 1be9bcbdc0884c3c9ad441628c26f37c8228fa21: STAGE_B_CLOSURE unchanged, exact 20-coordinate coefficient-only regular quotient and noise-only design/target-width diagnostic.
- Random slopes 143f4fb848a31e1f1da666f907f7e605332ddd8e: COORDINATION_CLOSURE, retains rank-two compact and projected comparisons and lattice handoff; no new task or evidence requiring another pair optimizer.
- Varying ae89f80a641c7a6a44f5dda807265ba62727049c: COORDINATION records PILOT_PERTURBATION (not independently rederived here), deterministic pilot-shift diagnostics, previous IRREGULAR_MEAN and negative smoothing-selection study. Do not transfer actual private raw design error into public noise calibration.
- Irregular 60410298ffab0fb3b397868c38f01d8cc0a0abea: GAUSSIAN_PHASE_INFERENCE, optional raw Gaussian common-location bounded odd-score confidence set and finite binary design strata with nuisance projection. 6 configurations x2000 replicates; nearly zero small-G power, observed coverage 1 for projected nuisance sets, no continuum general varying design transfer. TASK-007 formally complete in coordinator ledger; follow-up predates that acceptance.
- Reviewer cb82e32ffa7f2d4a6eca689be85cf8362c58a158: SUGGESTIONS 0b0f1ad699d047b5865ab986deb87de93d26329a, XREV-033 new square-root-weight integer product route; ordinary row prototype owned by reviewer. XREV-027–032 retained. No duplicate numerical prototype.

## 2. Statistical model versus estimator: consolidated frontier

All primary longitudinal models use whole-person addition/removal within stable institutional membership, no displacement, bounded person features and explicit visit/occupancy contract. Independent institutions are sampling clusters. The following table records representative strategies, not equivalence of their releases or objective functions.

| Scientific model/target | Admissible moment strategy | Critical scope and evidence |
|---|---|---|
| A regular fixed effects, within/between | Selected clipped mean normal equations (7 coordinates) | Exact regular within/between orthogonality; Stage A common fit favors targeted mean over full joint likelihood; clipping changes raw target |
| A regular random intercepts and AR | Conditional 6-coordinate lag/pair/count covariance; scalar residual likelihood as alternative | Correct fixed raw mean, shared pair mass, nonzero innovation; scalar likelihood competitive for variance, no universal default |
| B regular varying fixed mean | Dense 28 augmented Gram or 27 coefficient-only, exact regular coefficient-only 20 projection; separate 20-coordinate deficit codec | Common benchmark used 28; literal intercept alone fixed, time column privately clipped, exact quotients do not prove private risk advantage |
| B regular private random slope covariance | 19 global trajectory moments or 27 projected compact | Common global better residual variance, projected better shared covariance; no universal winner; hybrid characteristic update not default |
| C irregular common-intercept OU | Actual-time selected Gram plus gap and bounded residual moments; phase variant | Exogenous variable visits, informative separated gaps, common scalar projected phase; phase improves shared variance 9/12 common configurations, slow decay remains weak |
| B+C varying mean, private shared slopes, OU | 27 selected mean (or full 28) + 42 covariance, two cross-block variants | Specification accepted, exact conditional population identification and safe radius, combined private fit outstanding; gap information proxy strongly unfavorable |
| Scalar clustered inference | Five-coordinate affine score/meat, or five phase coordinates at common location; finite binary strata nuisance projection | Honest finite-sample test under actual null symmetry and ideal noise; conservative, especially small cohort; not general raw Gaussian varying-design inference |
| Marginal logistic / robust mean | Bounded person-local score/curvature at frozen reference, model-specific Taylor/kink analysis | TASK-008 scoped; marginal mean is not integrated latent random-effect likelihood; iterative improvement not universal |

Sources: INTEGRATED_MODELS, STAGE_BC_SPECIFICATION, GAP_INFORMATION_REVIEW, validation STAGE_A_LIKELIHOOD and STAGE_B_COMPARISON, irregular SHARED_STAGE_C and TASK_007/GAUSSIAN_PHASE_INFERENCE, varying TASK_008 and PRIMARY_BASIS, compression STAGE_B_CLOSURE. Originating fit experiments read, not rerun this iteration.

Distinguish targets: raw conditional mean, clipped working mean, individual/shared/residual variance, dependence rate, prediction at new institutions, sampling confidence set. A good mean estimator can be worth releasing even when covariance decomposition is uninformative. Model specification must not require all parameters be jointly estimated by one likelihood engine. A mean-only all-budget release is a valid prediction comparator, not a joint-output method. Target-specific covariance methods can be legitimate alternatives, not permission to use raw data to select which release to make.

## 3. Shared accumulation mathematics and nonshared stability

The essential computation is a small set of bounded local feature maps followed by selected sums, ordinary symmetric outer products, and stable grouped reductions. The following state identity makes the relationship between normalized pair scatter and cluster meat precise without conflating their sensitivity.

Let x_i in R^d be a bounded person-local vector, fixed conditional on any prior release. Maintain for one institution

    n = count
    S = sum x_i
    B = sum x_i x_i'
    P = sum_{i!=j} x_i x_j'.

Then S S'=B+P, and the state can be updated without total-minus-self cancellation:

    P <- P+S x'+x S'
    B <- B+x x'
    S <- S+x
    n <- n+1.

Merge disjoint states by adding B and counts and using P=P1+P2+S1 S2'+S2 S1'. Deletion reverses the update with S-x. These are exact algebraic identities, independent of the statistical sampling model. The actual query need not retain B if only P/n is required; need not retain P if only S S' or local Gram is required. For dot-product-only output use cheaper scalar trace state. Do not require a universal full state for every workload.

Different decoders have different neighboring changes:
- Person-local additive B: increment xx', Frobenius radius <=b² for ||x||<=b.
- Normalized ordered distinct-pair P/n (empty zero): addition into n>=1 changes by (Sx'+xS'-P/n)/(n+1), radius <=b²(3n-1)/(n+1); singleton creation zero. N>=2 yields d_N b². Old pair weights all change.
- Unnormalized group meat S S': addition change Sx'+xS'+xx', radius <=(2N-1)b²; singleton creation nonzero. P/n does not replace this in cluster sampling inference. Aligned full-ball vectors attain meat bound. Pair count/mass and institution mean have separate changes.
- Actual design operator C obtained by ordinary scatter of h_i=svec(H_i) followed by fixed reshuffle R=(3 P_sym-I)/2. Contraction and invertibility do not by themselves establish any domain stability. With PSD local H the nonnegative-inner-product bound applies; signed response pairs need general d_N. Direct C vs decoded M have different noise covariance.
- Projected quadratic cross equations factor through ordinary pair scatter of u_i=E[d_ik x_ik] and PSD Q_i=E[d_ik d_ik']; product probe weights are essential. The local Q_i=H_i² case preserves cross null but can worsen weak-direction conditioning. Arbitrary nonseparable reference-dependent nonlinear pair scores are not covered.
- Global centering Q=A-MM'/W subtracts a nonlinear global function of unreleased group state. It needs its own change proof (CENTERED_CROSS), is not postprocessing of A,C alone, and is not a default.

Thus one may share group-state computation for these concrete cases, but not silently reuse pair sensitivity, count weighting, or noise law. No general pair-kernel or tensor API required. Ordinary cluster meat is a genuine additional *workload*, not necessarily an additional accumulation algorithm. Sampling weights must match score and meat. Joint score/meat release must include all interacting blocks in the calibration; releasing multiple separate alternatives is not free. No new empirical result in this state observation.

## 4. Implementation proof obligations (review handoff, not authorization)

Preserve six distinct contracts from reviewer ARCHITECTURE_SYNTHESIS: model/estimand, strategy, geometry, accumulation, information/encoding, reconstruction. Each of the following must have an independently testable specification for a concrete consumer.

1. Actual stable feature map and domain. Literal intercept and jointly bounded person energy; actual schedule/visit order, public visit and occupancy caps, stable person/institution keys; no private selection causing other persons to be displaced. Separate raw private loading from clipped mean features; validate every permitted input or supply a deterministic bounded local fallback. Quantization can alter statistical target even when privacy holds. Record actual adjacency and physical units; no row-level sensitivity imported to whole-person records.
2. Exact selected local products or proven numerical error. XREV-032/033 give integer norm-checked selected row products with rational public factors and exact chunk/merge arithmetic; a person-local trajectory must enforce shared Frobenius energy across visits, not just independent row bounds. Use a literal intercept or its public affine/visit-mass encoding with explicit actual integer scaling; variable m cannot be decoded as T_max times person count. The ordinary weighted row reference alone does not certify the nonlinear basis/time/response transforms. Check actual local integer cap exactly; approximation utility separate.
3. Interacting group state. Use exact integer/rational forward recurrence and occupancy normalization (lattice handoffs), explicit empty/singleton/max-occupancy states, merge and deletion tests. Ordinary signed pair vs PSD design pair vs cluster meat use distinct bounds above. Public N controls group range, not total person count. Use bigint or checked chunk sums rather than silent global overflow. Private gaps and hat weights must obey actual norm/mass caps; class boundaries and final rounding need declared semantics.
4. Fixed encoded vector and actual sensitivity. Apply selected quotient/reshuffle/rational factor with a proof on actual change set, not arbitrary entrywise rounded Cholesky factors. One final lattice rounding yields dimension-dependent additive allowance in integer radius as reviewer and random-slopes prove. If using groupwise rounding instead, charge changed-group rounding and preserve exact global sums; these are different routes, not both free. No unproved total-data-size floating error bound. Use actual metric map for multiple edits if established, not just one-edit claim.
5. Native noise and decoding. Existing integer Gaussian carrier is promising; native input/scale conversion, actual ideal law match, saturation and rail handling must be verified. Discrete variance is not nominal scale squared exactly; INTEGER_NOISE_HANDOFF gives formula and MGF proxy. Actual decoded covariance, including isometric factors and correlated pooled coordinates, must be propagated before nonlinear PSD repair; saturation changes covariance. Conditional stages compose with all prior outputs frozen; sampling dependence is separate.
6. Reconstruction and statistical validation. Public bounds/floors and exact small constrained solves where appropriate, explicit weak-design fallback/uncertainty labels. No raw private diagnostic, adaptive unaccounted refit or exact training score disclosure. Actual quantized estimator needs target and empirical accuracy assessment; noise-aware inference needs actual null symmetry or a valid bias/error bound and actual tails, not only privacy.

The reviewer retains actual native prototype and extraction ownership. First ordinary regression/PCA before longitudinal complexity, preserving current encoded-vector/decoder seam. The existing longitudinal work supplies concrete test cases, not a demand to implement all of them: Stage A bounded within/between Gram, primary regular and irregular basis fixtures (including directed-lag skew), scalar/group matrix pair updates, projected factorization, actual irregular gap hats. Require explicit proof when replacing ideal arithmetic with a specific integer or float implementation. No new public model DSL, universal optimizer or generic inference API warranted by current evidence.

## 5. What the outstanding combined evaluation should decide

Keep the declared TASK-011 fixture and paired comparison. Parent GAP_INFORMATION_REVIEW explains why the two increment equations can be weak even at oracle mean and shared covariance: expected local log-rate noise-only SD 7.71 interior / 33.73 slow at G=256,rho=1, unknown scale. This is a local linear proxy, not actual bounded-grid RMSE or a general lower bound. Do not retrofit grid/allocations from these predictions. Report actual empirical component errors, oracle/noiseless/approximation and pilot shifts, parameter-boundary/fallback frequencies and design conditioning (synthetic diagnostics only). If rate poor, report identifiable narrower targets or mean-only rather than claim failure of entire model. If a specific covariance target materially benefits from one of the two cross strategies, document it; no requirement for a global winner.

Proposed stop after a valid small common comparison (coordinator decides):
- Whether successful or negative, mark only the scoped combined ideal-moment research question resolved, not native DP or general inference.
- Preserve specialized compressions as optional strategies, select defaults only after actual target/utility evidence and review.
- Shift priority from expanding model families and precision tuning to mathematical synthesis, reviewer implementation proof gates and scoped inference where useful.
- Do not commission new benchmarks to fill capacity. Reopen a direction only for a concrete scientific target or implementation blocker not covered by these results.

At present no common combined execution observed; no premature completion. This synthesis is conditional, not a claim that an expressive jointly fitted model is empirically useful at all budgets. No scripts, new experiments, numerical certification, production changes, issues/PRs or other branch modifications this iteration.
