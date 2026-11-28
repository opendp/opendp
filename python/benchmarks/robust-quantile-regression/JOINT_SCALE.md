# Concomitant Huber regression: joint coefficient and scale

2026-11-28. Ideal Gaussian addition/removal. Research only, no production API. This extends RESIDUAL_MOMENTS.md to direct local releases and end-to-end private estimation.

## Review dispositions

Read review SUGGESTIONS.md (664bff6c55d5b3585de17449d172a5f181a3df46), REVIEW_FRONTIER.md (94f386f26a01b90b21bc48c26ef185e73153bdd1), RECONSTRUCTION.md, PRIVATE_COUNT_INFERENCE.md. XREV-001: earlier workload certificates remain scoped; no workload optimum claimed here. XREV-002: not applicable, independent rows. XREV-003: applied again below, exact slack for tail observations and GLS covariance dominance. XREV-004: relevant to PSD curvature repair and constrained scale; defer optimizing repair-aware covariance, since inverse/floor/trust-region estimator and multiple-step objective matter more than raw Frobenius risk. Covariance dominance is an experiment property, not a risk guarantee for a fixed reconstruction. XREV-005: potentially applicable to bounded directional joint scores evaluated at fixed null parameters or with independent nuisance pilots. A direction involving scale has squared score containing quartic clipped-residual terms, not just the degree-two basis in RESIDUAL_MOMENTS.md. Fixed-candidate score and squared score can be released directly; degree-four Bernstein weights would also represent these on a grid aligned with that candidate's residuals, subject to mark bounds. The current pilot-dependent basis cannot generally reconstruct a score evaluated at a different complement pilot; do not assume reusable-fold inference or iid conditional sampling from a same-data pilot. Defer coverage tests until sampling and nuisance-bias assumptions are specified. No edits to reviewer or other branches.

## Normalize the scale coordinate

Use theta=(beta,k), k=c sigma>0 and gamma=2 eta/c² in (0,1). Up to multiplication of the previous perspective objective by 1/c, the per-row loss is k [Huber_1(r/k)+gamma/2]. Its gradient is -(a x,(a²-gamma)/2), a=clip(r/k,-1,1), b=1{|r|<k}. Away from kinks its Hessian is b/k times (x,a)(x,a)^T. All statistics bounded for ||x||<=1 without bounding y. Use a public lower bound on k in numerical updates. Normal-consistent gamma=E[min(Z²,c²)]/c² for Z standard normal, c=1.345 gives .39256756997224934. For other error laws the corresponding estimating equation defines a different scale functional. Asymmetry can shift the Huber coefficient target from the generating mean.

Let S=sum a x, V=sum(a²-gamma), H=sum b (x,a)(x,a)^T, in Frobenius-isometric coordinates. Normalized independent precisions lambda,nu,p (actual precision 2rho times normalized). For inliers, set z=a², t=||x||². Squared sensitivity lambda*z*t+nu*(z-gamma)²+p*(t+z)² is increasing in t and convex in z; for tails b=0,z=1. Exact supremum, for full radial bound (or any domain permitting unit norm and unrestricted residuals), is
 max(nu gamma²+p, lambda+nu(1-gamma)²+4p, lambda+nu(1-gamma)²).
The kink convention b=0 at equality is immaterial to the interior supremum. Thus optimize normalized block precisions on two nontrivial linear inequalities. No intercept is needed for this bound. In experiment lambda=1/4, nu=1/[4(1-gamma)²], p=1/8. Interior endpoint z=1 saturates; z=0 has strict slack. This is one feasible allocation, not a workload optimum.

## Free tail information and exact GLS

Append independent tail vector T=sum(1-b)a x and tail count N_out=sum(1-b), both with normalized precision 2p. For inliers both vanish. For tails original squared contribution <=lambda+nu(1-gamma)², leaving at least 4p, while the two appended squared contributions total <=4p. Feasible without changing original noise. More generally any bounded vector of tail statistics with squared weighted norm <=4p works for this baseline. No sampling assumptions in this proof.

Exact relations:
 S = H_xk + T,
 V = H_kk - gamma N_in + (1-gamma) N_out.
With a constant intercept x_0=kappa, N_in=H_00/kappa². Thus T,N_out=L Z for Z=(S,V,symvec(H)), with L fixed by kappa and gamma. Without intercept the tail count relation needs inlier count released separately or public total count; the tail-score relation still holds. The tail count can itself be reconstructed from V and H if intercept is present, but a second independent noisy observation improves precision.

Let original noisy Z have covariance Sigma, tail observation covariance Omega. GLS fusion
 Z_f = Z_noisy + Sigma L^T (L Sigma L^T + Omega)^-1 (tail_noisy-L Z_noisy).
Its error covariance is (Sigma^-1+L^T Omega^-1 L)^-1, dominated by Sigma. Tail score observations couple S to cross block H_xk; tail count couples V to H_kk and intercept H_00. Off-diagonal Frobenius coordinates imply Var(H_jk)=1/(4rho p); Var(S_j)=1/(2rho lambda); Var(T_j)=1/(4rho p). So GLS gives Var(S_j)_f/Var(S_j)= [Var(H_jk)+Var(T_j)]/[Var(S_j)+Var(H_jk)+Var(T_j)] = lambda/(lambda+p) = 2/3 for the chosen lambda,p. Scale-score ratio .9070786621 at kappa=1/sqrt(2); average isometric curvature coordinate ratios .8568339562 (d=4), .9598203225 (d=16). These are analytical covariance computations. The full dense d*d feature Gram receives no direct improvement except H_00, so average curvature improvement diminishes in d. The extra tail count and vector may be drawn and fused without increasing privacy, or ignored. A production implementation could sample directly from fused covariance after certification; no such change proposed here.

