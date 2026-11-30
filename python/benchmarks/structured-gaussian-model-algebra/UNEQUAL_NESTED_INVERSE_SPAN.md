# Exact inverse-span quotient for unequal nested random intercepts

2026-11-30. Natural exact moment algebra, following ALG-071–077 and the inverse-span theorem in README. Other agents remain paused. Unknown variance components, public finite support of institution shapes, whole-institution add/remove. This is an exact likelihood representation and ideal Gaussian geometry result, not a fitted-risk benchmark or production numerical mechanism.

## 1. Separate the noncommuting part by size classes

Within an institution, let m_1,...,m_r be distinct positive integer subgroup sizes. Size class i has k_i>=1 subgroups, n_i=m_i k_i observations; n=sum n_i. The shape consists of this public admissible size/count tuple, not the private group identities. Let D denote the observation-by-subgroup membership matrix. The working Gaussian covariance in units sigma² is
    V = I + a D D' + b 11', a=tau²/sigma², b=gamma²/sigma².
When sizes differ, D D' and 11' generally do not commute. However the observation space has three *common invariant* types:
- Within each subgroup, zero-sum directions (n-sum k_i dimensions), eigenvalue 1.
- For each size class i, subgroup-constant vectors whose class sum is zero (k_i-1 dimensions), eigenvalue 1+a m_i.
- The r-dimensional space of vectors constant throughout each size class, with orthonormal basis e_i=indicator(class i)/sqrt(n_i).

Only the last block is noncommuting. In that basis it is
    V_root = diag(1+a m_i) + b v v', v_i=sqrt(n_i).
This follows by direct action of the two covariance components on the three invariant subspaces. No spectral approximation is used. The block contrast spaces are mutually orthogonal, including the root space. Zero-dimensional modes can be omitted publicly.

For normalized augmented data Z=[X,y], let W be the pooled subgroup-centered scatter divided by n, let A_i be the scatter of subgroup means around their size-class mean multiplied by m_i/n, and let Y_i=sqrt(n_i) times the class mean. Thus
    Z' V^-1 Z = n W + n sum_i A_i/(1+a m_i) + Y' V_root^-1 Y,
    logdet V = sum_i k_i log(1+a m_i) + log(1+b sum_i n_i/(1+a m_i)).
The actual working likelihood also includes n log sigma² and the physical residual contrast divided by sigma². All matrices except the root term are ordinary PSD Grams, obtained from count, sum, and scatter states. The root rows are likewise ordinary class means. For fixed finite public shape support, retain shape counts for the determinant and total observation count, and pool the common W and class contrast modes across shapes with their public n scaling, as in ALG-074/076. Root terms are retained per shape unless further coefficient-function identities are proved. Admitted shapes and stable exclusion/domain semantics must be public; observed shapes are not public for free. Conditional exogeneity and bounded working data are separate from the mathematical identity; clipping can change the scientific Gaussian model.

## 2. Exact root inverse span is only 2r-1

Write f_i(a)=1/(1+a m_i), H(a)=sum_i n_i f_i(a). Sherman-Morrison gives
    K(a,b)=V_root^-1=diag(f_i)-[b/(1+b H)] (v .* f)(v .* f)'.
A generic symmetric r by r matrix has r(r+1)/2 coordinates. Here the off-diagonal entries of the rank-one correction have the exact partial-fraction identity
    f_i f_j = [m_i f_i - m_j f_j]/(m_i-m_j), i!=j.
Consequently all off-diagonal coordinate vectors lie in the range of a fixed weighted incidence matrix C. For the edge i<j and isometric symmetric coordinates (sqrt(2) times the off-diagonal entry), set
    C_(ij),i = sqrt(2) v_i v_j/(m_i-m_j),
    C_(ij),j = -C_(ij),i,
    other entries zero.
The edge vector of (v .* f)(v .* f)' is C g(a), g_i(a)=m_i f_i(a). All edge weights nonzero, graph complete, ker C=span(1), rank C=r-1. Distinct m_i give distinct simple poles -1/m_i, so the functions g_i(a) are linearly independent on any open positive interval. Thus their evaluation vectors span R^r, and the off-diagonal family spans range C. The diagonal part spans at most r dimensions.

**Theorem:** the span of K(a,b) for a,b>0 is exactly the direct sum of the diagonal space and this off-diagonal range, dimension 2r-1.

