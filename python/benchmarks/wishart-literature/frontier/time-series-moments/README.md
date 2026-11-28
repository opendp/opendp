# Event-private lagged moments: time-series research benchmark

**Research only.** This experiment extends the [Wishart literature benchmark](../../README.md) to finite time series. It tests an analytically calibrated, structured Gaussian release of *the same target* as full-matrix Gaussian and difference-of-Wisharts releases. No production OpenDP API, compiled sampler, or certified floating-point privacy guarantee is introduced. All data are synthetic. Sampling uses NumPy's noncryptographic RNG; it is **not** suitable for DP deployment.

## A single statistical target for every mechanism

Let `x[0:T]` satisfy a public bound `|x[t]| <= B`, and fix a public lag order `p < T`. Define zero-extended autocross products

\[
 c_h=\sum_{t=h}^{T-1}x_t x_{t-h},\quad h=0,\ldots,p.
\]

The Toeplitz matrix `M[i,j] = c[abs(i-j)]` is **exactly** the Gram matrix of the zero-padded lag design with `T+p` rows: for `t=0,...,T+p-1`, row `z_t=(x_t,x_{t-1},...,x_{t-p})`, where out-of-range values are zero. This also makes `M` positive semidefinite before noise. It is *not* generally the Gram matrix formed by dropping the first `p` incomplete rows; boundary handling is part of the statistical target.

Every method releases the same `c` (equivalently `M`), and a common postprocessor fits an order-`p` Yule-Walker model. The same floor `0.005*T` and sufficient-stability projection `||phi||_1 <= .995` are used after all releases, including for the nonprivate reference. The benchmark measures both error in these moments and error against that nonprivate Yule-Walker fit.

## Event-level privacy and exact sensitivity

Adjacency **replaces one time point**, with both old and new values in `[-B,B]`. An event affects up to `p+1` overlapping lag rows. Treating those rows as independently replaceable would waste sensitivity; directly analyze the autocross-product query instead.

Write `d=x_s-x'_s`, `u=|d|/B <= 2`, and `v=|x_s+x'_s|/B <= 2-u`. A change in one event gives

\[
 |\Delta c_0|=B^2uv,\qquad
 |\Delta c_h|\leq 2B^2u\quad (h\geq1).
\]

For a **positive diagonal information matrix** `diag(w0,...,wp)`, put `S=sum(w1,...,wp)`. Then

\[
 \sum_{h=0}^p w_h(\Delta c_h)^2
 \leq B^4u^2\big[w_0(2-u)^2+4S\big].
\]

For `0<w0<=8S`, the right side is monotone in `u` on `[0,2]` and maximized at `u=2`, yielding the **sharp** bound `16*S*B^4` when an interior event has `p` neighbors on either side. In particular, for `w0=8S`, the derivative of the bracketed objective is `8*S*u*(2*u-3)^2 >= 0`. Equality is attained by changing an interior `x_s` from `B` to `-B` while all its neighbors equal `B`. For shorter series or edge events, the expression remains a valid upper bound.

For the Frobenius metric on the full Toeplitz matrix, the diagonal and lag multiplicities are `w0=p+1` and `wh=2*(p+1-h)`. Therefore, for `p>=1`,

\[
 \Delta_F=4B^2\sqrt{p(p+1)}, \qquad
 \Delta_*\leq \sqrt{p+1}\,\Delta_F.
\]

The Frobenius bound is sharp for `T >= 2p+1`; the nuclear bound is conservative. For `p=0`, both sensitivities are `B^2`. These are **event-replacement**, not user/trajectory-replacement, bounds.

## Four candidate releases

| Method | Noise / calibration | Privacy accounting |
|---|---|---|
| `full-gaussian` | Isotropic noise in Frobenius-isometric `svec(M)` coordinates, scale `Delta_F/sqrt(2*rho)`; orthogonal Toeplitz projection | `rho`-zCDP |
| `lag-gaussian` | Isotropic Gaussian noise on `c`; sensitivity `4B^2*sqrt(p)` for `p>=1` | `rho`-zCDP |
| `lag-amplified` | Independent Gaussian lag noise with weights `w0=8p`, `w1=...=wp=1`; the *same* weighted sensitivity as `lag-gaussian` | `rho`-zCDP |
| `wishart` | Difference of two independent `W_{p+1}(p+2, I)` matrices scaled by `q=Delta_*/(2*epsilon)`; Toeplitz projection | Pure `epsilon`-DP in ideal arithmetic |

For `p>=1`, `lag-amplified` has per-coordinate noise variances

\[
 \operatorname{Var}(N_0)=\frac{B^4}{\rho},\qquad
 \operatorname{Var}(N_h)=\frac{8pB^4}{\rho}\quad(h\geq1).
\]

