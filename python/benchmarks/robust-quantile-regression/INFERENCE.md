# Finite-sample robust location-scale inference

2026-11-28. Ideal Gaussian, independent evaluation rows, addition/removal. Scalar location-scale is an exact test case for the earlier joint coefficient-scale theory, not a claim of full continuous-feature regression inference. No production API or certified numerical implementation.

## Review dispositions

Read SUGGESTIONS.md (cbbdeb51a89323a90100a7bc4bcc8a652b828a4b) and REVIEW_FRONTIER.md (da977a7fe33c3bcb43ecc6c301656d4aecc5306d). XREV-001 earlier restricted certificates still scoped, no new workload optimum. XREV-002 inapplicable to independent rows. XREV-003 earlier exact augmentations stand; this checkpoint uses a different common representation. XREV-004 and XREV-006 relevant to curvature repair in the exploratory Wald comparator; not transferable as optimality claims because the target is a bounded collection of candidate-dependent moments and inverse-Hessian risk, not unbounded PSD Frobenius loss. Defer reconstruction-aware covariance design; retain simple eigenvalue floor and record its failure at weak identification. XREV-005 applied explicitly to private-count correction for cell nulls; then remove the count penalty entirely by deriving one-sided score envelopes. The same-data histogram is used for all fixed candidate tests, not for conditioning on a selected pilot. No claims about reusable complement pilots with continuous features.

## Fixed-candidate Gaussian e-values

Let s in [-1,1], with conditional mean <=b under the null (b public and nonnegative), 0<lambda<1 and c=-log(1-lambda)-lambda. The inequality exp(lambda*s-c*s²)<=1+lambda*s follows from the power series for log(1+x), or the reviewer proof. Independence (or the stated sequential conditional mean bound) implies E exp(lambda*S-c*Q-log(1+lambda*b)*N)<=1 at fixed sample size; also holds for independent random N conditional on N, or the appropriate stopped-score supermartingale. Here S=sum s, Q=sum s². If the three summaries are affine functions of a common Gaussian release with known covariance Sigma, subtract half the variance of the entire exponent from its noisy version. Conditional Gaussian moment generating function cancels this correction exactly. Do not clip the noisy count or repair the squared-score estimate before this calculation. The full covariance is essential. A fixed mixture of e-values over signs, directions and bets is an e-value; reject if E>=1/alpha. This is a pointwise null guarantee; inversion requires no multiple-testing penalty across candidate values to cover a fixed true parameter. Simultaneous coverage of the entire identified set is a different claim and is not established.

Use a=clip((y-beta)/k,-1,1), v=(a²-gamma)/(1-gamma) with gamma=.39256756997224934 as in JOINT_SCALE.md, both in [-1,1]. The population target solves E[a]=E[v]=0; not necessarily mean/variance parameters. At fixed candidate, scores, their squares and cross-products have degree <=4 on each response interval separated by beta+-k and are constant outside the outermost knots. A public union of candidate knots and degree-four Bernstein basis reconstructs these exactly. Assign each row to five nonnegative weights summing to one in one bin, or a one-hot tail. Squared sensitivity <=1, independent of grid length; Haar root+contrast strategy has squared sensitivity <=J+1 by convexity, with L=2^J padded slots. Same release supports all tests, and approximate Wald inference using reconstructed inlier Hessian and score meat. At knots the Hessian is a one-sided convention: use beta-k <= y < beta+k, rather than asserting a differentiable Hessian there. The score itself is continuous at knots.

This applies to finite public feature support by stratifying response moments by feature pattern, using the corresponding public breakpoints per pattern; each row in one stratum, so the same sensitivity bound for cell coordinates. Haar per-stratum with equal depth budgets or an explicit maximum depth bound. More general continuous features yield moving hyperplane boundaries, not this exact univariate reduction.

## Outer cells via drift correction

