# Private GLM moment frontier

**Checkpoint 2026-11-28. Research only.** Branch from wishart-literature-benchmarks
at f8f11a21cf879499f1197b40c73f939349f72bdb. No production API, native sampler
or certified floating-point privacy guarantee. NumPy randomness is not suitable
for deployment.

## Resume here

**Thirteenth checkpoint:** [Normalized censored Poisson scores](CENSORED.md) derives a globally bounded convex score by normalizing the exact censored likelihood score by the conditional tail mean. Scalar Godambe information is preserved; regression weighting and comparable regularization matter. 192 paired datasets (24 cells, 8 repeats) show mixed private utility: normalized OP wins 9/18 mutually feasible cells, with fewer feasible calibrations than capped-mean quasi-score OP. Stronger complementary-endpoint calibration is retained for the baseline. XREV-012/013 scoped dispositions recorded. No certified numerics, real count data, or new production abstraction. Next realistic count data and identification-aware inference.

**Twelfth checkpoint:** [Fixed-marginal curvature fits](EXTENSION_FIT.md) derives transverse residualization and a global scalar interval envelope (ideal arithmetic), within .7% of grid lower bounds at five pilot norms. 384 paired trials (32 cells, 12 repeats) find axial extension improves coefficient fidelity in 32/32 cell means over optimized independent joint score/curvature, with median risk ratio .893; transverse extension reduces residual variance but has no consistent fitted-risk advantage over axial. XREV-009 now has a downstream example, XREV-008 minimal weighted accumulation unchanged. One million numerical sensitivity inequalities passed; no certified arithmetic or production abstraction. Next realistic count data, censoring and identification-aware inference.

**Eleventh checkpoint:** [Bounded-count OP profiles](COUNT_PROFILE.md) derives complementary two-endpoint gradient accounting and a tight scalar curvature maximum, tests capped Poisson and geometric objectives under Poisson/overdispersed data (96 paired trials), and distinguishes clipping correction from model specification and ridge bias. Matched-law OP is competitive with local Newton and averaged gradients; misspecified geometric correction sometimes compensates shrinkage. [Local extensions and shared algebra](LOCAL_EXTENSION.md) answers XREV-008/009/010 with minimal score/weighted-Gram accumulation, an exact one-dimensional fixed-marginal logistic curvature extension envelope at nonzero pilots, and encoded-coordinate inference variance. 500,000 residual inequalities checked; no downstream correlated-extension utility result, certified arithmetic or production abstraction. XREV-011 not directly applicable. Next real count data, robustness and identification-aware inference.

**Tenth checkpoint:** [Signed-gradient OP privacy profiles](PROFILE.md) specializes the change-of-variables bound to fixed-ray convex logistic gradients under add/remove, giving a shifted Gaussian profile for epsilon>=log(1+beta/lambda) and a matching Gaussian lower bound in the unbounded-size limit. Ran 96 paired trials at common (epsilon,delta) using exact GDP accounting for the Gaussian comparators; signed OP improves modestly over published OP, and moment/local methods remain competitive. No certified numerics or full-profile equivalence. Review documents unchanged. Next corrected Poisson OP and identification-aware inference.

**Ninth checkpoint:** [Modern Gaussian objective perturbation](OBJECTIVE.md) uses Redberg–Koskela–Wang Theorems 3.2 and 4.1, including approximate-minimum repair, and distinguishes all-orders zCDP calibration from fixed order-8 RDP. Completed 144 paired trials including public cancer and digits parity subsets; OP is much more competitive with the fixed-order accountant, but the comparison is not matched all-orders privacy. All observed residual checks passed; numerical certification and guaranteed solver completion remain open. XREV-007 accepted as a future inference diagnostic. Next consider common privacy-profile accounting, corrected Poisson OP and identification-aware tests.

**Eighth checkpoint:** [Conditional cumulant and variance-adaptive score tests](TILT.md) derive a direct tilted logistic cumulant upper envelope and two fixed-candidate Gaussian-noisy confidence-envelope tests. 14,400 paired scalar trials (48 cells, 300 repeats) with count-free releases find only 2.1% mean width improvement from tilted e-values; direct Hoeffding reduces width 6.8% versus Gram e-values, and direct Bernstein is worse than Hoeffding despite a sharper variance proxy. All remain conservative. This negative result motivates stronger fixed-sample tests and identification research rather than more covariance sweeps. XREV-006 scoped to local PSD reconstruction and deferred; XREV-005 extended. No other branch edits.

