# Joint affine cluster inference on a rounded Gaussian lattice

2026-11-29. Research-only mathematical extension of ALG-033/034 and the completed irregular worker TASK_007. Addresses nuisance and the actual ideal integer noise law together, not a general confidence-region API, native implementation or fitted benchmark. No new assignment required.

## 1. A single bounded dictionary for affine estimating equations

Suppose each person has w_i in R^d, ||w_i||<=1, group membership stable and public occupancy cap N>=1 (valid-domain person add/remove; no displacement). At parameter theta in a public parameter set Theta, the estimating score is L_theta w_i in R^p, for a deterministic public matrix L_theta. L_theta may be nonlinear in theta; only the score must be linear in the stored local coordinates at every candidate. Let W_g=sum_(i in g) w_i. Release the bounded dictionary

    q=(sum_g W_g, svec(sum_g W_g W_g')/(2N-1)).

ALG-033 proves its joint add/remove radius <=sqrt(2), attained on the unrestricted unit-vector ball. This is unnormalized group meat, not the normalized distinct-pair statistic. It uses the same group-local state; no new accumulator. For any candidate, decode

    U(theta)=sum_g S_g(theta), V(theta)=sum_g S_g(theta) S_g(theta)',
    S_g(theta)=L_theta W_g.

For linear regression with bounded raw response |y_i|<=1, ||x_i||<=1, choose w_i=(x_i y_i,svec(x_i x_i'))/sqrt(2), and L_theta w_i=x_i(y_i-x_i'theta)/sqrt(2). This includes all coefficients, even nuisance intercepts, jointly. General longitudinal designs can use person-local sums or selected Gram coordinates with an actual public norm cap. Do not assume outcome-dependent clipping preserves the raw target, and do not claim a nonlinear candidate-centered clipped score can be reconstructed from this finite affine dictionary. If person-local scores include private pilot weights, conditional privacy follows with the pilot frozen; statistical null symmetry needs separate proof.

## 2. A finite-sample multivariate mixture test

Assume at the true theta_*, the sampling institutions are independent and each S_g(theta_*) has centrally symmetric law about zero, conditional on exogenous designs/occupancy as appropriate. This holds for bounded linear score transforms of joint sign-symmetric institution errors at the true full coefficient vector, not necessarily for residuals at a fitted nuisance parameter. Conditional on the unordered orbits {S_g,-S_g}, their signs are independent fair Rademachers. Thus for every t in R^p,

    E[exp(t' U - t' V t/2) | orbits] <= 1.

Let q be measured with additive centered noise independent of data with mgf bound E exp(h'Z)<=exp(h' Omega h/2) for a fixed public PSD proxy Omega (actual covariance equality is not required). The decoded score noise has proxy S=L_theta Omega_U L_theta', where Omega_U is the first-block principal submatrix. For a momentarily unrounded release, denote its noisy score U0. Then

    E exp(t' U0 - t'(V+S)t/2) <= 1.

Mix t with the independent public prior N(0,(lambda I)^-1), lambda>0, by Tonelli. Gaussian integration gives the nonnegative e-statistic

    E0(theta)=lambda^(p/2)/sqrt(det(V+S+lambda I))
                * exp(U0' (V+S+lambda I)^-1 U0/2).

At the true theta, E E0<=1. This is a multivariate conditional-sign argument, not a CLT, and doesn't require estimating sampling covariance by a correct parametric likelihood. The ridge lambda is public and fixed (can depend on planned size and domain); do not choose it by looking at the release and then use the same bound without a mixture or selection accounting. The e-statistic is not claimed optimal.

## 3. Reconstruct a lower e-statistic with private meat, rounding and noise

Use one final exact nearest integer rounding at public scale Q>0, K=round(Qq). For an exact query and implemented isometric encoding, the integer addition radius is at most D=ceil(Q sqrt(2)+sqrt(m)), m=d+d(d+1)/2. This charges both rounding vectors by triangle inequality, using the reviewer's XREV-032 principle. If a rational contraction replaces exact isometric factors, redefine q as the actual contracted encoding and include its actual inverse/decoder in the formulas; do not silently transfer exact svec identities to approximate factors. The current mathematical statement assumes q as written, or an exactly specified encoding/decoder with the corresponding verified radius.

Let each coordinate have independent ideal discrete Gaussian J with law proportional to exp(-j²/(2 t0²)), t0=D/sqrt(2rho)>0, decoded by 1/Q. Here Omega=(t0/Q)² I is a valid mgf proxy: completing the square reduces the extra factor to a shifted lattice partition divided by the unshifted one, which is <=1 by the Poisson summation identity with nonnegative Fourier coefficients. This holds even though Var(J) differs from t0². Alternatively ideal continuous Gaussian with its actual covariance fits the same proof. Write release qhat=q+e+Z with deterministic per-coordinate rounding |e_j|<=1/(2Q), Z=J/Q. This statement is for ideal noise before saturation, not every native mechanism implementation.

For theta let A_theta denote the public linear matrix taking the isometric d-by-d meat to isometric coordinates of L_theta H L_theta'. Let k=p(p+1)/2, h=d(d+1)/2, sigma=t0/Q. Using sub-Gaussian two-sided tails for each row of A_theta and the union bound, with probability >=1-alpha2 at the true theta,

    ||Vhat-V||op <= ||Vhat-V||F <= delta_theta,
    delta_theta=(2N-1) [sigma sqrt(2 log(2k/alpha2)) ||A_theta||F
                                + ||A_theta||op sqrt(h)/(2Q)].

No union over all candidate theta is necessary for coverage of the true point. The rounding term follows from the Euclidean bound on e in the meat coordinates. General covariance proxy requires row-wise quadratic forms instead of sigma² row norms. No independence of the decoded meat and score noises is assumed for the union bound. Put Vplus=(Vhat+delta_theta I)_+, the PSD part, so Vplus>=V on this event (PSD part dominates its own argument). Define Hplus=Vplus+S+lambda I. The score rounding norm is <=r_theta=||L_theta||op sqrt(d)/(2Q). Because Hplus>=lambda I,

    ||Hplus^-1/2 U0|| >= (||Hplus^-1/2 Uhat|| - r_theta/sqrt(lambda))_+.

Thus the computable lower e-statistic is

    Elo(theta)=lambda^(p/2)/sqrt(det(Hplus))
       * exp( (||Hplus^-1/2 Uhat|| - r_theta/sqrt(lambda))_+² /2 ).

On the meat-upper event Elo<=E0: first lower-bound the quadratic in the Gaussian mixture with Hplus, then note its original integral at U0 decreases pointwise in the matrix V when replaced by Vplus>=V. This avoids a false assertion that just the inverse quadratic or determinant separately proves monotonicity of an arbitrary ratio. With no rounding use r=0 and omit its meat term.

Reject candidate theta if Elo(theta)>=1/alpha1. By Markov and the meat-tail failure bound, the acceptance set C={theta in Theta: Elo(theta)<1/alpha1} covers the true full theta with probability >=1-alpha1-alpha2. Project this joint set onto a target coordinate or linear functional to obtain a confidence set with at least the same coverage, without treating an estimated nuisance as known. A conservative enclosing set also retains coverage. No guarantee of short intervals, connectedness, feasible root inversion, power against every nuisance alternative, or nonempty sets. A finite candidate grid is not a certified continuous projection. The method only needs one fixed release for all candidates. If theta is on a boundary, coverage of a true point in Theta still holds. Statistical symmetry must hold at the true full parameter, not for every candidate under the true law. This is a narrow route around the known-nuisance restriction of TASK_007, not general latent-covariance or clipped raw Gaussian inference.

## 4. Numerical and carrier gates

If using a finite integer output carrier, require the pre-noise exact integer query to fit in the declared domain (via public size/range proof or actual valid-domain semantics). In an ideal mechanism that adds J then saturates, an observed output rail value may be handled by returning the full public Theta. If no coordinate equals a rail, no output saturation occurred and the preceding algebra applies. This is postprocessing of the release; never branch on an unaccounted private pre-noise overflow flag. An input query saturated before the noise cannot be treated as the exact rounded q. Exact rational/dyadic accumulation, isometric irrational factors, range and native noise law need their own certified implementation and outward maps. The formula here assumes the exact q and rounding errors, not floating NumPy accumulation. Locally quantizing a response/design can change the mean equation or destroy exact sign symmetry; merely bounding its norm suffices for privacy but not this coverage theorem. The reference statistical experiment must be for the actual local map, or a valid bias correction must be proved. This is especially important for raw Gaussian clipping and estimated nuisance.

The theorem uses an upper mgf proxy, so the ideal discrete Gaussian variance deficit discussed in INTEGER_NOISE_HANDOFF does not need to be corrected to equality for this conservative test. Exact variance matters for other Wald/likelihood procedures. Production tail law and postprocessing numerical enclosure are still separate. Returning a full set at a rail is a statistical safeguard, not evidence the carrier cannot saturate or that its map is implemented correctly.

## 5. Executed diagnostic (not native or certified numerical coverage)

Run OPENBLAS_NUM_THREADS=1 python check_affine_inference.py. Actual local container execution, NumPy, seed 291142. Bounded raw two-coefficient model x=(1,sign)/sqrt(2), true theta=(.2,.3), group-constant independent Rademacher design, independent shared errors uniform [-.35,.35] and individual errors uniform [-.1,.1]. Fixed unequal occupancy 4..8 (N=8), |y|<=1; true group scores have exact sign symmetry conditional on designs. w=(xy,svec(xx'))/sqrt(2), d=5, total 20 coordinates; Q=32, D=50 by the ideal rounding bound, lambda=.025 planned G, alpha1=.04, alpha2=.01. 2000 trials each of four G,rho configurations; approximate discrete Gaussian sampled from the normalized finite mass table on +/-ceil(12 t0), missing mass <=2 exp(-72) per coordinate under ideal law. This is a diagnostic approximation, not exact native sampling. Floating accumulation/rounding only; no exact isometric conversion or actual output rails exercised.

| G | rho | true rejection | oracle true-meat mixture rejection | fixed false candidate rejection |
|---:|---:|---:|---:|---:|
|32|1|0|.001|0|
|32|10|0|0|0|
|256|1|0|.0035|.986|
|256|10|.0005|.0035|1|

False candidate (.2,.45) fixes the nuisance intercept at its true value; this is NOT power for the profiled slope confidence set. Zero observed meat-upper failures in all 8000 trials; on every good event lower log e <= oracle log e, max observed difference across configurations -.2154588469. Analytical guarantee is independent of these diagnostics; empirical rejection near zero shows severe conservatism and poor power at G=32. No full confidence-set inversion, raw Gaussian or common B+C fit, benchmark of optimal inference, native sampler, or certified numerical inequality implementation. Do not introduce a generic confidence region abstraction on this evidence.

## 6. Coordination and scope

All 16 branch comparisons refreshed. Irregular [TASK_007](https://github.com/opendp/opendp/blob/longitudinal-irregular-schedules/python/benchmarks/longitudinal-irregular-schedules/TASK_007.md) delivered continuous scalar confidence sets with affine five-coordinate release, actual occupancy proof and asymptotic sandwich, plus coverage/power diagnostic. Accept scoped completion; extremely conservative finite-set coverage and naive meat Wald undercoverage, known-nuisance and actual bounded target restrictions. This note extends the affine principle to a joint vector with nuisance projection and ideal lattice tails, not a reason to reopen that assignment.

Reviewer [NUMERICAL_MOMENT_CONTRACT](https://github.com/opendp/opendp/blob/statistical-mechanism-review/python/benchmarks/statistical-mechanism-review/NUMERICAL_MOMENT_CONTRACT.md) and XREV-032 establish exact integer selected row accumulation and one final rounding with a dataset-size-independent map, proposed integer Gaussian carrier. [INTEGER_NOISE_HANDOFF](https://github.com/opendp/opendp/blob/longitudinal-random-slopes/python/benchmarks/longitudinal-random-slopes/INTEGER_NOISE_HANDOFF.md) gives lattice Gaussian variance and mgf formula; [SOFT_GAP_WEIGHTS](https://github.com/opendp/opendp/blob/longitudinal-random-slopes/python/benchmarks/longitudinal-random-slopes/SOFT_GAP_WEIGHTS.md) gives overlapping-gap monotone-weight identification and counterexample to interpolation-driven identification. Keep separated gaps on TASK-011 fixture. [SMOOTHING_SELECTION](https://github.com/opendp/opendp/blob/longitudinal-varying-coefficients/python/benchmarks/longitudinal-varying-coefficients/SMOOTHING_SELECTION.md) shows adaptive held-out smoothing selection often loses to full-data fixed penalty; no new selection layer justified. All originating simulations read, not independently rerun.

Parent/compression unchanged after scoped deliveries, not active task dependencies beyond the published spec. Validation unchanged for one substantive review after combined spec publication; TASK-011 remains active and sole outstanding assignment, no transfer under three-cycle policy. Reviewer active. No new worker or assignment. Prioritize completing combined comparison and mathematical synthesis; no further inference refinement unless a concrete consumer warrants it. No production changes, PRs/issues or other branch modifications.
