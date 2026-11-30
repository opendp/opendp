# Cluster-score inference under person privacy

2026-11-29. Mathematical work on the formerly unacknowledged TASK-007. Ideal arithmetic, no native privacy or general confidence interval claim. Independent institution sampling is not institution privacy. See ASSIGNMENTS for reassignment decisions.

## 1. Stable cluster score and unnormalized meat

At a fixed public scalar null/reference, let x_i be a scalar bounded person-local score with |x_i|<=B, including all fixed public projection and weighting factors. The score can be a clipped odd residual score. For stable institution IDs define S_g=sum_(i in g) x_i, U=sum_g S_g, V=sum_g S_g². A whole person adds/removes, old records unchanged, with public maximum group occupancy N>=1 (valid-domain adjacency, not an unproved displacement rule). Empty groups contribute zero.

Adding x to a group of old size n<=N-1 changes U by x and V by 2 S_g x+x². Hence |Delta U|<=B and |Delta V|<=(2N-1)B². Both are attained at the same adjacent pair (all scores B, add B to size N-1). On the full independent bounded-score domain the exact normalized joint Euclidean addition radius for (U/B,V/[(2N-1)B²]) is sqrt(2). More generally any nonnegative diagonal precision on these normalized coordinates has exact squared radius equal to its trace. This is also a safe bound for restricted actual scores, but sharpness may not survive restrictions. No public total count, public group count, or independent privacy units assumed. If score map is conditioned on a private pilot, freeze it for this proof and compose the budget. Do not use a sampling-symmetry argument to establish privacy.

The matrix version for a fixed-dimensional vector score ||x_i||<=B has Delta V=S_g x'+x S_g'+xx', with Frobenius radius <=(2N-1)B² by triangle inequality, attained at aligned vectors on full balls. Joint radius sqrt(2) for the vector sum and isometric matrix meat under the same normalizations. This uses exactly the ordinary Gram and stable group sum operations. It is not a statement about the distribution of vector-score confidence regions.

Unbounded occupancy cannot generally be removed from the ordinary sandwich meat: scalar aligned scores attain linear growth. Normalizing V by group size changes its sampling target; in particular sum_g S_g²/n_g estimates variance for a score sum with weights 1/sqrt(n_g), not for U. If occupancy is exogenous and each conditional group score has zero mean, weighted scores may target the same root, but their sensitivity, curvature and statistical variance all change. For weighted score a(n_g)S_g, addition has magnitude <=B (|a(n+1)|+n|a(n+1)-a(n)|), with a(0)S=0, and its outer-product meat must be recalibrated jointly. No automatic parallel composition. In particular using only sum_i x_i² misses cross-person correlation and is not a valid plug-in for V except under additional sampling assumptions.

## 2. A finite-sample test at a fixed scalar null

Assume, at the true fixed null, the scalar S_g are independent and symmetric about zero conditional on any fixed exogenous designs and occupancies being considered. This holds for jointly centered Gaussian residuals within each group followed by a fixed odd bounded person score and fixed weights, with independent institutions. It need not hold for a same-data fitted residual, response-dependent clipping of the augmented design, estimated nuisance, endogenous schedules, or general asymmetric errors. For nuisance fixed by an independent pilot, symmetry still requires the null score to be centered at the correct nuisance, not merely independent.

Conditional on the magnitudes |S_g|, nonzero signs are independent fair Rademachers; zero scores do not matter. Let the ideal Gaussian release of normalized coordinates use rho-zCDP at radius sqrt(2), so decoded U_tilde=U+Z_U and V_tilde=V+Z_V have independent centered Gaussian noises with standard deviations sigma_U=B/sqrt(rho), sigma_V=(2N-1)B²/sqrt(rho). (Other valid allocations may be used if the actual noise laws are known.) Because cosh(t a)<=exp(t² a²/2), the conditional moment generating function of U_tilde is at most exp(t²(V+sigma_U²)/2). Chernoff gives

    Pr(|U_tilde| > sqrt(2 (V+sigma_U²) log(2/alpha1)) | magnitudes) <= alpha1.

With V_plus=max(0,V_tilde+Phi^-1(1-alpha2) sigma_V), Pr(V_plus<V)<=alpha2. By the union bound the test

    reject if |U_tilde| > sqrt(2 (V_plus+sigma_U²) log(2/alpha1))

has finite-sample type-I error <=alpha1+alpha2. The proof does not require U and V statistically independent. Conditional on design and occupancy it uses only symmetry, cluster independence and the actual Gaussian law. No true V or count is disclosed or supplied to reconstruction. The clipping is candidate-centered odd score clipping, not a claim that ordinary clipped OLS residuals retain symmetry. The same test for a vector contrast is valid pointwise with a fixed scalar projection; no adaptive selection of that contrast after looking at noise or data unless separately justified.