**Seventh checkpoint:** [Reusable logistic inference](INFERENCE.md) proves a Gram-based approximation-bias and conditional Hoeffding correction for a single Gaussian moment release. XREV-005 is applied to continuous score-test inversion without a count in the Gram method. Executed 24,000 paired scalar trials (48 cells, 500 repeats) plus a 500-trial large-N stress test; Gram correction reduced mean set width in all 48 cells versus the count correction, but both tests are highly conservative. Ignoring approximation bias gave zero coverage in the large-N stress test. No certified continuous interval enclosure, multivariate coverage, real-data inference or variance-adaptive comparison yet. Preserve independent exploration; review documents unchanged.

**Sixth checkpoint:** [Capped Poisson quasi-likelihood](POISSON.md) replaces the naive clipped-count score with its model-corrected bounded counterpart, preserving convexity and eliminating population score bias under the specified Poisson law. Gradient and Hessian sensitivity are bounded by the cap rather than exp(R); saturation still destroys information. Completed 72 paired trials (24 cells, 3 repeats) comparing naive/corrected local and gradient methods, including cap and ridge variation. Local corrected improves true coefficient risk in 20/24 cells relative to naive with matched settings. XREV-005 motivates a fixed-candidate private-count e-value; XREV-004 deferred pending a relevant reconstruction workload. No coverage experiment, global comparator in this study, real data, or modern Gaussian OP yet. Next prioritize statistical robustness, stronger baselines, and reusable inference.

**Fifth checkpoint:** [Local likelihood releases under addition/removal](LOCAL.md) derives exact conditional joint score/Hessian sensitivity for canonical GLMs and a one-dimensional convex workload allocation. 128 paired logistic trials compare global quadratic/quartic moments, local pilot/Newton, and geometric or tail-averaged gradient baselines with a public normalizer. Local two-stage fitting is competitive at large R, but direct 40-step gradients are also competitive; small R favors global moments. Prediction and coefficient fidelity disagree. Review documents unchanged; cross-model implications and stable suggestion dispositions recorded. Next address Poisson, strong Gaussian OP, degree/trust selection, and inference rather than further fixed-workload precision tuning.

**Fourth checkpoint:** [Radius-mixture harmonic mechanisms](RADIUS.md) extends the score objective to public radius distributions, checks continuous ball variance profiles, implements explicit correlated harmonic noise and runs 288 paired synthetic logistic trials. Harmonic mixture improves coefficient fidelity over diagonal mixture in 33/36 configuration means; quadratic trace amplification remains competitive at small R. XREV-001 is addressed for this workload: orbit-averaged witness lower bounds give numerical upper/lower ratios at most 1.004107, so further tuning this objective is low priority. The review documents are unchanged. Addition/removal harmonic sensitivity reduces to a univariate polynomial; empirical work there remains open. Next prioritize local likelihood/strong optimization comparisons and degree selection rather than more diagonal or harmonic tuning.

**Cross-cutting checkpoint:** [REVIEW.md](REVIEW.md) records dispositions of XREV-001, XREV-002 and XREV-003 and derives the sharp score-preserving quadratic trace cone. At maximal traceless precision, raw energy precision improves by a factor 1+d(2C-1), C=(11+5sqrt(5))/8, over the independent isotropic Gram baseline, with spanning contacts certifying covariance Pareto maximality. An exact two-radius envelope generalizes to radial augmentations inside the parity cone. These are replacement results, not addition/removal or downstream risk claims. Continue independent GLM research; periodically inspect statistical-mechanism-review/SUGGESTIONS.md and REVIEW_FRONTIER.md (under python/benchmarks), recording stable suggestion IDs here or in REVIEW.md.

**Third checkpoint:** [Harmonic information blocks](HARMONIC.md) reduces the full rotationally invariant quartic logistic precision to eight parameters. Rotation averaging proves this family is sufficient for minimax pointwise score variance on a fixed parameter sphere. The exact sensitivity constraint is a three-variable polynomial on the unit cube; Bernstein subdivision bounds it globally in ideal arithmetic. Across 25 deterministic designs, variance ratios to the nearly optimal diagonal baseline range from .391 to 1.000, with the strongest gains at low dimension and large radius. No downstream harmonic estimator comparison yet. Next test radius-robust workloads and correlated noise on actual fits; strengthen optimization baselines.

