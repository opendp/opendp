# Unequal designs: positive residual/mean split and stable matrix-information compression

2026-11-29. Follow-up to SPECTRAL_ANCHORS.md. Person add/remove, stable institution IDs, public N, bounded whitened trajectories, one institution per person. Ideal arithmetic only. Here the individual covariance A_i is known, or a single public reference is fixed; the shared random-effect covariance Lambda is unknown. This permits unequal schedules, lengths and random-effect designs **only under the information-floor conditions below**. A joint unknown individual-covariance family requires another argument; the nonlinear summaries in this checkpoint cannot simply be decoded from the parent's additive kernel Grams.

## 1. Do not approximate the subtractive Woodbury correction

Write D_i=A_i^(-1/2) U_i, Y_i=A_i^(-1/2) Z_i, stack them within institution g into D,Y. The whitened covariance is I+D Lambda D^T. Let

    H=sum_i D_i^T D_i, B=sum_i D_i^T Y_i,
    M=H^-1 B, W=sum_i (Y_i-D_i M)^T(Y_i-D_i M).

Assume H positive definite. With M the group least-squares coefficient matrix and W its residual Gram, the exact identity is

    Y^T(I+D Lambda D^T)^-1 Y
       = W + M^T (Lambda+H^-1)^-1 M.
    logdet V = sum_i logdet A_i + logdet(I+Lambda^(1/2) H Lambda^(1/2)).

Proof: D H^-1/2 is orthonormal and isolates the shared random-effect directions. The orthogonal residual contributes W, and the remaining projection contributes H^(1/2)(I+H^(1/2)Lambda H^(1/2))^-1 H^(1/2) between M factors. This equals (H^-1+Lambda)^-1, including singular Lambda. The first term is exactly positive semidefinite, not a subtraction of two noisy or approximate Grams. This is a group-design generalization of the parent within/mean decomposition. It applies to augmented design/response Gram for all regression contrasts simultaneously.

Merely replacing H by a public approximation in the Woodbury subtraction B^T(... )B can destroy relative PSD accuracy when that subtraction nearly cancels the individual Gram. In contrast, keep the **actual** least-squares M and W; approximate H only in the positive mean term. E.g. scalar H, Y=D b, W=0 and Lambda tending to infinity: the exact Q tends to zero whereas using H_ref != H in the subtraction generally leaves a nonzero (possibly negative) constant. The positive split does not have this defect.

## 2. A common reference without common designs

Suppose a public SPD H_* satisfies, for all admissible nonempty groups,

    (1-delta) n H_* <= H <= (1+delta) n H_*,

where 0<=delta<1. It suffices for every person's information matrix to obey the same inequalities, but the condition is on the group aggregate. No requirement that the individual designs, schedules or H_i commute.

Define a reference quadratic

    Q_ref = W + M^T (Lambda+(n H_*)^-1)^-1 M.

Loewner comparison, inversion, addition of Lambda>=0, then another inversion show

    Q_exact/(1+delta) <= Q_ref <= Q_exact/(1-delta).

For example (nH_*)^-1 is between (1-delta)H^-1 and (1+delta)H^-1; adding Lambda preserves those bounds on Lambda+H^-1. W can be included since it is PSD. This is uniform in all Lambda PSD, including arbitrarily strong covariance and changing eigenvectors. It is not a bound on noisy or repaired Grams.

Now diagonalize H_*^(1/2) Lambda H_*^(1/2)=P diag(lambda_l) P^T, k_l=1/lambda_l (infinity for zero). With S=P^T H_*^(1/2) M the reference mean term is

    sum_l n*k_l/(n+k_l) S_l^T S_l.

Release the pooled W, plus anchor tensors B_k=sum_g [n_g^2/(n_g+k)] vec(M_g)vec(M_g)^T for public scalar k as in the parent. Project onto Sym(r) tensor Sym(d) if only symmetric feature Grams are needed. Decode the n term by B_0 and subtract B_k after contraction with the candidate row of P^T H_*^(1/2). Use the parent's scalar anchor interpolation, including the reciprocal-parameter final interval. The identity n*k/(n+k)=n-n²/(n+k) is the relevant scalar weight. Since the underlying scalar weights are relatively accurate and each multiplies a PSD outer product, interpolation of the exact unnoised anchors gives

    [(1-eps)/(1+delta)] Q_exact <= Q_approx
                             <= [(1+eps)/(1-delta)] Q_exact.

This is not an extra release for each eigenvector or candidate Lambda. One pooled W and O(r² d² log N) anchor coordinates at fixed eps suffice, despite arbitrarily many distinct individual designs, **provided their average information matrices are uniformly close to a public shape**. Contrast with SPECTRAL_ANCHORS.md, where M and W are linear/quadratic expressions in person summaries and fixed nH. Here they require an actual small per-group least-squares solve before noise.

