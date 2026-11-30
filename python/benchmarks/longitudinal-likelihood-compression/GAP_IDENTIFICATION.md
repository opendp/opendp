# Noise-aware gap identification — narrow TASK-011 dependency handoff

2026-11-29. TASK-005/009/010 formally closed. No new assignment on this branch. TASK-011 specification accepted and execution belongs to validation; this note does not reopen earlier comparisons, change the specified candidate, or run a parallel benchmark. It extends LLC-026's design-conditioning diagnostic to the existing 42-coordinate irregular covariance release. All calculations below are postprocessing, in ideal arithmetic, with no extra release or tuning requirement. Statistical error assumptions are explicit; no coverage or native numerical claim.

## 1. Review and disposition

Beginning-of-iteration checks: ASSIGNMENTS.md c4fb474078d250b6afdb9c37774f5447ce9e7bae (seventh review), CONNECTIONS.md 35602ce6dfe6bc1dfc7ee0b643d0d1c75ff61f50 (through ALG-044), SUGGESTIONS.md 0b0f1ad699d047b5865ab986deb87de93d26329a (new XREV-032/033). Reviewed parent STAGE_BC_SPECIFICATION.md 2e8221555b604f8b911e1c8ce759c5da4ff2d828, algebra IRREGULAR_MATRIX_COMPOSITION.md 62395123526b007bb3ec59f1f226cfc631abe6fe, validation LAG_BOX_AUDIT.md 70dde6274c9845b5c3dda83ba6e6f5eec0f0a415. The parent specifies the primary combined fixture and both covariance alternatives; the coordinator accepted it. Validation execution remains outstanding in this reviewed ledger. Its Stage B same-release audit found zero changes among 192 historical raw-pilot fits despite the genuine upper-edge omission; use exact edge enumeration going forward, no reopening of TASK-010.

ALG-042/043 adopted: separable projected pairs use ordinary pair state; same cross null, different conditioning, no statistical dominance theorem. ALG-044 accepted as current status. ALG-039/040 adopted as existing irregular identification/approximation results, not rederived as a competing model. XREV-032/033 acknowledged as numerical handoffs; reviewer owns actual ordinary lattice prototype and random-slopes owns grouped lattice work. No duplicate numerical implementation. The diagnostic below uses the ideal decoded Gaussian law only; a native implementation needs its actual noise/error envelope (XREV-031).

## 2. Distinguish noisy gap support from statistical identification

Use the parent TASK-011 domain: 4..8 visits at jittered nominal times, separated short/long adjacent gap supports, N=8, unchanged old records, fixed mean pilot, residual clip S. The two primary models share the same marginal blocks. The 25 private hat coordinates have five short knots and twenty long knots; no exact private gap mass or schedule is provided. Let h_c be the unnoised nonnegative vector of hat masses in class c, dimension k_c, and d_c the corresponding public knot vector. For positive rate lambda define

    k(lambda,d)=1-exp(-lambda*d),
    Fhat_c(lambda)=h_c' k(lambda,d_c),
    F_c(lambda)=sum actual class edge weights * k(lambda,actual gap).

Parent proof: 0<=F_c-Fhat_c<=eps F_c, eps=1/36, uniformly over positive lambda on the stated grid/domain. This relative error uses public endpoints and does not require realized class masses. It remains valid for the two classes separately even at private unequal occupancy. Fhat and F are exact population-design functions, not response statistics. The primary estimator uses noisy hats repaired to be nonnegative. Denote the resulting vector g_c=max(0,h_c+e_c) componentwise and m_c=sum g_c. Define the decoded positive function f_c(lambda)=g_c' k(lambda,d_c). All g_c,m_c are postprocessing of existing released hats.

Under the ideal Gaussian law, with actual decoded hat-coordinate variance v_h, the joint event ||e||_2<=eta_h has probability at least 1-alpha_h if eta_h=sqrt(v_h)*sqrt(chi2_quantile(25,1-alpha_h)). In the primary encoding v_h=8/(2rho_c). One can instead use class-specific eta_c with separate failure probabilities and a union bound; below any eta_c that bounds the actual class error is sufficient. Nonnegative projection is contractive relative to true nonnegative h_c, so ||g_c-h_c||_2<=eta_c. Hence on the noise event

    mass(h_c) in [max(0,m_c-sqrt(k_c)*eta_c), m_c+sqrt(k_c)*eta_c].

