# TASK-012 — ridge and reusable nonlinear moment competitiveness

2026-11-30. Research only, ideal Gaussian row addition/removal. Accept transferred lead responsibility; deliver the minimal remaining comparison requested by thirteenth/fourteenth reviews. Recommend scoped completion, pending coordinator review. No production edits or claim of a universal nonlinear dictionary.

## Coordination and scope

Read ASSIGNMENTS.md 76966e244a6674d9e0a9461aec4176fe50d3929a, CONNECTIONS.md bcd1e01bac6205e08752353cdded847984b60b5b, SUGGESTIONS.md a63d1495584874ab57e9713bc81387b2d20b97bb. TASK-012 transferred to this branch, active P0; TASK-013 accepted scoped complete, TASK-001–011 remain closed. Do not duplicate IV or earlier synthetic sweep. Read POLYNOMIAL_MOMENT_INFORMATION.md 9cb8d8d6f5af6f4e6295c176fb5bf2f508f22f1d and check_polynomial_moments.py 19ee53030f6107aebda601f26cec3de9c223b0dc. Adopt ALG-059 (degree-isometric candidate and fixed-candidate derivative variance), ALG-060 (transfer); ALG-061/062 optional exact harmonic quotient/radial alternative deferred, not a prerequisite. ALG-063 and XREV-037 accepted as IV closure; no duplicate comparison. XREV-036 adopted as stronger adaptive comparator with actual logistic coupling, not a change to the source comparator. ALG-054 still controls scope: moment algebra, no raw-data private optimizer research. Previous TASK_012_PREFLIGHT and TASK_012_CODEC_PREFLIGHT pin actual staging sources and independent reference equations. Native OpenDP/OpenDP Models unavailable; no install or native call in this iteration.

## Design

Reproduce: OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python competitive.py --reps 24

Executed successfully, NumPy 2.3.5/SciPy 1.17.0/sklearn 1.8.0. Final remote and local executed blob 699f86cc81ac4c07c4ef0cead6bd92e63ed4a330. Initial two-replicate smoke passed; full run repeated after explicitly using load_diabetes(scaled=False) (avoid even redundant full-dataset standardization) and adding paired comparisons with coupled4. Report only final run. 24 configuration rows x24 replications =576 dataset/penalty/budget instances; 288 private ridge and 1440 private logistic fits, total 1728. Two synthetic designs x24 per family, same covariate seeds and actual training size reused across budgets and penalties; public datasets each one fixed split, 24 repeated noise draws per row, not 24 independent samples. Synthetic n0=512 and 1024 fresh test rows; public n0=300 logistic and 240 ridge. Planned n0 used only in public summed penalty alpha=n0*lambda, not exact private count in the query. Privacy domain unknown size, unweighted, no intercept, one bounded row addition/removal; no replacement claim. R_x=1; ridge response separately clipped to [-1,1]. Logistic parameter ball radius 4 only for constrained target and final postprocessing; source comparator raw update not constrained to ball at every step, default update cap 1. Ridge natural exact unconstrained quadratic target. All alternatives separately calibrated at rho=.1 or 1, not simultaneous releases. Public lambda=.002 or .05. No private tuning.

Synthetic design X=.6*N(0,I) multiplied by (1,1,1,1) or (1,1,.25,.08). Logistic true beta=(1.5,1,1,2), binary response generated from RAW X; ridge beta=(.4,.35,.3,.25), additive .2 SD noise. Raw versus clipped working design is explicit target mismatch. Train/test same generating law, predictions evaluated on raw features; synthetic loss against true probabilities or fixed mean rather than outcome noise. Average clipped-design Gram/n0 min/max eigenvalues .1872/.2292 isotropic, .00207/.2830 anisotropic. This is a meaningful weak-direction regime in addition to original algebra experiment; no need to repeat its d=4 n/radius sweep. Feature clipping .590/.258, ridge response clipping .024/.008.

