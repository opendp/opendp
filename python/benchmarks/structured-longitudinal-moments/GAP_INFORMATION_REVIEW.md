# TASK-011 follow-up: information limit of the selected OU increment workload

2026-11-29. Parent specification component accepted by coordinator; validation owns execution. This is a narrow analytical interpretation aid for the existing fixture, not a new estimator, covariance calibration campaign or parallel benchmark. No common combined fit results observed at the pinned validation head. Ideal arithmetic, no native privacy or confidence interval claim.

## 1. Pinned frontier and dispositions

- Parent 853b747b396643e4bf4c8e4ed2505eafd6b9c47c, STAGE_BC_SPECIFICATION. No change to fixture or prescribed noise law.
- Algebra ad7f5b5ddd36beed898484a88bbfc0b74327b7b5, ASSIGNMENTS c4fb474078d250b6afdb9c37774f5447ce9e7bae, CONNECTIONS 35602ce6dfe6bc1dfc7ee0b643d0d1c75ff61f50. Seventh review accepts TASK-011 specification, validation unblocked, no ownership transfer. ALG-042/043 adopted: projected pair factors into ordinary scatter on local u_i,Q_i, same null but potentially worse conditioning; preserve declared comparison scales. ALG-044 adopted. No mandate for additional optimization.
- Validation d14e17777f658719b5629c23f4d8ae99d331e9d5, LAG_BOX_AUDIT. Prior box-LS flaw confirmed by stress cases and independently checked against SciPy; zero changes on all 192 historical raw-pilot common B releases. Thus the issue did not explain previous utility differences. Future exact solver correct; no reopen. Combined execution pending at this head.
- Compression 1be9bcbdc0884c3c9ad441628c26f37c8228fa21, STAGE_B_CLOSURE: exact regular 20-coordinate coefficient-only quotient (distinct from 20-coordinate deficit codec); conservative private design eigenvalue and target-width certificates under ideal noise, explicitly not confidence sets without valid statistical mismatch bound. Adopt diagnostic distinction.
- Varying 473113fc76c11a6d0281507057c5c40c14298619, IRREGULAR_MEAN: 25-coordinate actual irregular augmented Gram/mass-deficit codec, exact normalized addition supremum on specified unbounded-raw-response clip image; optional not primary mean in current common comparison. Actual intercept visit mass not person count. No automatic utility advantage.
- Random slopes 58abecb3e45076e717862ee8e8d92e379734f6ad, INTEGER_NOISE_HANDOFF: one final exact lattice rounding at scale 2^20, safe integer radius 2965828 for 42 coords; exact discrete Gaussian variance formula and mgf bound before saturation. Useful numerical handoff, not a native implementation or upstream local quantization proof. Keep actual finite-precision and ideal noise-law claims separate.
- Irregular 81039441ead9d49f8ad074cdaf6e0b07c5316ee4, TASK_007: explicit response to reassignment, local stop met, coordinator review pending (algebra ledger predates this checkpoint). Five-coordinate affine score/meat continuum inversion, coverage under independent symmetric institution sums and bounded affine score preserving target. Not general raw Gaussian nuisance inference; no transfer of finite-sample coverage to combined model. 12 configurations x2000 replicates, honest set conservative, private Wald can under-cover even at large G. Do not duplicate this assignment.
- Reviewer 80af02561aa3cca15d652eafb85825015632f5c6, SUGGESTIONS 99b708c315b70cbd95b8b3e60d69cebfa7c3df2c, new XREV-032: exact integer selected monomials + public rational encoder + one final lattice rounding. Adopt as numerical gate, no duplicate prototype or new sampler. XREV-027–031 dispositions unchanged.

## 2. Exact schedule-law expectation (new independent analytic check)

The combined specification's schedule law draws m uniformly from {4,5,6,7,8}, chooses a uniform m-subset of eight nominal times, then independently jitters retained times by uniform [-a,a], a=.2. Per-person edge weights sum to one: 1/(m-1) each. Define pi_k as the expected mass assigned to nominal gap k.