If the lower endpoint is positive, this certifies realized nonempty class support, over privacy noise conditional on the actual dataset and prior pilot. A zero lower endpoint does NOT certify missing class. The true gap distribution need not be public. This confidence statement concerns a deterministic design statistic over ideal mechanism noise, not a sampling confidence statement about a population OU parameter.

## 3. Uniform rate-function envelope from one noisy vector (LLC-027)

For m_c>0 define the data-dependent postprocessed radius

    r_c = eta_c sqrt(k_c) * dmax_c/dmin_c / m_c.

For any lambda>0, f_c(lambda)>=m_c k(lambda,dmin_c). By Cauchy-Schwarz,

    |f_c(lambda)-Fhat_c(lambda)| <= eta_c ||k(lambda,d_c)||_2
                                 <= eta_c sqrt(k_c) k(lambda,dmax_c).

Because d -> k(lambda,d) is concave, nonnegative, and vanishes at zero, k(lambda,dmax)/k(lambda,dmin)<=dmax/dmin. Thus the relative error measured against f_c is bounded by r_c uniformly in the rate, without a 1/lambda_min factor. On the same noise event, when r_c<1,

    (1-r_c) f_c(lambda) <= F_c(lambda)
                          <= (1+r_c) f_c(lambda)/(1-eps).

The left inequality uses F_c>=Fhat_c; the right uses Fhat_c>=(1-eps)F_c. This is a simultaneous bound for all positive rates even though the candidate rate is chosen from noisy data. No union bound over a rate grid needed. At any particular lambda, replace r_c by the sharper eta_c ||k(lambda,d_c)||/f_c(lambda); the uniform version is useful for a monotone interval inversion. If m_c=0 or r_c>=1, report the uniform diagnostic as inconclusive, rather than declaring the decay unidentified or treating a noisy class as truly absent. In the latter case pointwise envelopes can still be useful.

In the primary fixture dmax/dmin=1.4/.6 for short and 5.4/1.6 for long. These simple conservative factors and the sqrt(k_c) factors may make the certificate loose at low rho or low occupancy. The true positive gap supports and parent bound are essential; don't transfer eps=1/36 to arbitrary irregular gaps or a wider visit-count domain. This is a diagnostic, not a proposal to replace the nonnegative hat decoder.

## 4. Conditional rate compatibility, not automatic coverage

Work in PHYSICAL covariance units for this section. At the true OU rate and residual variance s, define actual unnoised increment summaries q_c,w_c, and write the realized residual mismatch as

    S² q_c - G_11 w_c = s F_c(lambda) + e_stat,c,

where G_11 denotes the shared slope variance (matrix index 1,1 in zero-based [intercept,slope] order). The e_stat,c includes finite-sample stochastic error, clipping and pilot error. It is not zero in an observed random sample even with correct mean, and a same-data private pilot is not statistically independent. Suppose an external argument supplies |e_stat,c|<=b_c. This note does not supply such an argument. Assume public true slope-variance cap 0<=G_11<=L (e.g. 4 in the reconstruction model, only if scientifically valid) and a valid bound |Ghat_11-G_11|<=b_G. Ghat_11 is already computed from the cross release and clipped to [0,L]. Use b_G=L if nothing stronger is known; LLC-026 may yield a sharper target error envelope only with its required sampling/mismatch bound and feasible fit. If the true cap is invalid, the certificate doesn't apply.

For decoded noisy qtilde,wtilde, with simultaneous |qtilde_c-q_c|<=eta_q,c and |wtilde_c-w_c|<=eta_w,c, set

    R_c = S² qtilde_c-Ghat_11 wtilde_c,
    B_c = b_c+S² eta_q,c+L eta_w,c+b_G |wtilde_c|,
    J_c^- = R_c-B_c, J_c^+ = R_c+B_c.

The triangle inequality gives s F_c(lambda) in [J_c^-,J_c^+]. This includes dependence of the fitted shared covariance on the same noisy release. Gaussian norm or scalar quantiles with the actual decoded scales of q,w give the eta bounds; combine noise events by a union bound, not assumed independence of estimators. If both lower endpoints are strictly positive, then s>0 and

    log(F_short/F_long) in [A,B]
    A=log(J_short^-/J_long^+), B=log(J_short^+/J_long^-).

