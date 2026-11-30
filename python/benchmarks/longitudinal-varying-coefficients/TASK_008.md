# TASK-008 — Person-local varying-coefficient logistic scores and curvature

2026-11-29. Local stopping criterion met, ready for coordinator review (not an upstream completion). Research only, ideal Gaussian arithmetic. This is a non-Gaussian marginal mean model with institution-correlated observations, not a latent logistic mixed-effects likelihood or a universal GLM compiler.

## Coordination

At iteration start inspected ASSIGNMENTS blob 7eb1a3d66ea51b3ed30783217bb7bf0aac203a87, CONNECTIONS blob 81199003f029cea34258478d631856cba3ee38ed, review SUGGESTIONS blob e7e498c69838cec6d0bd23796820f227a35aeb5a, parent README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5, validation BENCHMARK_LADDER blob ce53b3be3acaff3c86f737dcb25b0c02f235bfab. The fourth assignment review transfers TASK-008 (P1) to this branch; TASK-003 and TASK-009 scoped complete, TASK-010 led by compression with validation owning execution, TASK-007 led by irregular schedules. Accept TASK-008 and prioritize it over Gaussian curvature tuning. No duplication of the shared Stage B benchmark; its new fixture is Gaussian, whereas this is a separate binary-response model.

Read predecessor GLM LOCAL_EXTENSION and EXTENSION_FIT. Adopt the score/weighted-Gram representation; the fixed-marginal row-level curvature extension depends on its saturation geometry and is not automatically a trajectory-level theorem. Do not repeat transverse residualization tuning. ALG-033/034 acknowledged as the separate cluster-score meat/inference problem; not used for the point estimator and no same-data-pilot symmetry claim. ALG-035 adopted as the current Gaussian integration boundary; no claim of logistic covariance inference. ALG-025 relevant to fixed linear target release, but does not imply that isotropic preconditioned score noise beats raw-score noise after a nonlinear adaptive solve. XREV-027/028/030 adopted: reuse the encoded-vector seam, actual person energy and explicit weighted quotient, evaluate fitted loss instead of optimizing raw moments. XREV-029 inapplicable to this additive person-local score, and XREV-031 remains a numerical gate. No native DP or implementation authorization.

## 1. Model, protected unit, and statistical target

T=8 public regular visits. Independent sampling institutions g, exogenous occupancy uniform 4..8 in simulation; valid privacy domain 0..8, stable keys and no displacement. Person add/remove at one institution, all old records unchanged. Covariate preprocessing is person-local and uses no y. Let B=(1,b) with b centered linear time and B'B=T I. Define w=x-mean(x), a=mean(x); F=[B,diag(w) B,a B], preserving both public time columns. Clip the four private feature columns by one scalar to squared energy <=R²-2T. Thus F has shared total Frobenius energy <=R². Binary y in {0,1}^T is not clipped or jointly rescaled; this is a feature-only cap, distinct from the Gaussian primary Stage B augmented clip. Both radii 2.5sqrt(T),4sqrt(T) used. Do not import Gaussian response-clipping assumptions.