**Second checkpoint:** [Optimal degree weights and bounded-response GLMs](WEIGHTED.md) proves exact joint sensitivity for a normalized response-linear block and arbitrary tensor degrees. Convex precision optimization is within 0.002% of a numerical dual bound in the tested designs; quartic pointwise score variance improves by roughly 22% (logistic) and 24% (Poisson) versus isotropic. The 128 paired synthetic trials are exploratory; higher-radius Poisson strongly needs higher-order approximation, but current gradient baselines are weak. Next prioritize strong optimization baselines and harmonic/trace precision, not more diagonal weight sweeps.

The joint tensor diameter is exactly a scalar polynomial maximum, even on the
unit ball. Logistic regression has a particularly favorable parity structure:
one signed first moment and even feature moments. A sharp information cone
preserves optimal first-moment noise while adding even moments; radial deficits
can also be released without increasing sensitivity. See THEORY.md. The
interesting benefit is reusable approximate likelihoods, not simply a new
point estimator.

A first paired experiment suggests quadratic moments at small public logit
radii and quartic moments at larger radii, provided n is sufficiently large.
At large n, the better full-batch gradient baseline catches up. Small n can
favor quadratic over quartic. The local pilot/Newton baseline is not yet strong.
Do not conclude dominance of SSP: modern Gaussian objective perturbation,
optimized Gaussian precision outside the score-preserving cone, and strong
private optimization are still missing.

## Literature map (first pass)