Public feature choices independent of protected rows: Wisconsin breast cancer columns mean radius, mean texture, mean smoothness, mean concavity (0,1,4,6); diabetes BMI, blood pressure, s5, age (2,3,8,0). Predeclared by name, not train PCA/feature selection. Deterministic permutation seed 20261130, first 100 rows designated PUBLIC calibration, next 300/240 training, remaining 169/102 held out. In a hypothetical privacy deployment public calibration split must really be available and disjoint. Scale features by (x-cal mean)/(2 cal SD), diabetes outcome similarly. No full-data feature standardization, train-dependent tuning or public true parameter. No intercept; public centering is not fitting a private intercept. This is a restricted four-dimensional subspace and a fixed split, not a full-feature real-data or generalization study. Clip fraction .353 logistic/.433 ridge, ridge target .029. Held-out Brier and log loss for logistic, scaled outcome MSE for ridge; not a clinical model. Pairing uncertainty for public results is conditional mechanism Monte Carlo, not population/split uncertainty.

## Mechanisms and references

- Ridge exact selected quadratic anchor: actual source unknown-count unweighted no-intercept, normalized Gram and cross with squared addition radius 2, equal coordinate SD 1/sqrt(rho), physical Gram/cross scales one here. Spectral floor as pinned source, then add summed ridge penalty and solve. This is already the natural reusable moment specialization; no invented alternative necessary. No noisy y'y released. 14 coordinates and two blockwise products; could fuse. Ref raw and clipped empirical exact ridge, unpenalized clipped diagnostic.
- Logistic source10: actual source-style ten equal ideal budget iterations, joint 10 svec curvature and 4 score coordinates per step, independent SD sqrt(10/rho) in normalized coordinates, hmax=.25, score max=1, source eigenfloor before penalty and step norm cap 1. Final projection to radius 4 is explicit additional postprocessing to compare with constrained target. Raw outputs and predictions also recorded; 17.0% of source10 outputs outside ball across rows, no source4/coupled4 beyond ball. This is not native implementation equivalence (ideal noise, floating arithmetic, planning and projection).
- Stronger source4: same exact source equations and projection, four predeclared equal steps. Same scientific target and total privacy. Not tuned over iterations.
- Stronger coupled4: same four adaptive steps and identical standardized noises as source4, but use actual bounded logistic atom. For feature x norm <=1, p=sigmoid(x'b), binary label y, normalized atom (4p(1-p)svec(xx'), (y-p)x). Squared norm <=16q²(1-q)²+q² for q=max(p,1-p) in [.5,1]. Safe bound 1.29 from reviewer XREV-036; local numerical stationary-root check yields max 1.2861516953 (not numerical certificate). Thus each conditional stage has ideal SD sqrt(1.29*4/(2rho)); calibration holds for every frozen earlier private coefficient, no statistical independence assertion. Public caps and floor unchanged except lower noise. This is a genuinely stronger moment comparator, not another general private optimizer. No new external non-moment method tested; narrowed assignment permits a stronger adaptive moment comparator.
- Quartic and quadratic reusable objectives: folded label u=(2y-1)x, isometric symmetric monomials degree 1/2/4 or 1/2. Chebyshev interpolation of log cosh on [-4,4], exact linear -u'b/2. Public weights squared proportional to j|a_j|4^(j-1), exact normalized addition radius one by sum weights squared=1 and ||u||<=1. Same summed penalty and parameter ball. One joint release, 49 or 14 coordinates, actual blockwise 3 or 2 passes; possible fused pass not benchmarked. No extra privacy cost for solving polynomial. Public three fixed starts at zero and +/-2 first coordinate; choose lowest noisy objective from these solves, no access to training data during reconstruction. Not a global noisy-polynomial optimum certificate. Verified tensor derivative identity and actual normalized row bound as smoke checks; proof in ALG-059.
- Nonprivate constrained logistic oracle solves exact clipped empirical objective, raw/zero-penalty variants separately; noiseless versions of all candidates use identical postprocessing/iteration counts. Report squared parameter displacement to oracle, parameter MSE to generating truth when known, prediction loss, objective gap, clipping and penalty displacement, noiseless approximation/finite-iteration displacement, noisy-to-noiseless displacement. Shifts are paired, not independent variance components. All exact-reference fits reported success; three quartic pairs in public low-penalty rows had selected solver failure status (one rho=.1, two rho=1), retained; largest scaled projected-step residual over all quartic fits 6.04e-7, quadratic 7.55e-7. This diagnostic is not an unscaled normal-cone or global solver certificate. Postprocessing approximate solve does not affect ideal privacy.

