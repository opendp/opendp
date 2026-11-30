# Person-private hierarchical longitudinal likelihoods

2026-11-29. Follow-up to README.md and TRAJECTORY_LAGS.md. Common public observation schedule, stationary AR(1), individual and shared institution random intercepts. The privacy unit is a person/trajectory, not the institution. Arbitrary institution sizes, with a public upper bound N needed for the finite uniform interpolation below. Ideal Gaussian arithmetic, no production implementation or estimator-utility claim. Bounds use full Frobenius balls on trajectories or their compressed projections; the exact witnesses need not be attainable on more restricted designs (e.g. an appended fixed intercept). Read the earlier unequal-size mixed-effects work on wishart-literature-benchmarks; here interpolate the covariance parameter rather than moving large institutional matrices between private size classes.

## 1. Exact likelihood decomposition

Let Z_i be T-by-d trajectory data (design and response); residuals are Z_i beta for an appropriate common residual contrast. Individual temporal covariance A=R_phi+lambda_0 11^T is positive definite for |phi|<1 and lambda_0>=0. Within an institution of n individuals, covariance is I_n tensor A + lambda_g J_n tensor 11^T, J_n=11^T, lambda_g>=0 common across institutions. Put v=A^-1 1, a=1^T v>0, kappa=1/(lambda_g*a), with infinity for lambda_g=0. Woodbury and the determinant lemma give

    Z_g^T V_g^-1 Z_g
       = sum_i Z_i^T A^-1 Z_i
         - (1/a) (sum_i Z_i^T v)(sum_i Z_i^T v)^T/(n+kappa)
    log det V_g = n log det A + log(1+n/kappa).

Factor out the common residual variance separately. The individual inverse spans the six temporal kernels from README.md (AR(1) and individual intercept). Sherman-Morrison gives v=R_phi^-1 1/(1+lambda_0 * 1^T R_phi^-1 1), so v lies in the fixed two-dimensional span of endpoint and interior indicators. Let Q have public orthonormal columns spanning those directions, U_i=Q^T Z_i, u_i=vec(U_i). Then ||u_i||<=||Z_i||_F. For each group S_g=sum_i u_i, n_g=count. Define

    B_kappa = sum_(g:n_g>0) S_g S_g^T/(n_g+kappa).

The likelihood correction for all residual coefficients is a contraction of B_kappa with Q^T v on the two temporal indices. Only the two diagonal symmetric feature blocks and the symmetric part of the off-diagonal block are used. Orthogonal projection in isometric coordinates retains exactly these three symmetric matrices per anchor, without duplicating the off-diagonal block. The sensitivity bounds below on the full B_kappa continue to hold under this projection; the aligned scalar witnesses can be realized in the retained span when the full ball is allowed. For multiple response columns use the same selected residual contrasts. Public design constants and linear/count terms may permit more compression; do not add a dense intercept dimension unless needed.

The count histogram h_n over nonempty institutions (n=1..N) suffices exactly for the log determinant, total people, and number of observations. Under person addition/removal its squared L2 sensitivity is at most two (one size-bin decrement and one increment; only one at a new institution). No matrix is reassigned to size bins. If group sizes are public and fixed, the histogram is public; within-group person replacement has no size change. Unlike a size histogram of matrices, this scalar count representation is cheap and has bounded increments. Whether releasing all N scalar counts is worthwhile remains a workload question. When n is unbounded, a finite histogram is unavailable.

## 2. Exact addition and replacement sensitivity for one regularized group mean scatter

For x added to a group with n existing vectors, S their sum, ||x||<=R and ||S||<=nR. Scale to R=1. Define F_k(S,n)=SS^T/(n+k), zero at n=0 (also when k=0). For n>=1,

    Delta F_k = [xx^T+Sx^T+xS^T-SS^T/(n+k)]/(n+k+1).

The exact maximum Frobenius norm over full vector balls is

    D_add(n,k)=(2n+|1-n²/(n+k)|)/(n+k+1),

and D_add(0,k)=1/(1+k). To prove this, embed x,S in extra orthogonal coordinates to attain lengths 1,n without changing their original projection. Frobenius contraction by projection justifies this enlargement. At fixed lengths, write t=S^T x. The squared numerator is

    1+2n²+n^4/(n+k)^2 + 2(1-1/(n+k))*t²
      +4(1-n²/(n+k))*t.