Cross-family observation: when an estimating equation is piecewise activated, one region may leave exact slack for complementary scores, counts or weighted moments. If an affine identity links these to the original statistic, independent augmentation plus GLS gives a constructive covariance-dominating release. This generalizes the earlier complementary-weight result to disjoint activation and affine reuse (possibly relevant to censored likelihoods, hurdle GLMs, robust and bounded semiparametric scores). Actual saturation, public domain, and adjacency must be checked independently. No claim of Pareto maximality for this design.

## Executed end-to-end benchmark

Run OPENBLAS_NUM_THREADS=1 python joint_scale.py > results.json. Python NumPy 2.3.5, SciPy 1.17.0. 40 replications per cell, 20 cells, 800 datasets. n=400,2000; d=4,16; Gaussian, t2, heteroskedastic Gaussian, 10% upward response contamination, centered exponential. Features unit norm with x_0=1/sqrt(2). Truth intercept .5, slopes 1. Public nominal n,d and fixed feature domain; code uses array shape as nominal n in the fixed-size simulation, a genuine add/remove deployment must pass n_nominal independently of realized row count. All actual query bounds are add/remove. No raw response clipping. Public starting beta zero, sigma 1.5, coefficient norm radius 4 sqrt(d), sigma interval [.2,6], step norm <=1. Pilot eight joint gradient iterations at rho=.25. Continuations rho=.75, total rho=1, by adaptive composition; no same-data conditioning claimed for statistical inference. Pilot alone costs .25.

- Joint gradient: 16 further normalized noisy gradient steps, public diagonal preconditioner.
- Direct Newton: 3 steps with exact corner-calibrated joint score and curvature, public spectral floor .05*n/d.
- Fused Newton: same budget, steps, and base Gaussian random draws, free tail augmentation and GLS. Later queries differ because pilots diverge.
- Two-stage: 20% of continuation budget for one-hot histogram of absolute residuals at common pilot; estimate scale by minimizing absolute approximate clipped-square equation on public log grid, then three fixed-scale private IRLS updates with remaining budget. This matches the scale equation at the pilot, not the final joint objective. No private selection among methods. All steps use public constants chosen for exploration, not optimized by private data.
- Oracle: nonprivate L-BFGS-B on joint perspective objective, same scale bounds, no coefficient norm constraint (not active comparator guarantee). All 800 optimizer calls reported success. Not a private baseline.

Metrics: coefficient MSE versus generating beta (includes contamination/asymmetry target bias), squared sigma error relative to nonprivate sample joint optimum, empirical normalized objective excess over oracle, independent synthetic held-out perspective loss (1000 rows per replicate). Held-out loss is evaluation only, never used for privacy or estimator selection. No coverage or runtime claims.

Mean results across five designs:
|n|d|metric|pilot|gradient|direct Newton|fused Newton|two-stage|
|--|--|--|--|--|--|--|--|
|400|4|coefficient MSE|.03130|.02904|.03112|.02888|.02932|
|400|16|coefficient MSE|.21850|.14727|.17889|.16926|.17460|
|2000|4|coefficient MSE|.01141|.01024|.01028|.01024|.01024|
|2000|16|coefficient MSE|.11727|.03604|.02766|.02543|.02450|
|400|16|scale MSE|.03850|.00942|.00288|.00235|.01375|
|2000|16|scale MSE|.03865|.00958|.00003|.00004|.00582|
|2000|16|training objective excess|.04706|.03367|.00101|.00070|.00106|
|2000|16|held-out objective|1.02667|1.01480|.98215|.98192|.98226|

Fused beats direct Newton in 17/20 coefficient MSE, 13/20 scale MSE, 20/20 training objective excess, 17/20 held-out objective. Full-budget wins: coefficient MSE gradient 9, direct Newton 1, fused 3, two-stage 7; scale MSE gradient 3, direct Newton 6, fused 11, two-stage 0; training objective gradient 3, direct Newton 0, fused 10, two-stage 7; held-out objective gradient 3, direct Newton 2, fused 8, two-stage 7. Counts are cell means not significance tests. Joint updates outperform a one-time scale fit on scale accuracy, as expected when pilot error matters. Two-stage and gradient remain competitive on coefficient MSE, which is a different target from joint objective under asymmetric or contaminated errors. Fixed-scale IRLS may be more stable in low n/d regime. The oracle itself has coefficient error from sampling and model target bias. Do not claim dominance in statistical utility from covariance dominance alone.

## Next

Develop finite-sample directional score inference under a fixed candidate, then nuisance projection for joint regression/scale. Compare private sandwich estimates versus Gaussian-corrected score inversion, preserving identification and distinguishing scale estimands. Use actual public data and stronger literature baselines before design consolidation. Explore exact LAD with atoms and high leverage separately. No need to tune covariance endlessly.
