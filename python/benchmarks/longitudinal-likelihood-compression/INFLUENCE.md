# Prediction influence and bounded latent-effect objectives

2026-11-29. Follow-up to RANK_DEFICIENT.md. Known individual whitening, one institution per person, add/remove adjacency, stable IDs, arbitrary unequal designs. Ideal Gaussian arithmetic. No production mechanism, exact floating-point calibration or general estimator superiority claim.

## 1. The right conditional influence criterion

Let Y_i=A_i^(-1/2)Z_i, D_i=A_i^(-1/2)U_i and H=sum_i D_i^T D_i. For a fixed public PSD Lambda (including singular), let
    C=Lambda^(1/2)(I+Lambda^(1/2) H Lambda^(1/2))^-1 Lambda^(1/2).
For an added person x, set E=I+D_x C D_x^T. The conditional Gaussian block inverse gives the exact PSD increment
    Delta Q=(E^-1/2 Y_x - sum_i E^-1/2 D_x C D_i^T Y_i)^T
             (E^-1/2 Y_x - sum_i E^-1/2 D_x C D_i^T Y_i).
This holds for arbitrary augmented columns, not just one residual contrast. Define J_i=E^-1/2 D_x C D_i^T and L=E^-1/2. For fixed designs and independent full Frobenius balls ||Y_i||_F<=R, the exact Frobenius radius is at most
    R² [||L||op+sum_i ||J_i||op]².
Indeed bound the Frobenius norm of the conditional residual matrix by the triangle inequality, then use ||T^T T||F<=||T||F². In the scalar new-observation case (one row in T), the bound is exact for fixed designs: align all responses in one common feature direction, with each old trajectory aligned against J_i, and the new one along L. This is the block-row influence, not a global spectral norm of the original covariance. For multiple new rows the inequality need not be tight. ALG-001's two-ball oracle does not imply a rank-one maximizer for an arbitrary collection of old balls (ALG-008). If the private design varies, take a public envelope over admissible designs; never calibrate from the observed J_i.

A simpler sufficient criterion follows by duality on the Frobenius norm:
    sup_{||U||F=1} sum_i ||J_i^T U||F
      <= sqrt(n)*sqrt(||sum_i J_i J_i^T||op).
Since C H C<=C (whiten by Lambda and diagonalize its information matrix), sum_i J_i J_i^T <= E^-1/2 D_x C D_x^T E^-1/2. If n*||D_x C D_x^T||op<=ell uniformly over public admissible designs and additions, then the radius is <=R²(1+sqrt(ell))², even without a per-person information floor. This is sufficient, not necessary: direct block-row bounds can be better when only a few old trajectories influence the new one. Example: designs along coordinate axes, at most one previous person in the added direction. Other directions can have arbitrary occupancy and are irrelevant to the conditional prediction, so the direct row bound stays constant even as the global aggregate floor vanishes and n times leverage diverges. Conversely the RANK_DEFICIENT counterexample violates the bounded-row condition. The result is conditional on a stable admissible domain or public geometry, not a mechanism for privately testing that domain. Determinant increments use their separate PSD rank bounds.

## 2. Bounded latent fit: a sensitivity/fidelity tradeoff without rank assumptions

Fix a residual contrast (e.g. known regression coefficients) y_i, and assume ||y_i||<=R, ||D_i||op<=sqrt(K). The exact group quadratic is
    q_Lambda=min_{b in range(Lambda)} sum_i ||y_i-D_i b||² + b^T Lambda^+ b.
For public B>=0 impose the additional constraint ||b||<=B; call the result q_B. The same feasible set is used before and after adding a person. The objective gains a nonnegative term bounded uniformly by (R+sqrt(K) B)², hence
    0 <= q_B(new)-q_B(old) <= (R+sqrt(K) B)².
Proof: use the new optimum to bound the old minimum from above and the old optimum as a competitor for the new minimum. Empty groups have minimum zero at b=0; the argument includes group creation. This is independent of occupancy, rank, Lambda, and conditioning. It applies to any additive bounded loss with a fixed shared nuisance feasible set, even outside Gaussian models.

