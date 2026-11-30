# Private longitudinal likelihood compression

2026-11-29. Initial independent checkpoint, branched from structured-longitudinal-moments. One person/trajectory addition or removal, one institution per person, public integer cap N on occupancy unless explicitly relaxed. Common public schedule for the parent's quadratic construction. Ideal Gaussian arithmetic; no production measurement, numerical privacy certification, or new estimator utility claim.

Read parent README, PERSON_HIERARCHY, ANCHOR_DIFFERENCES and FIT_STUDY; wishart-literature-benchmarks: python/benchmarks/wishart-literature/frontier/gaussian-mixed-effects/UNEQUAL.md. The latter interpolates group sizes under **group** adjacency, whereas the following encoding has **person** adjacency. The parent already demonstrates strong benefits of difference anchors, but its small-sample simulation favors simpler covariance moments over full ML. We therefore first target the scalar determinant bottleneck rather than adding more matrix copies.

## 1. Encode size increments, not size classes

Let h_n count institutions of positive size n. Write D(k)=sum_g log(1+n_g/k), k>0. Choose public integer knots 0=a_0<a_1=1<...<a_m=N, with adjacent positive knot ratios at most q (dyadic knots plus N work for q=2). Define

    C_j = sum_g clamp(n_g-a_(j-1), 0, a_j-a_(j-1)), j=1,...,m.

This is the integral of the institution survival count over a size interval. It is not a histogram of institutions assigned to intervals. A person added to a group of size n increments exactly one C_j by one, namely a_(j-1)<=n<a_j; removals reverse this. Include empty groups as zero contributions; group creation/destruction changes C_1 only. The complete change set is the signed coordinate vectors (all attainable with admissible groups). Exact L2 and L1 sensitivity both one. A transfer between institutions changes e_j-e_l (possibly zero); sensitivity sqrt(2), attained for distinct intervals, assuming such transfers are allowed. Within-institution replacement changes nothing. If a person can contribute to multiple institutions, this calibration does not apply without contribution caps. The encoding assumes stable group identifiers, not a regrouping learned from private data.

Group count G=C_1 and person count P=sum_j C_j are exactly recovered before noise. There is no need to append independent noisy copies for algebraic sufficiency. If separately accurate P is a statistical priority, use the precision refinement below. For N=1 the construction is simply a count.

For f_k(s)=log(1+s/k), define slopes

    d_j(k) = [f_k(a_j)-f_k(a_(j-1))]/[a_j-a_(j-1)].
    D_hat(k)=d(k)^T C.

This equals sum_g I f_k(n_g), where I is linear interpolation in size. Integer knots at every size give an exact workload in N coordinates; geometric knots give O(log N) coordinates. No private knot selection or per-candidate release.

### Relative determinant and first derivative guarantee

For positive interval endpoints a,b, let lambda=1/k and g_lambda(s)=s/(1+lambda*s). Direct subtraction gives

    (g_lambda(s)-I g_lambda(s))/g_lambda(s)
      = lambda*(s-a)*(b-s)/[s*(1+lambda*a)*(1+lambda*b)]
      <= ((sqrt(b)-sqrt(a))/(sqrt(b)+sqrt(a)))^2 = eps_ab.

Maximize the two independent factors over lambda>=0 and s in [a,b] at 1/sqrt(ab) and sqrt(ab), respectively. This is the same algebra as UNEQUAL.md, but no group-norm sensitivity argument is needed. Since f_k(s)=integral_0^lambda g_t(s) dt and interpolation commutes with integration,

    (1-eps) D(k) <= D_hat(k) <= D(k),

uniformly over k>0, where eps=max eps_ab; the interval [0,1] has no interior integer sizes and is exact. Likewise the magnitude of the derivative in log k is sum_g n_g/(n_g+k)=lambda sum_g g_lambda(n_g), and its reconstructed value satisfies the identical relative inequality. Thus this is not just entrywise fit, nor just a pointwise logdet approximation. Ratio 2 gives eps=(sqrt(2)-1)^2/(sqrt(2)+1)^2=0.0294373. At k=infinity D=0 exactly. The bound is relative to the **nonnegative random-intercept determinant correction**, not the full log determinant after adding a possibly negative residual-scale contribution.

The second log-k derivative has kernel n*k/(n+k)^2, which is not everywhere concave in n; the same one-sided argument does not apply. A separate absolute error bound follows from standard interpolation remainder using the second size derivative of this kernel. More importantly, absolute likelihood contrast error can accumulate with G even if relative determinant error is small. Do not infer accurate estimates from this bound alone.

### No finite size cap: bounded parameter range

