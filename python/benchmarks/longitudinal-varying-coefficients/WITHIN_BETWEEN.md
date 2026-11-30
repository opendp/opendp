# Within/between quotient and free block precision

Checkpoint 2026-11-29. Follow-up to SELECTED_PRECISION. Whole-person add/remove, common public schedule, combined Frobenius energy, clipped intercept as a time-constant column. Ideal arithmetic. This is not a native privacy mechanism.

## Coordination at iteration start

Checked review SUGGESTIONS blob 9c86b72125785d9025ab141234179d42e5df9b77, algebra CONNECTIONS blob 1560a7ff4cfccbc10ecd611a7ff15e88c4b526e6 and parent README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5. No new IDs or newly indexed parent checkpoints. ALG-003 generalized to constant-subspace cross-block precision by Bessel rather than a positive atom assumption on cross terms; ALG-005 generalized to the actual within/between quotient. XREV-014/015 adopted as selected-block geometry guidance, but separate product balls need a different calibration. ALG-002 deferred for trace-specific nonlocal workloads; the centered bound below uses only ordinary copy precision. XREV-021/025/026 adopted in the matched-privacy, held-out loss comparison; no physical-radius sweep or public dataset yet. All other dispositions in COORDINATION remain unchanged.

## 1. Exact quotient and block-specific calibration

Let W in R^(T*d) have 1'W=0, A=e a' in R^(T*b) with e=1/sqrt(T)*1, y unrestricted. A contains all between-person predictors and optionally the intercept. Independent unit-local preprocessing gives ||W||F²+||A||F²+||y||²<=R². A single scalar trajectory clipping preserves the subspace identities; independent stable block clipping can also preserve them but has a different energy contract. Use the real Fourier B through h, K=2h+1, T>4h, U=B_(2h)/sqrt(T), m=2K-1, V=U[:,:K]. Define L_j=B' diag(U_j) B.

Retain WW for all m modes, WA for m-1 nonconstant modes, AA for only constant mode, Wy and Ay for K modes. WA constant is zero by centering; AA nonconstant is zero by orthogonality to 1. AA expanded Gram is I_K tensor sum a a'. No approximation. The number of ordinary isometric selected coordinates is

    m*d*(d+1)/2 + (m-1)*d*b + b*(b+1)/2 + K*(d+b).

For d=2,b=3,K=9, this is 198, vs 300 in prior cross-boosted representation and 1080 in dense selected Gram/cross. For K=3, 60 vs 90. Intercept assumed clipped and private here, not a fixed public count coordinate. A fixed intercept needs affine/count-specific treatment. No yy required for slope-only fitting.

Use copy precision in units 2rho/R^4 and cross coordinates scaled by sqrt(2). The earlier SELECTED_PRECISION cross-boosted baseline uses w_j=T*(K-|f_j|)/K² for Gram and T/K for cross. Retain WW precision and Wy precision unchanged. Set WA, AA and Ay precision to T on each retained mode.

Proof: let u=||W||F², v=||A||F²=||a||², z=||y||². Gram WW weighted contribution <=u² by unit leverage; Wy <=u*z by unit cross leverage (before factor 2), as previously. For any orthonormal subset U_j,

    W' diag(U_j) A = (W' U_j) a'/sqrt(T),
    T sum_j ||W' diag(U_j) A||F² <= u*v,
    T ||A' diag(U_0) A||F² = v²,
    T sum_j ||A' diag(V_j) y||² <= v*z.

Bessel proves the two inequalities. Consequently total squared information norm <=u²+v²+2uv+2uz+2vz <= (u+v+z)² <=R^4. This is a single joint mechanism, not five composed budgets. Sharp on the relaxed domain allowing arbitrary A and W=y=0, since pure A saturates. If a literal fixed intercept or raw trajectory domain prevents that witness, the certificate remains safe, not necessarily sharp. The quotient and amplification jointly covariance-dominate the prior experiment on decoded moments; no universal nonlinear-fit dominance.

WA gains T/w_j=K²/(K-|f_j|), AA and Ay gain K, others unchanged. Compared with an already quotiented baseline these are genuine precision improvements, not savings from deleting zero coordinates. More generally any block constant on a public observation subspace has a cross sensitivity governed by the restriction of the observation kernels to that subspace; for a one-dimensional constant subspace this proof is particularly simple. For arbitrary e and general kernels L_j, the cross bound is ||[L_1 e,...,L_m e]||op² ||W||F²||a||², with weighted linear combinations included in the columns. Restrict to C W=W by replacing the columns with C L_j e (transpose as needed for directed kernels). This gives an exact bilinear block radius on the independent full subspace balls, attained by rank-one W and any a direction. It covers known GLS kernels as well as diagonal ones; joint attainability across different blocks is not guaranteed. For multiple constant-like directions, do not extrapolate the one-dimensional exact formula.

For separate normalized block bounds u<=Uw, v<=Ua, z<=Uy, the same proof gives the safe squared radius Uw²+Ua²+2UwUa+2UwUy+2UaUy with the stated precision, rather than R^4 unless the total cap is also enforced. This follows by monotonicity; no sharpness asserted. Restore physical units after normalization.