For an unconstrained optimum b*=C sum_i D_i^T y_i, let M=H+Lambda^+ on range(Lambda). Completing the square gives
    q_B-q_exact = min_{b in range(Lambda), ||b||<=B} (b-b*)^T M (b-b*).
If ||b*||<=B, exact equality holds. Otherwise radial shrinkage of b* gives
    0<=q_B-q_exact <= (1-B/||b*||)² b*^T M b*
                    <= (1-B/||b*||)² sum_i ||y_i||².
Last inequality follows from q_exact>=0 and the unconstrained objective identity. This is a deterministic, contrast-dependent bound, not uniform relative accuracy: LLC-006 rules out that stronger claim on unrestricted designs. Clipping the fitted nuisance can bias the covariance parameter estimate, even when its effect on fixed-effect prediction is small. Adding the original Gaussian determinant makes a surrogate objective, not the log likelihood of a normalized constrained Gaussian model. A determinant-aware normalization would change the objective. Also q_B is generally not quadratic in the residual contrast; do not release a single augmented Gram and claim it reconstructs the constrained objective for all beta. A finite public grid of complete (beta,Lambda) candidates is possible but may be expensive. In the following diagnostic beta is known zero; no slope fitting claim. For Lambda=0 the query is ordinary pooled residual energy. Joint direct anchor release has squared radius bounded by sum of squared per-anchor radii; possible increment/derivative compression remains open. The bound is not a sharp Gaussian information design.

## 3. Selected cross-person and marginal covariance moments

For scalar loadings x_i in [-1,1], unknown shared variance tau², independent residual variance sigma², zero known fixed mean, set z_i=y_i/R, a_i=x_i*z_i, h_i=x_i². Before clipping, condition on the exogenous designs and group sizes:
    E[a_i a_j]=h_i h_j tau²/R²  (i!=j),
    E[z_i²]=sigma²/R²+h_i tau²/R².
Release the pooled selected cross-person sums A=sum_g [(sum_i a_i)²-sum_i a_i²]/n_g and C=sum_g [(sum_i h_i)²-sum_i h_i²]/n_g. Empty/singleton groups contribute zero. Then E[A]=C*tau²/R²; with ordinary G=sum z_i², H=sum h_i and person count P, E[G]=P*sigma²/R²+H*tau²/R². This removes self products, as in parent FIT_STUDY and random-slopes moments, but explicitly accounts for unequal information. A sensitivity <=3 follows from the parent's cross-person scatter. The nonnegative C has sharp global sensitivity 1 over h in [0,1]: for old group size n>=1, S=sum h_i, D=(S²-sum h_i²)/n, and added h,
    Delta C=(2 S h-D)/(n+1).
D in [0,n-1], so negative change magnitude <1. Positive change <=(2S-(S²-S)/n)/(n+1)<=1 (increasing for S in [0,n], equality at S=n and added h=1). Thus [A,C,G,H,P] squared sensitivity <=9+1+1+1+1=13. This is conservative joint calibration, not an exact joint radius. Release all five in one ideal Gaussian vector.

For marginal variance regression use [sum z², sum h*z², sum h, sum h², P], each per-person coordinate in [0,1], squared sensitivity <=5. Solve the two linear estimating equations for residual and shared variance, with public denominator floors and nonnegative projection. This ignores dependence in weighting but the expectations are valid under the model; inferential covariance must account for institutions. Clipping and private substitution change finite-sample expectations. Marginal variance regression identifies variance components when h varies; when h constant only their sum is identified. Cross-person equation instead identifies shared variance if C>0, but rare nonzero loadings make C very small. These are complementary identification regimes, not a universal preference for either estimator.

Matrix generalization (not executed here): with arbitrary D_i and known residual contrast, a_i=D_i^T y_i, H_i=D_i^T D_i. E[a_i a_j^T]=H_i Lambda H_j for i!=j. Pool symmetric cross-products divided by n and solve the linear operator equation on Sym(r) with design operator
    L(S)=sum_g (1/n_g) sum_{i!=j} H_i S H_j.
