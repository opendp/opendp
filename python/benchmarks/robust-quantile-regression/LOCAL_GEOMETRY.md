# Local weighted moments — 2026-11-28

Research checkpoint; ideal Gaussian addition/removal, fixed public bounds, conditional on an already private pilot. No production abstraction.

## Review dispositions

Read statistical-mechanism-review SUGGESTIONS.md, REVIEW_FRONTIER.md, and THEORY.md (theory blob 6236ee60b04426cc28883682a64d96e10574253b). No suggestion specifically targets this branch yet.

- XREV-001: applicable and addressed for the fixed score-curvature representation and isotropic quadratic workload below, by an exact contact distribution certificate. This does not establish optimal coefficient or inference risk; those depend on bread, score and workload orientation. No need to duplicate the reviewer's multivariate and survival studies.
- XREV-002: not applicable to independent-row robust regression, since the lag overlap change space is absent.
- XREV-003: applicable; the slack criterion directly certifies complementary weighted moments, with a stronger elementary uniform bound and an exact saturation certificate under additional conditions. Correlated alternatives remain open. The criterion is sufficient for retaining the baseline as an independent block, not a characterization of every joint design.

## Score and weighted Gram alone: exact isotropic workload

Write x in R^d, ||x||<=1; |a|<=1, 0<=w<=1. S=sum ax and G=sum w xx^T. Use Frobenius-isometric symmetric matrix coordinates. Suppose |a|=w=1 and unit x in all directions are jointly attainable in closure, including both signs of a (e.g. Huber, interior threshold limits). Huber Newton w=1{|r|<1}, Huber IRLS w=min(1,1/|r|). A score precision lambda and matrix precision mu with lambda+mu=1 are exact for isotropic block precision. Actual precision is 2 rho times normalized precision.

For normalized precision, separate score, matrix trace (direction I/sqrt(d)), and traceless subspace, with precisions l,p,q. For d>=2 the exact constraint is l+p/d+q(1-1/d)<=1. Indeed the decomposition squared norms for a unit rank-one matrix are 1/d and 1-1/d. All nonnegative terms are bounded by the unit corner; equality in closure.

For workload W=diag(A I_d,B I_m), m=d(d+1)/2, A,B>0, let
  C = sqrt(A d)+sqrt(B/d)+sqrt(B (m-1)(1-1/d)).
Minimize F = A d/l+B/p+B(m-1)/q. By Cauchy-Schwarz its minimum is C^2, achieved by
  l=sqrt(A d)/C,
  p=sqrt(B d)/C,
  q=sqrt(B (m-1)/(1-1/d))/C.
Actual risk is C^2/(2 rho). For d=1 omit the traceless term. In particular p/q=sqrt(2/(d+2)); trace is NOT automatically a direction to amplify.

XREV-001 certificate over unrestricted precisions: take a uniform sphere x and independent uniform sign a=+/-1 at w=1 in the attainable closure. The second-moment matrix of v=(ax,xx^T) is block diagonal with eigenvalues 1/d (score, d-fold), 1/d (trace), 2/[d(d+2)] (traceless, m-1-fold), from the sphere fourth-moment formula. The reviewer lower bound tr(sqrt(W^(1/2) M W^(1/2)))^2/(2 rho) equals C^2/(2 rho), achieved by the candidate. Thus no dense correlated precision can improve this fixed representation for this specific workload. This assumes radial features, no mandatory intercept, both residual signs; it does not transfer directly to anisotropic feature domains or asymmetric quantile scores. Frobenius loss is not coefficient loss. No numerical optimizer needed.

## Complementary weighted moments and squared-score deficit

At fixed pilot, take arbitrary bounded a,w as above, no relation between them required. With l+mu=1, augment S,G by T=sum (1-w)xx^T and D=sum (1-a^2)xx^T, independent normalized precisions (l,mu,mu,l). For one row their combined squared sensitivity is at most
  l[a^2+(1-a^2)^2]+mu[w^2+(1-w)^2]<=1.
Each bracket <=1 on its domain. Using ||x||<=1 separately for the vector and matrices justifies the bound. Original S,G noise unchanged. Reconstruct raw Gram Q=G+T and sandwich meat M=Q-D; the accuracy of these new outputs is not asserted optimal. For normalized precisions l,p,q in the preceding section, T can instead share the anisotropic matrix precision of G and D retain isotropic precision l: rank-one geometry yields the same inequality with mu=p/d+q(1-1/d). Thus the optimal score/Gram experiment for isotropic loss also admits the augmentation.

