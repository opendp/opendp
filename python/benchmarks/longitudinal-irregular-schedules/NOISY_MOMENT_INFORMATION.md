# Moment information under bounded observation error

2026-11-30. Scoped mathematical follow-up to BOUNDED_MOMENT_IDENTIFICATION.md. No new assignment, private regression solver or longitudinal rerun. This concerns population moment information, not an automatic DP minimax risk theorem.

## Coordination

At start read ASSIGNMENTS.md 76966e244a6674d9e0a9461aec4176fe50d3929a, CONNECTIONS.md bcd1e01bac6205e08752353cdded847984b60b5b, SUGGESTIONS.md a63d1495584874ab57e9713bc81387b2d20b97bb. Fourteenth substantive review accepts TASK-013; TASK-012 alone active, validation owner after thirteenth-review transfer. TASK-004/007/011 remain accepted complete. No reassignment here. ALG-054 retains moment-only scope. ALG-059/061/062 polynomial and harmonic encodings are optional for TASK-012; no duplicate fitted comparison. ALG-063 and XREV-037 reinforce distinction between moment omission, projection, calibration and actual target information; this note gives a separate population-information principle, not a new IV experiment. XREV-036 actual coupled integer atom proof not transferable to arbitrary bounded functions without checking actual conversion; no duplicate prototype. Previous numerical and sampling caveats retained. Coordinator explicitly acknowledged BOUNDED_MOMENT_IDENTIFICATION; this is a limited extension, not reopening any completed task.

## 1. Exact deterministic noisy-moment minimax theorem

Let K compact, continuous real target T and finite continuous moment vector f:K->R^d. Unknown pi arbitrary probability law on K. Write m(pi)=E_pi f, t(pi)=E_pi T. Observe y=m(pi)+e with ||e||<=delta, in any fixed norm on R^d; e is adversarial, not random. Estimators may be arbitrary functions of y. Define

    W(delta)=sup{|t(pi)-t(pi')| : ||m(pi)-m(pi')||<=2 delta}.

The exact worst-case absolute estimation error is

    R(delta)=W(delta)/2
            = inf_(a0,a) [ ||T-a0-a'f||_infty + delta ||a||_* ],

where ||.||_* is the dual norm. The second equality means a globally optimal affine estimator exists in value (an infimum suffices); nonlinear inversion cannot improve the worst-case error in this deterministic population experiment.

First equality: two compatible moment vectors have a common observation at their midpoint, so any estimate errs by at least half the target difference on one of them. Conversely, for each feasible observation y, the possible targets form a compact interval (convexity of the moment/target image intersected with the norm ball). Its midpoint errs by at most half the interval width, which is <=W(delta)/2 by the triangle inequality. Define arbitrary output for infeasible y.

Second equality: form the compact convex image C=conv{(f(x),T(x)):x in K}, and symmetric difference body D=C-C. Then W(delta)=max{z:(x,z) in D, ||x||<=2delta}. For delta>0, convex separation/Fenchel duality for intersecting the compact difference body with a closed ball yields

    W(delta)=inf_a [ h_D(-a,1) + 2delta ||a||_* ].

One can see the dual directly by adding an independent x' in the radius-2delta ball and constraining x=x'; relative-interior feasibility holds at zero (0 in ri D, 0 interior to the ball), so no duality gap. The support function h_D(-a,1) equals max_K(T-a'f)-min_K(T-a'f). Half this oscillation equals inf_a0 ||T-a0-a'f||_infty by choosing the midpoint of extrema. For delta=0 the earlier Hahn-Banach/Riesz distance theorem proves the equality directly; alternatively take delta down to zero by compactness and monotonicity of W. An affine estimator with the displayed approximation and dual-norm penalty has that exact worst-case error for fixed coefficients: the worst residual over distributions is attained by a point mass, and adversarial noise can align its contrast. For delta>0 coercivity in a ensures existence; at delta=0 use finite-dimensional span closedness. The result is invariant under invertible linear coordinate changes when the norm is transported accordingly.

Thus more accurate moment approximations can be poor at nonzero observation error if their coefficients amplify perturbations. Dimension by itself does not rank dictionaries. In particular a larger dictionary with the same projected error set cannot worsen the minimax value (ignore additional coordinates), but actual privacy calibration may change the error set. No implication that every exact reusable workload should be compressed.

## 2. Gaussian population experiment, not the actual sampling mechanism

If y=m(pi)+Z with independent centered Gaussian Z of fixed public positive definite covariance Sigma, the affine worst-case squared error is exactly

    inf_(a0,a) [ ||T-a0-a'f||_infty² + a' Sigma a ].

For any fixed affine coefficients, the worst bias is achieved at a point mass, and noise variance constant. Unlike the deterministic absolute-error theorem, do not assert that affine is globally minimax for Gaussian squared risk.

For any two distributions pi,pi' with target separation Delta and Mahalanobis moment distance d=||Sigma^-1/2 (m-m')||, equal-covariance Gaussian experiments have total variation 2 Phi(d/2)-1. Integrating the pointwise absolute loss sum against the smaller of the two densities gives minimax expected absolute error at least Delta Phi(-d/2); for squared loss the same argument using sum of squared errors>=Delta²/2 gives at least (Delta²/2) Phi(-d/2). Consequently if W_Sigma(delta) denotes the modulus above with Mahalanobis norm, then for every delta>=0,

    minimax expected absolute error >= W_Sigma(delta) Phi(-delta),
    minimax expected squared error >= W_Sigma(delta)² Phi(-delta)/2.

