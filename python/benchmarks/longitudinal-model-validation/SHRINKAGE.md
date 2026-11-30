# Can better calibration rescue private GLS?

**Numerical correction:** The original symmetric Gaussian helper had excess off-diagonal variance. The theoretical results are unchanged, but the empirical tables below are historical and require reruns with the corrected helper. See [ALIGNMENT.md](ALIGNMENT.md) for the correction and newly executed results.

Second checkpoint, 2026-11-29. Common schedule, one person add/remove, public maximum group size N, combined trajectory Frobenius bound R. Ideal Gaussian zCDP only. Follow-up to validation.py and README.md; no production code.

## 1. Conditional likelihood increment: PSD rather than a signed difference

Write A for individual covariance shape, P=A^-1, v=P1, a=1'v, g for institutional variance ratio. An institution of n existing trajectories has trajectory-matrix sum S. On adding a trajectory x, condition the new Gaussian observation on the old ones (apply the block inverse identity to each column of the augmented design-response matrix). Define

    c=g/(1+n*g*a), L=c*1*v', H=(A+c*11')^-1
    Q_new-Q_old=(x-L S)' H (x-L S).

This identity holds for all augmented columns, not only the true residual, and for n=0. In particular the full inverse-weighted Gram is monotone in PSD order under addition, although the regularized scatter correction by itself is not. Its Frobenius change is bounded by ||H^(1/2)(x-L S)||_F². Since ||x||_F<=R and ||S||_F<=nR, an ideal public bound on the radius in units of R² is

    max_(0<=n<N) inf_(t>0) lambda_max[
      (1+t) H + (1+1/t) n² H^(1/2) L L' H^(1/2)].

Proof: vectorize feature columns, and use the dual characterization of Frobenius norm. For unit dual matrix U, the support function is bounded by R(||H^(1/2) U||_F+n||L' H^(1/2) U||_F). Square and apply Young's inequality to the two summands. The bound follows from the spectral norm of the indicated PSD operator acting columnwise. Any positive public t provides a bound; a finite grid of t is sufficient, not an uncertified maximization over private data. For n=0 or g=0 use lambda_max(H) directly. Take min with parent triangle bound. No exact sharpness or finite precision claim.

Executed 9,600 random increment checks across four covariance shapes and eight occupancies (including n=0); maximum sampled Frobenius change / certified-in-ideal-arithmetic bound .9056762. Direct Gram differences agree with the conditional identity to 1e-12 absolute tolerance plus NumPy default relative tolerance. These are diagnostics, not a numerical certificate.

| phi | individual ratio | group ratio | old radius / R² | new radius / R² |
|---:|---:|---:|---:|---:|
|0|0|0|1|1|
|.35|.25|.25|2.5304|2.2109|
|.65|.5|.5|4.8930|4.6652|
|.9|.5|.5|18.7185|18.4299|

The improvement is modest at strong AR dependence. More importantly, the new bound preserves PSD increment geometry, useful for future trace/selected-block strategies.

## 2. Separate the estimands without paying a second privacy budget

Under the constant-coefficient within/between design, let E be an orthonormal basis for the centered temporal subspace and q=1/sqrt(T). Project [within covariate, y] onto E, and [intercept, between covariate, y] onto q. Release the two selected Gram blocks: within weighted by a public PSD contraction W and between unweighted. The total squared Frobenius sensitivity is at most R^4: if e1,e2 are the squared energies of the projected selected blocks, e1+e2<=R² by orthogonality and column selection, and e1²+e2²<=R^4. Independent isometric Gaussian noise on both blocks with SD R²/sqrt(2 rho) is one joint mechanism, not two mechanisms each using rho. This holds even though y appears twice. W is the inverse of the projected public residual covariance, normalized to spectral norm one. Both random intercepts vanish from centered observations. The between estimate is intentionally marginal OLS, not a full joint GLS; it ignores institution dependence in weighting and would need valid cluster-aware inference. Varying coefficients need not preserve the orthogonality, as sibling varying-coefficient checkpoint explains.

## 3. Executed comparison

Reproduce with OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python shrinkage.py --trials 48 (NumPy 2.3.5, SciPy 1.17.0). 24 configuration rows, 48 replicates each, eight methods (9,216 private fits, with datasets reused across rho and seeds reused across covariance regimes). Same T=8, cap 8, radius 4 sqrt(T), intercept-preserving clipping, slope target and noise-aware reconstruction as first checkpoint. Seeds 19000+k (data), 29000+k (noise). Paired common standard Gaussian draws for all full-Gram candidates; independent split-block draws shared among split candidates. Across full vs split families only datasets are paired. Monte Carlo SE for the paired squared-loss difference is reported by the script. All methods are separate alternatives, not simultaneous releases. No optimization of shrinkage on the private dataset. Except OLS and split-OLS, all comparators use additional public knowledge of truth: no feasible/private-pilot claim. Full GLS shrink25 and shrink50 scale covariance parameters by .25 and .5, not covariance matrices; split50 shrinks AR covariance toward I by .5. Scope: within/between slope error (not intercept, prediction or inference).

Selected rows, RMSE of two slopes:

|groups|phi|rho|OLS|old GLS|conditional GLS|shrink25|shrink50|split OLS|split GLS|split50|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|32|.65|.1|.4594|.7168|.7125|.6253|.6623|.3487|.4546|.4181|
|32|.65|1|.1388|.6111|.6080|.4197|.5393|.1267|.1774|.1404|
|256|.35|1|.0270|.1101|.0939|.0359|.0456|.0279|.0300|.0286|
|256|.65|.1|.0520|.5495|.5463|.1527|.3064|.0507|.0682|.0556|
|256|.65|1|.0351|.4184|.4065|.0465|.0861|.0362|.0388|.0367|
|256|.65|10|.0337|.1279|.1215|.0295|.0339|.0342|.0342|.0340|
|256|.9|10|.0372|.4882|.4862|.0334|.0432|.0376|.0377|.0375|

Across 18 correlated settings, wins against full pooled OLS: old GLS 0, conditional GLS 0, shrink25 3, shrink50 1, split OLS 12, split GLS 3, split50 8. Median configuration RMSE ratios respectively 4.46, 4.45, 1.39, 2.66, .973, 1.083, 1.008. Mean clipping fractions .22-1.99%. At 256 groups, phi=.65, rho=10, shrink25 minus OLS paired MSE difference -.00027 (SE .00017), so the modest gain is not clear with this sample. At 32 groups, phi=.65, rho=.1, split OLS minus pooled OLS MSE difference -.08948 (SE .04750). Report these as exploratory, not significance or universal ordering. Full covariance weighting is consistently bad under the tested reconstruction; tighter calibration alone does not reverse it.

## 4. Coordination and next steps

Read the initial random-slopes, irregular-schedules, varying-coefficients and likelihood-compression sibling README checkpoints. Likelihood compression now has determinant ramp increments, including a fitted ramp study; test those in the parent anchor comparison on the same within/between designs, rather than repeating its independent ramp-only comparison. Random slopes gives projected covariance contrasts; use those as a candidate for a separately targeted covariance estimator. Varying coefficients explicitly warns that temporal centering and basis expansion do not commute: do not transfer split-OLS without checking its estimand. Irregular schedules offers a PSD energy partition for OU innovations; a related principle is used here, but our split uses a common schedule and no gap encoding.

Next prioritize: (i) actual paired raw vs clipped vs noisy loss decomposition and new-institution prediction, (ii) covariate spectral alignment and conditioning (current within covariates iid before centering, possibly unfavorable to GLS), (iii) parent anchor + determinant ramp fits with continuous reference; evaluate weak identification with boundary diagnostics, (iv) confidence interval coverage and external software / real data validation. No public or adaptive choice of shrinkage recommended yet. The pilot does not compare every requested estimator and no external datasets or packages were used for validation. No native OpenDP or finite-precision privacy claims; no other branch changes, PRs or issues.
