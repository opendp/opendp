# Estimator utility: compact longitudinal covariance moments versus anchored likelihood

2026-11-29. Follow-up to PERSON_HIERARCHY.md and ANCHOR_DIFFERENCES.md. Person/whole-trajectory add/remove privacy, common public schedule, at most N people per institution. Ideal Gaussian simulation only. This is an actual executed numerical comparison, not a production DP mechanism, certified numerical privacy result, or comprehensive comparison against existing private mixed-model algorithms. The previous anchor covariance table was independently recomputed from its published formula and reproduced. The current work does not rerun all preceding checkpoints' randomized checks.

## 1. A substantially smaller statistical target

Consider the zero-fixed-intercept model with common slope beta,

    y_it = x_it^T beta + a_g + b_i + e_it,

where independent zero-mean group and individual intercepts have variances tau_g², tau_i²; independent individual stationary AR(1) residual processes have marginal variance sigma² and correlation phi. Require the usual exogeneity/independence conditions for the moment equations. Use common T>=3 and whole-person contributions Z_i=[X_i,y_i], Frobenius bounded after stable per-person clipping. This does not cover general random slopes, time-varying coefficients, missing visits, or arbitrary correlated regressors and random effects. Clipping can change the model; the moment identities concern the unclipped population and the true beta, not a claim that estimated coefficients or moments after clipping are unbiased.

At the true beta the three marginal residual autocovariances satisfy

    c_h = sigma² phi^h + tau_i² + tau_g², h=0,1,2.

The two consecutive differences identify phi and sigma² when sigma²>0 and phi!=1. The constant part identifies the sum of random intercept variances, but not its two components. The marginal slope can be estimated from ordinary Gram moments. For residual scalar contrasts, only the symmetric parts of positive-lag moments matter, so retain three symmetric feature matrices with temporal kernels I, (A_1+A_1^T)/2, (A_2+A_2^T)/2, where A_h is the one-sided shift. Frobenius normalize each kernel; they are orthogonal. Joint squared add/remove sensitivity <=1 for normalized whole-person ||Z_i||_F<=1 by README section 2. This is an upper bound; exactness is not needed. The unnormalized lag sums reconstruct the c_h with public time factors T-h and a private person count. No dense lag Gram or extra noise for redundant transpose coordinates.

Let u_i=Z_i^T 1/sqrt(T), and S_g=sum_(i in g) u_i. One more symmetric matrix suffices to separate the two intercept variance components:

    D = sum_(g:n_g>0) [S_g S_g^T - sum_(i in g) u_i u_i^T]/n_g.

For the true residual contrast v=(-beta,1), its expectation conditional on fixed exogenous sizes is T*(n-G)*tau_g² in physical units, where n is the person count and G the number of nonempty institutions. This follows because cross-person mean residual products have expectation T*tau_g². Exclude self products; otherwise the individual and residual variance terms contaminate the shared-effect moment. The normalization by n_g prevents sensitivity growing with institution size. Singleton institutions contribute zero; no need to reassign matrices when an institution grows. If no cross-person pairs exist, the shared variance is not identified by this statistic.

For normalized ||u_i||<=1, the exact addition norm bound at existing size n>=1 is (3n-1)/(n+1). Indeed let D_n be the group's previous matrix, ||D_n||_F<=n-1 by the triangle bound over ordered distinct pairs. Adding x gives

    Delta D_n=(S x^T+x S^T-D_n)/(n+1).

The radius follows and is attained by n equal unit vectors with an antipodal new vector. A new institution contributes zero. Thus 3 is the sharp supremum over unbounded sizes. For general radius R multiply by R². This analysis is for one added person and pooled output; group membership changes or multiple trajectories per protected user need separate calibration. Person count and nonempty institution count have joint squared sensitivity at most 2.

Use the three noisy marginal Grams to fit the slope and then compute the three residual autocovariance estimates by contrast. Fit nonnegative sigma² and total random-intercept variance on a public phi grid by least squares (simple two-variable nonnegative problem). Use D to estimate shared variance and project it to [0,total]; the remainder estimates individual variance. No likelihood search over random-intercept variances, anchor factors, or determinant histograms. This is a simple plug-in moment estimator, not efficient ML/REML, a calibrated inference procedure, or an unbiased finite-sample estimator. A private adaptive second stage or feasible GLS might improve slope utility but would have to account for additional privacy cost.

## 2. Matched experiment