It is convex on [-n,n], so maximum at one of the two collinear endpoints. The maximal norm there is 2n+|1-n²/(n+k)|; the original one-dimensional ball already attains these witnesses. In all cases D_add<=3 (e.g. numerator <=2n+1+n²/(n+k)<=3n+1). At k=0 and n>=1, D_add=(3n-1)/(n+1), approaching 3. Multiply by R² for physical units. This exact local-size envelope is a public global calibration only after taking its maximum over publicly allowed sizes, never using the private observed n. For n<=N-1 the formula itself can be evaluated offline; the bound 3 is independent of N.

For replacement in a fixed group of size n>=2 let S sum the n-1 unchanged vectors, x,y be the replaced pair. Write delta=x-y, m=(x+y)/2, z=S+m. The difference numerator is delta z^T+z delta^T. Pad S,x,y into extra coordinates to attain norms n-1,1,1 without changing the original projection. Now delta perpendicular to m, r=||m|| in [0,1], ||delta||²=4(1-r²). Put s=n-1. The squared symmetrized-product norm is 2||delta||²||z||²+2(delta^T z)². At fixed t=S^T m/r in [-s,s] (use a limiting argument at r=0), the upper bound is

    ||delta||² [4s²+2r²+4rt-2t²] <= ||delta||² * 4(s²+r²)
               =16(1-r²)(s²+r²) <=16s²,

since s>=1. Equality with S=s*x, y=-x. Thus exact radius D_rep(n,k)=4(n-1)/(n+k) times R². For n=1 it is sqrt(2)/(1+k) times R² when dimension>=2, and 1/(1+k) times R² in dimension one. Replacement that changes institution membership is two additions/removals, not this fixed-occupancy bound.

These formulas apply to one protected trajectory. For a person contributing multiple trajectories in multiple institutions, first bound per-person records stably, then telescope additions. In pooled output, triangle bounds on the per-anchor norm apply; in distinct orthogonal output partitions, sum squared per-partition bounds after packing the public L0/L1/Linf caps. Reuse TRAJECTORY_LAGS.md's sharp packing where statistics remain additive within protected units. The exact new bounds are for one trajectory; they do not establish a sharp combined lag-plus-shared-scatter sensitivity under general multi-contribution packing. Do not silently assume disjoint institutions or use observed group size in calibration.

## 3. Uniform approximation of variable-size likelihood without size-bin matrix releases

Even with variable n, the individual likelihood has the same six temporal kernels. To reconstruct the shared-institution correction at arbitrary kappa, a finite collection of public anchors B_k can approximate the entire quadratic likelihood, with an error guarantee on the residual quadratic rather than merely the correction term (which can nearly cancel the individual term).

For a fixed covariance parameter, put w_i=Z_i^T v/sqrt(a). Decompose A^-1 into the PSD matrix A^-1-vv^T/a and vv^T/a (Cauchy-Schwarz in the A^-1 inner product). For each group, its contribution from the latter equals

    sum_i w_i w_i^T - (sum_i w_i)(sum_i w_i)^T/(n+kappa)
      = W + r_n(kappa)*B,
    W=sum_i (w_i-mean_w)(w_i-mean_w)^T,
    B=(sum_i w_i)(sum_i w_i)^T/n,
    r_n(k)=k/(n+k).

Both W and B are PSD. Thus a uniform relative approximation to r_n gives a relative PSD approximation to the entire quadratic likelihood, even near complete removal of the group-mean direction. It is not a guarantee on likelihood minimizers, especially under weak identification.

Choose desired epsilon in (0,1) and public n<=N. Keep B_0 and positive public anchors from a=kmin to b=kmax, with consecutive ratios <=q. For k between adjacent positive anchors l,h, linearly interpolate B_k in k; this is equivalent to interpolating r_n. Exact relative secant deficit is

    (r_n(k)-I r_n(k))/r_n(k)
      = n*(k-l)*(h-k)/(k*(n+l)*(n+h))
      <= ((sqrt(h)-sqrt(l))/(sqrt(h)+sqrt(l)))².