For public k<=K, choose a last integer knot L>=K/eps, and append T=sum_(n_g>L) log(n_g/L)/log(1+1/L). For n<L a person addition changes exactly one ramp by one; for n>=L only T changes, by at most one. The same sensitivity one holds. Approximate each tail f_k(n) by f_k(L)+log(n/L). Its excess is log(1+k/L)-log(1+k/n), in [0,log(1+K/L)]. Relative error is at most log(1+K/L)/log(1+L/K); first log-k derivative magnitude is g(L)=L/(L+k), whose relative deficit is at most K/(L+K). Group count remains exact. Total person count is no longer recovered from these coordinates and must be released separately if needed (joint squared sensitivity <=2 for unit weights). For unbounded k and n the tail argument is invalid. The finite-cap parent matrix-anchor construction still needs its own approximation analysis before claiming unbounded occupancy for the whole likelihood.

## 2. Gaussian information design and exact joint calibration

For a Gaussian ramp release at rho-zCDP, isotropic noise variance is 1/(2 rho) per coordinate. At candidate k, determinant noise variance in units of 1/(2 rho) is ||d(k)||². For positive k the slopes are positive decreasing. Exact-size raw histogram at the same rho has squared sensitivity 2 for N>=2 and determinant variance 2 sum_n f_k(n)^2. This is a deliberately weak but existing baseline; compare also the exact ramp (integer knots), which preserves the complete exact determinant workload and already eliminates the large variance due to size-class moves.

A useful no-optimizer allocation includes a redundant total count observation. Let H=(1-alpha)I+alpha 11^T with 0<=alpha<1. Encode sqrt(1-alpha) C and sqrt(alpha) P, add independent unit-calibrated Gaussian noise and use linear least squares. Since e_j^T H e_j=1 for every attainable change, the precision is exact at the same rho. Its inverse is

    H^-1 = [I - alpha 11^T/(1-alpha+alpha*m)]/(1-alpha).

For alpha=1/2, person-count variance is 2m/(m+1) instead of m, and any linear workload variance is at most twice isotropic. This is an explicit tradeoff, not free information: small-k determinant and group-count noise may increase. The normalized exact lower bound for person count alone is 1 (its sensitivity is 1). More generally for a scalar workload d, any unbiased full-rank Gaussian strategy with e_j^T H e_j<=1 satisfies d^T H^-1 d >= max_j d_j² by Cauchy-Schwarz. A single direct release attains that bound if the candidate is public. For the determinant, max d_j=f_k(1); thus the simple ramp design has a computable per-candidate gap to even the best direct query, and not just to the naive histogram. A positive definite simultaneous family cannot generally attain all such single-query bounds. Weighted sums of these lower bounds also certify gaps for any fixed weighted collection of determinant/derivative/count workloads. These are XREV-001-style certificates, not a nonlinear fit-risk bound.

For joint release with the parent's anchor factor F and individual Gram precision w, let eta be the ramp precision weight (H as above or identity). The exact squared person-addition radius under the parent's unrestricted rank-one witness assumptions is

    R²_joint = w + eta + max(||F [1/(1+k_j)]_j||²,
                             max_(1<=n<N, -n<=t<=n) Q_n(t)).

Here normalized trajectory Frobenius radius is one and Q_n is exactly ANCHOR_DIFFERENCES.md's scalar quadratic. For each size the ramp change is a fixed e_j, norm² one independent of the data direction; the same witnesses saturate the Gram and anchor terms. This replaces the parent's size-dependent histogram radius eta or 2 eta by eta always. For physical bounds scale the matrix precision contributions consistently; count precision is unchanged. This applies to block-diagonal precision across Gram, anchor and ramp blocks, not arbitrary cross-block correlations. It also applies to the equicorrelation precision on the ramp block. For fixed occupancy replacement the determinant block vanishes. Transfers are two changes for quadratic blocks and need joint analysis before sharper claims. No claim that count observations are free: their accuracy is explicitly traded against other components.

## 3. Executed deterministic diagnostics

Computed the following by enumerating all integer sizes n<=N for each k using dyadic knots, and summing squared decoding coefficients (double precision, no simulated DP fits). Variance units 1/(2 rho); relative errors are max over sizes, so also valid for sums at these k. Full reproducible script in check_ramps.py. Compare with exact ramp, not only raw histogram.

