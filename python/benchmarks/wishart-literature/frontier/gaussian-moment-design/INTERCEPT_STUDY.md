# Intercept protection in Gaussian regression

Run `python intercept_study.py` and `python count_preserving.py` with NumPy,
SciPy and threadpoolctl. The included `correlated_regression.py` and
`validate_correlated.py` supply the prior baseline, workload Jacobians,
corner sensitivity constraints, noise generation geometry and prior rational
candidate. No private data, native OpenDP execution or certified numerics.

The first study uses four dimensions 2,4,8,16, sample sizes 128,1024,
rho .1,1,8, two energy levels, signal norms 0,1.5, two spectra, two feature
shifts and two intercepts. Independent public reference models use signal
norms 0,.8 and energy .25,.8. Five calibrations and four reconstructions,
768 evaluation configurations, four paired trials, 61,440 evaluations.
The objective is worst local residual-variance/R² risk relative to baseline
subject to baseline intercept risk, then additionally slope/prediction risk,
then additionally first-moment precision floors. The optimizer is numerical
SLSQP, not a global optimality certificate. Constraint violations and solver
status are recorded in JSON. Results are per-configuration trial-mean MSE
ratios. Prediction is measured against the nonprivate OLS fit on the
empirical feature design, not an external test distribution.

The constrained weights nearly recover the baseline. Recomputing the
intercept, centered solves with bounded means, and a heuristic feasible
moment projection do not robustly improve prediction or intercept errors.
The latter uses a centered PSD trace ball and radial cross-product
shrinkage; it is not the exact H-weighted projection. Its spectral floor is
a reference scale, not a proved tail bound after projection.

## Count-preserving scalar correlation

Write the baseline scalar precision in (E,N-E,F=N-Q) coordinates as
H0 = diag(P,D), P=[[a,c],[c,b]], D the response-sum precision. Let w=(1,-1),
k=w.T@P@w, C the feature-response cross-product precision and t=C/(2*k).
Define v=t*P@w, h=D-2*v[1], H=[[P,v],[v.T,h]]. The (0,0) and (1,0)
corner constraints are saturated since h+2*v[1]=D and h+2*v[0]=D+C.
The other two corners are unchanged. For the tested baseline H is positive
definite; Schur complement j=h-t*t*k>0. Its covariance is

    [[P^-1 + (t*t/j)*w*w.T, -(t/j)*w],
     [-(t/j)*w.T, 1/j]].

Hence the count covariance with E,N,Q is unchanged because (1,1)@w=0.
First-moment and cross-product noise remain unchanged. Var(Q) decreases
because Var(F) decreases; Var(E) increases slightly. The design is not
covariance-dominant for all moments. All formulas use sensitivity-one
precision and omit the common factor 1/(2*rho).

The second experiment independently tests the closed-form candidate and
optimizations allowing 5%,10%,20% local risk increases in prediction,
slopes and intercept, while minimizing worst local variance/R² risk.
Same evaluation grid with dimension 32 added and independent seed:
960 configurations, 4 paired trials, 5 strategies, 19,200 evaluations.
The original spectral solver is retained. Local constraints are not
finite-sample risk guarantees. The results support keeping the baseline
for strict general-purpose regression, with explicit accuracy tradeoffs
for inference-oriented calibrations. No production or repository changes.