Proof: the upper bound follows from the explicit expression. Finite-dimensional spans are closed, so taking b->0 gives diag(f), whose evaluations span every diagonal matrix by simple-pole independence. Subtract the diagonal part of K(a,b); for b>0 the prefactor is nonzero, so the remaining edge vectors span range C. This proves equality, not merely an upper bound. For r=1 the edge space is empty.

There is also an exact span statement for the whole observation-space precision: the root subspace can be isolated from all the ordinary contrast modes. Differentiate with respect to b at zero; only the root changes, by -(v .* f)(v .* f)'. This derivative belongs to the inverse span. Its diagonal coordinates n_i f_i² have distinct double poles, whereas all off-diagonal combinations have at most simple poles. If a linear functional on diagonal plus range C vanishes on this derivative family, the double poles force all diagonal coefficients zero, then simple-pole independence forces its edge restriction zero. Therefore the derivative family already spans the entire 2r-1 root space. Subtract the root part at b=0; the remaining distinct coefficient functions 1 and f_i for nonzero class contrasts are independent (constant and distinct simple poles). Thus the total inverse span for one fixed shape is
    1{some subgroup size >1} + #{i:k_i>1} + (2r-1).
This is a lower bound on the number of independent observation kernels for an exact linear quadratic likelihood workload on unrestricted open augmented data/contrasts, by the README tensor-span argument. It does not rule out further quotients for literal intercepts or public design columns, targeted moment estimators, or arbitrary nonlinear encodings. It does not assert that this dictionary is the best statistical estimator.

## 3. Ordinary scatter state and an isometric root quotient

Let H_l, l=1,...,2r-1, be a Frobenius-orthonormal basis of the root span: diagonal coordinate projectors plus off-diagonal isometric matrices from orthonormal columns U spanning range C. Form
    T_l = Y' H_l Y/n.
The root term is exactly n sum_l <H_l,K(a,b)> T_l. Only these small symmetric augmented feature Grams are needed; individual T_l can be indefinite. They are not independent covariance matrices and must not be individually PSD-projected as if they were.