For fixed m, each subset has m-1 adjacent selected pairs. For a nominal gap k in 1..(9-m), there are 8-k possible starting indices and choose(7-k,m-2) choices of the remaining selected indices outside the two endpoints and intervening k-1 unselected positions. Hence

    pi_k = (1/5) sum_(m=4..8) [(8-k) choose(7-k,m-2) /
                                  ((m-1) choose(8,m))],

with out-of-range binomial zero. For k=1..5 these are exactly

    (3/4, 5/28, 3/56, 3/200, 1/350),

sum one. Short-class expected mass .75, long .25. These are public population design expectations, NOT observed private masses or allowable substitutions for noisy realized hats in the primary estimator. The minimum mass over actual datasets can be zero. Jitter cannot change the nominal gap class due to separated supports; gap g=k+U2-U1 where the independent jitters are uniform [-a,a]. Although adjacent jitter differences within a person are dependent, this single-edge expectation uses only their marginals.

For each rate lambda>0, let

    A(lambda) = [sinh(a lambda)/(a lambda)]²
    e_k(lambda) = exp(-lambda k) A(lambda)
    f_c(lambda) = sum_(k in c) pi_k [1-e_k(lambda)]
    j_c(lambda) = lambda f'_c(lambda)
                = sum_(k in c) pi_k lambda e_k(lambda)
                   [k-2(a coth(a lambda)-1/lambda)].

Derive A by independence of jitter endpoints and the uniform mgf. These formulas are exact population schedule averages for the exact gap function, independent of the loading law, not a continuous likelihood or approximation claim. Expected pooled F at G planned institutions is 6G f, because occupancy has mean 6. Actual F fluctuates and its information cannot be set to this public expectation for calibration or private fitting.

Numerical evaluation (ordinary double precision, not certified transcendental bounds):

| Regime | f_short | f_long | j_short | j_long | d log(f_short/f_long)/d log lambda |
|---|---:|---:|---:|---:|---:|
| Interior | .261292575 | .156601658 | .208109570 | .089102379 | .227487169 |
| Slow | .112275463 | .078924532 | .103193172 | .063998483 | .108225058 |

These log-rate relative slopes differ by factor 2.10. Absolute increment signal and the angle of the scale/rate derivative columns both change; looking at the ratio slope alone understates the slow-rate problem.

## 3. A local noise-only information diagnostic

Consider a deliberately optimistic deterministic Gaussian *mean experiment for this selected moment family*, not the observed data likelihood. Grant the exact mean, shared G, exact schedule functions and loading corrections for free; replace empirical residual moments by their conditional population values. For two corrected physical increment sums (S² q_c-G11 w_c), use the prescribed direct covariance release's ideal independent noise on q_c only. With rho_c=rho/2, S²=128 and joint squared radius 8, the physical standard deviation in each coordinate is

    sigma = S² sqrt(8/rho).

Other private blocks and sampling errors are omitted by design. This is a proxy at the expected design F=6G f, not a pointwise lower bound for actual datasets, nor a claim that arbitrary private strategies face this noise floor. Let local parameters be log s and log lambda, evaluated at s=1. Jacobian J=6G [f,j]. The conditional local Gaussian Fisher information for the two increment means is J'J/sigma². With s unknown, the local unbiased contrast for log lambda has variance sigma²/||Proj_(f perpendicular) (6G j)||², equivalently

    SD(log lambda) = sigma ||f|| / (6G |det(f,j)|).

