# Structured feature moments and sparse regression

Checkpoint 2026-11-28. Research only; no production API or certified numerical mechanism. This child is based on f8f11a21cf879499f1197b40c73f939349f72bdb. See [parent design frontier](../../DESIGN_FRONTIER.md) and the [time-series study](https://github.com/opendp/opendp/tree/time-series-moment-benchmarks/python/benchmarks/wishart-literature/frontier/time-series-moments).

## Distinguish three dimensions

* Ambient feature dimension p determines the cost of forming/solving dense Gram systems.
* The dimension m of the span of attainable moment changes determines how many Gaussian coordinates are necessary for an exact moment workload.
* Parameter sparsity s, restricted curvature, and the information per active coordinate determine whether releasing even that smaller workload is worthwhile. Sparse rows need not imply sparse coefficients, and sparse coefficients need not imply structural Gram zeros.

The lagged work removes duplicates induced by a particular boundary convention. Feature expansion has an analogous quotient of the quadratic feature map, but only public algebraic constraints justify exact projection. Neither sample covariance rank nor an observed zero is a public identity.

## Second checkpoint: categorical contrast covariance

See [CONTRASTS.md](CONTRASTS.md) for exact subset contrast sensitivity, symmetry reduction to four weights, a Pareto-maximal score-preserving closed form, and 48 synthetic configurations. Fixed-score reallocation improves median prediction risk at 16 and 64 levels, while optimizing all moment MSE often degrades prediction. See the note for limitations and the next experiments.

## First analytical results

See [GEOMETRY.md](GEOMETRY.md) for proofs: exact moment quotient, one-hot count information at no loss of response precision, a multiblock extension with an exact weighted sensitivity formula, spline/polynomial moment dimension bounds, and conditional workload composition. The multiblock result is a useful alternative to independent block clipping: the activation set constrains how much simultaneous information can be released.

## Literature map

| Work | Consequence for this study |
|---|---|
| [Kifer, Smith, Thakurta (2012)](https://proceedings.mlr.press/v23/kifer12.html) | Sparse private ERM need not release a dense Gram; support selection and restricted fit are important alternatives. |
| [Talwar, Thakurta, Zhang (2015)](https://proceedings.neurips.cc/paper/2015/hash/52d080a3e172c33fd6886a37e7288491-Abstract.html) | Private Frank-Wolfe on the L1 ball, nearly optimal worst-case excess-risk rates with logarithmic rather than polynomial feature dimension dependence under coordinate bounds. Compare with this, not only dense SSP. |
| [Wang, Gu (2019)](https://www.ijcai.org/proceedings/2019/519) and [Cai, Wang, Zhang (2021)](https://tony-cai.com/assets/pdf/papers/Cost-of-Privacy.pdf) | Private iterative hard thresholding and model-specific rates; distinguish support recovery, prediction and estimation, and check restricted covariance and boundedness assumptions. |
| [Guha Thakurta, Smith (2013)](https://proceedings.mlr.press/v30/Guha13.html) | Stability-based feature selection; a private stability certificate is not equivalent to ordinary Lasso screening. |
| [Dick, Gillenwater, Joseph (2023)](https://proceedings.neurips.cc/paper_files/paper/2023/hash/a79699db176ed0efc04a9da171e52112-Abstract-Conference.html) | Private Kendall screening before regression; a particularly relevant strong empirical comparator. |
| [Cai, Li, Xia, Zhang (2026)](https://www.jmlr.org/papers/v27/24-1413.html) | DP-BIC for sparsity adaptation, debiasing and FDR control; point estimates after selection are not valid inference automatically. |
| [Wang, Xu (2021)](https://arxiv.org/abs/1901.06413) | Thresholded noisy sparse covariance estimates use statistical rather than algebraic sparsity. Thresholding is a postprocessor, not a justification to omit private coordinates. |
| [Sheffet (2019)](https://proceedings.mlr.press/v98/sheffet19a.html) | JL-based private second moments with a spectral condition or regularization; distinguish row sketches from public feature sketches. |
| [Hall, Rinaldo, Wasserman (2013)](https://www.jmlr.org/beta/papers/v14/hall13a.html) | Gaussian process noise and RKHS sensitivity motivate function-space mechanisms rather than arbitrary coefficient geometry. |
| [Lee, Ahn, Park (2024)](https://proceedings.nips.cc/paper_files/paper/2024/hash/257c140d25d1f7fc10f8ae5e17296299-Abstract-Conference.html) | Private Nyström kernel approximation; data-dependent basis construction must be accounted for. |
| [Lee, Park, Ahn (2025 preprint)](https://arxiv.org/abs/2507.17544) | RKHS random projections and private kernel ERM; compare approximation/generalization, not merely finite feature dimension. |

This is an initial bibliography, not a systematic novelty review. A dedicated search for private GAMs, wavelet/spline regression, and compressed sparse optimization remains open.

## First experiment

Run from this directory:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py > results.json

Tested on Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0. Fixed RNG seed; timings depend on hardware. NumPy RNG and floating-point computations are idealized simulation only. Replacement adjacency, fixed public n, row L2 norm <=1, |y|<=1, common rho-zCDP budget. For dense Gaussian SSP, noise is isotropic in (svec(G), b) with sharp squared sensitivity 4.5 on the generic unit-ball domain. Floor regularization is public; the floor is not the parent's strongest optimized estimator. No intercept is fit.

* Categorical means: 12 configurations, 24 replicates; compare to an already projected generic Gaussian, not an artificially noisy dense matrix. Fixed n permits centering count noise. Common floor and clipping. Risk against the generating conditional means.
* Signed sparse design: 24 configurations, three replicates each. Active rows have a entries of magnitude 1/sqrt(a). Vary d, n, rho and two coupled settings (a,s,sign correlation) = (4,4,0) or (16,8,.8). True L1 radius 2. Dense SSP (only d<=256), Gaussian marginal screen (rho/2) + SSP refit (rho/2), and private Frank-Wolfe (24 rounds, Gumbel selection, pure-DP per-round guarantee converted to zCDP). Fixed top 8 and radius 2; these are research baselines, not claims of optimized implementations of published methods. The zero model is public and essential because the signal decreases with dimension. Prediction loss against noiseless held-out target.
* Public diabetes data (scikit-learn, 442 rows): fixed physical-unit centering/scaling constants, bounded features and response, 24 random 350/92 splits per rho. Test MSE for normalized y. No privately fitted scaling. Not a high-dimensional observational study.

### Observed results

Median of configuration-level mean risk ratios to the zero predictor (smaller is better):

| d | dense SSP | screen SSP | private FW |
|---:|---:|---:|---:|
| 32 | .815 | 1.087 | 1.044 |
| 256 | 2.241 | 2.156 | 1.280 |
| 2048 | not run | 3.139 | 1.436 |

At d=256 and 2048 the zero model wins in all 16 configurations. FW is better than the other evaluated private estimators at those dimensions, but this is NOT useful learning. At d=32 the zero model wins 3/8. Three replicates are insufficient for stable rankings. For diabetes, mean test MSE of dense SSP is .1399/.1241/.1157 at rho=.05/.5/5; screen SSP .1531/.1377/.1240; FW .1473/.1494/.1343; zero .1446/.1509/.1470. Dense SSP is a good low-dimensional control.

For categories, the structured release lowers count and response noise variances by 1/9 relative to the generic projected Gaussian. Median risk ratios structured/generic are .992, .971 and .993 for d=16,256,65536, respectively. These modest differences are consistent with the modest calibration improvement; the large gain is computational. At d=65536, the dense Gram plus score has 2,147,581,952 coordinates (16.0 GiB at float64), versus 131,071 independent structured coordinates (about 1 MiB). Neither method actually forms a dense matrix for this experiment. At low observations per cell, both private estimators are poor, illustrating that compression does not create observations.

Median measured estimator times (ms, excluding data generation) at d=256: dense 10.51, screening .36, FW 2.59; at d=2048: screening 1.17, FW 31.01. These are one local run, not a performance guarantee. Dense simulated feature arrays are used for the sparse experiment, so it does not measure sparse-matrix storage improvements.

## OpenDP connection and next experiments

The parent already separates moment encoding, Gaussian calibration, and reconstruction. The current tree has native noisy-max/top-k (rust/src/measurements/noisy_max and noisy_top_k), NumPy Wishart and PCA/linear-regression moment tests, and a queryable logistic-gradient trainer (python/src/opendp/extras/sklearn/linear_model/_make_private_logistic_regression). Reuse noisy-max/top-k for a future private active set; reuse rowwise bounded transforms and conditional queryable accounting for residual-gradient workloads. Do not add a new public sparse/GAM framework. No native integration is attempted here.

Next, in order:
1. Exact spline product quotient, independent block contrast design, and numerical tests with public knots. Compare against the parent's strengthened moment covariance rather than tuning generic floors.
2. Independently vary a, s, correlation, conditioning and signal density. Include n proportional to p and signals on rare/common features; add public zero and nonprivate Lasso/oracle controls. Use enough repetitions and report uncertainty.
3. Compare DP Kendall screening, IHT with private peeling, and FW with fixed publicly chosen or privately tuned stopping/radius. Sweep budget split and hyperparameter sensitivity; use matched accounting and identical domain bounds. Evaluate adaptive residual-based screening under correlated suppressor features.
4. Benchmark actual sparse CSR or streamed workload accumulation; no p-by-p materialization at high p. Include high-dimensional public observational data (e.g. text features or genomics with a legitimate public license), and additive-model tasks with public spline knots. Compare public feature sketches, private basis construction and bias.
5. Seek covariance-optimal calibrations on the exact quotient; use saturated changes for a certificate, not a sampled maximum. Investigate approximate workload operators under a uniform residual bound and compare actual predictive risk. Preserve distinction between statistical and structural assumptions.