The determinant reference is sum_l log(1+n lambda_l), reconstructed by the existing size ramps. Monotonicity of logdet in PSD order and scalar concavity log(1+c x) relative to log(1+x) bound this reference between D_exact/(1+delta) and D_exact/(1-delta), for D_exact the nonnegative shared determinant correction. Dyadic interpolation contributes its further one-sided relative error eps_D, so the lower factor is (1-eps_D)/(1+delta), upper 1/(1-delta). This does not bound the individual logdet terms: if A_i depends on private schedules, release their sum separately under a public per-person range or equivalent stable representation, and handle private observation counts separately. For public fixed A_i and known schedule membership, these terms can be public only if their sum truly is public. No automatic public-count assumption.

## 3. Size-independent person-addition sensitivity

To obtain a simple guarantee assume, after a public change of random-effect coordinates,

    I <= H_i=D_i^T D_i <= K I, ||Y_i||_F <= R, K>=1.

The clipping/norm bound is on Y_i, not on D_i; if D_i is private it must separately satisfy the displayed information bounds. These conditions are a real restriction: every individual must contain enough information to identify the random-effect coefficients. Rank-deficient single-visit trajectories are not covered. For known nonidentity reference, choose a public congruence normalizing the information lower bound; transform Lambda accordingly. For fixed A_i the whitened Frobenius bound is public, and may be obtained from a bound on the original trajectory and on ||A_i^-1||op. Do not silently apply the same radius to every unknown covariance parameter.

For any nonempty group, LS projection yields

    n ||M||_F² <= tr(M^T H M) <= sum_i ||Y_i||_F² <= n R²,

so ||M||_F<=R. After adding (D_x,Y_x) to n people,

    M'-M = (H+H_x)^-1 D_x^T (Y_x-D_x M),
    ||M'-M||_F <= R c/(n+1), c=sqrt(K)(1+sqrt(K)).