## 2. A small certified gain from centering alone

For WW with arbitrary public diagonal-copy factor, let c_t denote the encoded row of U, Hmax=max ||c_t||², and kappa=max(0,max_(t!=s) <c_t,c_s>/Hmax). If Hmax=0 the query is zero. For any W with centered columns, ||W_t||² <= (1-1/T)||W||F² by Cauchy-Schwarz on the other rows. Thus normalized row energies p_t sum to one and are bounded by c=1-1/T. For T>=2 the capped simplex has max sum p_t²=c²+(1-c)². Expanding the squared moment norm, tr(P_t P_s) lies in [0,||W_t||²||W_s||²] for the rank-one PSD row atoms P_t. Therefore

    ||encoded WW||² <= Hmax * [kappa+(1-kappa)*(c²+(1-c)²)] * ||W||F^4.

This improves the unconstrained leverage certificate when kappa<1, without solving a quartic rank-one oracle. It is not claimed sharp. With centered support of size <=s (zeros outside), replace T by s in c, for s>=2; support 0 or 1 implies W=0. Centering a partially observed trajectory and filling zeros must actually preserve this zero-sum property. Row caps can further limit p_t for fixed energy, but do not substitute a private energy for the public global bound.

For Fourier projected-dense weights and T=32, squared radius factors are .9984587469, .9954702496, .9859446072 at K=3,5,9. Small gains: prioritize block amplification rather than extra centered optimization here. 6000 randomized normalized trajectories (2000 per K, seed 16922, independent block energy fractions from Dirichlet(.3,.3,.3)) checked both full amplified bound and this centered WW bound in NumPy; all passed. These are diagnostics, not proof or exhaustive extrema. Exact pure-A contacts follow algebraically. Centered WW gain not used in empirical comparison.

## 3. Executed matched study

Run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python quotient.py. Seed 40872; T=32, d=2, b=3 including clipped intercept, K=3,5,9, n=128,512,2048, rho=.5,4, 12 replicates per configuration: 216 datasets, 648 private fits. AR(.7) marginal SD .5, individual random intercept SD .35, common truth with Fourier modes 0,1,3 across K. Combined clipping R=3 sqrt(T), scalar person-local clip, same fit target for all methods. Public first-derivative penalty .005*n*T in frequency units. All rho for coefficients. Held-out independent 128-person design per dataset, prediction against true conditional mean. No private test data. No variance-component or institutional estimation. Exact quotient and Gram recovery checked on every dataset.

Compare (a) prior cross-boosted strategy with full feature blocks; (b) remove zero coordinates only; (c) quotient plus block precision boost. Same Gaussian draws for every method conditional on dataset. Actual Gram matrix-series variance proxy recomputed for each using independent symmetric WW/AA and rectangular WA noise; one-sided floor scale sqrt(2 variance log(p/.05)). The floor applies to penalized Gram; not a statistical confidence guarantee. Full Fourier coefficient error includes .0625 approximation error for K=3,5; privacy perturbation relative to same noiseless clipped penalized fit. Integrated within and between losses separated (between includes intercept).

Median configuration-level mean loss ratios to (a):

| Method | Integrated | Held-out prediction | Privacy perturbation | Within | Between/intercept |
|---|---:|---:|---:|---:|---:|
| Quotient only | .989621 | .990409 | .958279 | .998823 | .982420 |
| Quotient + boost | .802174 | .845740 | .385903 | .976615 | .529593 |

Quotient alone wins 16/18 integrated, 17/18 prediction and perturbation. Boost wins all 18 integrated, prediction, perturbation and between; within wins 16/18. Versus quotient alone the boost median ratios are .807475, .854829, .421191, .981773, .572825 respectively. For K=9,n=512,rho=4 integrated MSEs .051352, .050394, .018531. The substantial gain is from block-specific calibration, not just throwing away zeros; most gain lies in between/intercept estimation. No general dominance of nonlinear fits, no claim that these baselines exhaust optimal Gaussian designs. No comparisons against direct objective perturbation, real data or separate-radius estimators yet.

## 4. Reusable results

VC-007: Exact selected within/between quotient and K-fold or greater free precision for constant-subspace blocks, with a joint combined-energy certificate. General cross-block sensitivity for one-dimensional public temporal subspace reduces to an operator norm of projected kernel vectors. Relevant to panel/event studies, time-varying random effects and algebra synthesis. See section 1. Distinguish fixed intercepts from clipped time-constant features.
VC-008: Centered positive-atom copy precision refinement from row-energy cap and off-diagonal coefficient coherence. Applies to arbitrary diagonal copy factors with a public centering/support constraint; not a sharp general oracle. Section 2.
VC-009: Empirical separation of exact quotient savings from calibration savings; deleting redundant directions alone had little estimator benefit in this experiment, whereas block-aware precision mattered. Section 3. This qualifies representation-rank-based utility arguments.

Next: use constant-subspace kernel-vector bounds for known GLS, then selected residual lag and private pilot GLS; investigate smoothing selection with independent validation or an explicitly corrected noisy criterion. Keep covariance calibration tied to the actual energy contract and compare alternative estimators before production. No changes to sibling branches, production code, issues or PRs.
