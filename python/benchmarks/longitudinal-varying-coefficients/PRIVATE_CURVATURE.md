# Pilot-derived curvature for targeted mean estimation

2026-11-29. Independent follow-up to TARGETED_MEAN after scoped TASK-003 completion. Research only, ideal Gaussian arithmetic. New statistical workload: remove the population-reference-curvature assumption from the conditional targeted mean update, rather than further tuning Fourier Gram noise.

## Coordination

At iteration start inspected ASSIGNMENTS blob 0bc6447c3e84f9c68ffc3b88f7a1e74f5c1262d1, CONNECTIONS blob 29176b057b5f100553d4217f6fc73fc9f68c8da3, review SUGGESTIONS blob 9c86b72125785d9025ab141234179d42e5df9b77 and parent README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5. The second assignment review formally completes TASK-003 (scoped common-loading regular-schedule model); TASK-009 belongs to random slopes and likelihood compression, with our mean domain as an input. No new mandatory experiment here. TASK-001 BENCHMARK_LADDER blob e56671c6e31e9c77bc7c4394e4c5b0fbf5d80cf4 now links executed Stage A and Stage A likelihood results. Stage B is still a candidate-dependent extension. The present study uses our previously declared alternate two-public-column varying mean/common intercept model, not Stage A or primary Stage B private loading. No absolute-risk comparison with the other branches.

- ALG-027 adopted as a caution for covariance after mean fitting: even residual scores can confound squared mean error and variance. This study does not resolve the resulting statistical identification issue.
- ALG-028 deferred for this model: phase invariance handles a common projected shift, not general varying-coefficient errors; our residual clipping also breaks its exact translation argument. Do not import its variance identification without a new proof.
- ALG-029 acknowledged: scoped mean codec is accepted and available to TASK-006/009. Prior results do not establish a private-loading covariance fit.
- ALG-025 adopted in TARGETED_MEAN; extend the conditional query to an already private, data-dependent preconditioner here. This is not a fixed-linear optimum. Review XREV-021/025/026 inform actual public noise scales and held-out loss. No new review entries.

## 1. Conditional sensitivity without population curvature

Keep the fixed-public-column design F=[B,diag(w)B,(a/sqrt(T))B] and exact 17-coordinate mean codec of HIERARCHICAL_MEAN. Two public columns, T=8, r²=R²-2T. Private expanded design and response satisfy ||diag(w)B||F²+2a²+||y||²<=r². Person add/remove inside institutions, stable person-local centering and clipping; old records and group membership unchanged. Independent institutions are sampling units, not privacy units.

Condition on the DP pilot beta and its noisy Gram A (including public penalty). Any SPD preconditioner H computed from this same release is now fixed for the next query; it costs no new privacy by itself. Let J=H^-1, use Q=I and clip each residual to Euclidean radius S. The unweighted update with public damping eta>0 is

    beta_new = beta + eta/n_ref [ J sum_i F_i' clip_S(y_i-F_i beta)
                                - J P_ref beta + N ],

where N is isotropic centered Gaussian with SD Delta/sqrt(2rho_update). Bound Delta using only public caps and conditional J, never the realized private unnoised Gram. The penalty term and n_ref=6G are public conditional on pilot. For any full J partition its columns as J_alpha,J_W,J_B and put

    l_alpha = ||J_alpha B'||op
    l_W = max_t ||J_W B_t'|| / ||B_t||
    l_B = ||J_B B'||op / sqrt(2T).

Then a safe full-matrix bound is Delta = S [l_alpha+r sqrt(l_W²+l_B²)]. Indeed the contributions of the private design blocks have norms at most l_W ||diag(w)B||F and l_B sqrt(2)|a|; triangle plus Cauchy-Schwarz gives the claim. For block-diagonal J the three images are orthogonal, giving the tighter Delta=S sqrt(l_alpha²+r² max(l_W²,l_B²)) from TARGETED_MEAN. Neither is generally a sharp oracle. For every fixed output of the pilot both bounds hold on the full admissible neighboring domain; adaptive zCDP composition applies. No need to guarantee that the noisy Gram resembles the true Gram for privacy. Damping can be deterministic postprocessing of the noisy increment. No full institutional GLS score used.