This is a fixed-null test, not automatically a reusable confidence interval. Testing a collection of nulls on the same data must have a joint privacy release or sequential budget accounting. A confidence set on a predeclared finite parameter grid can be formed by accepting every tested point, with pointwise coverage of the true grid point when each test is valid; privacy must cover the full released family. Off-grid coverage, nuisance profiling, power, simultaneous vector inference and efficient continuum inversion are separate. Releasing U and V at an arbitrary estimated mean and pretending they are symmetric at the truth is invalid. This is deliberately an elementary, conservative inference baseline, not an optimal interval procedure. The sampling sign argument is independent of the DP proof and would need the actual native sampler tail law for production inference. A cluster CLT / robust sandwich alternative may be substantially more powerful but has distinct regularity conditions.

## 3. Executed diagnostics

Run OPENBLAS_NUM_THREADS=1 python check_cluster.py. Local execution, NumPy/SciPy, seed 291135. N=8,B=1. Checked 80,000 random scalar add/remove pairs, max ratio to exact joint bound .829097; aligned analytic witness attains equality. Fixed-null simulation: G=32 or 256, deterministic occupancies 4..8, independent Gaussian shared institution effect SD 1.5, individual error SD 1, score clip(y,-1,1), true null mean zero. alpha1=.04, alpha2=.01; 10,000 independent draws per setting, rho=.1,1,10. No estimated nuisance, fit, trajectory generator or alternative-power comparison. In the person-iid meat diagnostic below the actual sum of individual squared scores is supplied nonprivately, so its failure is statistical, not added noise. Oracle-meat column uses actual cluster V with the same noisy U.

| G | rho | private cluster test rejection | oracle meat rejection | wrong person meat rejection |
|---:|---:|---:|---:|---:|
|32|.1|.0013|.0039|.1619|
|32|1|.0031|.0048|.1675|
|32|10|.0031|.0033|.1707|
|256|.1|.0050|.0054|.1719|
|256|1|.0058|.0059|.1691|
|256|10|.0051|.0051|.1699|

These Monte Carlo estimates are not the coverage proof. The actual test is highly conservative relative to .05; power and narrower methods need evaluation. No claim of superiority to conventional cluster-robust inference. Primary result is that changing the privacy unit from institutions to persons does not justify changing the sampling covariance from clusters to persons, and that an explicit stable meat query is available at finite occupancy.

## 4. Coordination and next priorities

Reviewed all 16 branch comparisons, latest TASK_009 and TASK_009_IDENTIFICATION, STAGE_BC_REFERENCE, PHASE_PAIR_STATE, PRIVATE_CURVATURE, parent INTEGRATED_MODELS (unchanged this pass), reviewer ARCHITECTURE_SYNTHESIS and SUGGESTIONS through XREV-031. Parent last responded to TASK-006; TASK-010 integration response not verified in this pass. Under the user's new policy, treat nonresponding task owners as inactive for those tasks; see append-only assignments for transfers, not a factual claim about worker execution outside visible commits.

TASK-009 both components now meet scoped stop: lead joint 27-coordinate bounded score and clipped baseline, independent multirow null/projection theorem, pilot obstruction and cross-institution correction. Lead's hybrid lost in all eight private-pilot configurations on independent Stage B-style data, a negative result not universal dominance. No need to pursue another fixed-score optimization. Common Stage B/C generator and exact nonprivate reference now available on validation. Remaining main deliverable is common Stage B paired comparison and integrated specification. Cross-institution correction from identification branch cancels projected mean in population under iid exogenous design and independent/fixed pilot (before clipping); samplewise common translation cancellation is not heterogeneous same-data pilot cancellation, and marginal nuisance remains.

Reviewer converges on existing OpenDP encoded-vector transform/decoder seam and selected statistical moments; supports narrow person-local contract and normalized pair primitive candidate. Irregular worker's PHASE_PAIR_STATE supplies exact bounded lattice recurrence and per-group rounding error bound, a useful numerical direction but not native certification. Varying PRIVATE_CURVATURE finds public-reference targeted score gains fragile, private curvature block only partly remedies prediction; no generic adaptive preconditioner default. Keep numerical accumulation and noise-law gates distinct from ideal proof. No other branches, production code, PRs or issues modified.

The cluster test offers a concrete reassignable inference starting point (not a required default), and the scalar/vector score and meat sensitivity argument is independent of model family. Prefer useful coverage/power checks or a scoped impossibility over a new generic inference subsystem.