fit_study.py (NumPy only, reuses check_anchor.py's factor/sensitivity). Executed with OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python fit_study.py 32. Seed 48013, independent seed 48014 for the new moment-method noise. 72 configurations x 32 trials = 2304 synthetic datasets; five private estimators per dataset (11520 fits), plus the exact and interpolated noiseless grid fits. T=8, two features, true beta=(.5,-.3), residual SD=.5; 32,128,512 institutions with independent sizes drawn from 4,8,16,32 with probabilities .35,.35,.2,.1. Public N=32; rho=.5,4,32 (the highest is a very weak privacy regime, included to see limiting behavior). True phi=.35,.7; ratios tau_i²/sigma² and tau_g²/sigma² each .25,1. Feature design has independent row and person components; no group-level regressor or intercept confounding. Whole-person combined Frobenius radius sqrt(T)*2.5; mean clipping fraction .00112856. Normalize by this public radius before releasing moments; restore response variance to physical units. Gaussian models on the original data, not exact Gaussian likelihoods after clipping.

Methods:

- Anchored grid ML: six orthonormal temporal kernels, 14 anchors at 3% approximation accuracy and cap N=32 (three symmetric feature matrices per anchor), exact-size histogram of counts plus separate person count. 40% rho for individual moments, 40% for anchors, 20% for histogram+count (squared sensitivity <=3). Compare independent and adjacent-difference factors at exact public full-ball sensitivity from check_anchor.py. Same standard Gaussian draws across the two anchor encodings. Grid phi=0,.35,.7,.9, individual ratio=0,.25,1, shared ratio=0,.25,1,4 (48 points). Includes truth, gives neither estimator continuous optimization. At each candidate use the actual linear-combination noise SD (from all Gram and anchor noise, excluding count), apply common noise-aware augmented-Gram eigenvalue flooring, then profile residual variance and combine with noisy log determinant. Use noisy person count floored at one. The log determinant is linear in noisy histogram, no nonnegative projection. This is a deliberately simple reconstruction heuristic; the floor is not a theorem about the private likelihood optimizer or finite-precision accuracy.
- Private OLS: direct raw pooled Gram on full normalized trajectory, sensitivity 1, all rho for coefficients. No covariance estimation.
- Public-shape GLS: knows true phi, individual and shared variance ratios as public information; releases the single exact inverse covariance Gram at conservative sensitivity ||A^-1||op + (||v||²/a)*max_n D_add(n,kappa) from PERSON_HIERARCHY. All rho for coefficients. A useful comparator with more public information, not a feasible general unknown-covariance estimator.
- Compact moment method: three normalized lag Grams and one cross-person mean scatter with sensitivity <=3, plus the two counts. Same 40/40/20 budget split, no anchor/noisy size histogram. OLS slopes from the lag-zero Gram and the reconstruction in section 1. Same public phi grid, but continuous nonnegative variance estimates. No privacy expenditure for candidate fits.

Each fit evaluated against the exact nonprivate grid ML on the same clipped data and against generating parameters. Both oracle and noiseless interpolated fit use the same grid and essentially zero spectral floor. The oracle's selected phi agrees with the generating phi in every trial of this particular experiment (well-separated grid points and large effective observations); this does not imply general finite-sample identification. No held-out prediction, uncertainty intervals, public datasets, separate train/test split, or comparison to a specialized externally implemented private mixed-effects estimator. Comparing estimators of the same population parameter does not make their finite-sample estimands or public information identical.

## 3. Results

All ratios are medians across configuration-level means of squared errors, not ratios of pooled MSEs. Ratios with zero denominator in the reference are computed with floor 1e-30; use caution for discrete phi estimates. No significance tests. Random-intercept error is the sum of squared errors for the two variances, not the error of their sum.

Difference / direct anchor ML, relative to same exact grid ML:

| Metric | Median ratio | Wins /72 |
|---|---:|---:|
| Slope norm squared | .96534 | 53 |
| phi | .95682 | 24 |
| Residual variance | .999997 | 36 |
| Random-intercept variances | .33010 | 66 |

Median slope ratios to private OLS (against true beta) are 13.3399, 3.4405, .8777 at 32,128,512 institutions. Difference ML wins 23/72 against OLS on true slope error. Public-shape GLS has still lower slope loss in the large-sample settings; difference ML / public-shape GLS median true slope ratios 4.6380,3.6801,2.8049 by size. Thus full unknown-covariance fitting is expensive, even after improving anchor covariance. Do not use the relative anchor improvement as evidence for the full estimator. Noiseless interpolation has median squared slope discrepancy ~1e-11 relative to exact grid ML, and selected phi matches on every trial: approximation is not the dominant problem in this experiment.

Compact moment method / difference ML, relative to generating parameters:

| Institution count | Slope | phi | Residual variance | Joint random-intercept variance error |
|---:|---:|---:|---:|---:|
| 32 | .5491 | .5346 | .01721 | .28190 |
| 128 | .9943 | .4596 | .08491 | .49601 |
| 512 | 1.3319 | 0 | .43097 | 5.02307 |
| All | .8623 | .4002 | .07232 | .36276 |

Zero ratio for phi reflects a median of ratios with exact public-grid selection, not an exact estimator for arbitrary continuous phi. Across all 72 configurations the compact method wins 42 in true slope loss vs difference ML, 49 in phi, 60 in residual variance, 40 in individual variance and 52 in shared variance. Its slope loss wins only 6 configurations versus all-budget OLS. The compact method is much more robust for variance estimation at small n, but difference ML provides considerably better joint random-intercept accuracy at large n. The very high rho settings and well-specified model favor ML in its asymptotic regime. The residual-variance advantage of the compact method also reflects the particular augmented-PSD floor and profile objective used for ML; a different reconstruction could change the comparison.

## 4. Implications and next steps

This provides a concrete reason not to equate a very expressive Gaussian codec with better statistical utility. Prefer compact model-specific score/covariance moments when they are competitive; retain anchored likelihood research as an optional candidate where the full likelihood or efficient estimation matters. The cross-person U-statistic-like scatter is a broadly reusable stable group aggregation; together with the compressed lag Gram it needs no copy-axis mixing. It naturally extends to selected projected trajectory summaries and group covariance contrasts. The earlier difference factor remains valuable for the likelihood workload and is not redundant with this simpler estimator.

Before proposing either model for production, compare against stronger specialized private mixed-effects or adaptive methods; evaluate varying schedule/length, realistic parameter misspecification and exogenous group-level regressors, stronger residual/covariance estimators and public datasets. Derive a tighter joint sensitivity for the selected marginal lags and cross-person scatter under L0/L1/Linf caps rather than generalizing the runtime codec prematurely. Also explore known covariance/low-dimensional covariance families with a small private pilot and direct GLS statistic, evaluating the composition cost. Do not force models onto moments if utility is worse. No production changes, no modifications to other research branches.