| N | k | m | raw histogram variance | dyadic ramp variance | max relative det error | max relative score error |
|--:|--:|--:|--:|--:|--:|--:|
| 32 | 1 | 6 | 485.596 | .739723 | .0232774 | .0222222 |
| 1000 | .01 | 11 | 223169.79 | 21.93210 | .0102464 | .00041356 |
| 1000 | 1 | 11 | 71942.31 | .740324 | .0232774 | .0222222 |
| 1000 | 10 | 11 | 28400.88 | .0299974 | .0239528 | .0291375 |
| 1000 | 100 | 11 | 6104.80 | .000614925 | .0237224 | .0293593 |
| 10000 | 1000 | 15 | 60996.20 | .00000946001 | .0240086 | .0287049 |

At N=1000 and k=1, the direct scalar lower bound is log(2)^2=.480453; the dyadic ramp is within 1.55x of it, for the determinant alone. The enormous raw histogram ratios reflect a poor coordinate system under person adjacency, not evidence of an enormous gain over the best mechanism or estimator. Exact ramps can be used where approximation bias matters. Need matched ML/REML comparison against the exact ramp, compact moments and pilot GLS; profile-count noise must be included. No inference, empirical utility, or production sampler claims.

## 4. General quadratic approximation: public spectral patches

A separate candidate for large inverse spans is local polynomial approximation in whitened covariance rather than entrywise interpolation. For covariance family V(theta) SPD and reference A=V(theta0), write E=A^-1/2 (V(theta)-A) A^-1/2. On a public patch with ||E||op<=r<1 uniformly over admissible schedules and hierarchy sizes,

    K_p=A^-1/2 sum_(j=0)^p (-E)^j A^-1/2.

In whitened coordinates the residual of the inverse approximation is I-(I+E)sum_j(-E)^j=(-E)^(p+1). Diagonalizing E proves

    (1-r^(p+1)) V^-1 <= K_p <= (1+r^(p+1)) V^-1.

This relative PSD bound is also valid for residual Grams and their profiled minima. If V is affine in s parameters on the patch, E is a linear combination of s matrices, and K_p can be expanded in at most binomial(s+p,p) coefficient kernels by grouping noncommuting words with the same monomial. The coefficients are symmetrized sums of all words, not products of separately averaged kernels. This avoids a tensor grid but can still be expensive in s and p. Exact spans or low-rank structure may be much smaller.

More generally if B=A^-1/2 V A^-1/2 has public spectrum in [a,b], 0<a<b, a Chebyshev residual polynomial R_l(x)=T_l((a+b-2x)/(b-a))/T_l((a+b)/(b-a)) has R_l(0)=1. Then p_(l-1)(x)=(1-R_l(x))/x is polynomial and |1-x p_(l-1)(x)|<=1/T_l((a+b)/(b-a)) on [a,b]. Congruence gives the same relative PSD guarantee with this smaller residual bound. Compare degree and actual release noise to rational anchors, not just approximation accuracy. Rational anchor mixtures have the advantage of local, nonnegative reconstruction in the parent's one-parameter model. Multivariate interpolation can grow exponentially; polynomial patch coefficients can instead grow combinatorially. Neither is universally best.

The log determinant on the same patch is log det A + tr log(I+E), with truncated Taylor sum sum_(j=1)^p (-1)^(j+1) tr(E^j)/j. Absolute remainder <= rank(E)*r^(p+1)/((p+1)(1-r)); replace rank with observation dimension if needed. For affine V the trace coefficients use the same monomial indexing, but distinct scalar moments. If changes have low rank, exploit the determinant lemma and Woodbury in the random-effect space rather than constructing dense observation kernels. When A is fixed and E has a fixed public range, project to that range before evaluating powers. For private designs and variable hierarchy membership the reference itself can depend on private data: this argument proves approximation only, not privacy or bounded sensitivity. In particular, releasing per-institution kernels whose dimension varies is not a valid shared fixed output contract. Need to define pooled coefficient moments, derive person-level change bounds and examine whether patch radii remain uniform near zero variance or unbounded group sizes. Do not reuse the whole-cluster Bessel bound for those nonadditive changes.

A useful public-design sufficient condition for patch coverage: if V=V0+sum_j theta_j V_j with V_j PSD, nonnegative theta_j, then multiplicative bounds (1-r)theta0_j<=theta_j<=(1+r)theta0_j imply (1-r)A<=V<= (1+r)A, independent of the norm or rank of V_j. Coordinates with theta0_j=0 are not covered except at zero. Matrix-valued random-effect covariance can use relative Loewner bounds on its parameter matrix if the design map is fixed at each dataset. This provides a statistical-complexity-based patch condition but not a size-independent global covering number near singular components. Irregular OU residual parameters are not affine PSD components in general. For random slopes/irregular schedules, investigate each reference and local change bound independently.

