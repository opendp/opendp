# Wishart and Gaussian moment mechanisms: literature comparisons

Research benchmark, not a differential privacy implementation. All data are synthetic.
This branch contains no production estimator changes. The NumPy reproductions use
idealized arithmetic and seeded non-cryptographic noise; the nuclear-Laplace sampler
is approximate MCMC, with no end-to-end privacy or mixing certificate.

## Reproduce

Run from this directory:

```sh
python -m pip install numpy==2.3.5 numba==0.65.1 threadpoolctl==3.6.0
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python benchmark.py
python summarize.py
```

The local run used Python 3.13.5 and the versions above. It mirrors the relevant
real-arithmetic formulas at these commits, not compiled OpenDP executions:

- Shared PCA moments: [d339062](https://github.com/opendp/opendp/commit/d33906275a0e122ebf8208d5cd175e421c0632df)
- PCA reconstruction: [09737c2](https://github.com/opendp/opendp/commit/09737c2ac6aec6c6ec0ddc7938891903bb34af30)
- Regression moments and solver: [a4af706](https://github.com/opendp/opendp/commit/a4af706c122f564b52fab14e01df77bfe1183baf)
- Certified sampler (not executed here): [541dd0c](https://github.com/opendp/opendp/commit/541dd0ce90187447a1a0bb787f17beafccbecab7)

Dimensions 4, 8, 16, 32, 64; n=256 or 2048; epsilon or rho=0.25, 1, 4;
flat or geometrically decaying feature spectra; known or unknown count; private
or public-origin centering for PCA, intercept or no intercept for regression.
All feature rows have L2 norm at most one and responses are clipped to [-1,1].
There are 240 configurations per task, 16 independent synthetic datasets per
configuration and paired data across methods. Total 46,080 estimator
evaluations, 5,120 raw noise evaluations and 960 published-projection evaluations.

All ratios compare trial-mean errors within a configuration, then take the median
over configurations. Wins count configurations with strictly lower trial-mean
error. Epsilon-DP and zCDP methods are compared **only within their native measure**.
Fixed size uses one replacement (two symmetric edits); variable size uses one
addition/removal. PCA releases three components. Regression excess empirical
prediction MSE is mean squared prediction difference from nonprivate OLS.

## Baselines

- Wishart: current difference-of-Wisharts noise with d+1 degrees of freedom;
  privacy scale b=2q. Current trace/count calibration and PSD trace-ball PCA
  projection; current augmented regression coordinates and analytic floor.
- Nuclear swap: symmetric nuclear-Laplace density proportional to
  exp(-nuclear_norm(Z)/b), substituted into the same structured query, same
  privacy scale and same postprocessing, including the same regression floor.
  This isolates the distribution and is not the published end-to-end method.
- Nuclear full: full real square nuclear-Laplace from d'Orsi and Novikov,
  including the symmetrized version. Their Algorithm 2 uses half the budget for
  full-square noise and projects onto a noisy nuclear norm ball. The separate
  covariance experiment implements that SVD projection and symmetrizes the
  result; restrict its comparison to known count, public-origin PCA, converting
  both covariance errors to denominator n.
- Laplace: calibrated independent svec/cross coordinate Laplace baselines,
  using Cauchy-Schwarz block sensitivity bounds; the PCA baseline splits the
  remaining budget evenly between Gram and mean when necessary and reserves 5%
  for private count. Regression floors use independent public simulated 95th
  percentiles of the operator norm, including public intercept diagonal
  restoration. This is not a bit-for-bit reproduction of historical OpenDP.
- Analyze Gauss: Frobenius-calibrated isotropic symmetric Gaussian noise
  (zCDP adaptation), with the same PCA reconstruction and separate mean/count
  budgets when needed. At public origin/public count all budget goes to Gram.
- AdaSSP-style: three equal zCDP allocations for minimum eigenvalue, Gram and
  cross-product, with svec Gaussian calibration and a lower-confidence
  eigenvalue estimate, then adaptive ridge. This is an adaptation of Wang's
  Algorithm 2, not its original epsilon/delta constants or the revised algorithm.
- Empirical floors: independent public noise simulations (512 Wishart draws
  or four nuclear-Laplace chains) estimate 95th percentiles of the relevant
  principal submatrix spectral norm, with public intercept restoration when
  appropriate. The other four nuclear-Laplace chains supply estimator draws.
  Empirical quantiles are a utility experiment, not certified confidence bounds.

The nuclear sampler updates ordered eigenvalues or ordered singular values
using coordinate slice sampling; log densities include the corresponding
Vandermonde factors. Eight chains, 800 warmup sweeps, 30 sweeps between each
of 64 retained draws. Haar eigenvectors (or left/right singular vectors)
complete the samples. Banks are reused across configurations, so results are
not independent across configurations. Basic split R-hat is measured on the
nuclear radius, largest magnitude eigen/singular value, Frobenius norm and
sum of signed eigenvalues (sum of singular values in the full-square case).
Maximum observed split R-hat: 1.0325. Mean nuclear radius divided by its known
Gamma expectation ranged from 0.9829 to 1.0245. This is evidence of reasonable
mixing, not proof of convergence. In particular, conclusions at d=64 warrant
longer-chain replication. Cached nuclear draws exclude sampling cost from
per-estimator timings; do not interpret these timings as end-to-end sampler
comparisons. The certified Rust sampler and native OpenDP bindings were not
available in the local runtime.

## Local results (2026-11-28)

### Noise, equal b

Mean spectral norm / (bd) and mean Frobenius norm / (b d^(3/2)).

| d | Wishart spectral | Symmetric nuclear spectral | Full nuclear symmetrized spectral | Wishart Frobenius | Symmetric nuclear Frobenius | Full nuclear symmetrized Frobenius |
|---:|---:|---:|---:|---:|---:|---:|
|4|1.3170|1.3245|1.6540|0.8084|0.7979|1.0264|
|8|1.4812|1.3941|1.8328|0.7828|0.7204|0.9805|
|16|1.5567|1.4734|1.9237|0.7481|0.6866|0.9481|
|32|1.6067|1.5209|1.9679|0.7331|0.6649|0.9282|
|64|1.6210|1.5322|2.0016|0.7184|0.6537|0.9173|

Wishart is near symmetric nuclear Laplace (6% spectral, 10% Frobenius
penalty at d=64), and substantially better than the full-square law even after
symmetrization. Both Wishart and nuclear-Laplace have optimal-order raw
spectral and Frobenius perturbation error for bounded-row covariance in the
large-sample regime. The established nuclear-Laplace small-sample rates are
not automatically a theorem about the current estimator.

### PCA

| Error | Wishart / nuclear swap | Wishart / entrywise Laplace | Gaussian / split Analyze Gauss |
|---|---:|---:|---:|
|Affine reconstruction squared error|1.0340|0.6876|0.9836|
|Subspace projector Frobenius|1.0070|0.8823|0.9922|
|Mean L2 (private mean only)|1.0884|0.7187|0.9286|
|Covariance Frobenius|1.0437|0.5246|0.9856|
|Total variance absolute|1.0097|0.1375|0.3146|
|Eigenvalue L2|1.0462|0.4648|0.9421|
|Count absolute (unknown count only)|1.0021|0.9805|0.7330|

Wishart improves affine reconstruction in 230/240 configurations against
entrywise Laplace but only 69/240 against the symmetric nuclear swap. Gaussian
improves total variance in all 240 configurations, with near-parity in subspace
and reconstruction. For the 60 fixed-size public-origin configurations, the
median covariance Frobenius ratios against the published full-square nuclear-ball
projection (symmetrized output) are 0.424 Wishart, 0.391 nuclear swap,
0.769 entrywise Laplace. This comparison changes both noise geometry and
postprocessing; the published projection uses a different radius policy.
It is not evidence of superiority over an optimized symmetric nuclear-Laplace
estimator.

### Regression

| Candidate / baseline | Median excess MSE ratio | Wins / 240 | 10th–90th percentile |
|---|---:|---:|---:|
|Wishart / nuclear swap|1.0188|96|0.925–1.151|
|Wishart / entrywise Laplace|0.6150|232|0.219–0.873|
|Gaussian / AdaSSP-style|0.6603|237|0.465–0.841|
|Wishart empirical / Wishart analytic|0.9264|164|0.663–1.131|
|Nuclear empirical / nuclear swap|0.8755|182|0.630–1.105|
|Wishart empirical / nuclear empirical|1.0699|76|0.892–1.372|

The empirical-floor comparison suggests the existing analytic Wishart spectral
bound is conservative; a sharper *proven* bound is worth investigating.
This does not justify replacing a bound with a simulated quantile in production.

## Literature and remaining gaps

- [Dwork et al., Analyze Gauss (STOC 2014)](https://doi.org/10.1145/2591796.2591883):
  additive Gaussian PCA, the foundation of the Gaussian path. The trace-aware
  and joint first/second-moment calibration are the distinguishing refinements.
- [d'Orsi and Novikov, On Purely Private Covariance Estimation (ALT 2026)](https://proceedings.mlr.press/v313/d-orsi26a.html):
  full-square nuclear-Laplace perturbation with optimal large-sample Schatten
  p>=2 error, plus nuclear-ball projection for small samples. Symmetric
  nuclear-Laplace is a stronger noise-only baseline for symmetric queries.
  Wishart offers constructive sampling without log-concave MCMC, but certified
  sampling cost needs separate evaluation.
- [Wang, Revisiting differentially private linear regression (UAI 2018)](https://proceedings.mlr.press/r16/wang18b.html):
  AdaSSP adaptively regularizes using a separately private minimum eigenvalue.
  Our Gaussian regression jointly releases the normal equations and floors
  the already-noisy spectrum instead. An adapted comparison is included above.
- [Lev et al., Iterative Hessian Mixing (ICML 2026)](https://proceedings.mlr.press/v306/lev26a.html):
  recent sketching-based DP-OLS method improving AdaSSP risk bounds; not
  implemented here. Also not benchmarked: data-dependent SSP (Ferrando et al.,
  [TMLR 2025](https://arxiv.org/abs/2405.15002)), the November 2026
  [AdaSSP-Revised preprint](https://arxiv.org/abs/2611.08737), Dong et al.'s
  [trace-adaptive covariance estimators](https://arxiv.org/abs/2205.14324),
  and the [PPCA exponential mechanism](https://www.jmlr.org/papers/v14/chaudhuri13a.html).
  They have different objectives or mechanisms; this study is not a
  state-of-the-art claim.
- [Jiang et al., Wishart Mechanism (AAAI 2016)](https://arxiv.org/abs/1511.05680):
  not a valid pure-DP baseline because the translated PSD support depends on
  the private matrix. Difference-of-Wisharts has full symmetric support and
  a different proof. Prior Wishart–Laplace distribution work predates this
  implementation; novelty of its use in DP remains unestablished.

Further validation: real datasets with public bounds, broader dimensions,
stronger nuclear sampler diagnostics, alternative weighting and sharper proven
tail bounds, native/certified sampling performance. No real data was used.

The generated results.json and summary.json are intentionally not checked into
the repository. The latter contains full per-comparison aggregate diagnostics.

## Follow-up: Wishart spectral flooring

See [sharper Wishart spectral bounds](WISHART_FLOOR.md) and the paired `wishart_floor.py` benchmark.

## Follow-up: optimizing the moment strategy

See [moment strategy optimization](MOMENT_OPTIMIZATION.md) for the Gaussian correlation and weighting grid, independent regression validation, and a public covariance-dominance criterion for dropping the separate Wishart PCA count release.

## Consolidated Gaussian design

See [Gaussian moment design](GAUSSIAN_DESIGN.md) for production refinements and the correlated inference prototype.

## Current research frontier

[DESIGN_FRONTIER.md](DESIGN_FRONTIER.md) is the consolidated resume point, with all studies, original result files, reproducible commands, design decisions and next steps. Start there for further research.