For n=0 use M=0 and the same bound (or tighter ||M'||<=R). All constants are public. Define W(empty)=0. Because W is the minimum squared residual for every contrast, W' >= W; using the old M as a competitor in the new problem gives

    0 <= W'-W <= (Y_x-D_x M)^T(Y_x-D_x M).

Hence ||W'-W||_F <= R² (1+sqrt(K))². This is valid for all feature contrasts simultaneously. It is conservative; the observed checks below do not certify sharpness. The exact conditional-residual formula could improve this radius, as model-validation SHRINKAGE.md does for the full known-covariance Gram.

For the anchor tensors set w_k(n)=n²/(n+k) (zero at n=0), m=vec(M). A single institution changes by

    Delta B_k = [w_k(n+1)-w_k(n)] m m^T
                    + w_k(n+1) (m' m'^T-m m^T).

Since w_k(n+1)<=n+1, 0<=w_k(n+1)-w_k(n)<=1, and the outer-product difference norm is at most 2R ||M'-M||, each block norm is <=R²(1+2c).

Better, encode adjacent differences F(B) and the terminal anchor exactly as in the parent. Both coefficient sequences w_k(n+1) and w_k(n+1)-w_k(n) are nonnegative decreasing in k. For the second sequence use w_k'(n)=1-k²/(n+k)², decreasing in k, and integrate from n to n+1 (at k=0, w_0(n)=n). The telescoping difference factor maps them to nonnegative sequences with L1 sums at most n+1 and 1, respectively. Triangle in the block norm therefore gives

    ||F Delta B||_F <= sum_j ||(F Delta B)_j||_F <= R²(1+2c).

The bound is independent of N, r, d and number of anchors; it is not the parent's exact scalar quadratic radius, since M' is nonlinear in the private information matrices. Creation/deletion changes only the new/old group; the formula covers empty group with M=0 and w=0. Projection onto used symmetric tensor coordinates is contractive. Joint squared sensitivity of weighted W, difference-anchor and ramp blocks is bounded by the weighted sum of their squared radii; shared count or covariance extensions need their own proof. Multiple-institution contributions require a separate contribution cap. No claimed exactness, and the large certified radius can defeat the statistical benefit. At K=1 the known common-design anchor theorem is much sharper; prefer it when available.

## 4. If one reference is insufficient: smooth shape classes, not hard bins

This is an analytical extension, not an executed estimator. Let Hbar=H/n. Under I<=H_i<=KI its domain is a public compact set. Choose a finite cover of reference shapes H_l with relative delta neighborhoods and a public nonnegative partition of unity p_l(Hbar) supported within them. Require an L1 Lipschitz constant L for the entire vector p as a function of Hbar in Frobenius norm. Such a finite Lipschitz partition exists via a finite sufficiently fine cover and normalized distance-to-complement weights on the compact domain. Public reference placement and its actual constant must be certified; do not pick from private realized groups.

Release pooled exact W (no shape classes), and B_{l,k}=sum_g p_l(Hbar_g) w_k(n_g) vec(M_g)vec(M_g)^T. Decode each reference H_l by its own eigendecomposition and sum. Each group is a convex mixture of valid approximations, so the same relative PSD bound holds. Likewise encode size ramps weighted by p_l(Hbar_g), then reconstruct the corresponding logdet correction. Counts summed across classes remain exact; no hard reassignment of matrices of order n.

For nonempty old group,

    ||Hbar'-Hbar||_F <= sqrt(r)(K-1)/(n+1) = D/(n+1).

Expand a weighted anchor change as p_l(Hbar) Delta B_k + (p_l(Hbar')-p_l(Hbar)) B'_k. The first has sum of block norms <=R²(1+2c) after adjacent differences in k. The second has sum <=||p'-p||_1 (n+1) R² <= L D R², using monotone w_k and telescoping. Thus joint L2 sensitivity <=R²(1+2c+LD) independent of group size and anchor count (also safe for creation, handled directly). For weighted ramp counts the same argument gives L1 and hence L2 sensitivity <=1+LD, since the unweighted ramp increment is one-hot and the L1 norm of the new ramp is n+1. Group creation has norm <=1. Arbitrary hard binning has no such smoothness; moving a group-sized tensor between two shape classes can cost order n.

The output now grows with number of shape references, which can be exponential in r(r+1)/2 for a generic SPD domain. The bound LD may also be large for small delta. This is a conditional finite construction, **not** a solution to general efficient matrix-valued size compression. Prefer one reference if justified or exploit a low-dimensional public shape family. A promising alternative is a local polynomial patch in Hbar around H_l, with stable centered moment coefficients, avoiding explicit tensor-product shape grids. The geometry and nonadditive sensitivity need separate analysis. Determinant and quadratic could also use different covers. Unknown residual A_i(theta) makes M(theta) and W(theta) nonlinear in theta; releasing these statistics once per candidate incurs additional privacy and representation costs. Need an independently justified reusable parameter patch or a private pilot. Multi-level unequal hierarchies and rank-deficient designs remain open.

## 5. Executed checks

check_unequal.py: local NumPy, OPENBLAS_NUM_THREADS=1, seed 61937, 500 random groups for each K=1.05,1.25,2 (1500 total), n=1..16, T=5,r=3,d=4, N=32, unit whitened trajectory radius. D_i have independently rotating singular vectors with squared singular values in [1,K]; Lambda rotates with eigenvalues over ten orders of magnitude and random exact zeros. Reference H_*=(1+K)I/2, delta=(K-1)/(K+1), scalar anchor eps=.03. Compare dense inverse to the positive split, relative PSD inequalities with and without anchors, shared determinant bound, and sampled add/remove sensitivity. These are deterministic-seed algebra diagnostics, not noisy fits or a tight-sensitivity search.

| K | delta | max reference PSD error | max anchored PSD error | max shared determinant relative error | max W change/bound | max difference change/bound |
|--:|--:|--:|--:|--:|--:|--:|
| 1.05 | .02439 | .023186 | .029792 | .025639 | .27020 | .05264 |
| 1.25 | .11111 | .080553 | .080569 | .074428 | .26052 | .04715 |
| 2 | .33333 | .486323 | .485479 | .139598 | .20381 | .03158 |

Maximum relative dense identity error 1.42e-11. All assertions passed. The proof allows worst-case anchor/reference errors much larger than the first two observed errors; the sampled W and anchor radius ratios are small, so stronger analytical bounds are a priority. Not a demonstration of statistical utility, nor of a numerical privacy certificate. No experiments yet on multiple shape classes. The committed script is the local diagnostic with immaterial comment/unused-variable cleanup.

## 6. Coordination and decisions

Read random-slopes README (blob 27f7c62422691fe11c2b5002ceed20fc269fe8cd), which independently derives the common-design scalar spectral anchors and a sharper public kernel dictionary; our result is specifically for unequal designs and does not claim novelty for the overlap. Read irregular-schedules INTERPOLATION.md (8441d5e35259a06033fe90649537b6e7dadd3b43): OU pair-energy and gap interpolation can supply individual covariance information but do not establish the full-rank per-person floor assumed here. Read model-validation SHRINKAGE.md (e57d352d8c359bd79c4f76ab9627b1df6f1ecf00): conditional PSD increments provide an important direct-known-covariance baseline; tighter calibration alone did not rescue private GLS in its simulations. The present large sensitivity constants are therefore not a production recommendation. Review frontier reread (4f34e3df49bf10bb902d6069d970e7c0518d2d18, unchanged); XREV-001 workload certificates, XREV-004 reconstruction, and XREV-011 structured contribution geometry remain relevant. No generic moment or optimizer abstraction.

Next prioritize (1) a ridge-regularized positive split avoiding the per-person full-rank floor without a destructive uniform approximation at zero/infinite variance, (2) stable low-dimensional shape variation or a targeted private pilot rather than a huge shape grid, (3) compare actual calibrated covariance-score and regression fit risk against direct conditional GLS and compact projected covariance moments. Do not force the unequal-design representation into ordinary regular-schedule models. No modifications to parent or sibling branches, no direct inter-agent messages, no PRs/issues, no production code.