Self-adjoint PSD operator in Frobenius geometry: each ordered term has quadratic form tr(S H_i S H_j)>=0 for symmetric S and PSD H_i,H_j; ordered pairing makes output symmetric. Encode this via cross-person scatter of vec(H_i), with appropriate index rearrangement, not a giant list of distinct schedules. Frobenius bound ||H_i||F<=sqrt(r) K if only op bound, or use a direct public Frobenius bound; actual radius must include this scaling. A public marginal design can make the operator public, but not when the contributing individuals or schedules are private. Identifiability requires positive minimum eigenvalue on the target subspace; no generic claim that sparse rank-one designs suffice. For unknown beta use projected augmented feature tensors and residual contrasts, plus separate privacy and reconstruction analysis. Compare against marginal covariance moments, which can identify some directions even if the cross-person operator is singular.

## 4. Executed matched-budget diagnostic

influence_study.py run locally with NumPy 2.3.5, OPENBLAS_NUM_THREADS=1. Seeds 29031/29032. 24 configurations x 40 independent synthetic datasets =960, varying institutions 32/256, rho=.5/4, tau²=.25/1/4, uniform group sizes 4/8/16/32. Each person has one observation, known beta=0, true sigma²=1 (unknown to estimators), clip radius R=5. Dense designs: signed uniform [.4,1]; sparse: signed 0/.1/1 with probabilities .5/.4/.1. Gaussian group random slope and independent residual. Average clipping below .24% in these cases. All methods are separate mechanisms, not simultaneous releases.

Exact direct anchor comparator: k=sigma²/tau² on infinity plus 2^5,...,2^-5 (12 candidates). q(k)=G-sum B_g²/(H_g+k) with normalized z; determinant sum log1p(H_g/k). At public cap N=32, exact quadratic change <=N because it is nonnegative by conditioning and the new total G<=N in the changed group. Also the conditional scalar innovation and |B_g|<=sqrt(n H_g) give <=(1+sqrt(N-1)/(2 sqrt(k)))². Take min of these public bounds per candidate and sum squares; not the exact joint radius. Direct clipped-nuisance anchors use bound (1+cap)² for finite k, 1 at infinity, cap=.5 or 1 in normalized residual units. All likelihood variants use 70% rho for quadratic anchors, 20% for determinant anchors (radius sqrt(sum log1p(1/k)^2)), 10% for person count. Same paired noise vectors within likelihood family; positive profile variance floor 1e-6 in normalized units. Both moment estimators use full rho on their respective five scalars. Denominator floors 1 in normalized statistics. All returned shared variances projected to [0,8] physical units, including oracle and noiseless comparator, to avoid an artificial advantage from bounding only moment estimates. This is post-fit projection, not constrained ML. No residual upper cap. Nonprivate reference is exact same-grid fit on clipped data, not continuous ML. Compact cross and marginal estimators use continuous moment estimates; discrete grid includes generating variance ratio and can favor grid oracle. No external package comparison, private beta fit or inferential coverage claim.

Pooled MSE over configurations/replicates for physical shared variance tau² (lower better):

| Strategy | Dense 32 | Dense 256 | Sparse 32 | Sparse 256 |
|--|--:|--:|--:|--:|
| Exact grid oracle (no noise) | .48787 | .004105 | .58180 | .02743 |
| Private direct exact anchors | 5.67813 | 6.54616 | 5.67139 | 8.58257 |
| Private cap .5 | 7.78322 | 2.76775 | 8.18471 | 3.05526 |
| Private cap 1 | 6.74090 | 4.22825 | 8.15804 | 5.40623 |
| Private cross-person moments | .76585 | .05464 | 15.30906 | 2.19188 |
| Private marginal moments | 1.95288 | .13289 | 1.36812 | .14897 |
| Cap .5 noiseless | .87723 | .89616 | .82705 | .81634 |
| Cap 1 noiseless | .48792 | .004074 | .58180 | .02743 |
| Cross moments noiseless | .53210 | .04935 | 1.32100 | .24338 |

Physical residual variance MSE:

