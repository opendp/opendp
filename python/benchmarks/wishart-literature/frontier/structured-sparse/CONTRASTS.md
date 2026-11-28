# Contrast-optimal categorical regression moments

2026-11-28, second research checkpoint. Fixed public n, record replacement, |y|<=1, public full Cartesian product of categories. Ideal Gaussian mechanisms only. See [GEOMETRY.md](GEOMETRY.md) for raw marginal geometry.

## Relation to literature

The count contrast quotient is closely related to the matrix mechanism and Fourier factorizations for marginal workloads. See [McKenna et al., HDMM](https://arxiv.org/abs/2106.12118) and especially [Lebeda, Nikolov, Tang, Weighted Fourier Factorizations (2026)](https://arxiv.org/abs/2512.21499), which establish Gaussian factorization optimality for weighted marginal/product workloads. Do not claim novelty for orthogonal count contrasts or symmetry reduction alone. The question here is joint response and Gram information under replacement and its usefulness for regression, rather than marginal counting MSE. A full comparison with those theorems remains open.

## Exact quotient sensitivity

Let Q_i have orthonormal columns spanning the zero-sum subspace of R^{d_i}. The feature z_i=Q_i^T e_{j_i} has squared norm h_i=1-1/d_i and inner product c_i=h_i-1_{i in S} between two rows, where S is the set of changed categories. The quotient of count tables consists of sums of tensors z_A= tensor_{i in A} z_i for nonempty A; the empty count is public. Response coordinates are sums of y z_B, including B=empty if desired. Main effects use count subsets of size one or two and response subsets empty or singleton. For each subset use scalar information weights u_A and v_B respectively. Set h_A=prod h_i, c_A=prod c_i (empty product 1).

The exact weighted squared replacement sensitivity is

    max_{S subset [k]} 2 sum_A u_A (h_A-c_A)
          + 2 [sum_B v_B h_B + |sum_B v_B c_B|].

Indeed the count differences give the first term. The response term is a convex quadratic in (y,y'), so its maximum on [-1,1]^2 occurs at vertices, with sign of yy' chosen to maximize the expression. Both response signs and all S are attainable. For add/remove instead the exact squared bound is sum_A u_A h_A + sum_B v_B h_B. Restricted feasible combinations can only decrease the bound. If they are private, cannot calibrate to observed combinations.

This is also an optimal-family reduction: for a quadratic workload loss invariant under independent permutations of each factor's levels and global response sign, the information design can be averaged over these symmetries. Feasibility is convex in H and tr(W H^{-1}) is convex for W PSD. Each tensor of zero-sum standard representations is irreducible for the product of symmetric groups (over the reals, with scalar commutant); different subsets are inequivalent. Count and response copies are separated by response-sign parity. Thus a symmetrized information matrix is scalar per subset and parity. If all k blocks have d levels and the objective is also invariant under block permutation, only four weights remain for main effects: singleton counts u, pair counts t, total response v0, singleton response v. This reduces the full Gaussian covariance optimization for invariant loss to a four-variable convex problem, not merely a heuristic diagonal restriction. This statement does not cover non-invariant predictive loss, non-Gaussian mechanisms, or privately learned weights.

## Balanced main effects

Let h=1-1/d, l=|S|, R=v0+k h v. The count half-squared change is

    l u + [l(k-l)h + l(l-1)/2*(1-2/d)] t.

The response squared change is 2(R+|R-l v|). Hence there are at most 2(k+1) linear constraints, obtained by replacing the absolute value with its two signs. Normalize to squared sensitivity 4k; then actual per-coordinate variance is 2k/(rho * weight).

The raw baseline from the previous checkpoint releases pair tables at weight 1/(k-1) and main response tables at weight 1, with no extra singleton table. Orthogonal contrast transform and precision fusion of duplicate marginals induce weights

    (u,t,v0,v) = (1/d, 1/(k-1), k/d, 1).

This is a strong baseline: fixed n is used, and all duplicate lower-order information is fused. It is PSD Pareto maximal. More generally the raw design with all singleton incidence constraints saturated has this property on its quotient (assuming positive weights for the coordinates considered). Opposite endpoint responses at S=empty saturate and span the response subspace; changing one factor level at a time with opposite responses also saturates by incidence equality. After subtracting response vectors, the resulting count differences span the count quotient because single-factor edges connect the full product graph. Thus no nonzero PSD information increment remains feasible. This is a statement about increasing information in PSD order, not about optimizing an arbitrary risk.

## Free Gram reallocation at fixed response precision

Keep v0=k/d, v=1. Then R=k and R-l>=0, so the exact constraints for preserving response sensitivity 4k reduce to

    u+(k-1)h t <= 1.

Necessity is l=1. Sufficiency follows because the bracketed coefficient of t is l(k-1)h - l(l-1)/2. This removes the need for a numerical sensitivity optimizer. For any positive public workload coefficients A,B, minimizing A/u+B/t under this constraint gives

    q=(k-1)h,
    u=sqrt(A)/(sqrt(A)+sqrt(B*q)),
    t=(1-u)/q.

The same response variance is retained; count and pair variances trade off. The l=0 and l=1 changes saturate and span, as above. Thus every interior point on this line is Pareto maximal. Unequal levels and block weights have the general subset constraints above; a closed-form heterogeneous reallocation is future work.

## Workload and experiment

Use regression design x=(1,z_1,...,z_k) with public orthonormal contrasts, not raw redundant dummy coefficients. Consider unweighted squared Frobenius error of the reconstructed Gram plus squared Euclidean error of its score. Per unit singleton contrast noise the Gram error multiplier is 3-2/d: two intercept-cross appearances plus a within-block map z -> Q^T diag(Qz) Q of squared Frobenius norm (1-2/d)||z||^2. For the latter, QQ^T=I-11^T/d, so the squared norm is (Qz)^T[(QQ^T) elementwise squared](Qz). Each pair coordinate appears twice. Thus the four aggregate cost coefficients are

    A=k(d-1)(3-2/d), B=k(k-1)(d-1)^2,
    C=1, D=k(d-1).

Compare raw baseline, fixed-response closed form, and numerical minimizer of A/u+B/t+C/v0+D/v subject to the linear constraints. The numerical minimizer uses SLSQP on four relative weights and explicit sensitivity rescaling; it is not a numerically certified optimizer or deployable mechanism. The symmetry argument establishes the form of the global optimum, not a certified numerical optimality gap for SLSQP.

Run from this directory:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python contrasts.py > contrast-results.json

The script checks exact sensitivity by exhaustive endpoint enumeration for (k,d)=(2,2),(2,3),(3,3) for each candidate (9 checks), then runs k=3,5, d=4,16,64, n=1024,8192, rho=.05,.5, correlated-level mixture probability 0,.5; 48 configurations x 12 replicates, five estimators each. All candidates use common random numbers and the same public spectral floor .25*n/d, clipped predictions, held-out noiseless means, no privately tuned parameters. The mixture has uniform marginal levels and correlated blocks; full product sensitivity remains valid. The synthetic effects are centered uniform +/- .6/k, intercept .15, response noise SD .2, and y clipped to [-1,1]. A nonprivate fit and public zero predictor are controls.

## Results (local executed study)

Ratios are medians across 16 configuration-level averages per d, relative to the raw baseline. Lower is better.

| Levels/block | Fixed-response moment MSE | Fixed-response prediction MSE | Fully optimized moment MSE | Fully optimized prediction MSE |
|---:|---:|---:|---:|---:|
| 4 | .974 | 1.003 | .380 | 1.430 |
| 16 | .887 | .928 | .292 | 1.454 |
| 64 | .806 | .716 | .236 | 1.192 |

Fixed-response prediction wins: 4/16, 16/16, 13/16. Fully optimized prediction wins: 1/16, 2/16, 2/16. Raw baseline beats zero in 15/16, 9/16, 1/16. Lower risk versus raw is not necessarily successful learning at high d. Results summarized in [contrast-summary.json](contrast-summary.json); regenerate full configuration output with the script. Python dependencies NumPy 2.3.5, SciPy 1.17.0. These are finite Monte Carlo results with no uniform guarantee or confidence intervals. No real data yet for this checkpoint.

Interpretation: the unrestricted moment objective spends too much privacy precision on the numerous pair coordinates and too little on response. In contrast, preserving score noise and reallocating only count precision substantially helps in some settings. This parallels the parent branch's workload-specific precision constraints. For d=64,k=3, singleton weight increases from .015625 to .09861, with pair weight only decreasing from .5 to .45785; the reason is that raw repeated singleton measurements are diluted by factor d. For d=4,k=5 the optimized fixed-response design actually reduces singleton precision; this is a workload tradeoff, not a monotone covariance improvement.

## Next

1. Derive a regression-local Jacobian loss around public reference designs; compare against score-preserving fixed-response weights and the stronger baseline of a public intercept-only fit. Protect intercept accuracy explicitly. Test unequal categories and sparse public interaction graphs.
2. Extend to spline product quotients and sharp replacement bounds; the count contrast result is a useful discrete reference but cannot be transferred to arbitrary simplex-valued features without a proof.
3. Compare true sparse optimization and adaptive residual screening once the signal regime is independently controlled. No public API or generic covariance optimizer proposed yet.

The main insight is not just compressing the Gram: exact sensitivity on the quotient can expose a small, analyzable family of precision tradeoffs. Prediction and moment losses can disagree dramatically.