Proof: maximize n/((n+l)(n+h)) over n>=0 at sqrt(l*h), and maximize (k-l)(h-k)/k over k at sqrt(l*h). Thus geometric ratios 2 yield <=.0294373, ratio 1.5 <=.0102051. Set q accordingly. For 0<=k<=kmin interpolate linearly between B_0 and B_kmin; the relative deficit for k>0 is (kmin-k)/(n+kmin) <= kmin/(1+kmin). Choose kmin<=epsilon/(1-epsilon). At k=0 the residual mean weight is exactly zero. For k>=kmax, interpolate in h=1/k between B_kmax and B_infinity=0. For r_n=1/(1+n*h), the relative secant excess is n² h*(1/kmax-h)/(1+n/kmax)<=N²/(4*kmax²). Choose kmax>=N/(2 sqrt(epsilon)) and >=kmin. At infinity the coefficient is exactly one.

All interpolation weights are nonnegative and public functions of the candidate parameter. The resulting quadratic matrix Q_approx satisfies (1-epsilon) Q_exact <= Q_approx <= (1+epsilon) Q_exact in PSD order, on the noiseless dataset, uniformly in the covariance parameters. Determinants are reconstructed exactly from the scalar size histogram (for finite k>0); do not evaluate the infinite shared-variance limit as a finite likelihood. The bound also applies to the profiled residual quadratic at fixed covariance parameters, by taking minima over the same regression coefficient space. It does not control the relative error of log likelihood or the variance parameter fit.

Example: epsilon=.03, N=1000, kmin=epsilon/(1-epsilon), kmax=N/(2 sqrt(epsilon)), ratio<=2, need 18 positive anchors and B_0, hence 19 shared-scatter copies (three symmetric feature matrices per copy). This grows logarithmically with N at fixed accuracy, not linearly in the number of private size classes. The six individual kernel moments and count histogram are separate. Exact size-class release may be preferable when N is tiny and occupancies public. The compressed approximate representation is useful because it avoids sensitivity proportional to n, not because 19 copies are automatically cheap.

## 4. Joint calibration and practical decision

For the full collection of positive weights w_j on anchor blocks, squared person-addition sensitivity <= R^4 sum_j w_j D_add(n,k_j)^2, further bounded by 9 R^4 sum_j w_j. This sum is conservative for simultaneous changes (different anchors can prefer different signs). Add the squared sensitivity of the six orthonormal individual kernel moments (<=R^4 for a combined Frobenius ball) and any scalar histogram with its chosen weights; the total is valid without composition across every candidate covariance parameter. The statistic is accumulated once; any candidate k is reconstruction. The anchor representation can use the existing small copy factor but no claim of a free extra release: more anchors can increase noise for each linear combination. A public diagonal allocation or jointly derived covariance may significantly improve this, and must be compared to exact-size public baselines and specialized DP mixed-effects estimators. A generic optimizer is not warranted. The common compressed lag representation remains preferable for ordinary VAR/AR(p), and must not be replaced by dense temporal Gram matrices. Extending the shared hierarchy construction beyond one institutional level with unequal occupancy, crossed effects, missing schedules, or random slopes remains open.

## 5. Executed diagnostics

Executed check_hierarchy.py locally with NumPy: 3000 randomized addition comparisons, 2500 randomized fixed-occupancy replacement comparisons, explicit attained collinear contacts at each tested size/anchor, and 10000 random interpolation comparisons over n<=1000 and k=10^U for U uniform in [-8,8]. Seed 2911. Largest ratio to addition radius 1.0000000000000004 (roundoff), replacement .9999999245867137; maximum relative interpolation error .02999999020292332. All assertions passed with numerical tolerance. This checks the new formulas, not prior checkpoint diagnostics, certified arithmetic, native DP, likelihood fit quality, or statistical utility. Code follows. No private data used.

Next: quantify utility of the anchor approximation and covariance choice before expanding abstraction. Analyze joint exact sensitivity with compressed individual moments, and boundary-corrected lag kernels for higher-order AR/VAR; evaluate fixed known covariance, simpler robust regression, specialized private estimators and the proposed mixed model on the same privacy unit and statistical target. No production changes.