| Strategy | Dense 32 | Dense 256 | Sparse 32 | Sparse 256 |
|--|--:|--:|--:|--:|
| Exact grid oracle | .003769 | .000566 | .004158 | .000523 |
| Private direct exact anchors | .98673 | .37429 | .99781 | .38174 |
| Private cap .5 | .27909 | .01171 | .31219 | .00419 |
| Private cap 1 | .55239 | .01816 | .57520 | .01502 |
| Private cross-person moments | .08686 | .002608 | .21360 | .02319 |
| Private marginal moments | .37493 | .03029 | .02434 | .000877 |

These are pooled MSEs, no confidence intervals, significance claims or systematic hyperparameter tuning. Direct anchor comparisons use simple conservative calibration and a crude floor, so this is not a comparison against the best private likelihood mechanism. The upper bound of 8 on tau² affects losses, especially for noisy anchors and weakly identified cross moments. Cap .5 noiseless produces clear shared-variance bias, cap 1 near exact here; actual fraction of unregularized group fits hitting cap 1 is about .3-.4% dense and 12.5-12.7% sparse (actual finite-k hits can be smaller). Lower sensitivity improves residual variance but does not make these likelihood variants competitive against selected moments. Dense designs favor cross-person moments, sparse designs favor marginal ones because h² dispersion remains appreciable but cross-person informative pairs are rare. No evidence that the gate from RANK_DEFICIENT improves fitting; this experiment instead tests a different surrogate. Raw clipping, sampling, approximation, and privacy risk are not fully decomposed, though noiseless oracle and cap/cross controls separate some components. Do not force a shared representation when a simpler target works. Next compare joint marginal/cross estimating equations and a private pilot + direct local score under actual influence bounds; preserve unknown-beta and matrix-valued cases as separate extensions.

## 5. Coordination and reusable results

Beginning-of-iteration sources: SUGGESTIONS.md 9c86b72125785d9025ab141234179d42e5df9b77 (unchanged through XREV-026); CONNECTIONS.md 0d55f2e310fae703a96da44826f79d5f5a250cec (new ALG-010–013); parent README 4ebd3b703a3d003642c1936ff490fd1314d5c5d5 (unchanged indexed checkpoints).
- ALG-010/011: inapplicable as quantitative oracle for nonadditive unequal-group objectives; commuting independent-unit workloads not this geometry.
- ALG-012: adopted as corroboration of ALG-001, not transferred to the many-old-ball problem; exact scalar new-row influence here uses a different direct witness.
- ALG-013: adopted correction. Prior validation README/SHRINKAGE numerical utility comparisons are superseded due to its off-diagonal svec variance error. Do not use those tables as current evidence. This iteration uses scalar independent Gaussian noise, so that particular error does not arise. Parent fit_study.py sym_noise averages A and A^T (correct unit isometric variance), but no new rerun of its matrix fits claimed.
- ALG-008 generalized by LLC-006 and section 1's explicit conditional block-row criterion; ALG-009 adopted via matched-budget scalar experiment. ALG-003 is not a sensitivity theorem for these nonlinear group objectives.
- XREV-001, XREV-021 and XREV-025/026: adopt actual calibrated workload and physical loss as evaluation priorities. No quantitative transfer of score-regret bounds or covariance-optimality claim.

Broadly reusable results:
- LLC-009: conditional innovation block-row influence certificate, sharp for a scalar new observation under fixed designs and full response balls. Bounded n-scaled posterior leverage is sufficient but not necessary; distinguish public domain certificates from private realized leverage.
- LLC-010: infimum of additive losses over a fixed bounded nuisance set has a global person-addition bound when each new loss term is nonnegative and uniformly bounded on that set. Gaussian latent-effect constrained objective is exact when unconstrained optimum is feasible; otherwise explicit squared-shrinkage bias bound. Not a quadratic workload for arbitrary residual contrast and not a normalized Gaussian likelihood.
- LLC-011: unequal-design covariance cross moments with design operator sum of H_i S H_j/n over distinct people. Positive semidefinite on symmetric matrices, complementary to marginal covariance identification, scalar nonnegative denominator has sharp sensitivity one. Matrix extension analytical only, with no practical utility or sharp joint radius claim.

No other branches, PRs, issues or production code modified.
