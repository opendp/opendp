# Continuous gap weighting: identification, conditioning, and approximation limits

2026-11-29. Optional narrow post-TASK-009 handoff for TASK-011, not a new estimator benchmark. TASK-011 belongs to parent/validation; regular Stage B and this branch's assignments remain completed. This follows IRREGULAR_LATTICE.md's gap-class discontinuity and algebra IRREGULAR_MATRIX_COMPOSITION / ALG-039–040. Ideal arithmetic, actual person add/remove, stable old records, fixed public positive gap interval [a,b], a<b. Conditional Gaussian covariance identities at correct fixed mean before clipping; no native mechanism, same-data pilot unbiasedness or inference claim.

## 1. Reusable theorem: monotone overlapping gap weights

Let mu be the finite nonnegative measure of adjacent observed gaps, using person-local weights 1/(m_i-1), zero when m_i=1. Let f_lambda(d)=1-exp(-lambda d), lambda>0. Replace disjoint short/long classes by complementary weights w(d), 1-w(d) in [0,1]. Let F_-=integral w f_lambda dmu, F_+=integral (1-w) f_lambda dmu. Assume both positive. The same corrected increment equations as ALG-039 hold with weighted response and squared-loading-difference moments:

    E[q_-]-Gamma11 w_- = s0 F_-(lambda),
    E[q_+]-Gamma11 w_+ = s0 F_+(lambda).

Here w_- and w_+ denote the two accumulated loading-difference moments, not the function w(d). Marginal energy and shared pair operator unchanged. This is a changed selected workload, not exact equivalence of private experiments.

Define a probability measure pi_lambda proportional to f_lambda dmu, p=E_pi w, and H_lambda(d)=d/expm1(lambda d). Differentiating,

    d/dlambda log(F_-/F_+) = Cov_pi(w,H_lambda)/(p(1-p)).

H_lambda is strictly decreasing in d: with x=lambda*d, its negative derivative is [1+exp(x)(x-1)]/(exp(x)-1)^2 >0. By the independent-copy covariance identity, any nonincreasing w gives a nonnegative derivative. Strict positivity holds if w differs on a pair of positive-measure gap sets, since H is strictly decreasing. For affine w=(b-d)/(b-a), every nonconstant gap distribution qualifies, including overlapping support and no hard threshold. This preserves global identification of lambda and hence s0 and individual variance when shared C is nonsingular, s0>0, and the other ALG-039 assumptions hold. With all gaps equal, the ratio is constant (or one side empty), and the two increment equations cannot separately identify s0 and lambda. More general smooth monotone weights with flat regions can fail when all gap mass is in a flat region. This is a selected-equation theorem, not a statement about full likelihood identification.