Compared with `lag-gaussian`, it improves diagonal/energy precision by a factor of **`8p` at no increase in privacy loss or lag noise**. Compared with the *Toeplitz-projected* `full-gaussian`, it also improves energy variance by `8p`, but does **not** dominate all lag variances: short lags can be noisier and long lags less noisy. The full-matrix Gaussian baseline samples the exact distribution *after* orthogonal projection without materializing redundant noise coordinates.

For displayed comparisons, choose `rho` from `epsilon = rho + 2 sqrt(rho log(1/delta))`, with `delta=1e-6`. Thus all four *ideal* methods imply `(epsilon,delta)`-DP, but **Wishart has the strictly stronger pure-DP guarantee**. Wishart/Gaussian comparisons should not be interpreted as isolating noise geometry at identical privacy semantics.

## Reproduction

From this directory, with Python 3.13, NumPy 2.3.5, SciPy 1.17.0 and pytest:

```sh
python -m pytest -q test_benchmark.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python benchmark.py --repetitions 48
```

`results.json` is the checked-in deterministic summary. The script writes 120 method/configuration summaries from **5 models × 3 sizes × 2 epsilon levels × 4 mechanisms**, with 48 independent simulated datasets per configuration (5,760 mechanism evaluations). AR models: `phi=.4`, `.95`, `.99`, a stable AR(4), and a stable AR(8); `T=256,1024,4096`, `epsilon=1,4`. Series are generated with fixed public coefficients, normalized target marginal SD `0.32`, clipped to `[-1,1]`; holdout length is 512. These experiments do not represent general time-series or empirical-data utility.

Metrics include lag-moment MSE and energy/variance MSE (normalized by `T`), coefficient MSE against the nonprivate Yule-Walker estimator, mean squared difference between held-out private and nonprivate forecasts, held-out forecast MSE against observations, and squared error of the truncated lag-spectrum. The spectral target is the unmodified truncated Fourier series; no positivity constraint is enforced.

### Recorded results (2026-11-28)

Each number is the median across **30 configurations** of the *ratio of 48-trial mean losses* to the projected full-matrix Gaussian baseline. Ratios below one favor the candidate. The independent Wishart line is descriptive only, given its stronger privacy guarantee.

| Method | Lag MSE | Energy MSE | AR coefficient MSE | Forecast disagreement MSE | Forecast wins / 30 |
|---|---:|---:|---:|---:|---:|
| Lag Gaussian | .909 | .979 | .997 | .939 | 19 |
| **Lag amplified** | **.563** | **.102** | **.813** | **.787** | **25** |
| Wishart (pure DP) | .261 | .272 | .306 | .295 | 23 |

The amplified lag design reduces **moment MSE in all 30 configurations**, but not coefficient or forecast loss in every configuration. Forecast disagreement ratios by lag order have medians `.644` (AR(1), 18 configurations), `.882` (AR(4), 6), `.970` (AR(8), 6). Higher-order AR requires a more careful allocation across the off-diagonal lags. These are Monte Carlo results with only 48 repetitions, not proved downstream dominance.

The favorable Wishart results are sensitive to the `(epsilon,delta)` conversion used for Gaussian accounting and to the conservative Wishart nuclear-sensitivity bound. This experiment should **not** be read as showing pure-DP Wishart universally dominates Gaussian mechanisms.

## Next research steps

1. **Structured design for AR/VAR objectives.** Optimize off-diagonal weights for a *public* reference family of Yule-Walker or forecast-loss Jacobians, with exact event-level calibration; compare to the strong `lag-amplified` baseline rather than only naive full Gram. Extend to block Toeplitz lagged cross-covariances for vector series.
2. **Event- versus trajectory-level adjacency.** A single protected trajectory requires a contribution bound over its whole autocross vector; event-level bounds do not carry over. For multiple subjects, aggregate per-trajectory bounded statistics before releasing them.
3. **HAC and score inference.** For regressions or GMM, score autocovariances generally depend on *fourth-order* products of original observations, not just the existing Gram release. Specify time-series dependence assumptions and a privacy unit, derive a valid sensitivity and sampling-covariance bound, then test confidence-set coverage. Do not repurpose the branch's independent-score inference proof for dependent data.
4. **Production and scientific validity.** Compare realistic nonstationarity, seasonality, trend, near-unit roots, and actual datasets; use certified OpenDP samplers/numerics and privacy maps rather than NumPy; test whether chosen finite-sample Toeplitz boundary convention is appropriate. The current analysis does not claim sampling-theoretic error bars or robust coverage.

The simple diagonal-amplification result seems worthwhile to retain regardless of which estimator API eventually consumes these moments. Do not add a time-series-specific public API until the event-/trajectory-level semantics and downstream use cases are clear.
