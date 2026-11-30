# Pilot-error geometry and phase-invariant covariance scores

2026-11-29. Ideal Gaussian arithmetic, research only. Follow-up to TARGETED_INFORMATION, ALG-023/025/026, and sibling bounded-score research. No production mechanism, novelty or general fit superiority claim.

## 1. A second-order identifiability obstruction for even scores

Let X be Gaussian with SPD covariance V and mean t v, for a fixed public direction v. Let f be any bounded measurable even function on the entire observation vector (f(-x)=f(x)). At a zero mean reference its expectation is the same under the symmetrized mixture of N(tv,V) and N(-tv,V). Compare that mixture to N(0,V+t² vv'). The expectation of f agrees to second order in t, including for vector-valued bounded scores componentwise.

An explicit proof with a quantitative bound: whiten and rotate v to the first coordinate; let a=|t| sqrt(v' V^-1 v). Relative to the standard Gaussian density in this coordinate, the two density ratios are
    F(x)=exp(-a²/2) cosh(a x),
    G(x)=(1+a²)^(-1/2) exp(a² x²/(2(1+a²))).
For a<1 the squared L2 difference under the standard Gaussian is exactly
    E[(F-G)²]=cosh(a²)+(1-a^4)^(-1/2)-2 exp(a^4/2)
              = a^8/6 + O(a^12).
Indeed E F²=cosh(a²), E G²=(1-a^4)^(-1/2), and E FG=exp(a^4/2) by the univariate Gaussian quadratic moment identity. All other whitened coordinates cancel. By Cauchy-Schwarz, the absolute expectation difference of any f bounded by B is at most B times the square root of this exact expression. No smoothness of f is required. The formula also gives the local derivative identity (by differentiating Gaussian densities against a bounded f): the coefficient of t² in E f under the location shift is the covariance derivative in direction vv'.

Consequently, for a collection of even scores applied to each Gaussian institution vector, if an unknown common mean pilot error is along the institutional random-effect loading, its squared error has exactly the same local moment Jacobian column as an added variance in that loading direction. A linear estimating contrast cannot both annihilate this leading squared pilot bias and retain sensitivity to that covariance parameter. This is a population local-identification obstruction, not a DP lower bound or a claim that the original Gaussian model is unidentified. It applies to scores even in the entire group vector, e.g. quadratic residuals or cosine projections of within-group linear contrasts, including clipped even scores. If the mean error has a different direction or scores use across-institution differences, odd moments, or an independently estimated mean, the argument need not apply. If v varies exogenously across groups but the covariance perturbation is the same rank-one loading direction in each, the statement holds conditional on each design. A same-data pilot is not a fixed conditional Gaussian reference; the theorem describes the fixed or independent-pilot population experiment, not conditional unbiasedness after adaptive reuse.

This explains a concrete failure mode of ALG-026: adding squared pilot error as a nuisance column may make a target nonidentifiable, not just worsen its variance. No amount of Gaussian precision tuning repairs that local rank deficiency.

## 2. Phase-invariant moments with exactly the same addition radius

For a scalar Gaussian projection W=mu+E, E~N(0,v), release the complex characteristic score
    z(W)=(cos(w W),sin(w W)), w>0 public.
Its population mean as a complex number is exp(i w mu) exp(-w² v/2). The magnitude identifies v independently of the common mean mu. A single real cosine moment instead multiplies the covariance signal by cos(w mu), confounding a small mean error with extra variance. Using the sine coordinate is substantive: it provides a first-order mean direction.

For person-local scalar W and private person count, the joint query (sum cos, sum sin, count) has exact add/remove Euclidean radius sqrt(2): every present person contributes a vector of squared norm two. The cosine-only/count query also has radius sqrt(2) (on unrestricted W). Therefore adding sine need not worsen either existing marginal variance for this *isotropic* encoding. This is not a dominance claim over the optimized real-only Gaussian mechanism; count/contrast precision or a known mean might favor a different design.

Even a same-data DP pilot common intercept shift can be removed *exactly in law*, not by pretending conditional Gaussianity. For any finite raw dataset and any common shift b(D,pilot), the complex sum after subtracting b is exp(-iw b) times the raw sum. Conditional on data and pilot output, fresh isotropic bivariate Gaussian noise is rotation invariant and independent count noise is unchanged. The joint law of (noisy magnitude,noisy count) is therefore independent of b, for fixed w and noise scale. The pilot mechanism still consumes its own budget if released or used elsewhere; the magnitude/count mechanism itself can simply skip the common shift. This statement is about the conditional output law, not independence of the resulting estimate from the pilot on random data. The sampling distribution of the magnitude is exactly the same as the no-shift mechanism. No clipping that breaks the translation identity, private choice of w, heterogeneous projection normalization or pilot-dependent noise scale is allowed in this assertion.

For heterogeneous fixed shifts mu_i and common variance v, the expected phasor mean is exp(-w²v/2) times the mean of exp(i w mu_i). Its modulus is between exp(-w²v/2) times max(0,1-w² Var_i(mu_i)/2) and exp(-w²v/2). Proof: rotate by the average shift and use cos x>=1-x²/2. With variable conditional variances v_i, use the same inequality with weights proportional to exp(-w² v_i/2). Thus common shifts vanish, but heterogeneous pilot error can still mimic extra variance; no uniform inverse bound near saturation. These fixed-shift population identities need independent pilot or an appropriate dependence argument. The exact samplewise rotation applies only to a common shift. Numerical evaluation of trigonometric functions on unbounded IEEE values is a separate safety issue.

## 3. Stable institutional variance identification using differences

Consider the small projected-person model W_gi=mu+a_g+e_gi, independent Gaussian institution effects of variance tau and independent person errors of variance v, exogenous occupancies and stable group IDs. One whole person adds/removes, including singleton creation. Sampling institutions are independent; people within them are not. W can be a fixed arithmetic-mean temporal projection under a common covariance shape; v then includes individual intercept and residual variance in that projection. Do not infer identification of the entire longitudinal covariance from this scalar example.

Use the marginal complex sum and count above. For each group of n>=1 additionally accumulate
    P_g=(1/n) sum_(i!=j) cos(w(W_i-W_j)/sqrt(2)),
    C_g=n-1
with empty group zero. Differences cancel both mu and shared a_g; conditional on exogenous occupancy, E[P_g]=C_g exp(-w²v/2). Marginal population phasor magnitude is exp(-w²(v+tau)/2). The two population moment ratios therefore identify v and tau on nonempty informative groups. No clipping of raw outcomes. A common shift cancels exactly from P_g and from noisy marginal magnitude in law, even when the shift was obtained by a same-data pilot. If every institution is singleton, C=0 and separation is impossible.

For an addition into an existing group of old size n>=1, the old pair term changes by -1/(n(n+1)) times the old ordered pair sum and the new ordered pairs contribute 2/(n+1) times the sum of n kernels. Since each cosine lies in [-1,1], |Delta P|<=(3n-1)/(n+1)<=3. Delta C=1; for new singleton both changes zero. Hence pair/count squared radius <=10 independently of occupancy (a safe bound, not a sharp cosine-specific radius). Allocate rho/2 to each query in the simulation; isotropic marginal SD sqrt(2/rho), pair SD sqrt(10/rho). Stable person privacy holds for raw scalar W with no range clipping in ideal arithmetic. A data-dependent residual map must be conditional on a separately accounted pilot and unchanged for old people at fixed pilot; no implicit public count. If using this model for actual trajectories, the projection and loading must preserve the same marginal law across persons or explicitly incorporate unequal conditional variances. In particular arbitrary irregular schedules or random slopes do not obey the simple two-ratio formula.

Reconstruct using noisy count floors and magnitude/ratio projection into [exp(-w² Vmax/2),1], then v_hat=-2 log(pair ratio)/w² and tau_hat=max(0,marginal variance minus v_hat), with public upper cap if chosen. This is a heuristic finite-sample nonlinear reconstruction; phase magnitude has upward noise bias near zero, and saturation affects identification. No unbiasedness or coverage assertion. A choice of public frequency w trades variance sensitivity against sampling signal; use the actual model and bounds rather than tune on raw private data. For a vector of fixed projection frequencies, each paired cosine/sine block has unit squared norm, so a public weighted partition with sum of squared weights bounded preserves the envelope; joint covariance and identification still need proof.

## 4. Executed local diagnostics

Reproduce OPENBLAS_NUM_THREADS=1 python check_phase.py. Actual local container execution (NumPy/SciPy). Gaussian quadrature for a=.1,.2,.35,.5 agrees with the exact density-distance formula; L2 squared divided by a^8 is .166694,.167103,.170813,.184792, consistent with limiting 1/6. Quadrature and cancellation are diagnostics, not interval-certified bounds.

Toy projected model v=.8, tau=.5, w=.8, G=32 or 256, exogenous uniform occupancies 4..8, rho=.1,1,10, 200 paired replicates per G/rho (1200 datasets), seed 291133. Artificial common shifts 0,.5,1.5 on the same sample; no private mean fitting, not the shared Stage A benchmark. The two estimators use the same pair/count query and same privacy allocation; real-only marginal comparator assumes zero mean and uses only cosine/count. Phase method adds sine at same isotropic marginal SD. Couple phase noises across shifts by rotation to verify invariance; each individual simulated mechanism has the required marginal noise law. No comparison with stronger raw quadratic or independent mean estimator yet. Vmax=4 for marginal and within variance reconstruction, tau capped at 3. No claim the selected frequency or split is optimal.

Selected RMSE of shared variance (real-only / phase):
| G | rho | shift 0 | shift .5 | shift 1.5 |
|---:|---:|---:|---:|---:|
|32|.1|.3431/.3370|.4847/.3370|2.3587/.3370|
|32|1|.2054/.1978|.3695/.1978|2.4308/.1978|
|32|10|.1812/.1823|.3568/.1823|2.4329/.1823|
|256|.1|.0713/.0717|.2716/.0717|2.4988/.0717|
|256|1|.0631/.0633|.2674/.0633|2.5000/.0633|
|256|10|.0595/.0599|.2715/.0599|2.4976/.0599|

At G=256,rho=1, shift .5 paired phase-minus-real MSE=-.067508 (MC SE .002850); zero shift +.0000267 (MC SE .0000419). At shift 1.5 scalar reconstruction often hits the public upper variance cap; do not interpret its error as an uncapped estimate. Maximum noisy magnitude discrepancy under coupled rotations 2.28e-13. The phase method is not always superior even in this toy model at correct mean; the principal gain is immunity to an imposed common shift, not claimed new estimator efficiency. No full benchmark or external reference.

## 5. Worker review and research decision

All 16 heads compared. Reviewer SUGGESTIONS and REVIEW_FRONTIER unchanged; parent and broader ahead counts unchanged (not proof of immutable heads). New longitudinal results:
- [TASK_002](https://github.com/opendp/opendp/blob/longitudinal-random-slopes/python/benchmarks/longitudinal-random-slopes/TASK_002.md): actual observed-data adjacent relative-score lower bound at interior variance c=1 is 5n/36+1/6; bounded cosine pair projection and matched scalar pilot alternative. Core stop met in restricted known-mean/whitening submodel. Matrix projection extension relevant to §1: relative tangent coordinate can lose boundary directions, and even cosine cannot remove same-loading mean bias. Need independent pilot/phase or explicit heterogeneous bias.
- [HIERARCHICAL_MEAN](https://github.com/opendp/opendp/blob/longitudinal-varying-coefficients/python/benchmarks/longitudinal-varying-coefficients/HIERARCHICAL_MEAN.md): exact fixed public basis, projected linear and deficit/count codec at squared normalized radius 2, integrated regular common-loading model and matched fit. Core stop met; alternate cap preserving both public basis columns, no Stage B random loading. No further Fourier tuning.
- [STAGE_C_PILOT](https://github.com/opendp/opendp/blob/longitudinal-irregular-schedules/python/benchmarks/longitudinal-irregular-schedules/STAGE_C_PILOT.md): variable occupancies, conditioning and independent oracle/DP-pilot study; large pilot errors dominate small-G regime. §2 provides possible common-intercept error mitigation, not a remedy for all heterogeneous mean errors. Remaining varying-mean and reference comparison; active.
- [MATRIX_MOMENTS](https://github.com/opendp/opendp/blob/longitudinal-likelihood-compression/python/benchmarks/longitudinal-likelihood-compression/MATRIX_MOMENTS.md): exact rank-two null test equivalent to full conditional Gaussian covariance identification on scalar known-mean designs, 22-coordinate quotient and local direct score comparison. Core stop met; multirow extension pending. The projection score task should build on this null test rather than repeat it.
- [STAGE_A](https://github.com/opendp/opendp/blob/longitudinal-model-validation/python/benchmarks/longitudinal-model-validation/STAGE_A.md): generator and dense/Woodbury reference implemented, 12 rows x 6 replicates, four methods. Timeout on larger run; external R absent. Conditional six-scalar residual release does not uniformly improve covariance risk. Anchor/ramp comparison and more robust matched evaluation remain important.
See ASSIGNMENTS for scoped completions and next cross-branch task. No other branches, production code, PRs or issues modified.
