# Public-data regression and covariance-aware centering

2026-11-29. Ideal continuous Gaussian simulation, fixed-size unweighted row replacement, d>=2, intercept-aware OLS/Ridge. No native mechanism or finite-precision certificate. Follow-up to ROBUST_REGRESSION_VALIDATION.md. Actual nonlinear fits on public data, with held-out evaluation and nonunit physical feature radii.

## 1. Centered normal equations with public mass

Let n>0 be public, S=sum x, Y=sum y, G=sum xx^T, C=sum xy. Write the private release as tilde G=G+N_G, etc. Under the invariant selected moment design, the feature sum noise N_S is centered isotropic Gaussian with per-coordinate variance v_s and independent of the Gram and target-sum noises. In exact arithmetic define

    A = tilde G - tilde S tilde S^T/n + v_s I/n
    B = tilde C - tilde S tilde Y/n.

Both are unbiased for the centered normal equations. This is just postprocessing of the same release, with no additional privacy budget. Solve with spectral flooring on A and slope-only ridge, then recover intercept (tilde Y-beta^T tilde S)/n. The intercept is no longer directly regularized by flooring the augmented Gram. Unbiased centered equations do not imply unbiased fitted coefficients.

The centered Gram error is

    N_G - mu N_S^T - N_S mu^T - (N_S N_S^T - v_s I)/n

where mu=S/n. With public clipping radius R, ||mu||<=R. Let p be the failure probability and tau=d+2 sqrt(d log(3/p))+2 log(3/p). The usual chi-square upper tail gives ||N_S||²<=v_s tau with failure <=p/3. On this event

    ||mu||<=M=min(R,||tilde S||/n+sqrt(v_s tau)/n).

For each fixed dataset the linear error is centered Gaussian; its isometric symmetric-coordinate covariance is bounded by [max(v_g,v_e/d)+4 v_s ||mu||²] I, where v_g is traceless Gram variance and v_e is raw trace variance. This uses the Frobenius operator norm <=2||mu|| of z -> mu z^T+z mu^T and independence from N_G. The Gaussian probability of a symmetric convex spectral-norm ball is no smaller under a PSD-smaller covariance (Anderson inequality). Thus the source isotropic spectral bound is valid at the displayed deterministic variance envelope for true mu. On the same sum-noise event the released M upper bounds that envelope; no conditioning Gaussian noise on a selected M is necessary. The quadratic remainder has operator norm <=v_s max(1,tau-1)/n. A valid ideal Gaussian centered floor is therefore

    spectral(d,sqrt(max(v_g,v_e/d)+4*v_s*M²),p/3)
       + v_s max(1,tau-1)/n.

The union of the linear and sum-noise events fails with probability <=2p/3, hence <=p. The source bound is the minimum of its two individually valid p/3 bounds, not a selection based on private noise. The argument concerns noise deviation, not a confidence guarantee for the regression or invertibility of the true Gram. Public n is essential; no extrapolation to noisy weight mass. This is an optional reconstruction, not a new moment encoder.

## 2. Experiment

Refetched opendp-models main 66510c8aeee63ab087da68ca7797ffa3ecacba3a (unchanged from previous pass); previous exact-head review of _moments/gaussian.py and linear_model constructors/solver applies. Compare current fixed-size intercept normalized moment weights as a function of physical feature radius R, and robust (g,s,b,t)=(.1,.125,.125,.075). Both use the existing one-sided trace augmentation, actual exact angular radius, and restore physical units before solving. For augmented flooring use the covariance envelope max(v_g,2*v_s,v_e/d); for baseline it equals the source bound scale squared. Same alpha=0 or 1 and floor failure .05. Four strategies: current encoding/augmented floor, current/centered, robust/augmented, robust/centered. The same release is reused for both reconstructions; no extra noise. Paired standard Gaussian draws across encodings. The centered floor is not necessarily smaller, and the debiasing is not a guarantee of less MSE.

Public datasets loaded locally from sklearn 1.8.0 (diabetes, 442 rows, 10 features) and statsmodels (fair, 6366 rows, 8 features; statecrime, 51 rows, 4 features). A seeded split per dataset uses a separate public calibration subset of approximately 20%, then 25% of remaining rows for held-out testing and the rest for training. Calibration supplies feature means/std and target centering/90th-percentile absolute scale; no private tuning. Diabetes loader's existing feature scaling is affine and is canceled by restandardization on the calibration subset. All data are public; experiment simulates private training only. The held-out features and targets are clipped using the same bounds. Unit target radius, physical feature radii .5,1,2; feature shift 0,.5; rho=.25,2,16; ridge alpha=0,1. Seed 28419, 36 configurations per dataset, 100 paired draws each, 10,800 trials, 21,600 simulated releases, 43,200 fits (two reconstructions per release). One split per dataset, not independent resampling of datasets or repeated splits. Compare to nonprivate clipped-data fit on same training rows. Metrics held-out prediction perturbation, slope and intercept perturbation, and actual held-out response MSE. See public_regression_benchmark.py.

Median per-configuration MSE ratios against current augmented baseline:

| strategy | prediction perturbation | slope | intercept | actual response MSE |
|---|---:|---:|---:|---:|
| current centered | 1.0220 | 1.0072 | 1.0001 | 1.0000 |
| robust augmented | .8466 | .9298 | .9418 | .9998 |
| robust centered | .8823 | .9531 | .9717 | .9995 |

90th percentile prediction perturbation ratios 1.4612,1.3157,1.4339 respectively; wins 46,68,64 of 108. Median centered/augmented ratio within robust encoding was 1.00000087. The centered solver does not show a consistent gain and is not recommended as a default.

Stratification is more informative than pooled medians. Robust augmented relative to current augmented:

| physical feature radius | median prediction perturbation | median slope | median intercept | wins prediction |
|---:|---:|---:|---:|---:|
| .5 | .4087 | .5457 | .7352 | 36/36 |
| 1 | .8148 | .8738 | 1.0185 | 32/36 |
| 2 | 1.2301 | 1.0970 | .9410 | 0/36 |

The robust normalized allocation's uniform score regret guarantee does not transfer to all physical prediction objectives. The current weights depend on physical feature radius, whereas the robust weights do not. The strong reversal argues against replacing the existing default by the normalized constant ratio. Actual response MSE is often dominated by nonprivacy error; do not conflate privacy perturbation improvements with population prediction gains. Dataset-specific median robust augmented prediction perturbation ratios were .8383 diabetes, .7863 fair, .9375 statecrime; the small statecrime split yields a particularly variable centered solver. No claim of broad empirical generalization.

## 3. Decision

Retain the current default absent further evidence. The proposed centered floor is mathematically valid in ideal arithmetic and reuses existing noise, but adds reconstruction complexity without a reliable benefit. The radius dependence is a useful concrete direction: if optimizing prediction rather than normalized score error, choose public coordinate/loss weights consistently with physical clipping bounds and actual inverse conditioning. This need not expand the codec. Compare a simpler radius-aware allocation against the current radius-aware baseline, and only if there is a substantive gain across relevant objectives. Do not make a separate estimator or runtime solver solely for this experiment. No production changes, native tests, weighted/private-mass evaluation, or finite-precision claims. Respect independent research agendas and review branch conventions.