This follows by eliminating the first derivative column (or solving J' l=(0,1)); the inverse-information expression is exact in the local linear Gaussian proxy. If s known, the SD is sigma/(6G ||j||). The marginal energy is not an extra independent scale constraint when individual variance nu is unknown and interior: its mean depends on s+nu, and local nu changes can absorb the derivative in s. The other blocks in this proxy are design-only or depend solely on shared G. Unknown G, noisy design and sampling covariance are separate in the real experiment. No lower bound on clipped finite-grid biased estimator risk follows; a bounded parameter grid can trivially have smaller error by shrinkage, precisely because the unbiased proxy is not that estimator. Do not infer impossibility of estimating OU decay from other statistics or full observations.

| Regime | Planned G | Total rho | Local log-rate SD, unknown s | Same, oracle s |
|---|---:|---:|---:|---:|
| Interior |32|.1|195.14|26.34|
| Interior |32|1|61.71|8.33|
| Interior |256|.1|24.39|3.29|
| Interior |256|1|7.71|1.04|
| Slow |32|.1|853.32|49.11|
| Slow |32|1|269.84|15.53|
| Slow |256|.1|106.66|6.14|
| Slow |256|1|33.73|1.94|

At equal G and rho, the slow/inner log-rate local SD ratio is 4.37, not just the 2.10 relative-ratio slope factor. At G=256,rho=1, the interior proxy SD 7.71 already exceeds the width log(3/.02)=5.01 of the entire public log-rate search interval, and slow 33.73 exceeds it substantially. This predicts substantial boundary/regularization influence, but is NOT a measured prediction error or guaranteed outcome for the validation estimator. The absolute physical increment noise scale, 362.04 at rho=1 and 1144.87 at rho=.1, is large compared to the expected corrected increment sums. A successful optimization and full-rank population identification are insufficient evidence of accurate decay estimation.

As a deterministic signal calculation at G=256, suppose correct oracle scale s=1 and exact shared corrections: expected interior physical increment sums (401.35,240.54), slow (172.46,121.23), vs noise SD 362.04 per coordinate at rho=1. When s is unknown, only the part of the rate derivative orthogonal to f helps; at slow rate, most of the derivative is nearly collinear. These calculations help explain why a purely smaller dictionary or finer gap interpolation need not solve the statistical problem. The gap interpolation error bound in STAGE_BC_SPECIFICATION remains useful, but privacy noise and nuisance confounding can dwarf it. No public population-law oracle F or known s injected into the planned fit.

## 4. Implication for the common benchmark and reporting

Keep the prescribed comparison and simple sequential decoder. If rate errors are large, compare oracle/noiseless and actual noisy diagnostics first. Distinguish:
- true exact realized class mass and derivative condition on synthetic data;
- interpolation discrepancy at exact hats;
- pilot/clipping shift;
- covariance privacy noise and repair/boundary selection;
- sampling and parameter grid approximation.

No claim that these squared shifts add independently. Report log-rate RMSE and boundary/fallback frequencies separately from physical covariance error. The local proxy is an explanation for weak information, not a substitute for executing the assigned experiment. If rate is weak but a scientifically meaningful combined variance is better identified, report that narrower target with explicit weighting, not silently fix lambda or assert covariance estimated accurately. No new score family, gap grid tuning, or extra worker assignment requested; coordinator may decide whether a distinct statistical workload is justified after the results.

For actual deployment the design diagnostic must use already private noisy hats, not exact schedule-law information substituted for realized design. At any fixed candidate lambda, let Hhat be noisy raw isometric hat coordinates and a_c(lambda) the public coefficient vector 1-exp(-lambda knot) on class c. Conditional on data, before any nonnegative projection, the variance of a_c'Hhat is sigma_c² ||a_c||² with sigma_c²=8/(2rho_c). A uniform, conservative privacy-only envelope follows from ||Hhat-H||<=sigma_c sqrt(chi-square_K(1-alpha)): bound each contrast error by this norm times ||a_c(lambda)||, simultaneously for all lambda. Interpolation error requires a separate positive mass bound (mass upper can be obtained from same norm event and class-indicator contrast). This is uncertainty about realized gap functions, not coverage for lambda or a sampling interval; do not use repaired hats as though their noise remained Gaussian. LLC-026 handles analogous design-block uncertainty for C. No new release.

## 5. Check and scope

Executed in JS tool runtime: enumerated all 4..8 subsets of nominal times and verified the displayed expected masses, evaluated closed-form f,j, determinants and proxy SDs at both rates, G=32/256 and rho=.1/1. This is deterministic algebra/numeric evaluation, no simulated estimator draws, no new common benchmark, no script committed. Source exact formulas and finite enumeration suffice to reproduce. Historical Stage B and sibling results read, not rerun. Parent TASK-011 specification remains accepted; validation responsible for paired execution. No edits outside this branch, no PR/issue or production code.
