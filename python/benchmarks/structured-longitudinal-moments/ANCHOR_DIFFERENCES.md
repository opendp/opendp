# Difference encoding for person-private hierarchical likelihoods

2026-11-29. Follow-up to PERSON_HIERARCHY.md. One trajectory is the privacy unit, common public observation schedule, at most N people per institution, person addition/removal. Full normalized trajectory Frobenius ball, shared regularized scatter of the two-dimensional temporal projection. Ideal arithmetic. No model-fitting utility or finite-precision guarantee. This is a concrete use of copy-axis correlation with no generic covariance optimizer.

## 1. Exact joint anchor sensitivity for an arbitrary public linear factor

Let B_k=sum_g S_g S_g^T/(n_g+k), with zero empty group contribution, S_g=sum_i u_i, ||u_i||<=1. Choose public finite anchors k_j>=0 and a factor F on their copy axis (not necessarily square for the sensitivity theorem). Adding x to a group of n>=1 people changes the transformed matrix blocks by

    Delta_j = a_j (xx^T + Sx^T + xS^T) - b_j SS^T,
    a=F [1/(n+k_j+1)]_j,
    b=F [1/((n+k_j)(n+k_j+1))]_j.

The squared isometric Frobenius norm summed across blocks is maximized over ||x||<=1, ||S||<=n. Pad x and S into independent extra coordinates to attain lengths 1,n; the original changes are orthogonal projections of the padded changes, so this upper bounds all shorter vectors. At full lengths, put t=S^T x and A=a^Ta, B=b^Tb, C=a^Tb. Expanding gives

    Q_n(t) = A(1+2n²)+Bn^4 + 4(A-n²C)t + 2(A-C)t².

All t in [-n,n] are attainable if the feature space has dimension at least two, by taking n identical old vectors and one new vector. Hence the exact squared radius is the maximum of Q_n at the two endpoints and its stationary point if concave and in the interval. This is a scalar quadratic calculation, not numerical maximization over data. For n=0 the squared radius is ||F [1/(1+k_j)]_j||². Take the maximum over n=0,...,N-1 (public cap, never observed occupancy). Rescale by R^4 for general trajectory norm R. For scalar vectors the endpoints are attainable, but the padded interior maximum is only a safe bound. Restricted designs and appended constant columns likewise need separate sharpness analysis.

The actual longitudinal likelihood uses only symmetric-feature projections of the two-by-two temporal blocks, as in PERSON_HIERARCHY. Its projection cannot increase the norm. The witnesses still attain the bound: choose all trajectories supported in a common unit temporal direction in span(endpoint,interior) and let their feature directions realize t. This requires at least two free feature coordinates; no fixed intercept in the witness. Thus the exact formula applies to the three symmetric matrix copies per anchor, not only the larger unprojected statistic.

For a single added person, append the individual orthonormal-kernel Gram block with squared precision weight w and the exact scalar size histogram with weight eta. The same temporal direction produces a rank-one projector in the six individual kernel span, saturating its norm squared 1, independently of the anchor witness. The histogram change has norm squared 2 for existing groups (different old/new nonempty sizes), 1 for new groups. The exact joint radius is therefore

    max(w+eta+||F [1/(1+k_j)]||²,
        w+2 eta+max_(1<=n<N,t in [-n,n]) Q_n(t)).

Omit absent blocks or the existing-group case when N=1. This assumes a combined unit Frobenius ball and unrestricted rank-one witnesses, not independently clipped feature/response balls or weighted count. Thus joint calibration is also simple. For within-institution replacement at public fixed size n>=2, anchor changes all share one matrix factor; the exact squared anchor radius is 16(n-1)² ||F [1/(n+k_j)]||² by PERSON_HIERARCHY. For n=1 use 2||F [1/(1+k_j)]||² on the full ball of dimension >=2. The individual Gram replacement need not saturate simultaneously (antipodal trajectories have the same Gram), so add its separate radius only as a conservative bound. No claim about replacement that changes institution membership.

## 2. Adjacent differences rather than direct anchors

For increasing anchors k_0,...,k_(m-1), encode B_0-B_1,...,B_(m-2)-B_(m-1),B_(m-1), where subscripts in this display are indices, not numerical regularization values. F is the upper bidiagonal difference matrix with diagonal 1 and superdiagonal -1. Its inverse is suffix summation. No extra output coordinates or dense factorization needed; inverse adjoint is prefix summation.

Both scalar coefficient sequences 1/(n+k+1) and 1/((n+k)(n+k+1)) decrease to zero with k. Consequently the difference factor gives nonnegative a,b, with their sums equal to their first original entries. A simple size-independent certificate is

    sum_j ||Delta_j||_F
      <= (1+2n)/(n+k_0+1) + n²/((n+k_0)(n+k_0+1))
      <= (3n+1)/(n+1) <= 3.

