# Privacy-aware spectral weighting

2026-11-29. Ideal arithmetic, person add/remove, research only. Channel inspection at start: SUGGESTIONS.md 9c86b72125785d9025ab141234179d42e5df9b77, CONNECTIONS.md 1560a7ff4cfccbc10ecd611a7ff15e88c4b526e6, parent README 4ebd3b703a3d003642c1936ff490fd1314d5c5d5. All identical to last COORDINATION.md inspection; no new IDs. Advance XREV-021 (public workload weights before trace tuning) and XREV-026 (physical radii); adopt ALG-003 for the orthogonal within block. ALG-001 remains adopted as an unrestricted-ball exact result, not an equality claim on fixed-intercept domains. ALG-009 anchor/ramp comparison remains pending.

## 1. Exact optimizer of a first-order risk proxy

Consider one centered scalar covariate and response. Assume independent people, exogenous covariate and residual vectors, public common orthonormal eigenbasis with independent design and residual covariances having positive eigenvalues c_j and r_j. Random intercepts vanish on the centered subspace. Let m be the public planning sample size, b a public slope reference, R the combined trajectory Frobenius bound. Only release the weighted 2x2 Gram (or its selected entries), using a PSD temporal weighting with eigenvalues w_j>=0. Sensitivity <=R² max w_j. Isometric Gaussian entries have diagonal SD s=R² max(w)/sqrt(2rho), off-diagonal SD s/sqrt(2). At an unclipped, well-conditioned population Gram, linearize the slope ratio. The sampling variance of its score is m sum c_j r_j w_j²; Gaussian score variance is (1/2+b²)s². Divide by squared expected Gram. Multiplying the resulting proxy by m gives

    F(w) = [sum_j c_j r_j w_j² + gamma max_j w_j²] / (sum_j c_j w_j)²
    gamma = (1/2+b²) R^4 / (2 rho m).

This is a first-order approximation to slope risk, not an exact finite-sample or clipped-population objective. In particular the random denominator, clipping bias, floor, and sampling/privacy cross terms are not included. No inferential validity claim.

**Theorem (exact minimizer of this proxy):** for strictly positive c_j,r_j and gamma>0, choose the unique h>min r satisfying

    sum_j c_j (h-r_j)_+ = gamma.

Then w_j = min(1,h/r_j) minimizes F. Sort r, compute h=(gamma+sum_{j<=k} c_j r_j)/(sum_{j<=k} c_j), choose the first prefix with h<=r_{k+1}, with r_{last+1}=infinity. This is O(T log T), no generic optimization. Proof: normalize sum c_j w_j=1 and introduce t>=max w. Minimize strictly convex quadratic sum c_j r_j w_j²+gamma t² under linear constraints. KKT gives w_j=min(t,lambda/r_j), with positive lambda (equality multiplier in half-objective convention). Stationarity in t gives gamma t=sum c_j(lambda-r_j t)_+. Substitute h=lambda/t and use scale invariance. The candidate satisfies all KKT conditions and is unique under the normalization. For gamma=0 use ordinary inverse variance. The public privacy-dominated threshold gamma>=sum c_j(r_max-r_j) yields exactly OLS. As gamma tends to zero, normalized weights converge to ordinary GLS. Unlike replacing phi with a smaller AR parameter, this caps the precision directly.

**Reusable result for synthesis/review:** any commuting scalar weighted regression score with independent-unit sampling term diagonal in public modes and an L-infinity-squared sensitivity penalty has the same capped spectral rule. No novelty claim. It does not directly generalize to multivariate noncommuting designs, multiple coefficients, institution-coupled full GLS, private covariance, or arbitrary Gaussian precision. A public choice of m,c,r,b is required; using actual private values without accounting is invalid. A conservative public m reference is permissible but affects utility. The beta_ref=0 experiment removes knowledge of slope, not the public design/covariance assumptions.

## 2. Executed experiment

Run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python optimal_weights.py (NumPy 2.3.5, SciPy 1.17.0). Independent convex epigraph formulation checked 100 positive random spectra/gamma values using SLSQP, max relative objective discrepancy 2.62e-14 (initialized at analytical solution; algebra proves global optimality, numerical check is a sanity check not independent global certificate).

