# Polynomial moment information: approximation, noise, and dimension

2026-11-30. Research-only moment algebra; ALG-054 controls scope. Classical polynomial approximation and symmetric tensor identities, no claim of novelty for polynomial private objectives. A concrete candidate for TASK-012 following earlier ray/index geometry, not a general private optimizer, a default estimator, or a production mechanism. This investigation asks when a finite reusable moment dictionary can support nonlinear regression across an entire public coefficient ball, rather than just a single ray.

## 1. Exact homogeneous moment geometry

Let a local vector u satisfy ||u||<=1 in R^d. For a finite set of positive integer degrees J, let T_j=sum_i u_i^{tensor j}, represented isometrically in Sym^j(R^d). The coordinate for multi-index k of total degree j is sqrt(j!/prod k_l!) prod u_l^{k_l}; there are binom(d+j-1,j) coordinates. Then inner products of atoms are (u'v)^j, and atom norm squared is ||u||^(2j).

Release independent blocks w_j T_j, with public positive w_j and sum w_j²=1. The exact addition/removal radius is 1 on the full ball (attained at any unit u). Under replacement the exact squared change for a pair u,v is sum_j w_j²(||u||^(2j)+||v||^(2j)-2(u'v)^j). This pair formula is not a claim that the replacement radius equals the addition radius or that antipodal pairs maximize it. Grouped or weighted local moment maps need actual unit-level sensitivity, not a row-level substitution. Unknown-size adjacency and fixed public normalizer n0 are used below.

In ideal Gaussian arithmetic at rho-zCDP, decode Ttilde_j=T_j+Z_j with independent isotropic symmetric-tensor Gaussian Z_j of coordinate variance sigma_j²=1/(2 rho w_j²). If a degree coefficient is exactly zero and no other consumer needs it, omit the block. All polynomial objectives with this degree set may be evaluated from the same release, without further access to private data. In particular the second-order sufficient statistics of bounded linear regression are a special case: either use the corresponding degree-two augmented-vector dictionary with its actual joint domain, or select Gram/cross products on the separate X/y bounds as in the staging implementation. Do not impose a joint ball on independently bounded fields to preserve a polynomial formula. Canonical GLMs can use a polynomial for the log partition and a separate response cross moment; binary logistic admits the exact folded-label simplification below.

## 2. Decoded derivative covariance, not raw tensor dimension

For a homogeneous polynomial term a_j <Ttilde_j, theta^{tensor j}>, the score noise in direction h is j a_j <Z_j, sym(h tensor theta^{tensor (j-1)})>. For r=||theta||>0, symmetrization averages over the j distinct positions of h. Its squared Frobenius norm is

    ||sym(h tensor theta^{tensor (j-1)})||²
      = r^(2j-2) [||h||²/j + (j-1)(h'theta)²/(j r²)].

Consequently the exact decoded score covariance (for the summed loss) is

    Cov(G(theta)) = sum_j (a_j²/(2 rho w_j²))
          [j r^(2j-2) I + j(j-1) r^(2j-4) theta theta'].

At r=0 take the continuous extension, with only the degree-one block remaining. Thus axial and transverse eigenvalues are sums of j² and j contributions respectively, times a_j² r^(2j-2)/(2rho w_j²). Divide by n0² for average loss. This is exact at a fixed candidate with additive isotropic Gaussian tensor noise; evaluating at an estimated theta changes the law. Dimension binom(d+j-1,j) governs accumulation/storage cost but does not directly enter a fixed-direction derivative variance. One must not bound the useful score displacement by the entire Frobenius norm of the noisy tensor if a contraction argument is available.

For the worst axial direction at a fixed public radius R>0, put c_j=j |a_j| R^(j-1). Cauchy-Schwarz gives

    min_{sum w_j²=1} sum_j c_j²/w_j² = (sum_j c_j)²,
    w_j² = c_j / sum_l c_l.

This is the exact optimum within this degree-isotropic precision class for the displayed worst fixed-candidate directional variance. It is not a fitted risk optimum, nor an optimal general moment mechanism, nor an optimum of the uniform error bound below. It may spend too much precision on coefficients near R when the scientific parameter is far inside. Different coefficients or a joint family of targets require a public chosen allocation or an accounted adaptation. For exact ridge, one should compare to the stronger selected Gram/cross calibration and reconstruction, not insist on the entire augmented tensor.

## 3. Uniform derivative error and reconstruction

A data-dependent reconstruction cannot directly use the fixed-candidate covariance as an independent Gaussian error bound. A conservative uniform control is available without paying the full tensor dimension.

For an isometric symmetric Gaussian noise tensor Z_j, let L_j be its unrestricted multilinear norm: sup over j unit vectors of |Z_j(v_1,...,v_j)|. At fixed vectors this is centered Gaussian of variance <=sigma_j², since symmetrization is an orthogonal contraction. Take an epsilon-net of the unit sphere of size <=(1+2/epsilon)^d, epsilon=1/(2j). Telescoping across j factors shows L_j <= max_net |Z_j| + j epsilon L_j; the vectors in each difference have length <=epsilon and all other vectors are unit. Hence, by a union bound, with probability >=1-delta_j,

    L_j <= 2 sigma_j sqrt(2 [j d log(1+4j)+log(2/delta_j)]).

This bound is intentionally conservative; it uses all multilinear directions and not sharp symmetric Gaussian width. It holds simultaneously for every theta and h in the balls, including postprocessed estimates, and needs no independence of the selected theta and noise. A union over the finite degree set gives sum delta_j. In particular the uniform score-noise bound on ||theta||<=R for the normalized polynomial objective is

    e_noise <= (1/n0) sum_j |a_j| j R^(j-1) L_j.

This grows with sqrt(d) at fixed degree (up to degree/log factors), rather than sqrt(binom(d+j-1,j)). The number of moments still matters for computation and the sum of coefficient magnitudes may grow drastically at large R or degree. For a large ambient d and genuinely low-dimensional public reference subspace, the previous RAY_SCORE_MOMENTS / INDEX_MOMENT_GEOMETRY may be computationally preferable. Neither representation is universally efficient.

Suppose the true loss is sum_i ell(theta'u_i)/n0 plus a public regularizer, on ||theta||<=R. Suppose ell is approximated by a public polynomial P with sup_{|s|<=R}|ell'(s)-P'(s)|<=e_approx. The deterministic gradient difference is <=(n/n0)e_approx, including private realized n; use a public count upper bound or a valid accounted count bound if reporting a public numeric guarantee, not raw n. For a canonical GLM, the linear response term can be exact with its own bounded moment. Let the true empirical objective be mu-strongly convex (e.g. positive public ridge on all released directions). Let theta_hat be any feasible reconstruction from the noisy polynomial with a normal-cone residual <=e_solver, i.e. there exists a vector in the normal cone at theta_hat whose sum with the noisy objective gradient has norm <=e_solver. The constrained true sample minimizer theta_* then satisfies

    ||theta_hat-theta_*|| <= ((n/n0)e_approx+e_noise+e_solver)/mu.

Proof: true gradient plus normal cone is mu-strongly monotone, contains zero at theta_*, and contains an element of norm at most the numerator at theta_hat. This does not require the noisy polynomial to remain convex; any approximate stationary point satisfying this actual residual bound suffices for the error guarantee. It is not a guarantee that a convenient decoder finds such a point, and small projected-step residual is only a diagnostic unless converted to a justified bound. Unlike raw-data output perturbation, solving the already-private objective is postprocessing and no solver accuracy is needed for privacy itself. Unpenalized intercepts or weak identification invalidate the uniform mu assumption. Population bias, regularization bias, and held-out prediction remain separate. A fixed polynomial may not be consistent at increasing n; approximation errors need independent certification. No requirement to use Taylor or Chebyshev bases; a better finite dictionary, stable mixed basis, or exact local moments may be preferable.

## 4. Deterministic diagnostic: approximation versus privacy error

Actual local container execution of check_polynomial_moments.py, seed 291146 for 300 tensor identity checks over d=2,4,8 and j=1,2,3,4,6. Maximum kernel discrepancy 4.440892098500626e-16; maximum derivative Gram discrepancy 2.842170943040401e-14. All assertions passed. For binary logistic fold u=y x with y=+/-1, ||x||<=1:

    ell(s)=log(1+exp(-s)) = log 2 - s/2 + log cosh(s/2).

Use Chebyshev interpolation of log cosh(s/2) on [-R,R], convert to even monomials plus the exact linear term. The table reports numerical maximum derivative error on 40001 grid points (not a certified sup) and exact fixed-radius axial Gaussian SD formula at rho=1 in summed units. Dimension shown for d=4, degrees 1,2,4,...,J, omitting constant; no intercept. Precision weights use the fixed-radius axial optimum above. All degrees alternatives, not joint release.

| R | Degree | Coordinates | Derivative grid error | Axial noise SD |
|---:|---:|---:|---:|---:|
|1|2|14|.011499|.52507|
|1|4|49|.0004762|.54378|
|1|6|133|.00001656|.54630|
|1|8|298|.0000005243|.54664|
|2|2|14|.066910|.67013|
|2|4|49|.0098131|.79132|
|2|6|133|.0012029|.84886|
|2|8|298|.00013399|.87696|
|4|2|14|.23114|.85783|
|4|4|49|.094263|1.38352|
|4|6|133|.032183|2.08288|
|4|8|298|.0099806|3.04012|
|8|2|14|.42431|1.00690|
|8|4|49|.31819|2.23380|
|8|6|133|.20872|5.38946|
|8|8|298|.12621|13.8850|

The small-radius regime supports accurate approximations with limited fixed-candidate noise growth; large-radius monomial coefficient cancellation can destroy the benefit even if the unnoised approximation improves. This is a mathematical tradeoff, not a reason to require polynomial moments for all GLMs.

## 5. Small paired logistic comparison against source-style adaptive moments

Executed second part of check_polynomial_moments.py, seed 291147, NumPy/SciPy in container, 160 paired datasets (40 per row), four features, bounded Gaussian-normalized design, binary labels from sigmoid(x'true), true coefficient .8 R times first coordinate, n=128/2048, R=2/4, rho=1, public n0 equal planned synthetic n, summed ridge penalty n0*.01, no intercept, stable row add/remove. Holdout 512 independent bounded design vectors per replication, compare predicted probability to true conditional probability. Exact regularized constrained sample oracle via SLSQP. Each polynomial strategy uses one private tensor release with fixed public allocation, then numerical constrained reconstruction (one start); unnoised counterpart diagnoses approximation separately. All candidates share actual bounded input, penalty, privacy total; source comparator unbounded final coefficient is also reported after public projection to radius R for comparison with constrained sample target. Projection is an explicit additional postprocessing, not native source behavior. Source-style comparator reproduces no-intercept unknown-size unweighted equations from validation TASK_012_PREFLIGHT and actual _adaptive_regression.py, _quadratic.py: 10 equal ideal rho stages, score SD sqrt(10/rho), symmetric curvature SD .25 sqrt(10/rho), source spectral floor with failure .05, public step bound 1, starting zero. Actual native sampler, native accounting and staging package not executed. No public-data, other penalties, anisotropy, high-dimensional or independently tuned competitor evidence yet.

Sample-target MSE (squared coefficient norm from constrained sample oracle):

| R | n | Source raw | Source projected | Deg2 noisy | Deg4 noisy | Deg6 noisy | Deg4 noiseless |
|---:|---:|---:|---:|---:|---:|---:|---:|
|2|128|.535595|.472706|.022388|.027734|.028333|.00001698|
|2|2048|.00223443|.00223443|.00259601|.00008572|.00008555|.00000445|
|4|128|.557200|.557200|.125123|.068533|.148176|.00092700|
|4|2048|.00404982|.00404982|.09244376|.00032394|.00055750|.00014668|

Mean probability prediction MSE against true conditional probability:

| R | n | Source projected | Oracle | Deg2 noisy | Deg4 noisy | Deg6 noisy |
|---:|---:|---:|---:|---:|---:|---:|
|2|128|.01117819|.00471867|.00475293|.00500010|.00481980|
|2|2048|.00112537|.00111196|.00086524|.00112304|.00111648|
|4|128|.01231897|.00703844|.00606535|.00703506|.00743230|
|4|2048|.00319595|.00308152|.00135018|.00314111|.00320035|

Paired sample MSE difference deg4 minus source-projected, with standard error: -.444973 (.046459), -.00214871 (.00019400), -.488667 (.062261), -.00372588 (.00038151), respectively. In this small synthetic experiment fourth-degree substantially improves sample-target displacement relative to the source-style 10-step baseline; second degree is competitive on scientific prediction due to approximation offsetting ridge bias, not necessarily a better approximation to the empirical objective. Sixth degree can add noise and computation without helping. No failed polynomial solves in 960 numerical fits (480 unnoised, 480 noisy), max projected-step stationarity diagnostic 3.10713e-6. This is not a uniform KKT or global optimality certificate. Source exceeded radius R in 11/40 cases in first row and none elsewhere. All alternatives are individually calibrated, not jointly released. Total timed loops 1.69,4.62,1.69,4.49 sec including data, reference, all fits; not per-method timings. The script is a straightforward compressed-coordinate reference, not an optimized tensor kernel. Polynomial can be one data pass if fused; reference currently computes per-degree blocks. Source uses ten passes. Fit on private outputs incurs no additional privacy. High-degree tensor dimensions and coefficient cancellation may make this a poor approach at higher d, larger R or different target. Strong specialized alternatives beyond source-style default and public-data evidence still needed.

## 6. Handoff and decision

Candidate for TASK-012: use exact selected quadratic moments as the ridge anchor and low-degree reusable polynomial objectives as an alternative nonlinear moment system, with reference to existing ray/curvature candidates when dimensional cost matters. For a minimal remaining comparison choose a genuinely public feature subspace of modest dimension (do not use raw training PCA to choose it), independent public calibration or public feature scales, at least one additional condition/penalty regime and one available public dataset, source-faithful matched ridge and logistic/Huber, strong appropriate alternative (e.g. better justified source iteration or published method, labeled faithfully), same target or explicit constraint/clipping mismatch. Report paired error, actual dimension and runtime/pass costs, and approximation/regularization bias. Do not sweep degrees or insist polynomial wins; negative high-dimensional/large-radius results are legitimate stopping evidence. Source-style ridge may already be exactly the natural moment specialization, so don't invent an inferior competing representation to claim uniform novelty. The research question is the representation/noise/approximation tradeoff, not optimization of a raw private solver.

Review: all sixteen branch comparisons unchanged relative to twelfth review. TASK-012 varying lead third consecutive missed substantive response; existing validation worker accepted comparator preflight and has been blocked on candidate specification. Transfer only remaining lead/comparison responsibility to validation using this concrete candidate or a justified simpler alternative, no new worker. TASK-013 compression has two consecutive missed reviews since substantial IV checkpoint; keep ownership and previous narrow follow-up, not duplicate. Other tasks and reviewer unchanged. No production changes, other branch edits, new issues/PRs or independent private optimizer work.