For storage, write C0 for C with its final column dropped, C0=U R by thin QR, R invertible. With E_ij=sqrt(2) sym(Y_i Y_j')/n as an edge of matrix-valued cross moments, the off-diagonal quotient is U' E=R^-T C0' E. The intermediate C' E is a signed incidence/divergence scatter: each size pair adds the same weighted cross to one class and subtracts it from the other. It has only r-1 independent class blocks. This identity avoids retaining an r by r array of feature matrices; a direct pair traversal and triangular solve have O(r² d²) arithmetic and O(r d²) matrix-state storage (excluding the public r² scalar factor/geometry). No fast Cauchy-product algorithm or native timing claimed. The diagnostic builds explicit dense basis matrices, not an optimized accumulator. Arbitrary signed factors and nearly degenerate numerical QR require their own outward precision/accuracy proof; these are exact real identities, not implementation instructions.

For augmented feature width d, D=d(d+1)/2, the root quotient requires (2r-1)D coordinates rather than r(r+1)D/2 symmetric-kernel coordinates or rd(rd+1)/2 full vectorized root Gram coordinates. For example d=4:

| r | full vectorized root | symmetric-kernel root | exact quotient |
|---:|---:|---:|---:|
|1|10|10|10|
|2|36|30|30|
|3|78|60|50|
|5|210|150|90|
|8|528|360|150|

The reduction is from quadratic to linear growth in the number of distinct sizes, not the total number of subgroups. Extra within/contrast matrices and counts are unchanged. Unlike polynomial surrogate moments this is exact for every admissible covariance parameter. For r=1 it is precisely the balanced-within-institution root scalar mode. When a random effect is publicly absent, merge identical coefficient modes or recompute the smaller span before encoding; zero true/fitted variance in a larger model does not itself make the larger release identical to its specialization.

## 4. Preserve the source energy geometry and all Gaussian likelihood contrasts

Treat the root mode initially as the single full vectorized scatter R0=vec(Y)vec(Y)'/n, with separate stacked feature and response fields. By orthogonality of the observation-space decomposition, the within, class contrast, and root trace energies for each normalized field sum to at most one. These modes have different matrix widths but the energy-simplex proof of ALG-076 is unchanged: each PSD Frobenius norm <=trace, and normalize each field's trace axis by its actual width (root widths r*p,r*q). The count/trace precision is identity plus the same count deficit, per-mode field difference and total field difference contrasts. Its squared row-*unit* contribution bound is 5, regardless of mode count. Here the protected unit is an entire institution, not an individual observation. The ordinary unstrengthened energy bound is already 5; the benefit of the extra trace contrasts is increased precision at no increase in that bound.

The T_l coordinates are exactly the orthogonal projection of R0 onto span(H_l) tensor Sym_d, with row-major vectorization. Indeed <H_l tensor B, R0>=<B,T_l> for every symmetric isometric feature basis B. The Frobenius norm of the retained root coordinates is at most ||R0||F. Crucially, the two stacked-field trace axes are retained: I_r is in the span of the diagonal H_l, and
    sum_(l diagonal) T_l = Y'Y/n.
Thus the root trace-energy contrasts and the other mode scalar factors remain unchanged. The source-strengthened squared contribution bound 5 survives the exact quotient. This is an ordinary orthogonal linear encoder plus the existing small scalar factor, not a new tensor mechanism. Public shape-specific factor selection, pooled ordinary modes, and their actual change geometry can follow ALG-076. The bound does not cover edits changing an institution's private shape by one person without a separate argument; triangle 2 sqrt(5) is safe when one whole institution contribution is replaced, not claimed sharp.

In ideal Gaussian arithmetic, the quotient measurement with this precision factor is exactly the projection of the full vectorized-root Gaussian experiment onto its retained coordinates. The full precision is identity on discarded directions, and acts nontrivially only on retained trace axes, so orthogonal projection commutes with the trace/count factor. Every linear likelihood contrast has identical joint decoded noise law. This is an exact workload-preserving dimension reduction, not a lower marginal noise variance for those contrasts. It does not reproduce discarded statistics with their private means; do not claim full experiment dominance or equivalence of an arbitrary PSD repair using discarded coordinates. A common decoder depending only on the quotient has the same distribution under both experiments. For r=1 and two nonzero modes, with the source domain and source decoder, the factor and law reduce to the source balanced random-intercept special case. Numerical lattice noise under arbitrary rotations is not law-equivalent in general; native numerical certification remains open.

## 5. Executed verification and stopping boundary

Actual local container execution, OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python check_unequal_nested_span.py, NumPy 2.3.5 and SciPy 1.17.0, seed 291155. Local git hash 424691ff18572d0760d740d239eb3988df8757d5 matches the committed file. 300 random shapes with r=1..5 distinct sizes sampled from 1..9, k_i=1..3, p=3,q=2 separate unit-ball blocks; half with literal intercept scaled by sqrt(2). Four arbitrary positive (a,b) per shape, 1200 dense comparisons. All assertions passed:
- maximum Gram discrepancy 8.752998326144734e-13;
- maximum logdet discrepancy 9.539036227579345e-13;
- maximum root kernel projection error 3.3306690738754696e-16;
- basis orthogonality discrepancy 8.881784197001252e-16;
- max observed strengthened encoded atom squared 4.5123595596143815; projection never increased root norm.

Additional 2000 matched Gaussian contrast checks (r=1,2,3,5,8, 20 full Gaussian draws and 20 public a,b pairs per r) compare the full raw symmetric root coordinate draw to its exact projection, including zero components. Max contrast discrepancy 1.5800694086465228e-12, projected covariance identity discrepancy 5.551115123125783e-16, trace residual zero. This is a diagnostic of the isotropic complement law and trace retention; it does not invoke actual OpenDP or estimate fitted utility. The analytical factor argument establishes the strengthened source-law statement. No new fitted-risk comparisons, timing, public-data evidence or claim of statistically competitive noncommuting reconstruction. Repair of signed modal matrices and conditioning of large shape families remain important obstacles; using a full-root PSD repair is a different reconstruction, not automatically preserved by this quotient.

The result shows that a natural noncommuting covariance composition need not force a full symmetric kernel basis. It is the first exact unequal-subgroup extension here that simultaneously retains unknown variance components and keeps the strong orthogonal-mode contribution bound. Next assess whether the reduced dictionary actually helps a relevant fit or whether a smaller exact population moment estimator is preferable at realistic privacy and institution counts. Do not require every model to use a common likelihood decoder. No agent assignment, branch-wide status poll, sibling branch or production change.
