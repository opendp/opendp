# Second-order gap interpolation and positive parameter increments

2026-11-29. Follow-up to README.md. Independent research, ideal arithmetic, no production changes. Executed synthetic algebra checks in check_interpolation.py. Review frontier and suggestions reread: blobs 4f34e3df49bf10bb902d6069d970e7c0518d2d18 and 9c86b72125785d9025ab141234179d42e5df9b77, unchanged. This is a concrete workload comparison before more elaborate precision tuning (XREV-021). No claim of empirical estimator utility or literature novelty.

## 1. Uniform second-order interpolation in log gap

Use the endpoint E and PSD pair blocks P,M from README. Let u=log g, x=lambda exp(u), a=tanh(x/2), b=coth(x/2), and d=log(1-exp(-2x)). Primes below are derivatives in u. Set p=x/sinh x. Then 0<p<=1, p'=p(1-x coth x)<=0, a'/a=p, b'/b=-p. In particular

    b''/b = p^2 - p' = x^2/(cosh x-1)-x/sinh x,
    a''/a = p^2 + p' = 2p^2-b''/b.

The first expression lies in [0,1]. Nonnegativity follows from p'<=0. For the upper bound, multiply by (cosh x-1)*sinh x, obtaining the equivalent inequality
    (cosh x-1)*(sinh x+x)-x^2*sinh x >= 0.
Expand using sinh(2x)/2. The linear coefficient is zero; the coefficient of x^(2k+1)/(2k+1)! for k>=1 is 4^k-4k^2, nonnegative (4^k >= 4k^2 by induction for k>=1). Therefore |b''|<=b. Also a''/a<=p^2<=1 and a''/a>=-1. Both coefficients have relative curvature <=1 globally, with no restriction on lambda>0.

For d, put y=2x. Then d'=q=y/expm1(y) in (0,1], d''=q*(1-y/(1-exp(-y))) in [-1,0]. Indeed y/(1-exp(-y))-1<=y follows from exp(y)>=1+y; q*y<=1 follows from exp(y)-1>=y^2 (Taylor lower bound y+y^2/2+y^3/6 >= y^2). Thus |d''|<=1.

Use public knots u_0<...<u_(m-1), with maximum spacing h. Each private edge apportions P,M and its count to the two bracketing knots using ordinary nonnegative linear hat weights. Their weights sum to one, preserving the PSD energy partition, observation count, and entire sensitivity proof of README section 3 (including replacement). Weighted counts need not be integers. The actual design and timestamps are unchanged. All output dimensions and calibration are public. Decoder evaluates a,b,d at knots and sums.