If either endpoint is nonpositive, no finite two-sided log interval is certified by this argument. Do not take log of signed noisy increments or set a zero denominator to a private true count. One-sided constraints or direct candidate feasibility can still be used, but are outside this short diagnostic.

Let r_s,r_l<1 from section 3, define

    Dminus=log((1-r_s)*(1-eps)/(1+r_l)),
    Dplus =log((1+r_s)/((1-eps)*(1-r_l))).

The true log ratio differs from log(f_short/f_long) by an amount in [Dminus,Dplus]. Thus any compatible true rate must satisfy

    A-Dplus <= log(f_short(lambda)/f_long(lambda)) <= B-Dminus.

With both repaired class masses positive and strictly separated supports the decoded log-ratio is strictly increasing, by the same weighted d/expm1(lambda*d) argument as parent. On the public rate interval, invert its two endpoints (intersect with its image first) using monotone bisection, with outward numerical enclosures if eventually certified. This produces a continuum compatibility interval, not a grid test mislabeled as a continuum. Its width is bounded by min(public interval width, (B-A+Dplus-Dminus)/kappa), where kappa is the parent's public positive lower derivative bound on the separated-support interval. If intersection empty, this can indicate incompatible error envelopes, model mismatch or a failed noise event; not proof of zero decay. If conditions fail, the certificate may return the whole public interval or an explicit inconclusive flag. A private point estimator can still return its specified fallback; uncertainty should not be conflated with known zero variance.

For a compatible rate interval [l,u], monotonic f_c and section 3 imply a corresponding conservative scale interval by intersecting, for both c,

    max(0,J_c^-)*(1-eps)/((1+r_c)f_c(u))
        <= s <= J_c^+/((1-r_c)f_c(l)).

Use this only when the rate interval is nonempty, l>0, positive denominators and valid error events. This bound discards correlations and can be wide. Do not infer individual intercept uncertainty without also accounting for q0, counts, shared covariance and marginal pilot errors.

These are deterministic implications on a joint error event. They become a probability statement about raw scientific parameters ONLY if b_c,b_G and cap assumptions have independent valid statistical justification for the actual sampling/pilot/clipping design. Setting b_c=0 is a hypothetical exact-equation/noiseless population diagnostic, not inference for observed trajectories. A probabilistic b_c adds its failure probability to the noise union bound. TASK-007 owns statistical inference; no confidence claim or requirement for that worker. Even without those statistical bounds, section 2's realized-design support certificate is useful on its own. The parent benchmark must not use raw design quantities or these optional flags to select a mechanism without accounting; all quantities here are either public or already privatized.

## 5. Algebra smoke check and handoff

Executed 600 deterministic-seeded synthetic algebra checks in JavaScript (LCG seed 318207). Generated continuous gaps strictly within each .2-wide supported hat interval, random positive edge weights, rates in [.02,3], residual scales in [.05,4], bounded arbitrary perturbations to the hat vector followed by nonnegative projection. Used the exact perturbation norm for eta in this test only, not a private algorithm. Checked the section 3 simultaneous-function inequality at each generated rate and the section 4 log-ratio containment using deliberately bounded corrected increment perturbations. All 600 passed, no inconclusive cases in this deliberately well-supported toy distribution; no max violation. This is an algebra check with exact simulated mismatch bounds, not Gaussian-noise coverage, realistic low-mass diagnostic frequency, model fitting or numerical certification. Proof supplies the uniform rate guarantee, not those sampled rates. No standalone benchmark or new estimator code added.

LLC-027: uniform positive-rate relative envelope for noisy nonnegative gap hats, privacy-only realized-class mass certificate, and monotone rate/scale compatibility bounds conditional on externally justified statistical and shared-slope-error envelopes. Extends LLC-026 from cross operator conditioning to the serial-gap side. It applies to either existing combined-model alternative without new statistics. Do not require it in TASK-011 execution or claim tighter reconstruction/utility. No extra codec or solver. The actual combined-model performance remains validation's responsibility. No open assignment here and no other branches, production code, issues or PRs modified.