## 2. A high-probability contraction certificate for clipped-design quadratic objectives

Write G=sum F'F+P_ref >=0, A=G+E, where E=sum_j s Z_j E_j is the decoded Gram Gaussian series, E_j public symmetric factor matrices, Z_j iid standard normal, s the known pilot coordinate SD. Use the standard matrix Gaussian series tail bound

    Pr(||E||op > t) <= 2p exp(-t²/(2 s² ||sum_j E_j²||op)).

The same bound applies separately to each principal block with its actual restricted factors and block dimension. Set overall failure level .05 and use either one full threshold or three block thresholds with failure .05/3 each. Define the full H as (A+t I)/n_ref with its eigenvalues floored to max(t/n_ref,1e-8); for block H do this separately on diagonal blocks with corresponding t_j. This always gives SPD even when the noise event fails.

On the full good-noise event, n_ref H >= G; hence eigenvalues of H^-1/2 G H^-1/2 / n_ref lie in [0,1]. On the simultaneous block good-noise event, each n_ref H_j >= G_jj. Any PSD block matrix with b diagonal blocks satisfies G <= b diag(G_jj): represent G as a Gram and use ||sum_j v_j||²<=b sum_j||v_j||². Thus the preconditioned eigenvalues lie in [0,b], here b=3. If G is positive definite, the unclipped noiseless quadratic update strictly contracts toward its minimizer in the H norm for any 0<eta<2/b, in particular eta=.5; the full H allows eta=1. In singular cases the statement is nonexpansiveness, with possible unit eigenvalues in null directions. The good-noise event has probability at least .95 for each fixed dataset under the ideal pilot Gaussian law. This is an optimization statement for the **unclipped residual score** on the already clipped design, not an event on which privacy holds. Residual clipping, new Gaussian noise, and bias relative to the raw population mean all remain. No general inference or convergence guarantee for the actual noisy estimator. An undamped block step has no uniform contraction guarantee; included as a utility comparator.

These upper curvature bounds can be quite conservative. In the fixture the public unit-coordinate Gram thresholds before SD and n_ref scaling are 1513.40 full and (77.97,1466.96,370.81) for alpha, within, between. It is the actual decoded Gram covariance that matters, not just the dimension. Do not replace the full Gram guarantee by the block guarantee at step one without justification.

## 3. Executed experiment

Reproduce OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python private_curvature.py. Executed with NumPy 2.3.5. 500 random single-person diagnostics: max Gram/cross discrepancy 3.91e-14; max sampled true-radius/bound ratios .95086 (block) and .68499 (full), both <=1. Algebra, not the sample maxima, supplies the certificate.

384 generated training datasets (2 G values 32/256 x 4 A0--A3 covariance regimes x 3 covariate-scale scenarios x 16 replicates), reused across rho=.1,1,10: 72 configuration rows, 1152 dataset-budget pairs, eight computed mean fits per pair. The three scale scenarios use paired seeds, not independent evidence. T=8, fixed public B, cap R=4sqrt(8), residual cap S=2.5sqrt(8), same coefficient truth and covariance regimes as HIERARCHICAL_MEAN. Raw covariates use centered independent standard normal temporal noise and independent normal level plus its sample mean; independently scale the within and between blocks by (1,1), (.5,2), or (2,.5). These are distinct raw design laws, not changes to physical bounds or regression coefficients. Generator draw order differs from prior scripts, so do not claim identical datasets even at nominal scale. Raw held-out covariates at 64 independent new institutions; target is true fixed conditional mean. No external data.