Let cell C=[beta0-hb,beta0+hb] x [k0-hk,k0+hk] with k0>hk>0. Uniformly in y,
 |a(theta)-a(theta0)| <= (hb+hk)/k0.
Use nonexpansiveness for the location change; for scale the maximal clipped-linear change is |k-k0|/max(k,k0). The v difference is <=2/(1-gamma) times the a difference. If the true score mean is zero anywhere in C, the center's signed score means are bounded above by these quantities, clipped at 1. Apply the count penalty to test the cell null. If the true parameter is in the public union of cells, its containing cell is a valid null, so the union of nonrejected cells is a confidence set with coverage >=1-alpha. Its coefficient and scale projections or enclosing hulls retain that coverage. A finite grid of uncorrected point tests expanded to neighboring cells does not in general have this guarantee.

## Stronger method: one-sided score envelopes

For any bounded real score s(theta,z), define l_C(z)=inf_{theta in C}s(theta,z), u_C(z)=sup_{theta in C}s(theta,z). If some theta in C has E[s(theta,Z)]=0, then E[l_C]<=0 and E[-u_C]<=0. Each is a bounded one-sided score, so the Gaussian-corrected e-value above applies with b=0, with squared moments of these *envelope scores themselves*. Fixed mixtures of such tests across directions/bets remain valid composite cell tests. This is not a claim of exact equivalence to the composite null; the envelope can be conservative because it permits a different extremizer on each row. Crucially it removes the worst-case n-scaled drift penalty and need for an explicit noisy count in the exponent.

For the scalar concomitant model, write beta_l,beta_u,k_l,k_u for rectangle endpoints. The lower location score is clip((y-beta_u)/k_u,-1,1) when y>=beta_u, and clip((y-beta_u)/k_l,-1,1) otherwise. The upper uses beta_l, with k_l for nonnegative residual and k_u for negative. For scale:
 d_min=max(|y-beta0|-hb,0); d_max=|y-beta0|+hb.
 v_min=(min(d_min/k_u,1)^2-gamma)/(1-gamma);
 v_max=(min(d_max/k_l,1)^2-gamma)/(1-gamma).
The four directional lower envelopes are a_min,-a_max,v_min,-v_max. They are piecewise polynomials of degree <=2; squares degree <=4. All breakpoints are public, so exact reconstruction from a single degree-four Bernstein moment release still works. The computational cost may grow with cells or features; no claim of efficient high-dimensional global inversion.

**Cross-family result:** one-sided pointwise envelopes turn a mean-zero score test into a valid composite-cell test without a uniform count-bias penalty. If the envelopes and squares can be represented affinely from a fixed private Gaussian experiment, all cells can be tested by postprocessing. This works for nonsmooth scores too, including quantile indicator envelopes; for atoms use the appropriate two subgradient inequalities rather than incorrectly asserting a zero selected sign score. Possible applications include nuisance boxes in causal scores, interval-valued moment conditions, ordered thresholds, and weakly identified models. Need genuine pointwise bounds and independent sampling or a valid conditional expectation assumption; finite grids alone are insufficient. Reviewers may investigate other representations independently.

## Executed experiments

Reproduce using OPENBLAS_NUM_THREADS=1 python score_inference.py > results.json and OPENBLAS_NUM_THREADS=1 python score_envelopes.py > envelope-results.json. Python NumPy 2.3.5 and SciPy 1.17.0. Both simulations use 150 repetitions for each of 6 sample-size/design combinations, 900 independent generated datasets per script, separate seeds (not paired across scripts). Reuse datasets across strategies and privacy budgets within each script. n=200,1000, rho=.1,1. Scalar location beta=0; normal scale k=1.345, t2 scale k=1.7536847387622871 solving the population equation; flat design has masses gamma/2 at +/-5 and 1-gamma at 0, so beta=0 and every k in (0,5] solves both score equations. Evaluate one representative k=2, not simultaneous identified-set coverage. All inference restricted to public rectangle [-1.225,1.225] x [.45,4.05]. Centers spaced .05 and .1, 1764 cells, center release padded 2048 slots, envelope release 4096 slots. Alpha=.05, fixed equal mixture across two axes, two signs and four bets min(.8,{1,2,4,8}/sqrt(n_nominal)). Public nominal n only for bet and Wald floor tuning, count penalty uses noisy actual N. Nonprivate exact score sets are also computed, not a private baseline.

