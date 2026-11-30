# Count-consistent likelihood and matrix-valued spectral anchors

2026-11-29. Follow-up to README.md, independent research only. Same person add/remove privacy, common public schedule, public occupancy cap N. Ideal Gaussian arithmetic and synthetic data.

## 1. A reconstruction problem in the parent benchmark

Parent FIT_STUDY.md uses an independent noisy person count P_tilde in the profiled residual-scale term and L(theta) times the noisy size histogram in the determinant, where L_n(theta)=n*logdet A(theta)+log(1+n/k(theta)). The latter uses a second estimate of P, namely sum_n n*h_tilde_n. This is a valid private release but a poor reconstruction: the second count has variance proportional to sum_n n², and its error multiplies a parameter-dependent quantity. The same noisy P should be used for both terms. Compute the shared correction D separately and decode logdet as P_tilde*logdet A+D_tilde. No additional privacy expenditure, no change to the parent mechanism, no assertion of a privacy bug.

With positive P, the equivalent profile objective after division by P and removal of parameter-independent terms is

    T log RSS(theta) + logdet A(theta) + D(theta)/P.

This is for common T and ordinary ML with residual covariance factored into sigma² times the shape. The scale estimator still uses RSS/(T P). Do not reuse this formula for REML or irregular schedules without deriving the correct observation count and degrees of freedom. Keeping counts consistent is necessary for this cancellation in noisy reconstruction.

## 2. Matched ramp estimator experiment

ramp_fit.py uses the parent fit helpers: same T=8, N=32, two fixed slopes, covariance parameter grid (48 candidates), normalized per-person clipping, difference anchor and individual-kernel noise, PSD floor and profiling. Two occupancy distributions: original dyadic sizes 4,8,16,32 (so dyadic determinant interpolation is exact), and those sizes independently perturbed by a uniform integer in [-2,2], clipped to [1,N]. 72 configurations per occupancy distribution (32,128,512 institutions; rho=.5,4,32; phi=.35,.7; individual and shared variance ratios .25,1), 12 paired datasets each: 1728 synthetic datasets total. Seed 8173, noise seed 8174. Fixed privacy budget split 40% individual, 40% difference anchors, 20% scalar statistics. Hist+independent count calibration squared sensitivity 3 from parent. Ramp strategies squared sensitivity 1 with either identity or alpha=.5 count-weighted precision. All share identical noisy quadratic matrices per dataset; no joint release of alternative mechanisms. Oracle scalar and noiseless matrix diagnostics are not private mechanisms. Original histogram and consistent histogram are the same release with different reconstruction. Exact ramp uses 32 coordinates; dyadic ramp uses six. Reported simulation ran locally with a manually transcribed equivalent subset of the parent's fit helpers (network DNS unavailable in container); committed ramp_fit.py imports the actual parent helpers via the sibling directory. The committed import-based script was not separately executed. No claims about production privacy or numerical certification.

Pooled mean squared errors against generating parameters, not median per-configuration ratios. Count and full log determinant MSE average equally over configurations, replicates, and (for log determinant) grid candidates. Full determinant includes person count and logdet A; these are not the small scalar shared-correction variance from README. The large raw-histogram errors include inconsistency of person-count estimates, not only determinant approximation. Slope risk is squared Euclidean error, random risk sum of squared errors of individual/shared variances.

| Strategy | Count MSE (off knots) | Full logdet MSE (off knots) | Slope risk | phi risk | Residual variance risk | Random variance risk |
|--|--:|--:|--:|--:|--:|--:|
| Original histogram | 6.083 | 2380798 | .040046 | .086062 | .746671 | .062220 |
| Consistent histogram | 6.083 | 1866.67 | .034142 | .079821 | .006099 | .044201 |
| Exact ramp | 61.384 | 2213.80 | .034034 | .078970 | .006032 | .019932 |
| Exact ramp + count precision | 3.628 | 135.17 | .034063 | .078970 | .006023 | .018746 |
| Dyadic ramp | 10.749 | 414.52 | .034069 | .078970 | .006000 | .019485 |
| Dyadic ramp + count precision | 3.079 | 148.26 | .034055 | .078970 | .006026 | .019523 |
| Oracle scalar (same noisy matrices) | 0 | 0 | .034040 | .078970 | .006048 | .019466 |
| Noiseless anchored matrices and exact scalar | 0 | 0 | .000177 | 0 | .000022 | .001010 |