Compare all-rho reusable mean (mean-only), .75rho reusable mean, and .25rho reusable pilot + .5rho targeted correction. The latter methods reserve .25rho for covariance but **do not execute that covariance query in this experiment**, so only mean risks are reported, not new joint covariance results. Same standard pilot and score draws across alternatives. All use the same 17-coordinate strategy and penalty .005 n_ref T P. The pilot and mean baselines use a two-sided matrix-series eigenvalue floor (slightly different from earlier one-sided floors). Targeted variants: nominal raw-population reference with scales (1,1); private upper block curvature undamped and half damped; private full upper curvature; distribution-free isotropic public T I plus penalty; oracle raw-population curvature with known actual scale (extra public information). The oracle raw reference need not equal clipped-data curvature. Private preconditioners use only already noisy A, public n_ref and public cap-dependent noise factors, not the true design scales. No covariance weighting. All choices fixed in code; no private best-method selection. Full-score bound is conservative and no attempt to optimize precision. Printed per-row paired difference SE for private block vs split; not a formal simultaneous inference result.

Median configuration-level MSE ratios to .75rho reusable mean (integrated / held-out prediction):

| Design scales (within,between) | Nominal reference | Private block | Private block half-step | Private full | Isotropic public | Oracle raw reference |
|---|---|---|---|---|---|---|
| (1,1) | .534 / .575 | .832 / .822 | 1.029 / 1.020 | .899 / .928 | .466 / .509 | .534 / .575 |
| (.5,2) | 1.169 / 1.319 | .992 / 1.160 | 1.139 / 1.248 | 1.039 / 1.238 | 1.245 / 1.398 | .531 / 2.145 |
| (2,.5) | 1.836 / 5.575 | .865 / 1.126 | 1.125 / 1.288 | 1.099 / 1.218 | 1.603 / 4.112 | .931 / 1.761 |
| All 72 | 1.107 / 1.301 | .875 / 1.053 | 1.092 / 1.185 | 1.025 / 1.167 | 1.113 / 1.352 | .668 / 1.443 |

Private block wins integrated loss in 49/72 and held-out loss in 30/72 vs split; against nominal reference, 44/72 and 48/72. It reduces nominal held-out loss by median ratio .211 in (2,.5) and .911 in (.5,2). Across all settings median private-block ratios vs split for alpha/within/between errors are 1.183/1.031/.887. All-budget reusable mean median integrated/prediction ratios vs split .871/.859 (not a joint-output comparator). Nominal wins neither metric in any (2,.5) row. Nominal-scale isotropic correction is especially strong, but also fails under scale imbalance. Damped block wins just 12/72 integrated and 8/72 held-out. Mean clipping fractions .0475/.2708/.2043 respectively, so altered clipping target is a major confounder in stress cases. Median score radii pooled across settings nominal 10.976, private block 10.356, full 9.416, isotropic 9.680, oracle 23.650 before dividing by n_ref. Large oracle score amplification and raw-design weighting can reverse prediction gains even with correct raw-population reference. No claim of a universal ranking, sharp bound, or distinct additive decomposition of clipping/sampling/privacy effects.

## 4. Decision and handoff

VC-022: Adaptive pilot-Gram preconditioning of a directly calibrated bounded person score: a safe full-matrix norm bound and tighter block-diagonal bound, both conditioned on already private curvature. No extra Hessian query or population law required. Fixed public columns and actual shared expanded energy are essential. Section 1.

VC-023: Full/block upper-confidence curvature constructed from actual decoded Gaussian series gives an unclipped quadratic contraction certificate (block count b gives eta<2/b); this is distinct from DP, actual clipped-score convergence or statistical accuracy. Section 2.

VC-024: Negative/conditional utility result. Pilot-derived block curvature protects against grossly wrong nominal curvature but does not retain nominal-reference gains reliably in held-out prediction, and provably conservative damping hurts this fixture. No evidence for replacing reusable mean estimation by a generic adaptive curvature refit. Section 3.

TASK-003 remains completed at its scoped level. This independent experiment addresses a new reference-robustness question, not an assignment prerequisite. The next priority is integration support for TASK-006/009 if a concrete compatibility gap appears, rather than repeated tuning of this fixed update. Separate covariance fits remain available in previous checkpoints; no new covariance execution or inference claim. No shared Stage B private loading fixture, native DP, finite precision proof, production code, PRs/issues or sibling edits.