Center experiment compares direct cell and Haar Gaussian strategies, drift-corrected outer cells and uncorrected expanded grid. Wald is an exploratory plug-in comparator from same noisy release: choose center minimizing squared gradient norm, one Newton step with spectral floor .01*n_nominal, PSD clip meat, include Gaussian score covariance evaluated at chosen center. Chi-square(2) 95% ellipse and projected half-widths. This is not a proven finite-sample interval, since selected-center noise, derivative estimates, floors and weak identification invalidate standard asymptotic arguments. Wald widths not clipped to public rectangle; outer confidence widths restricted to that rectangle. Numerical interpolation and covariance are ideal-arithmetic formulas, not certified floating-point enclosures.

Envelope experiment uses Haar only; 195 independently checked record/candidate reconstructions (including knots and tails) and 3900 within-cell score-bound checks passed in check_envelopes.py; also checks sensitivity and independent interior polynomial evaluation. Exact formulas justified analytically; numerical checks not privacy certification.

Selected results (joint empirical coverage and mean projected hull widths, units beta and k; envelope data independent from center data):
|design|n|rho|method|joint coverage|beta width|k width|
|--|--|--|--|--|--|--|
|normal|200|1|Haar drift|1.000|1.017|1.673|
|normal|200|1|Haar envelope|1.000|.691|.961|
|normal|200|1|Haar Wald|.900|.376|.447|
|normal|1000|1|Haar drift|1.000|.524|1.287|
|normal|1000|1|Haar envelope|1.000|.331|.461|
|normal|1000|1|Haar Wald|.947|.161|.186|
|t2|1000|1|Haar drift|1.000|.549|1.497|
|t2|1000|1|Haar envelope|1.000|.420|.675|
|t2|1000|1|Haar Wald|.920|.222|.316|
|flat|1000|1|Haar drift|1.000|1.204|3.600|
|flat|1000|1|Haar envelope|1.000|1.009|3.600|
|flat|1000|1|Haar Wald|.720|.476|3.839|

Across 24 center configurations, outer joint coverage >=.993; across 12 envelope configurations observed coverage 1.000. These are 150-replicate estimates, not exact coverage; nominal lower bound 95% from proof under assumptions. Haar envelope is narrower in coefficient width than Haar drift in all 12 corresponding cells, and in scale width in all eight identified cells, equal at full public width in flat design. Not a paired significance test. At n=200,rho=.1 direct-cell drift normal essentially accepts entire region (width 2.447 of 2.45 for beta and 3.6 of 3.6 for k); Haar envelope widths .979,1.479. The envelope remains conservative vs Wald, particularly fixed mixture and cell resolution. Flat scale projection hull is full width; this does not prove every scale cell accepted in every dataset. No strong published inference baseline, real-data coverage, runtime comparison, or continuous-feature regression implementation yet. Simulated fixed n for statistical law; mechanism proof is add/remove independent of realized count. No new review branch writes.

## Next

Develop exact quantile partial-identification tests with atoms, using inequalities E[1{Y<q(X)}|X]<=tau<=E[1{Y<=q(X)}|X] and nonnegative feature instruments. Compare exact rank/order-statistic procedures where available and investigate distribution-free scalar baselines. Investigate cell-envelope compression for low-dimensional continuous features, perhaps via public triangulation with a bias certificate; do not assume global histograms are practical in d. Public datasets and literature-tuned point-estimation baselines still needed. Avoid further arbitrary covariance sweeps.