At n=0 the corresponding bound is 1. Thus squared sensitivity <=9 independently of the number of anchors (and without a finite size cap); the exact public finite-size quadratic certificate is much tighter for the geometric anchors studied here. This does not imply that every reconstructed anchor has constant variance: suffix sums accumulate noise. Correlation is important because likelihood reconstruction queries anchors and local interpolations, not arbitrary oscillatory combinations of anchors.

## 3. Executed comparisons

Run check_anchor.py with NumPy (tested 2.3.5, OPENBLAS_NUM_THREADS=1). Use epsilon=.03 and geometric anchors as in PERSON_HIERARCHY (zero plus positive anchors from eps/(1-eps) to N/(2 sqrt(eps)), adjacent ratio <=2). Three invertible square factors: direct identity, adjacent differences, and a balanced signed multiscale transform of differences with a root total and zero-mean contrasts, amplitude <=1. The last is a research comparator, not proposed infrastructure. Compute the exact finite-n sensitivity from section 1 numerically; all numbers below are ideal-geometry diagnostics, not outward-rounded certificates. All compare the anchor-only statistic with the same rho; variances in units 1/(2 rho). No privacy budget charged to the individual Gram or histogram in this table.

| N | m | Factor | Radius squared | Maximum marginal variance | Median marginal variance |
|---:|---:|---|---:|---:|---:|
| 32 | 14 | direct | 81.9152 | 81.9152 | 81.9152 |
| 32 | 14 | difference | 1.1482 | 16.0754 | 8.6118 |
| 32 | 14 | multiscale | 14.9180 | 20.1106 | 12.6146 |
| 1000 | 19 | direct | 134.2414 | 134.2414 | 134.2414 |
| 1000 | 19 | difference | 1.2593 | 23.9265 | 12.5929 |
| 1000 | 19 | multiscale | 19.2636 | 23.7466 | 18.6070 |
| 10000 | 22 | direct | 162.2188 | 162.2188 | 162.2188 |
| 10000 | 22 | difference | 1.2816 | 28.1958 | 14.7387 |
| 10000 | 22 | multiscale | 21.6817 | 32.0025 | 19.1109 |

Difference wins on median marginal variance for all three sizes; multiscale has slightly smaller worst marginal variance at N=1000. Prefer differences because both accumulation and reconstruction are simple and there is no compelling gain from multiscale. For N=1000 the worst difference marginal variance is below half the direct marginal variance. Therefore every interpolation of two adjacent anchors with nonnegative weights summing to one has lower variance: difference variance <=max marginal variance by convexity, while direct variance >=half its marginal variance. The tail interpolation towards zero simply scales an anchor. This proof applies to each linear matrix contrast (common factor on all orthonormal matrix coordinates). It establishes improvement for the shared-scatter correction at each public covariance candidate, not for arbitrary combined likelihood contrasts including other blocks, or nonlinear fits. Not PSD dominance over the entire vector of anchors: largest eigenvalue of difference covariance is 194.1734 vs 134.2414 for direct at N=1000. In particular a general-purpose promise of covariance dominance is false.

With unit weights on individual kernel Gram and histogram, conservative joint squared radius at N=1000 is 137.2414 for direct versus 4.2593 for difference, using the same exact anchor calibration plus 1+2. Joint utility requires comparing all block weights and actual reconstruction, not just the anchor-only table.

Executed 3000 random increments (1000 per factor, four-dimensional vectors, N=1000) and dense angle-grid checks at n=1,2,17,999 for each factor. All assertions passed. These verify the derivation numerically, not a production privacy test or a benchmark of fitted mixed-effects models.

## 4. Architectural decision

The difference factor is a strong practical motivation for a copy-axis linear transform, rather than unrestricted Gaussian covariance. It also fits the same abstraction as within/between scatter, class modes and temporal basis mixing. Support no new public API; direct accumulation of differences or applying the factor after stable accumulation should be compared for numerical cancellation. No dense lag Gram: retain compressed oriented lag blocks for VAR, plus exact boundary corrections for complete-window models. The previous L0/L1/Linf packing applies to within-unit additive lag statistics; shared group scatter requires telescoping or a separate joint contribution proof. Actual utility of anchor interpolation, log-determinant histogram noise, fixed effects reconstruction and variance-component estimation remains unknown. Compare to known-covariance and specialized private estimators on the same estimand and privacy unit before implementing. No native OpenDP execution, no production edits or changes to sibling branches.