At (a,w)=(+/-1,1), (+/-1,0), (0,1), unit feature directions, the diagonal four-block design saturates (including anisotropic G,T version). If all such corners are attainable in closure then those contacts span the full space: opposite signs separate score, rank-one matrices span symmetric matrices, the (0,1) corner yields the deficit after subtracting G. Consequently this augmented precision is covariance Pareto maximal among arbitrary precisions on the four-block space. Huber Newton has all three; Huber IRLS has the second as |r|->infinity (unbounded response domain), and first at |r|=1. Clipping residual support can remove saturation. This maximality is not a claim that all subworkloads are optimally estimated. The preceding two-matrix correlated design can have more precise meat than the free reconstruction at equal score precision.

**Cross-family result for the reviewer:** any pilot-conditioned estimating equation with a bounded scalar score and a nonnegative bounded scalar weight multiplying the same rank-one feature matrix admits complementary raw-Gram and meat release without reducing score or weighted-Gram accuracy, using the stated block calibrations. This includes Huber and smoothed quantile, some normalized GLM Fisher scores and bounded scalar semiparametric scores. Check actual score and weight bounds, feature geometry, adjacency, and conditioning in each case. It does not directly cover vector-valued residual scores, dependent or overlapping changes, replacement, or weights requiring a raw-data-dependent normalization. This is a mathematical reuse opportunity, not a proposed general API.

## Why IRLS is different from Newton

Huber rho(r)=r²/2 for |r|<=1, |r|-1/2 otherwise. As a function of r² it is concave, so its tangent in squared residual majorizes the objective, with weight w=min(1,1/|r|). The local quadratic surrogate has gradient -S and Hessian G_IRLS=sum w xx^T. Nonprivate exact minimization (or a suitable generalized inverse) decreases the objective. Unlike the actual Newton curvature, w is strictly positive at all finite residuals, and G_IRLS >= G_Newton in PSD order. The IRLS step is more conservative: not necessarily smaller in Euclidean norm for arbitrary noncommuting matrices, but the inverse quadratic form decreases. Noise, floors, trust regions and contamination invalidate a general monotonicity guarantee for the private estimator.

## Exploratory paired benchmark

Run OPENBLAS_NUM_THREADS=1 python local_comparison.py. 100 replications per cell, 20 Huber cells, 2000 datasets. Common pilot rho=.5; each continuation rho=.5, score normalized precision .5 for all local alternatives. Same score noise and coupled isotropic matrix noise for Newton with meat, Newton alone, IRLS alone; meat is not actually needed to reconstruct the former coefficient update and its matrix marginal is simulated directly. Continued gradient uses eight additional steps at rho=.5. Pilot alone costs less. Public spectral floor .1*n/d and radius sqrt(d). Unit row norm, nominal public n, same generator as study.py. The anisotropic workload-optimal precision is not yet simulated; all comparisons use isotropic blocks.

Mean coefficient MSE across five designs:
| n | d | pilot | Newton+meat | Newton only | IRLS | continued GD |
|---|---|---|---|---|---|---|
|400|4|.03911|.04453|.04450|.04102|.04294|
|400|16|.17559|.27041|.25688|.19572|.21389|
|2000|4|.02607|.02642|.02642|.02581|.02634|
|2000|16|.10968|.13250|.13243|.11848|.12965|

Newton only beats Newton+meat in 18/20 cells, IRLS beats Newton only in 19/20, IRLS is best of the four full-budget continuations in 17/20, Newton only in 1/20, gradient in 2/20. These are cell means not significance tests. Pilot often has lower generating-coefficient error than all refinements, particularly under contamination: optimizing a robust empirical objective is not equivalent to recovering uncontaminated truth. No privacy-safe adaptive selection or stopping rule established here. Exploratory settings, not tuned baselines, no inference or runtime claim.

## Independent next direction

Explore ordered quantile pilot residual intervals: exact nested-category summaries, ties, local conditional density estimation with bounded feature-weighted bands, and the approximation/inference cost of smoothing. Independently investigate residual scale via bounded empirical CDF rather than forcing a global moment approximation. Compare objective perturbation and stronger iterative baselines. The review is supplementary; do not converge solely on precision tuning.