Original dyadic occupancy: consistent histogram full determinant MSE 1780.19, count-refined exact ramp 132.61, count-refined dyadic ramp 114.41. Corresponding residual variance risks .006656, .006483, .006472; joint random variance risks .038782, .022787, .022828. Original histogram residual variance risk .945153. The pooled random variance risk difference versus consistent histogram is meaningful in this particular experiment but concentrated: median per-configuration ratios are very close to one. No confidence intervals, no systematic near-boundary or weak-identification sweep, no external software or estimator validation. Discrete grid includes truth and can mask small approximation changes. In the pure determinant approximation comparison (same noiseless anchored matrices and count), 0/864 dyadic-size and 1/864 perturbed-size fits changed variance parameters; all other fits were identical up to numerical roundoff. The one off-knot change was at 32 institutions.

Disposition: fix count consistency conceptually before assessing new mechanisms; no edit to sibling branch. The scalar compression is useful and count precision inexpensive. At N=32 exact ramp is a strong baseline and removes interpolation error; dyadic ramp buys representation size, not a demonstrated downstream advantage. Matrices now dominate slope and residual variance errors. Oracle scalar provides little improvement over ramp; noiseless matrix oracle provides dramatic improvement, so continuing to optimize scalar covariance allocations is unlikely to be the best next step in these settings. Parent compact moment and pilot GLS alternatives remain essential. The present comparison isolates scalar choices; it does not rerun all parent estimators. No optimality claim for alpha=.5 or the budget split.

## 3. Matrix-valued random-effect covariance without a multivariate anchor grid

For a single institutional level with shared public random-effect design U (T by r, full column rank, identical for each person), individual SPD covariance A, and arbitrary common PSD r-by-r variance component Lambda, the institutional covariance is

    V_n = I_n tensor A + J_n tensor U Lambda U^T.

Define H=U^T A^-1 U, positive definite, B_i=H^-1/2 U^T A^-1 Z_i, and M=H^1/2 Lambda H^1/2. Diagonalize M=P diag(lambda_l) P^T, lambda_l>=0, and let k_l=1/lambda_l (infinity for zero). The rotated person summaries are b_i=P^T B_i. Woodbury or diagonalization of J_n yields

    Z_g^T V_n^-1 Z_g =
       sum_i Z_i^T A^-1 Z_i
       - sum_l (sum_i b_i[l,:])^T (sum_i b_i[l,:])/(n+k_l).
    log det V_n = n log det A + sum_l log(1+n/k_l).

This remains true for singular Lambda by continuity or using the eigenvalue formula with zero correction in null directions. No inversion of Lambda is needed. The direction P can rotate arbitrarily across candidate parameters; no jointly diagonalizable family assumption.

### Release once for every eigenvalue and direction

Let Q be public with orthonormal columns spanning a fixed space containing range(A(theta)^-1 U) for every candidate theta. For fixed public A take dimension p=r. If A is also parameterized, derive a common span: for AR(1) residual precision and fixed U, the span of U, D U, adjacency U has dimension <=3r. If A includes individual random effects in a fixed public design U0, Woodbury adds range(R^-1 U0), so p<=min(T,3(r+r0)) for AR(1) base residual and U0 with r0 columns. This does not assume private person-varying designs. Use the rank of the public dictionary instead of the upper bound.

Encode x_i=vec(Q^T Z_i), S_g=sum_i x_i, and B_k=sum_g S_g S_g^T/(n_g+k) at the parent's scalar anchors. At any candidate, b_i is a public r-by-p linear map of Q^T Z_i, with map C=P^T H^-1/2 U^T A^-1 Q. Evaluate the shared correction by contracting B_(k_l) with row l of C on both temporal indices, summing over l. Only Sym(p) tensor Sym(d) is used: discard the alternating-by-alternating component of Sym(p*d). For general feature dimension d, at most p(p+1)/2 symmetric d-by-d matrices per anchor; identical dimension for any number of candidate covariance matrices or their eigenvectors. If the exact public span is smaller, remove those redundancies separately. Parameter dimension does not enter the number of anchors. Cost still grows quadratically in p and d; low-rank variance components alone do not reduce p if their orientations vary over a large public space.