At delta=0 this recovers half-ambiguity absolute lower bound and quarter-squared ambiguity lower bound for identical Gaussian laws. These are lower bounds, not exact risk formulas for nonzero noise. A high-probability upper bound can use deterministic theorem with delta=sqrt(chi-square_d(1-alpha)) for Gaussian noise in Mahalanobis norm. For a fixed affine estimator a, the scalar projected Gaussian tail instead gives tighter directional coverage bound |bias|+z_(1-alpha/2)*sqrt(a'Sigma a), without a dimension-sized norm envelope. It is not a simultaneous guarantee for choosing a after observing the release.

All of these statements grant the exact population moments plus noise. A real private regression mechanism releases empirical bounded sums, often with noisy counts, conditional pilot and heteroskedastic sampling variance. Its law may distinguish mixtures having the same expected moment; the two-point Gaussian lower bound cannot be imported to that experiment without a proof (e.g. actual likelihood or coupling bound). The covariance matrix must be the decoded noise covariance of the actual release, not just an intended isotropic scale. For actual data sensitivity, changing or directly contracting a dictionary may require recalibration; no equality of DP experiments inferred. The earlier population obstruction remains valid for expected-moment reconstruction, not for arbitrary raw-data DP mechanisms.

## 3. Executed finite-support check

Run node check_noisy_moment_duality.js. Four possible Gaussian variances V=(.25,.75,1.5,3), arbitrary probabilities on these values, target average variance. Use one or two bounded phase features with population moments f_j(v)=(1-exp(-j v))/2 (actual observation feature (1-cos(sqrt(2j) r))/2, range [0,1]). Use an infinity-norm deterministic error bound delta per coordinate, fixed across dictionaries, so dual norm l1. This is not a matched privacy mechanism or clipping/phase estimator benchmark; it deliberately fixes decoded error coordinates to isolate information. For each d=1,2 and delta in {0,.001,.01,.05,.2}, independently enumerate feasible vertices of the primal pair-of-probabilities LP and all sign orthants of affine approximation LP with objective uniform error+delta sum |a_j|. Retain actual maximizing mixtures and minimizing coefficients. Gaussian feature expectation computed with ordinary floating exp; vertex solving and feasibility at 1e-8, not certified LP or transcendental bounds. All 10 comparisons passed at 1e-7 duality tolerance; maximum discrepancy 7.22e-16.

| delta | One moment minimax absolute error | Two moments minimax absolute error |
|---:|---:|---:|
|0|.423056|.150076|
|.001|.430600|.180236|
|.01|.498500|.439797|
|.05|.790108|.790108|
|.2|1.375|1.375|

At delta=0, the two-moment optimum uses slopes (17.34188,-12.81806); substantial opposing coefficients reduce noiseless approximation error but amplify observation error. At delta=.01 optimal slopes (15.93875,-10.13087). At delta=.05 optimum discards second feature, slopes (6.01838,0). At delta=.2 the constant midpoint 1.625 suffices, and both dictionaries have worst-case error half the full target range. The pair witness for two moments and delta=0 uses probabilities (0,.62329567,0,.37670433) vs (.16205441,0,.83794559,0), matching both moments to floating precision, with target separation .30015274. These are actual finite-support population witnesses, not adjacent private datasets. Finite support differs from arbitrary continuous variance mixtures; do not interpret numeric values as a universal bound or actual fitted utility. No simulation RNG or real datasets.

## 4. Handoff and stop

This theorem gives an exact population information criterion for moment design beyond noiseless affine representability: uniform approximation error plus the actual dual observation-error norm. It also gives a scoped Gaussian two-point information diagnostic. It does not choose a universal dictionary, optimize privacy precision, or force existing estimators to share a representation. Useful to TASK-012 and coordinator synthesis as an explanation of coefficient cancellation/perturbation amplification, distinct from their actual empirical regression comparisons. No need for another longitudinal benchmark, further phase search or new solver. TASK-012 still owned by validation; no new assignment or changes outside this branch. No production code, issue or PR.
