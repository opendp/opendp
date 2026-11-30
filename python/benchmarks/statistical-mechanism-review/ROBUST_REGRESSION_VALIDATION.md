# Robust addition allocation and paired nonlinear regression comparison

2026-11-29. Ideal Gaussian arithmetic, normalized independently bounded feature and response rows, d>=2, weighted or unweighted. No native OpenDP execution or production changes. Follows ROBUST_WORKLOAD_GAUSSIAN and INTERCEPT_WORKLOAD_GAUSSIAN. This pass compares actual nonlinear fitted coefficient/prediction perturbation against the latest staging encoding, not only score proxies.

## 1. Simple private-mass addition design

For intercept score loss with public reference radii J>=L, use the three rays G,I,Y from ROBUST_WORKLOAD_GAUSSIAN. Set alpha=1-1/d, A=(d+1)/2-1/d, E=1/d². Use the direct mass/deficit scalar encoding sqrt(c)*m, sqrt(k)*(m-e), e=tr G, from INTERCEPT_WORKLOAD_GAUSSIAN, with

    alpha*g=1/8
    s+c=7/16,  s/c=sqrt(d+1)
    b+t=7/16,  b/t=sqrt(d)
    k=alpha*g+s+b.

The squared addition radius is exactly one: c+t+k=1, and the usual separately convex energy-corner proof applies (unit weight and unit target radius are attainable). The covariance has Var(m)=1/c, Var(e)=1/c+1/k. These weights require only public d, no coefficient radii. For the three ray losses, valid lower bounds on the full optimal Gaussian risks are respectively

    LB_G=(sqrt(alpha*A)+sqrt(d+1)+1)^2
    LB_I=(sqrt(d)+1)^2
    LB_Y=(sqrt(d)+1)^2.

These follow from the unit-energy contact and Cauchy-Schwarz, dropping the energy loss; see INTERCEPT_WORKLOAD_GAUSSIAN section 2. For I and Y they are also infima on the full query space (unused coordinates have positive precisions tending to zero).

Ray Y regret is exactly 16/7. For I, the relative cost is at most

    (16/7)*(1+(sqrt(d+1)-sqrt(d))²/
                   (sqrt(d+1)*(sqrt(d)+1)²)) < 5/2.

For G without energy loss put x=sqrt(alpha*A)/(sqrt(d+1)+1), 0<=x<=1/sqrt(2). Its ratio to LB_G equals (8*x²+16/7)/(1+x)²; the derivative changes sign from negative to positive at most once, so the maximum is at an endpoint and is 16/7. The additional energy cost relative to LB_G is at most .18: use k>=9/16, E<=1/4, sqrt(alpha*A)>=1/sqrt(2) and put z=sqrt(d+1)+1>=sqrt(3)+1. Then

    E*(1/c+1/k)/LB_G
        <= ((16/7)*z+16/9)/(4*(z+1/sqrt(2))²) < .18.

The expression decreases with z in that range. Thus G regret <16/7+.18<5/2. The finite-ray principle proves uniform full Gaussian score regret <=2.5. This is a convenient sufficient guarantee, not a minimax solution. A direct numerical evaluation of the explicit candidate-to-lower-bound ratio for d=2,...,10001 gave maximum 2.308587095608128. That check is not a floating-point certificate.

The fixed-size candidate is the existing research ratio (4,5,5,3) with public trace or private mass/deficit encoding from ROBUST_WORKLOAD_GAUSSIAN. Do not change the already robust no-intercept fixed-size default.

## 2. Current baseline and actual fitted-estimator study

Refetched opendp-models main 66510c8aeee63ab087da68ca7797ffa3ecacba3a: _moments/gaussian.py, linear_model/_make_private_linear_regression.py, linear_model/_quadratic.py. The newer backend implements the general one-sided energy precision, diagonal support and pooled mass refinement. The intercept default weights and one-sided deficit are unchanged for the selected regression workload. The study uses its actual unit-radius relative precisions, including private mass/energy covariance, and copies the source spectral-floor functional and solve order into a standalone ideal arithmetic simulation. It does not import or call the native mechanism. Unit feature/target radii throughout; physical-radius effects remain untested.

The comparison changes the precision allocation and corresponding scalar factor, not the underlying requested moments. Use matched rho and exact one-addition or one-replacement sensitivity, not the same uncalibrated encoded Gaussian scale. Both candidates use a covariance upper bound in the same augmented isometric svec coordinates to set the spectral floor: max(traceless variance, twice feature sum variance, max eigenvalue of the mass/normalized-trace covariance). This equals the current source isotropic upper bound on the tested baseline. Both apply the same eigensolver and slope-only ridge regularization. The covariance upper bound is a conservative common comparison rule, not a new general finite-precision spectral tail theorem.

Seed 87329; 384 configurations, 24 paired trials each, 9216 datasets, 18432 simulated private fits and one nonprivate clipped-data fit per dataset. Dimensions 2,8,20; n=128,1024; rho=.25,2; addition versus fixed-size replacement; unweighted versus uniform [0,1] weights; shifts 0,.5; generating slope norms .25,2; regularization 0,1. Independently normal feature rows scaled by sqrt(d), shifted in first coordinate then clipped to unit norm. Scalar response is generating linear prediction plus shift and .15 Gaussian error, clipped to [-1,1]. Weighted regression uses clipped weights in all moments. In the variable-size regime even an unweighted dataset has private count/mass. Fixed-size unweighted restores public mass. All comparisons use paired data and common normal draws. Error measured against the nonprivate clipped-data OLS/Ridge solution: empirical-design prediction MSE, squared slope norm error, squared intercept error. No held-out test set, population loss, calibrated inference or statistical sampling error claim.

Results below are ratios of per-configuration mean losses, not means of per-trial ratios. Each regime has 96 configurations.

| Regime | Median prediction / slope / intercept | 90th percentile prediction / slope / intercept | Wins prediction / slope / intercept |
|---|---|---|---|
| addition unweighted | .845854/.831703/1.154357 | 1.072590/1.051171/1.944219 | 73/82/14 |
| addition weighted | .878921/.809878/1.208663 | 1.128448/1.075060/2.037681 | 66/76/15 |
| replacement unweighted | .884041/.851053/1.077074 | .974895/.971446/1.356844 | 96/96/31 |
| replacement weighted | .917980/.894188/1.072484 | .994348/.983287/1.370262 | 87/96/27 |

The robust allocation improves slopes and prediction in most settings, especially replacement, but worsens intercept error in most settings. This is a substantive tradeoff. No covariance dominance and no unconditional change of default justified. The score-loss objective has a different emphasis than actual nonlinear fitting; it is not a sufficient statistic for comparing downstream error. Addition tails are less encouraging than replacement. No further universal covariance machinery is needed to explore this tradeoff; weights and scalar factors suffice.

Reproduce with robust_regression_benchmark.py (NumPy only; output JSON includes all per-configuration losses). Executed with OPENBLAS_NUM_THREADS=1. No native tests; no independent public-data validation. Reproducibility code is a research benchmark, not a production mechanism or test.

Next: independently validate the most useful candidates on public datasets and non-unit physical feature/response bounds. Consider reducing complexity by consolidating the existing one-sided energy precision and direct mass/deficit variants where their semantics truly match; do not introduce duplicate covariance code merely to preserve this research parameterization. Retain current defaults until the actual estimator loss and intercept tradeoff justify a change. Evaluate estimator-relevant utility before continuing to refine small theoretical score gaps. Respect independent research agendas and review branch conventions.