For a positive scalar f=a or b, |log f|'<=1 and |f''|<=f imply sup_interval |f''|<=exp(h)*f(u). The linear interpolation remainder has magnitude <=(h^2/8)*sup_interval |f''|. Consequently

    epsilon(h)=h^2*exp(h)/8
    (1-epsilon(h))*Q_lambda <= Qhat_lambda <= (1+epsilon(h))*Q_lambda
    |logdet_hat - logdet| <= (#edges)*h^2/8.

Both hold for all lambda>0, and the PSD bound applies in observation space and to arbitrary design/residual contrasts. Since d is concave in log gap its interpolation error is nonpositive. b is convex so its secant error is nonnegative; a is not assumed convex. For h small the tolerance is O(h^2), compared to O(h) nearest-knot error. The same proofs apply to log lambda interpolation instead of log gap. For log gap range log(1000) and 16 equally spaced knots, h=.460517, epsilon=.0420147; nearest-knot with log tolerance log(1.05) requires 72 knots for the earlier bound. A 16-knot hat release keeps only 33 feature Grams (including E), rather than 145. This is a certificate, not a lower bound or optimal dictionary size.

## 2. A positive parameter-anchor increment encoding

Comparison for independent people and a bounded public lambda interval with K>=2 increasing anchors lambda_j. For one person, abbreviate a_j(g), b_j(g) at these anchors. Write a base Gram
    B = E + sum_edges [a_0 P + b_(K-1) M]
and 2(K-1) PSD increments
    A_j = sum_edges (a_(j+1)-a_j) P,
    D_j = sum_edges (b_j-b_(j+1)) M.
At anchor k, Q_k=B+sum_(j<k) A_j+sum_(j>=k) D_j. Decode exactly at the anchors, linearly in log lambda between them (same second-order certificate). This avoids signed differences of full inverse Grams and uses PSD increments even though Q_lambda is not monotone. The number of matrices 2K-1 depends on parameter range, not schedule range.

For any individual PSD edge block X of trace t and scalar coefficient vector c in the output stack, the stack Frobenius norm is ||c||_2 ||X||_F<=||c||_2*t. Triangle inequality plus the energy partition gives radius C_inc*U, where
    C_inc=max(1, ||(b_(K-1)(gmin), b_0(gmin)-b_1(gmin), ..., b_(K-2)(gmin)-b_(K-1)(gmin))||_2).
Proof: the a vector consists of nonnegative entries summing to a_(K-1)<=1. b_(K-1) decreases in g; each b_j-b_(j+1) also decreases in g. For the latter, b'_g=-lambda/(2*sinh^2(lambda*g/2)); x/sinh^2(x/2) decreases in x>0 because x coth(x/2)>1. So the b vector's norm is maximized at gmin. E has unit coefficient. The radius is certified but not necessarily sharp on feasible trajectories. At an anchor the decoder uses exactly K raw blocks, so scalar contrast noise variance is K*C_inc^2*U^2*||v||^4/(2rho). Between anchors it is no larger (convex decoder norm). Do not extrapolate outside the public anchor range.

The comparison direct-anchor baseline releases Q_j/b_j(gmin) jointly: each scaled Gram has trace <=U, stacked sensitivity sqrt(K)*U, and decoded variance at anchor k is K*b_k(gmin)^2*U^2*||v||^4/(2rho). A public workload weighting can improve this baseline: for scaled direct anchor Grams w_j Q_j, the same edge argument bounds sensitivity by U sqrt(sum_j w_j^2 b_j(gmin)^2). For probabilities pi_j>0 over target anchors, optimal positive w_j^2 proportional to sqrt(pi_j)/b_j(gmin), by Cauchy-Schwarz, yields an upper bound (sum_j sqrt(pi_j)*b_j(gmin))^2 on normalized expected contrast variance. This optimizes the certified bound for this diagonal family, not actual trajectory sensitivity or all encodings. Avoid a data-dependent selection of weights.

The hat gap encoding has normalized contrast variance 1+sum_g(a_g^2+b_g^2). All three normalized variances here divide by U^2*||v||^4/(2rho); only the quadratic workload is compared. At lambda=.1,1,10, for gmin=.01, gmax=10, 16 log gap knots vs 11 log parameter anchors, the normalized values are:

| lambda | gap hat | direct normalized anchors | positive increments |
|---:|---:|---:|---:|
| .1 | 6.646e6 | 4.400e7 | 9.959e6 |
| 1 | 6.647e4 | 4.400e5 | 9.959e6 |
| 10 | 688.2 | 4407 | 9.959e6 |

This is a negative result for unweighted positive parameter increments: the smallest lambda's difficult small-gap contrast contaminates the whole anchor path even where it is not used. Gap hats are much better in this example, and use only 33 versus 21 Grams. Both grids have the same maximum log spacing .460517 and second-order approximation certificate on their respective axes. For gap range 1..10 the direct normalized anchors instead beat gap hats at lambda=10 (11.002 vs 13); no universal winner. Workload weighting or separate releases for parameter subranges are possible follow-ups. Parameter anchors can also be necessary for nonlinear random effects; do not dismiss them for those models on an OU-only result.

Determinants and private observation count must also be protected for full likelihood. A direct anchor log determinant (negative) can be released jointly as a bounded scalar family, or expressed using nonnegative increments of d_j with one negative baseline. The gap hat count release in README is already sufficient. No equal-budget full-likelihood utility comparison here; the table holds fixed the budget assigned to quadratic moments and ignores scalar counts. Also not a claim of estimator-risk dominance or optimality.

## 3. Executed checks

Run OPENBLAS_NUM_THREADS=1 python check_interpolation.py. NumPy synthetic data, seed 73241, 300 configurations of 1..25 observations, 1..6 columns, log-uniform gaps .01..10, unit Frobenius trajectory energy, 11 lambda anchors .1..10. 3300 covariance evaluations. Direct dense inverse and determinant vs exact edge and positive increments. Full PSD relative error via Cholesky whitening of the observation-space matrix, including rank-deficient designs; interpolation, energy, sensitivity and determinant checks.

Observed: exact edge relative error 1.72e-13, absolute determinant error 5.12e-13, anchor exact relative error 1.72e-13; maximum PSD relative interpolation error .0267823 vs .0420147 bound, logdet error per edge .0104312 vs h^2/8=.0265095. Maximum normalized gap radius 1 (singleton witness), anchor radius ratio .382073 in these draws (not a sharper certificate). No violations. Numerical checks do not prove privacy, certified rounding, inferential coverage, or utility.

## 4. Coordination and next steps

Generalizable to likelihood-compression agent: relative coefficient curvature plus a PSD partition gives second-order interpolation without sensitivity growth. Positive increments offer an alternative to differences of nonmonotone inverse operators, but shared calibration can be very pessimistic. For the time-series agent: actual adjacent observed visits rather than all lag pairs; preserve compressed regular grid. No modification to either sibling. Read the reviewer frontier again this pass; no new suggestions. Next: compare full noisy profiled OU likelihood to pooled OLS, known covariance GLS and covariance moments on synthetic exogenous missing/irregular schedules, including noise in counts, clipping and a common reconstruction. Then random-intercept anchor utility and sharper sensitivity for institutional effects. Need literature review and numerical safety before production.