Model conditional marginal means E[y_it | exogenous covariates, occupancy]=sigmoid(F_it' beta_*). In simulation this is exactly true on the returned clipped features: generate y from this probability AFTER clipping features. This does not estimate the raw-unclipped covariate logistic coefficient when that is a different model. Target is beta_* and fixed marginal probabilities at new institutions with the same preprocessing. Identifiability requires full-rank population curvature, not person or visit independence. Penalized empirical working objective

    L(beta)=sum_it [log(1+exp(F_it' beta))-y_it F_it' beta] + .5 beta' P_ref beta

is convex, and its unpenalized expected score vanishes at beta_* by the marginal mean model; a nonvanishing scaled penalty changes the population target. Dependence changes sampling covariance, not this expected estimating equation. It is NOT the joint probability likelihood of correlated binary outcomes. With independent institutions, bounded contributions and an identifiable population Hessian, cluster-level LLN/CLT can justify marginal M-estimation under the usual sample-size/penalty/privacy conditions; this note proves no finite-sample confidence intervals or asymptotic coverage. Actual cluster meat is the outer product of summed person scores, not the sum of individual or visit meats. DP pilot conditional privacy is not conditional sampling independence.

## 2. Shared conditional accumulation and actual person radius

Condition on any fixed public or previously private pilot beta0. Let p_i=sigmoid(F_i beta0), z_i=y_i-p_i, h_i=p_i*(1-p_i). The per-person negative-gradient score and Hessian of the working loss are

    g_i=F_i' z_i,
    H_i=F_i' diag(h_i) F_i.

Aggregate with ordinary sums. No cross-person interaction in these queries, despite sampling dependence. For each person, ||z_i||<=sqrt(T), 0<=h_it<=1/4, and

    ||g_i|| <= R sqrt(T),
    ||H_i||F <= tr(H_i) <= R²/4.

For a zero public pilot, replace the score bound by R sqrt(T)/2 exactly because each residual magnitude is .5. For any bounded pilot one can optionally bound z_i using sigmoid(R||beta0||); this is not needed in the experiment. The general stable local contract is a weighted feature sum plus weighted Gram, with absolute score weights bounded by A, nonnegative curvature weights bounded by C, shared F energy R, and T public: radii A R sqrt(T) and C R². If C=0 omit the curvature block. No row-level adjacency or separate feature balls are assumed. Signed bounded curvature weights still permit a Frobenius triangle bound, but PSD and convexity conclusions require more.

Normalize g_i by its score radius and H_i by its curvature radius, encode the latter isometrically. Concatenated normalized addition squared radius <=2 on the whole-person ball; use independent ideal Gaussian SD 1/sqrt(rho_joint). This is a safe joint certificate, not sharpness, optimal allocation or a fixed-marginal free-curvature theorem. Score-only radius is the appropriate score bound, with SD radius/sqrt(2rho_score). A public penalty is added at reconstruction, not measured. A DP pilot can be chosen from the same data: for every pilot output these bounds hold uniformly on the neighboring domain; adaptive sequential total rho0+rho1. No new privacy cost for solving or applying public transformations to the released vector.

Exact temporal quotient: index [1,b,w,bw,a,ab]. For arbitrary private weights h_it, pointwise identities H03=H12, H05=H14, H25=H34 hold. Symmetric 6-by-6 Gram therefore lies in an 18-dimensional linear space instead of 21. Each repeated pair has isometric Frobenius basis entries 1/2 at the four symmetric positions; an ordinary off-diagonal has entries 1/sqrt(2), diagonal 1. Projection is exact, and does not increase Frobenius norm. At an arbitrary pilot, weights are private and not constant, so earlier unweighted zero cross terms, between diagonal equality and public-column Gram from count do NOT carry over. The score has six coordinates. Thus joint payload is 24 scalars, not a whole dense higher-order moment tensor. No count required for this objective; n_ref public planning size used only for penalty. At the zero pilot additional unweighted identities could be removed, but use the same 18-coordinate quotient for a simple common baseline.

## 3. Direct preconditioned score and local remainder

Let J be any fixed linear preconditioner from the already private pilot (not necessarily block diagonal). Partition columns J_alpha,J_W,J_B into two-column blocks. Define

    l_alpha = ||J_alpha B'||op
    l_W = max_t ||J_W B_t'||/||B_t||
    l_B = ||J_B B'||op/sqrt(2T)
    r=sqrt(R²-2T).

Using triangle and Cauchy-Schwarz on the private feature block energies as in PRIVATE_CURVATURE, the directly calibrated score Jg has safe radius

    Delta_J = sqrt(T) min(R||J||op, l_alpha+r sqrt(l_W²+l_B²)).

For a block-diagonal J one can further use the orthogonal image bound from that checkpoint. All terms use public physical bounds and conditional private J, no unnoised Hessian. Direct isotropic release and raw score release followed by J both satisfy the conditional privacy claim; their covariance matrices differ. There is no automatic dominance of the former. A second-stage score/curvature payload costs separate privacy, irrespective of whether it reuses the pilot's basis.

Let delta be any coefficient step. Logistic sigmoid has |p''(t)|<=1/(6sqrt(3)). Taylor's theorem gives, for each person,

    ||g_i(beta0+delta)-g_i(beta0)+H_i(beta0)delta||
       <= ||F_i||op ||F_i delta||²/(12sqrt(3))
       <= R³ ||delta||²/(12sqrt(3)).

Proof: each residual Taylor term in the observation vector has magnitude <=|F_it'delta|²/(12sqrt(3)); its l2 norm <= sum |F_it'delta|²/(12sqrt(3)); multiply by F_i'. Aggregate remainder <=n R³||delta||²/(12sqrt(3)) with actual n, a deterministic approximation bound, not a privacy calibration using private n. Objective Taylor remainder similarly <=n R³||delta||³/(36sqrt(3)) by integrating the score remainder. Public quadratic penalty has zero third-order remainder. The released score/curvature describes a local quadratic, NOT a globally sufficient logistic statistic. Large pilot errors or steps can invalidate a Newton approximation; curvature may be poorly conditioned near saturation. Higher-order moments require separate bounds and were not justified by this small comparison. No private line search based on raw objective values is authorized by the local release.

Nonsmooth contrast: scalar Huber score psi_c(r)=clip(r,-c,c) has curvature indicator 1{|r|<c} off kinks. Starting at r=c+epsilon and shifting residual by -2epsilon yields score change -epsilon although initial curvature is zero. A uniform O(step²) bound over residuals arbitrarily close to the kink is false even for fixed feature 1. Weighted inlier Gram still admits conditional sensitivity, but a local second-order approximation needs a kink-margin condition or an explicitly smoothed loss. For ordinary Poisson, exp(linear predictor) and unbounded outcomes do not satisfy these same bounded weights without a different domain/score correction. This separates the shared accumulation operation from model-specific derivative and approximation theorems.

## 4. Noncomposition with integrated latent random effects

A true logistic random-intercept likelihood after integrating the shared effect need not be a sum of these local Bernoulli log losses. Concrete witness: scalar intercept theta, group effect A equally likely +a or -a, conditional probability sigmoid(theta+A), p=sigmoid(a)=.8 at theta=0. For one observed y=1, the marginal log-likelihood score is 2p(1-p)=.32. For two y=1 in the SAME institution the score is 2p(1-p)/(p²+(1-p)²)=.470588..., not .64. The posterior of A changes when a person is added, so old contributions change even with unchanged old raw records. This disproves person-additive transfer of the local marginal score/curvature contract to the exact integrated likelihood. It does NOT prove unbounded sensitivity of all such likelihood scores; a separately derived conditional innovation/influence bound or a different marginal estimating equation may be possible. Conditional on a public/frozen person-local weight map, non-diagonal observation weighting within a person could be included with a new operator bound and correct estimating equation, but institution-coupled weights are not covered by the proof. No arbitrary latent GLM covariance model is claimed.

## 5. Executed matched comparison

Reproduce OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python local_logistic.py. Executed NumPy 2.3.5, SciPy 1.17.0. 500 seeded single-person diagnostics at both radii, arbitrary random pilots and full preconditioners. Maximum weighted-Gram reconstruction error 8.88e-16; sampled normalized squared joint norm .553666 <=2; sampled direct-score/bound ratio .417715 <=1; sampled Taylor-remainder/bound ratio .199018 <=1. Orthonormal quotient check passed. These are ordinary floating-point checks, not exhaustive maxima or certified numerical bounds. Actual Gaussian coordinate covariance and floor described below; no production OpenDP call.

Generate exogenous within/between covariates with independent normal temporal noise and normal person level. Clip private features only, then generate y using the conditional marginal probabilities. beta_* is strength times (-.2,.25,.65,.3,-.45,.2); strength 1 or 2. To induce dependence while preserving the Bernoulli marginal, for each visit independently choose a common institution uniform with probability dep, common person uniform with probability dep, or an independent uniform otherwise, and threshold at its own p_it. dep=0 or .35; shared uniforms independent of designs. This induces within-person and within-institution sampling dependence, not a specified logistic latent likelihood. Independent held-out 64 institutions; target true marginal probabilities on the same clipped-feature domain. Training G=32,256; public R=2.5sqrt(8),4sqrt(8); 16 replicates per design setting; 256 generated training datasets (paired seeds across radii), 48 configurations after repeating at rho=.1,1,10, 768 dataset-budget instances. Average feature clipping fraction .1702 across settings. Public penalty .01*(6G)*T times diag(0,1,1,1,1,1); not private count. Nonprivate reference uses exact working loss damped Newton, up to 30 iterations; no external software cross-check or certified optimum status recorded.

Comparison uses the same 24-coordinate joint score/curvature query at public beta0=0 and actual decoded Hessian Gaussian covariance. Public two-sided Gaussian matrix-series floor t=s_H sqrt(2 ||sum E_j²||op log(12/.05)), with E_j orthonormal symmetric quotient factors, s_H=(R²/4)/sqrt(rho_joint). Factor 5.7344427401 before noise SD. Repair penalized Hessian by eigenvalue floor t. The common first-stage pilot uses .4rho, and alternative second queries use .6rho. Direct-score and raw-score updates use J from the repaired pilot Hessian; joint update remeasures local Hessian at pilot, adds same public penalty and floors. Each uses one unit Newton-like step, subtracting public penalty gradient at current pilot. No raw-data line search, no data-dependent method choice. All-budget baseline is a single local update at zero (same representation with rho), not fully optimized private logistic regression. Pilot-only, exact local curvature/noiseless update, and nonprivate reference are diagnostics, not matched private mechanisms. Standard draws paired across methods conditional on datasets; different covariance factors mean noise realizations are not identical. All alternatives independent hypothetical releases, not a simultaneous multi-method release.

Median configuration-level mean MSE ratios to the all-budget zero-pilot update:

| Estimator | Integrated coefficient | Held-out probability MSE | Excess marginal log loss |
|---|---:|---:|---:|
| Direct preconditioned score | .5243 | .5585 | .5524 |
| Raw score then precondition | .5020 | .5266 | .5070 |
| Local score + curvature | .4152 | .5005 | .4670 |
| Nonprivate penalized fit | .1961 | .2099 | .2079 |
| Exact local second update diagnostic | .2502 | .2395 | .2555 |

All private final two-stage alternatives improve median risk over the one-step baseline. Raw score wins 43/48 integrated, 39/48 prediction; direct wins 40/48 and 37/48; joint wins 38/48 and 36/48. Joint curvature is useful, but has more losses at strong privacy. Median relative held-out probability MSE by rho:

| rho | Direct score | Raw score | Joint local score/curvature |
|---|---:|---:|---:|
| .1 | .7938 | .7659 | .9295 |
| 1 | .5557 | .5318 | .5005 |
| 10 | .4882 | .4779 | .3112 |

Direct/joint median held-out MSE ratio .866,1.119,1.490 by increasing rho, direct wins 12/16,6/16,3/16. Stronger logistic coefficients (strength 2) favor remeasuring curvature: joint prediction ratio .2719 vs .4843 direct. Thus unlike a globally quadratic objective, meaningful changing curvature justifies a second local measurement in this fixture, particularly when privacy noise is small; in strong privacy simpler score-only correction is competitive. Direct isotropic preconditioning does not dominate even raw-score release and postprocessing. No general algorithm recommendation or optimality claim. Per-row paired direct-minus-joint probability-loss SE printed; no simultaneous uncertainty guarantee. Reference and local oracle illustrate approximation and noise/floor effects, not additive error decomposition.

Limitations: zero-pilot one-step baseline deliberately limited, no multi-iteration DP-SGD/objective perturbation competitor or optimized budget split, no held-out institutions with different design laws, no inference, no latent likelihood or covariance parameter estimates. Coefficient error refers to the generating clipped-feature marginal model, not an unmodified raw-feature model. Exact weighted quotient and sensitivity do not imply all local fits improve. No need to repeat a larger GLM or Huber precision sweep to meet this scoped stopping criterion.

## 6. Reusable results and disposition

VC-028: Conditional bounded person-local score + weighted curvature contract on shared trajectory energy. Logistic joint radius sqrt(2) in normalized units; zero-pilot score bound halves. Weighted product identities yield 18-coordinate curvature and six-coordinate score in the concrete varying-mean model. Distinguish private weights from unweighted orthogonality. Sections 1–2.
VC-029: Explicit global logistic score Taylor remainder, direct preconditioned sensitivity on fixed-column shared-energy domain, and Huber kink counterexample to uniform quadratic remainder. Same accumulation does not imply same approximation theory. Sections 3–4.
VC-030: Marginal logistic versus integrated latent random-effects noncomposition witness, and matched-budget result that useful local curvature depends on noise and nonlinear curvature changes. Direct isotropic score not automatically preferable to raw score. Sections 4–5.

TASK-008 accepted and local scoped stopping criterion met: one concrete valid non-Gaussian conditional score/curvature contract, useful empirical example, explicit limitations/noncomposition. Ready for coordinator review; do not alter upstream status. TASK-003 remains complete. No new generic Jacobian runtime, production code, PR or issue, no edits to sibling branches.