Classical context: Han, Malioutov & Shin (ICML 2015), https://proceedings.mlr.press/v37/hana15.html, Chebyshev expansions with stochastic trace estimates for computational log determinants (not a DP sensitivity theorem); Li et al. (VLDB Journal 2015), https://doi.org/10.1007/s00778-015-0398-x, linear strategy/matrix mechanism. The ramp change geometry and joint person-level calibration here are derived directly, not attributed as novel without a literature review.

## 5. Reconstruction and identification

For fixed covariance parameters and full-rank design X, the PSD inverse guarantee implies the same relative bound for the design Gram X^T V^-1 X. Its log determinant differs by at most p_beta max(-log(1-eps),log(1+eps)), where p_beta is the design rank. Profiled residual sum of squares is similarly relatively accurate. For REML use the correct design rank and total observation count; if scale is profiled, a positive residual quadratic and positive residual degrees of freedom are necessary. Rank changes or noisy PSD repairs are not covered by this deterministic bound.

For a negative twice log likelihood at fixed scale, the absolute approximation gap is bounded by eps_q Q/sigma² plus the absolute determinant errors (and REML design log determinant error). For uniform bound delta on a compact parameter set, any exact minimizer of the approximate objective lies in the true objective's 2 delta sublevel set above its minimum. If a genuine global quadratic growth condition F(theta)-min F >= (mu/2) dist(theta,argmin F)^2 holds on the set, distance <=2 sqrt(delta/mu). If a score approximation is uniformly bounded by e and the true gradient is strongly monotone with constant mu, interior stationary solutions have distance <=e/mu (boundary constrained minimizers require variational inequalities). Weak identification, boundary variance components and near-rank deficiency can make these bounds vacuous. Uniform objective accuracy alone cannot control derivatives; the ramp theorem separately controls a scalar determinant score, not the entire likelihood score or Hessian.

For an affine decoding workload w(theta), actual noise variance is w^T Sigma w including all correlations and counts; derivative noise uses differentiated decoding weights where differentiable. Uniform finite-grid bounds may use Gaussian tails and a union bound; continuous parameters require a covering/Lipschitz argument or the norm of encoded Gaussian noise. Do not apply these linear noise formulas after nonlinear PSD repair as though it were affine. For weak identification use likelihood contrasts and observed noisy-statistic experiment comparisons, not just a large objective-to-parameter bound. Need compare exact noiseless and approximate noiseless fits separately from their private counterparts to isolate bias. Consider exact ramp determinant vs compact ramp and current histogram under equal budget, including exact direct public-covariance GLS, private pilot + direct GLS under composition, and iterative private likelihood with matched person adjacency. No superiority claim yet.

## 6. Review dispositions and sibling handoffs

Read statistical-mechanism-review SUGGESTIONS.md (blob 9c86b72125785d9025ab141234179d42e5df9b77) and REVIEW_FRONTIER.md (4f34e3df49bf10bb902d6069d970e7c0518d2d18).
- XREV-001 accepted: scalar workload lower bound above is an exact change-witness certificate. More elaborate workload gap lower bounds can be useful if this simple strategy is not competitive.
- XREV-004/006 accepted as diagnostic direction, not used to claim utility: raw Gaussian variance can differ from repaired likelihood risk; compare Euclidean and structured repair at low/high signal.
- XREV-007/010 relevant: weak identification and actual noisy-statistic experiments matter; use affine noise algebra before repairs, not latent Gaussian-corrected likelihood ratios as observed likelihood.
- XREV-003/009 deferred: no free extra precision established, and ramp equicorrelation explicitly trades precision. Cross-block near-contact proof required for any fixed-marginal extension.
- XREV-008/011 relevant only as representation exchange. Ramps have one-coordinate changes under person adjacency; parent matrix scatter is not additive in persons. Do not propose a universal moment compiler or force common proofs. Other review topics not needed for this initial scalar workload.

Share pointers (no edits to sibling branches): random slopes can use local relative PSD patches and low-rank trace expansions, but private slope covariates change the sensitivity problem; irregular schedules can use the spectral patch test with schedule-uniform bounds, not assume affine covariance; model validation should test exact vs approximate ramp with parent anchor differences, profile counts, and weakly identified variance components. The new determinant ramp is reusable in other grouped likelihoods whenever the size-dependent scalar correction can be interpolated, and the exact coordinate-change geometry holds. For crossed or multilevel group sizes, a person can change multiple counts and we must account for this, not reuse sensitivity one. No direct communication or changes to sibling branches performed.

Next priority: evaluate exact ramp versus dyadic ramp and parent histogram in the same fitted-model experiment (including count covariance), then characterize a useful matrix-valued random-effect patch with a provable person-addition sensitivity. Keep compact model-specific covariance moments as a strong comparator and do not introduce production abstractions, PRs or issues.