Quantitative bound for affine w: if kappa(lambda)=min_{d in [a,b]}(-H'_lambda(d)), then

    derivative >= kappa(lambda) Var_pi(d)/[(b-a) p(1-p)]
               >= 4 kappa(lambda) Var_pi(d)/(b-a).

Proof: write covariance as half the expected pairwise product of differences, and use the lower slope bound. A simple public, conservative kappa >= exp(-2 lambda b)/2 follows from numerator integral_0^x t exp(t)dt >= x²/2 and denominator (exp(x)-1)² <= x² exp(2x). On a compact public rate interval this is strictly positive. But Var_pi(d) is realized private design dispersion, not a public lower bound. Uniform inverse conditioning does NOT follow; as gap variance vanishes, the affine-weight ratio loses sensitivity quadratically in gap dispersion. Do not calibrate noise from realized dispersion.

## 2. Exact stability, continuous approximation, and numerical implications

For each person, distribute each normalized adjacent-edge response energy and squared-loading-difference contribution across the two soft classes by w(d) and 1-w(d). Their total nonnegative mass is unchanged, so the previous block radii 1 and 2 respectively remain sufficient; other blocks unchanged. Public affine w is Lipschitz 1/(b-a). At fixed residuals, loadings, visit counts and ordering, perturb each represented gap by <=delta, within [a,b]. The L1 error in the two response class totals is <=2 P delta/(b-a), and in loading-difference totals <=4 P delta/(b-a), using prior per-person mass bounds. This removes the hard threshold jump (IRREGULAR_LATTICE §3). Does not account for changes in raw time-dependent mean rows, loading conversion, residuals, ordering, or visit selection; those need their own bounds.

For a single global public piecewise-linear hat grid, release total hat masses of all gaps (normalized per person), rather than two disjoint grids. Mass <=1 per person, same sufficient radius. At fixed grid knots d_k, approximate

    Fhat_-(lambda)=sum_k hat_mass_k w(d_k) f_lambda(d_k),
    Fhat_+(lambda)=sum_k hat_mass_k (1-w(d_k)) f_lambda(d_k).

For affine w, exact hats reproduce w(d) itself and thus soft-class masses. The second derivative of either product w f_lambda or (1-w) f_lambda in gap coordinate is bounded in absolute value by lambda²+2 lambda/(b-a). Therefore absolute interpolation error per class <=mu(total) h² (lambda²+2 lambda/(b-a))/8, h maximum grid width. Unlike simple unweighted f, both products need not be concave; do not reuse the one-sided ratio guarantee. To convert to relative/log ratio error need actual class signals bounded away from zero; small soft-class mass or weak gap dispersion can invalidate useful rate accuracy. Quantized hats in IRREGULAR_LATTICE preserve positivity and mass; with nearest rounding resolution A, add <=mu(total) h [lambda+1/(b-a)]/(2A) using the product Lipschitz bound. For a strictly positive public minimum knot spacing h_min, the L1 change of the entire hat vector under gap perturbation delta is <=2 delta/h_min (continuous across knots), so there is no class-threshold mass discontinuity. At fixed m_i/order this also bounds per-person normalized hat changes; actual upstream time representation remains uncertified. One can use exact rational gap inputs, affine weights and integer hats; local rounding of complementary weights preserves the class norm and adds corresponding deterministic statistical error. No claim of a fully implemented exact integer soft-gap codec.

Fhat ratio is monotone in lambda whenever positive histogram mass occupies distinct knots with different w: apply the same theorem to the knot measure. **But approximate identification is not evidence of actual identification.** A dataset with one distinct actual gap inside a grid interval is split across two knots, making the approximate ratio strictly monotone even though the exact ratio is constant. The approximate dictionary can manufacture a positive apparent derivative. In noisy data, projection of histogram mass or a public floor can do the same. Neither fixes lack of information; any rate estimate in this regime is effectively regularized/approximation dependent. Do not claim that exact identification transfers through arbitrary interpolation or PSD/noise repairs.

## 3. Executed diagnostic and tradeoff

Executed main() of check_soft_gaps.js in JS tool runtime, seed 291141; CLI node check_soft_gaps.js reproduces. 240 synthetic gap measures with 40 gaps and uniform weights; half separated (20 uniform [.6,1.2], 20 uniform [2.4,3]), half tightly concentrated around 1.8 with width .04. Public interval [.6,3], affine w, 17 equally spaced knots with width .15; rate drawn uniform [.1,2]. Check positive derivative, analytic lower bound, absolute interpolation error at .1,.5,1,2 and true rate; solve approximate log-ratio inverse by clipped bisection. All assertions passed. Hard comparator threshold 1.8; use only cases with both hard class masses positive.

- Maximum absolute class interpolation error / stated bound .6191902159.
- Minimum true soft log-ratio slope .00001543588; minimum approximate slope .00018627184; minimum observed ratio of true slope to conservative analytic lower bound 1.70748.
- Median soft/hard slope ratio .34049336 over cases with a valid hard ratio; concentrated-gap median soft slope .00004613787 vs hard .00409024013. This is a change in derivative conditioning, not a full statistical information or privacy-risk comparison (class masses and noise laws differ).
- Maximum rate error on exact population target after interpolation and constrained inversion 1.85422038 over rate interval [.1,2]. This large negative result arises despite correct monotonicity and valid small absolute interpolation bounds. No claim about noisy estimator performance.
- All gaps at 1.73: exact log-ratio derivative numerically -5.55e-17 (analytically zero); approximate knot ratio derivative .00222602630 at lambda=1. Concrete example of spurious apparent identification.

No common B+C dataset, no noise, no fit comparison, no private model selection. This diagnostic checks a mathematical remedy for a discontinuity, not whether it improves utility. The analytic lower bound and interpolation error bound do not rely on sample diagnostics.

## 4. Disposition and handoff

Inspected assignment ledger through sixth substantive review, CONNECTIONS through ALG-041, SUGGESTIONS through XREV-031, parent README and branch comparison (latest listed substantive parent files ACCUMULATION_REVIEW, INTEGRATED_MODELS, STAGE_B_REVIEW), validation BENCHMARK_LADDER. TASK-011 remains active and assigned to parent then validation; no assignment change or request for additional benchmark from this branch. ALG-039 generalized from disjoint supports to complementary monotone weights under explicit gap-dispersion condition. ALG-040 generalized to global continuous hats, but its separated-support lower-slope and one-sided interpolation claims are not transferred; new counterexample shows false apparent rank. ALG-041 adopted scoped convergence; no universal winner. XREV-029 unchanged (ordinary pair accumulator); XREV-031 addressed narrowly by continuous weights and explicit quantization/conditioning caveats; XREV-030 no new utility experiment. Prior dispositions retained.

Recommendation: keep separated-gap classes as the primary TASK-011 candidate when fixture or represented time domain permits exact classification and meaningful separation. Soft weighting is an admissible alternative when threshold discontinuity is a concrete problem, NOT a default. It removes numerical discontinuity but may severely worsen inverse conditioning and produce interpolation-driven rate estimates; test only when justified by actual utility. No new primitive or solver. The branch remains at its scoped stopping point, available for a concrete future assignment. No production code, issues, PRs or edits to other branches.