Same generator as ALIGNMENT.md, T=8 phi=.85, individual/group variances .5, six people per simulated institution. Compare ONLY within coefficient error; previous combined slope loss concealed potential gains because between-person uncertainty dominated. 3 alignments (flat, low and high residual variance), 32/256/1024 institutions, radii 2.5 and 4 sqrt(T), rho=.1,1,10,100, 96 replicates, 72 configurations, 27,648 private fits. rho=100 is intentionally very weak privacy, asymptotic diagnostic. Public design/residual spectrum and planning count from simulation specification; no private tuning. Oracle public b=.6 and coefficient-free reference b=0. All methods release only the centered 2x2 Gram for within slope; same total rho, matched bounds and common standard Gaussian noise (corrected svec). No between-slope or held-out prediction claims here. Independent sample/noise seeds 71000+j/81000+j. Noiseless raw, clipped, and noisy estimates; report shifts as RMS, not additive independent loss. Paired MSE difference SE per configuration; no multiple-testing claims.

Across 72 configurations, oracle capped beats OLS in 49, ties in 19, loses in 4 (rounded RMSE); beats GLS in 58. Coefficient-free capped beats OLS in 49, ties 15, loses 8; beats GLS 57. Median RMSE ratios relative to OLS .8581 and .8507. All 19 oracle ties correspond to exact identity weights. Median ratios by rho:

| rho | GLS | capped | capped b=0 |
|---:|---:|---:|---:|
|.1|1.523|1.000|1.000|
|1|1.166|.952|.954|
|10|.790|.785|.782|
|100|.692|.679|.682|

Selected configurations, within-slope RMSE:

|alignment|institutions|radius/sqrt(T)|rho|OLS|GLS|capped|capped b=0|
|---|---:|---:|---:|---:|---:|---:|---:|
|flat|32|4|.1|.17178|.27727|.17178|.17178|
|flat|32|2.5|10|.01660|.01667|.01401|.01403|
|flat|256|2.5|1|.00773|.00721|.00630|.00628|
|high|1024|4|1|.00456|.00708|.00422|.00425|
|high|1024|4|10|.00439|.00331|.00296|.00298|
|high|1024|2.5|1|.00942|.00488|.00513|.00489|
|flat|32|2.5|1|.02654|.04308|.02676|.02730|

At flat 256, radius 2.5 sqrt(T), rho=1, capped minus OLS paired MSE -.0000201 (SE .0000044). At high 1024, radius 4 sqrt(T), rho=10, paired difference -.0000105 (SE .0000024). Worst oracle relative loss about 0.8% in rounded RMSE. At high alignment with tight clipping (30.55% clipped), ordinary GLS can beat capped because the proxy ignores clipping bias. For high 1024 radius 2.5 sqrt(T), rho=.1, capped sampling/clip/noise shifts .00393/.00735/.00303, again showing clipping can dominate. The coefficient-free rule is promising but still uses oracle public covariance and design, and does not dominate oracle capped or GLS. No deployment recommendation.

## 3. Historical Gaussian correction: actual reruns

Re-executed validation.py --trials 12 and shrinkage.py --trials 48 in the local runtime with corrected symmetric_noise. Both smoke checks passed. Reference nonconvergence remains 1/12 in the 256-institution zero-variance case; retained. These results supersede historical tables in README.md and SHRINKAGE.md. Core result survives. Example correlated case phi=.65 vi=vg=.5, 256 institutions:

|rho|ML|REML|OLS|compact|feasible GLS|oracle GLS|
|---:|---:|---:|---:|---:|---:|---:|
|.1|.017|.017|.035|.146|.469|.326|
|1|.017|.017|.022|.046|.311|.295|
|10|.017|.017|.020|.023|.109|.091|

At rho=1, compact covariance RMSE (.156,.424,.332,.151), at rho=10 (.076,.301,.188,.151), ordered phi, residual, individual, institutional variance. REML (.009,.032,.050,.034). Feasible GLS never beats OLS in the correlated rows. Corrected shrinkage: 18 correlated settings; old GLS, conditional GLS, shrink25, shrink50, split OLS, split GLS, split50 wins vs OLS = 0,0,3,2,11,0,6; median RMSE ratios 4.113,4.097,1.463,1.985,.992,1.073,1.010. Exact conditional identity checks unchanged. Reruns use the committed scripts; full per-row output can be regenerated. Do not use historical uncorrected tables for further quantitative comparison.

## 4. Next

Evaluate misspecified public spectra and size references, public-training or privately accounted pilot weights, component-specific inference and clipping-aware risk. Compare anchor+ramp likelihood to improved split estimators on common designs, without assuming the latter solves covariance estimation. Cross-check nonprivate reference against external statistical software and real datasets still pending. No OpenDP native mechanism, finite precision certification, changes outside branch, PRs or issues.