Apply scalar anchor interpolation independently at each k_l, but release the same matrix anchors for all l. To prove relative PSD accuracy for the entire quadratic, note A^-1-A^-1 U H^-1 U^T A^-1 is PSD (whitened orthogonal complement). Each rotated effect direction contributes a within-person-across-institution scatter W_l plus a PSD between-person scatter times r_n(k_l)=k_l/(n+k_l), exactly as in parent PERSON_HIERARCHY. Replacing each r_n by its scalar anchor interpolant gives (1-eps) Q_exact <= Q_approx <= (1+eps) Q_exact by summing PSD inequalities. No cancellation of a large shared correction invalidates the bound; this is a relative bound on the full residual quadratic, not relative error on its correction. Zero eigenvalues have r_n(infinity)=1 exactly. The determinant uses the same scalar ramp release for all eigenvalues and sums their decoded values. Because each log(1+n/k_l) is nonnegative, the same relative determinant correction bound survives summation, with no factor r in the relative error; absolute error may grow with r. The full logdet A term and person count must be reconstructed consistently as in section 1. Eigenvalue crossings do not affect the value guarantee; derivative error across crossings and anchor knots requires separate matrix-function analysis.

### Person-level sensitivity

Since Q is a public orthonormal projection, ||x_i||<=||Z_i||_F<=R. The exact joint copy-factor radius from ANCHOR_DIFFERENCES applies without changes to the full scatter, for person addition/removal. Projection to Sym(p) tensor Sym(d) cannot increase it. For unrestricted Frobenius balls and at least two feature directions the anchor-only radius remains attained by x_i supported on a common temporal direction with feature vectors realizing the parent's scalar t witness. This does not require an upper bound on the candidate covariance eigenvalues for sensitivity; anchor knots and N are public. Additional normalized individual kernel moments have squared sensitivity <=R^4 by the parent Bessel argument. The upper bound on joint radius is the sum of these and ramp sensitivity with their actual precision weights; do not assume exact joint saturation unless the individual kernel span contains the same temporal rank-one witness. In particular p>2 may lack that property. Multiple-institution contribution and multilevel sensitivity still require separate work.

This construction is stronger than a general polynomial patch for common U: it uses scalar anchor count O(log N) at fixed tolerance, rather than polynomial monomials in r(r+1)/2 covariance parameters. It is not a general result for unequal per-person random-effect designs, irregular observation schedules, arbitrary crossed effects, or nested unequal-size hierarchies; the shared common U and common A imply the n H information matrix, which is crucial. If U_i varies, the corresponding sum of U_i^T A_i^-1 U_i is a matrix-valued size; scalar anchors on eigenvalues of Lambda alone no longer suffice. Also the result does not prove that releasing all these projected scatter blocks is statistically worthwhile.

### Executed numerical checks

check_matrix.py: seed 781, 300 random configurations, T=5,r=3,d=4,n=1..16; SPD A and full-rank U, rotating eigenvectors with eigenvalues spanning 1e-6..1e6 and random exact zeros. Compare dense inverse and determinant with exact spectral decomposition; check relative PSD residual Gram error and determinant interpolation. Executed with one BLAS thread: maximum relative exact quadratic error 2.888e-10, max relative PSD error .026468, max relative determinant correction error .023175; all assertions passed. This verifies formulas numerically for the sampled cases only, not outward-rounded privacy calibration. Diagnostic directly reconstructs scalar interpolation per group, equivalent to linear decoding of pooled anchors; it does not simulate DP matrix-valued fits or test general private-design sensitivity.

## 4. Coordination and decisions

Read prior review dispositions in README. Count consistency exemplifies review XREV-004/010: decoding and objective structure matter more than marginal variance alone. Scalar oracle experiment is a direct reason to defer further ramp precision tuning, not a proof of globally optimal workload allocation. XREV-001 certificates remain relevant for matrix workload design. No shared implementation abstraction is proposed.

For random-slopes agent: common public U plus common A is a useful intersection; arbitrary covariance orientations need no grid over the entire variance matrix, only reusable scalar spectral anchors on projected person summaries. For irregular-schedules agent: nH is lost under variable designs/schedules; do not transfer this argument without a uniform reference or stable matrix information sum. For model-validation agent: use one count consistently across profile scale and logdet A; compare count-refined exact ramp before testing determinant approximation. These are documented pointers, not messages sent to other agents; no sibling changes.

Next: investigate matrix-information sums for unequal designs and nested effects, or a better targeted joint quadratic workload for covariance scores (especially the large noise along nearly canceled mean directions). Compare against compact covariance moments or a private pilot + direct GLS; quantify nonlinear fit risk, not just matrix variance. No production changes, PRs or issues.