Seeds 610000+j and SeedSequence([620000+j,k]); paired datasets and fixed public split across methods. Source4/coupled4 same noise stream, source10 independent, polynomial4 stream 4, polynomial2 stream 2 (shares generator seed but differs coordinates/order from adaptive). Pair by j, don't infer independent noise for methods sharing streams. JSON has risk, shifts, paired mean loss differences and Monte Carlo SE relative to source10 and coupled4, log loss, objective gap, timings, flags and clipping. Ridge has only one private method, so delta column relative to itself is zero, not uncertainty vs oracle. Code reports measured timings per method without preprocessing/reference. No actual native numerical or inference certification.

## Results

Median configuration-level MSE ratios across 12 logistic rows (not pooled across synthetic probability and public Brier units):

| Quartic relative to | Sample-target coefficient MSE | Prediction MSE | Wins (sample/prediction) |
|---|---:|---:|---:|
| Source10 | .12975 | .85809 | 11/12, 11/12 |
| Coupled4 | .34043 | .92805 | 11/12, 12/12 |

Quadratic beats quartic on sample-target MSE 3/12, prediction 9/12, scientific parameter MSE 6/8 synthetic rows. Quartic scientific parameter MSE wins 7/8 versus each source10 and coupled4. Prediction ordering does not coincide with objective fidelity: approximation can offset clipping/penalty bias. Not a general claim this offset will help in other datasets.

Selected coefficient MSE to clipped penalized empirical oracle:

| Design | lambda | rho | Source10 | Source4 | Coupled4 | Quartic | Quadratic |
|---|---:|---:|---:|---:|---:|---:|---:|
| Isotropic | .002 | 1 | .1255 | .0508 | .0333 | .0149 | .0468 |
| Anisotropic | .002 | .1 | 2.4777 | 2.3495 | 2.0874 | 5.5475 | 4.1257 |
| Anisotropic | .002 | 1 | 1.0481 | 1.0760 | .8806 | .4201 | .4285 |
| Anisotropic | .05 | .1 | .1715 | .1180 | .0791 | .0175 | .0412 |
| Breast cancer | .002 | .1 | 1.0488 | 1.0604 | .8468 | .7672 | .4959 |
| Breast cancer | .002 | 1 | .3864 | .3425 | .2655 | .0732 | .0818 |
| Breast cancer | .05 | .1 | .4008 | .3174 | .2245 | .0452 | .0677 |
| Breast cancer | .05 | 1 | .0597 | .0387 | .0251 | .0046 | .0423 |

In weakly regularized anisotropic rho=.1, quartic minus coupled4 coefficient MSE +3.4600 (MC SE 1.1424), scientific coefficient MSE 11.543 vs 5.917, but prediction MSE .002457 vs .002549 (paired difference -9.22e-5, SE .000369). Weak directions allow substantial coefficient displacement with little prediction cost. Noiseless quartic approximation coefficient MSE .0009195, noise+repair displacement 5.5401, so this failure is not mainly polynomial approximation. At rho=1 same regime quartic minus coupled4 coefficient MSE -.46055 (SE .26395), and stronger penalty rho=.1 reverses failure. In anisotropic high-penalty regime unpenalized-vs-penalized reference displacement 5.9994, illustrates regularization tradeoff rather than privacy alone.

Public breast cancer Brier MSE and sample oracle:

| lambda | rho | Oracle | Source10 | Coupled4 | Quartic | Quadratic |
|---|---:|---:|---:|---:|---:|---:|
| .002 | .1 | .07161 | .07489 | .07581 | .07341 | .07288 |
| .002 | 1 | .07161 | .07337 | .07296 | .07193 | .07181 |
| .05 | .1 | .10009 | .10070 | .10089 | .09995 | .09513 |
| .05 | 1 | .10009 | .09971 | .10005 | .09991 | .09481 |

