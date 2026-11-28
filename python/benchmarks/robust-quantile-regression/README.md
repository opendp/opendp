# Robust and quantile regression frontier

Research only; parent: wishart-literature-benchmarks. No production API.
Run OPENBLAS_NUM_THREADS=1 python study.py > results.json.
80 replications per cell, 40 cells; ideal Gaussian mechanisms, public nominal sample size for step sizes and floors (not a released realized count). Addition/removal of one row, unit feature norm. Pilot rho=.5, continuation rho=.5; fresh 32-step baseline rho=1. Smoothed median is not exact LAD. Coefficient error against generating beta includes contamination bias. No coverage claim.

## Exact conditional geometry

Condition on any fixed pilot. Release S=sum a x, H=sum b xx^T, M=sum a² xx^T, using Frobenius-isometric symmetric coordinates. For unit Huber a=clip(r,-1,1), b=1{|r|<1}. The closure of (b,a²) is the vertical segment (1,t), t in [0,1], plus (0,1). For normalized score precision lambda and PSD matrix P acting identically on each symmetric coordinate, exact squared addition sensitivity is max(P11, lambda+P22, lambda+P11+2P12+P22). This follows by monotonicity in feature norm and convexity in t. Attainment requires unrestricted residuals and unit features; bounded residual support may remove corners. For any lambda in (0,1), independent P0=(1-lambda)I/2 and P1=(1-lambda)[[1,-.5],[-.5,1]] both attain one. P1-P0 PSD; covariance (2 rho P)^-1 therefore dominates. Marginal matrix variance ratio 2/3, contrast H-M ratio 1/3, score unchanged. This is not a proof of Pareto maximality in the unrestricted information space. It also applies to smoothed median with normalized score clip(r/h,-1,1), normalized curvature indicator, true Newton step scaled by h. At asymmetric quantiles the two tails differ, but one normalized tail has magnitude one and the interior traverses zero to one in squared score; same corners if residual range allows them.

## Local versus global approximation

For public ||beta||<=B, ||x||<=1, |y|<=Y, residual range [-R,R], R=Y+B. If p uniformly approximates score psi within eta, per-row vector error <=eta; summed error <=n eta. Integrating p gives loss error <=R eta if anchored at zero. Degree k polynomial score requires moments of augmented (x,y) through degree k+1 (symmetric tensor dimension binomial(d+k+1,k+1) for top degree with d features plus response). Jackson approximation gives O(R/k) uniform error for 1-Lipschitz Huber score, with universal constant; exact score discontinuity for check loss makes continuous approximants have uniform error at least half the jump, even with arbitrary degree. A bounded-density assumption instead gives expected error O(h) for smoothing the sign within width h. This is a distributional, not uniform empirical guarantee.

For Huber score local linearization at r, displacement u=x^T delta, remainder <= |u| 1{||r|-1|<=|u|}. Thus summed score remainder <= ||delta|| times number of rows within ||delta|| of either kink. With conditional residual density bounded by L the expected normalized remainder is <=4L||delta||² for fixed pilot and fresh independent rows. Same-data adaptive pilot needs a uniform empirical-process argument, not conditioning as if independent. No response bound is needed for the local score/curvature/meat sensitivity. This distinguishes response clipping for global polynomial release from bounded influence in residual direction; leverage must still be controlled.

## Multiple exact quantiles at a fixed pilot

For common residual r and levels tau_j, score a_j=tau_j-I{r<0}, with a common tie convention. S_j=tau_j sum x - sum x I{r<0}. Two vector summaries suffice for arbitrarily many levels. Meat cross-products are tau_j tau_k sum xx^T + (1-tau_j-tau_k) sum xx^T I{r<0}. Different quantile pilots destroy this exact two-block reduction, but if their predictions are pointwise ordered the indicator patterns are nested (K+1 patterns), not 2^K. Exact quantile curvature is not the empirical zero Hessian: population bread is E[f(Y=x^T beta|X)xx^T]. Requires density and identification assumptions. Atoms and ties require subgradient intervals; no generic normal approximation.

## Initial results

Structured local coefficient MSE beats independent in 36/40 cells, 32-step gradient in 12/40, continued pilot in 8/40. Curvature MSE ratio exactly 2/3 using coupled noise; contrast approximately 1/3. Example median n=400 d=16 mean over five designs: independent .3010, structured .2864, continuation .1507. At n=2000 d=4: .0215, .0215, .0220. These are exploratory, not tuned strong baselines. Curvature and meat release benefits inference but meat is unused in this point-estimation experiment; a score-and-curvature-only release is an essential next baseline. A dense curvature matrix has typical spectral noise O(sqrt(d)/sqrt(rho)) versus population curvature scaling n/d in isotropic unit-norm design, suggesting n >> d^(3/2)/sqrt(rho) for reliable inversion. The floor and trust radius are public heuristics.

## Latest checkpoint

[JOINT_SCALE.md](JOINT_SCALE.md) derives exact concomitant score/curvature sensitivity, free tail-score/count observations and GLS covariance dominance. `joint_scale.py` executed 800 datasets with a private common pilot and fixed-budget joint Newton, fused Newton, gradient and two-stage IRLS comparisons; fused Newton improves objective excess over direct Newton in all 20 cells, but does not dominate coefficient error. New review dispositions XREV-004 and XREV-005 recorded. Resume with directional score inference, joint nuisance projection, and public data / strong baselines.

[RESIDUAL_MOMENTS.md](RESIDUAL_MOMENTS.md) establishes exact grid-aligned Bernstein residual moments with histogram sensitivity, bounded-variation Haar reconstruction, intercept-mark redundancy, and the joint Huber perspective coefficient/scale derivatives. `residual_moments.py` compares the shared release to adaptive scalar scale plus dedicated local moments (36 configurations; adaptive wins 34). Review dispositions unchanged. Resume with direct joint coefficient/scale calibration, end-to-end pilots and inference, and genuinely multi-threshold workloads.

[ORDERED_QUANTILES.md](ORDERED_QUANTILES.md) develops dyadic joint score and rank-difference curvature-band releases, conditional density error, and a residual-scale CDF proposal; `quantile_bands.py` was executed in 24 fixed-public-pilot configurations. Review dispositions unchanged. Resume with shared signed residual CDF, private scale and threshold selection, and end-to-end private pilots and inference. Earlier local geometry remains relevant.

[LOCAL_GEOMETRY.md](LOCAL_GEOMETRY.md) records XREV-001–003 dispositions, exact isotropic score/curvature workload optimality, free complementary Gram and meat information, and the paired Huber Newton/IRLS comparison (`local_comparison.py`). Resume with ordered quantile pilot intervals and scale estimation. The earlier next steps below remain outstanding where not addressed.

## Next

Derive score-only, score-curvature-only and IRLS weighted moment alternatives; compare objective perturbation and tuned gradient methods. Quantile density smoothing bias and score inversion, joint quantiles with ordered pilots, scale calibration with bounded residual indicators, public datasets and held-out prediction/calibration/coverage. For inference distinguish privacy noise from sampling and pilot dependence. Do not force all objectives into moment releases.