- Zhang et al., [Functional Mechanism](https://arxiv.org/abs/1208.0219), VLDB 2012:
  coefficient perturbation for polynomial regression objectives, including
  logistic Taylor approximation. Compare calibrated joint geometry and objective
  repair rather than coordinatewise L1 noise alone.
- Huggins, Adams, Broderick, [PASS-GLM](https://arxiv.org/abs/1709.09216), NeurIPS
  2017: nonprivate polynomial sufficient statistics, streaming and approximation
  guarantees for MAP/posterior quantities. Their low-degree approach predates
  this study; privacy geometry is the distinguishing question.
- Ferrando and Sheldon, [Private Regression via Data-Dependent SSP](https://arxiv.org/abs/2405.15002),
  2024 preprint/TMLR 2025: privately measured marginals can improve SSP; their
  logistic surrogate is an especially relevant comparator for discrete data.
  Not benchmarked here; evaluate on categorical and mixed-feature datasets.
- Kulkarni et al., [Differentially Private Bayesian Inference for GLMs](https://proceedings.mlr.press/v139/kulkarni21a.html),
  ICML 2021: noise-aware Bayesian inference using approximate moments for
  logistic and Poisson regression. Use their uncertainty-aware treatment rather
  than pretending the perturbed likelihood is exact.
- Chaudhuri, Monteleoni, Sarwate, [DP ERM](https://jmlr.org/papers/v12/chaudhuri11a.html),
  JMLR 2011: output and objective perturbation, including curvature/Jacobian
  privacy cost and regularization. Redberg, Koskela, Wang, [Improving the
  Privacy and Practicality of Objective Perturbation](https://proceedings.neurips.cc/paper_files/paper/2023/hash/2ceda49041816da6d5a34eb3b612607f-Abstract-Conference.html),
  NeurIPS 2023: modern Gaussian OP accounting and computational repair; priority
  baseline, not implemented in the first experiment.
- Arora et al., [DP GLMs Revisited](https://arxiv.org/abs/2205.03014), NeurIPS 2022:
  dimension/rank-sensitive excess population risk guarantees, including
  dimension-independent regimes, and private model selection. These give
  asymptotic targets, not proof of optimality of a moment release.

## Relation to OpenDP and neighboring research

Reviewed parent DESIGN_FRONTIER.md and time-series-moments/README.md on the
sibling time-series-moment-benchmarks branch. The latter calibrates exact
event-replacement sensitivity of a structured lag workload; the present
unit-row replacement result is distinct (not a time-series adjacency proof).
The parent uses Gaussian information designs and saturation to avoid wasted
privacy budget; here those concepts extend to symmetric tensor degrees.

Reviewed constructors on sklearn-sgd-classifier, 3295-mfix-logistic-row-stability,
and sklearn-logistic-objective-perturbation. The first two use adaptive
composition of bounded per-example gradient sums, fixed iterations and public
normalization. The latter uses spherical Laplace noise, a rank-one Hessian
Jacobian bound, a public ridge lower bound and numerical residual repair,
converting pure DP to zCDP if requested. The benchmark is a simplified
ideal-arithmetic analog, not a benchmark of compiled constructors. In particular
it uses all-coefficient ridge and no intercept, projected gradient descent with
public smoothness, and public ball-constrained evaluation.

## Reproduce

From this directory with NumPy, SciPy and scikit-learn:
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python benchmark.py 4

Writes results.json (per-configuration mean holdout log-loss and **squared
coefficient distance**, not per-coordinate MSE, to the exact-objective
nonprivate constrained ridge fit). Run with a larger repetition count for
stable conclusions. First run: 48 synthetic configurations (n=128,1024,4096;
d=3,8; radius=1,4; feature scale condition ratio=1,10; rho=.1,1), and 12
observational configurations (breast cancer, digits parity, iris virginica vs
rest; two radii, two budgets), four repetitions each, paired datasets/test
splits across methods. Synthetic parameter norm .8R; ridge .02 on mean loss.
Public feature transforms, no learned scaling; selected small feature subsets
are for feasibility, not representative high-dimensional tests.

All private methods satisfy the same nominal rho-zCDP guarantee under one
fixed-size replacement in ideal arithmetic. OP uses the stronger
sqrt(2rho)-pure-DP guarantee. The output perturbation baseline assumes exact
constrained minimization; approximate optimization residuals are not certified
for it. The polynomial solver uses two public/noisy starts, no private data
after release; no guarantee of global optimality. The local method splits
half for 10 pilot gradients, quarter for gradient, quarter for Hessian and
clips Hessian eigenvalues before adding ridge. No hyperparameter selected
from confidential data. No privacy for the nonprivate and polynomial oracles.

### First recorded results

Median across configuration means of squared coefficient distance:
| Method | All 60 | R=1 | R=4 | n=128 synthetic | n=4096 synthetic |
|---|---:|---:|---:|---:|---:|
| quadratic isotropic | .10550 | .00650 | .16970 | .46615 | .01780 |
| quadratic score-preserving | .10078 | .00348 | .17937 | .49857 | .01834 |
| quartic isotropic | .01361 | .00694 | .04400 | .75634 | .00307 |
| quartic score-preserving | .01215 | .00711 | .03677 | .60472 | .00262 |
| gradient 10 | .07352 | .02285 | .09010 | .54590 | .01427 |
| gradient 100 | .05086 | .04660 | .06353 | .94523 | .00249 |
| local | .08314 | .06240 | .13747 | 1.42976 | .00341 |
| output | .15957 | .12837 | .19496 | 1.26170 | .00388 |
| OP pure-converted | .20871 | .18323 | .26022 | 1.56154 | .00872 |

Median holdout excess relative to exact-objective nonprivate fit: quadratic
isotropic -.000131, quadratic score-preserving -.000128, quartic isotropic
-.000053, quartic score-preserving -.000011, gradient10 .003792, gradient100
.000705, local .000765, output .001223, OP .001815. Negative values can arise
from sampling, shrinkage or approximation; no population superiority claim.
Nonprivate polynomial oracle median coefficient distance .008020 (quadratic)
and .000622 (quartic). For 12 observational configurations, quartic
score-preserving .01311 vs .03291 isotropic and .06958 gradient100. Only four
trials per cell: exploratory; no error bars or robust ranking. Noise draws
are independent across methods, datasets paired. Raw results regenerate
locally; only this compact summary is archived in the first checkpoint.

## Next discriminating experiments

1. Optimize the exact scalar diameter over diagonal weights for expected
   score/Hessian workloads, compare against the parity cone and the parent's
   harmonic/trace precision ideas. Use matched noise draws and uncertainty
   intervals, not repeated unconstrained sweeps.
2. Implement Gaussian objective perturbation with a checked published privacy
   map and numerical repair, accelerated/averaged gradients and adaptive
   schedules. Vary ridge, radius, pilot split and step count separately;
   assess sensitivity to knobs rather than counting them.
3. Poisson with public response cap and logit bound; compare constrained
   Chebyshev approximation to local Hessian and direct optimization. Vary
   response distribution, imbalance, actual condition number, d and n more
   widely. Add public count datasets and categorical DD-SSP comparator.
4. Test random linear workload sketches and harmonic projections; separate
   representation bias, privacy variance, build/storage/runtime and
   nonconvex solver error. Compare against rank-restricted exact fit.
5. Validate score inversion and noise-aware inference coverage, especially
   near separation and under misspecification. No inference API yet.

Do not introduce a generic polynomial-moment public abstraction. If eventual
implementation is warranted, prefer simple likelihood-specific internal
encoders or a private local quadratic release that reuses existing Gram
mechanisms, with privacy unit and approximation domain explicit.