At lambda=.002,rho=1 quartic minus coupled4 Brier difference -.0010283 (MC SE .0002108), sample coefficient difference -.19231 (SE .07419). Quartic vs source10 sample difference -.31320 (SE .05175), Brier -.0014459 (SE .0003956). Exact reference log loss .25081; source10 .25592, coupled4 .25574, quartic .25251, quadratic .25075. At higher penalty rho=1 reference log loss .35081, quadratic .33471 (better prediction despite less faithful sample objective). Conditional on one public split, not general clinical performance or population inference.

Ridge exact moment anchor: synthetic anisotropic low penalty rho=.1 coefficient displacement .10243, prediction MSE .003916 vs clipped nonprivate .001860; higher penalty .05 displacement .01258, prediction .002125 vs .001488. At higher penalty scientific coefficient MSE .12845 vs .16104 for low penalty in this strong-privacy setting, but noiseless .10215 vs .02962. Public diabetes:

| lambda | rho | Sample displacement MSE | Private prediction MSE | Oracle prediction MSE |
|---|---:|---:|---:|---:|
| .002 | .1 | .04330 | .13317 | .12516 |
| .002 | 1 | .00401 | .12580 | .12516 |
| .05 | .1 | .02005 | .12454 | .12118 |
| .05 | 1 | .00193 | .12136 | .12118 |

Public outcome MSE in scaled units. This illustrates strong natural ridge specialization, not superiority over another ridge mechanism. No high-dimensional or full-feature result.

## Cost and limits

Mean measured Python time in milliseconds across rows (query includes block calculations and Gaussian noise; excludes raw-data prep and reference):

| Method | Coordinates released | Sequential stages / blockwise passes | Query ms | Total ms |
|---|---:|---|---:|---:|
| Ridge | 14 | 1 / 2 products | not separated | .090 |
| Source10 | 140 | 10 / 10 iterations | .281 | .640 |
| Source4 | 56 | 4 / 4 iterations | .106 | .231 |
| Coupled4 | 56 | 4 / 4 iterations | .100 | .215 |
| Quartic | 49 | 1 / 3 degree blocks | 3.621 | 26.790 |
| Quadratic | 14 | 1 / 2 degree blocks | .907 | 12.541 |

Adaptive iteration has several products on each pass; these are logical accesses, not exact memory scan counts. Timing reflects straightforward tensor feature construction and three-start Python/SLSQP, not optimized implementation. Quartic total ~125x coupled4 here despite fewer sequential private releases. Coordinate count at d=32 already 52,920 for quartic (ALG-062); no claim polynomial is practical in high dimension. No need for another encoder/tensor-degree sweep to close this task. A useful follow-up would require a concrete application where low-dimensional nonlinear dictionary amortizes multiple private-output queries or accuracy justifies computation; otherwise preserve strong local adaptive moments. User scope remains moment algebra.

**Reusable principle:** exact quadratic regression and low-degree polynomial nonlinear objectives share isometric moment algebra, but global moment reuse, local score-curvature coupling, objective approximation and target conditioning trade off. A one-shot quartic dictionary is competitive in this scoped low-dimensional sample-target comparison, not always in scientific prediction, and can fail badly under weak regularization and anisotropy even with tiny unnoised approximation error. Public design or scientifically justified regularization matters. Do not require polynomial, harmonic or staged adaptive representation for every estimator. Keep targeted selected moments and reconstruction separate from native numerical safety.

TASK-012 remaining lead/validation deliverable met, request scoped acceptance: one new condition/penalty sweep, two public datasets, actual source-faithful ridge/adaptive comparators, stronger coupled adaptive alternative, reference and loss decomposition, paired uncertainty, dimension and timings. No native OpenDP build, full high-dimensional data, external strong non-moment baseline, independent population confidence coverage, or formal uniform solver bound. No new tasks requested; TASK-013 closed and no duplication. No other branches, production code, PRs or issues modified.
