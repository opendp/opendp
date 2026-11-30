# Constant-subspace GLS and partial whitening

Checkpoint 2026-11-29. Follow-up to WITHIN_BETWEEN. Common public equally spaced schedule, independent whole-person add/remove, combined trajectory Frobenius radius R, clipped time-constant intercept. Ideal Gaussian arithmetic; not a production privacy mechanism.

## Coordination at iteration start

Review SUGGESTIONS blob 9c86b72125785d9025ab141234179d42e5df9b77 and parent README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5 unchanged. Algebra CONNECTIONS blob 0d55f2e310fae703a96da44826f79d5f5a250cec adds ALG-010–013.
- ALG-010: adopted as a future exact replacement comparator for unrestricted diagonal kernel moments. Inapplicable as an exact oracle on actual centered and constant feature subspaces or noncommuting GLS kernels. Do not silently change person addition to replacement.
- ALG-011: deferred; fixed-marginal extensions on a shared commuting Gram stack are promising for lag-zero additional moments, not automatically for directed lag or nonlocal GLS cross blocks.
- ALG-012: noted corroboration; deferred use of two-ball innovation oracle to embedded-person hierarchical covariance. Avoid sampled numerical rank as a proof of exact identities.
- ALG-013: adopted as an audit requirement. Earlier local scripts study.py, selected.py, quotient.py use (A+A')/2 overall for isometric symmetric noise, hence diagonal variance 1 and off-diagonal .5, not the validation sibling's incorrect normalization. This inspection is not a rerun of those experiments. New script uses explicit orthonormal symmetric coordinate bases; verified basis orthogonality. Do not rely on superseded validation tables.
- ALG-003 and ALG-005 generalized to reusable constant-subspace GLS summaries in sections 1–2. XREV-014/015/021/025/026 remain relevant to selected blocks, physical bounds, actual covariance floors and held-out losses. No other disposition changes.

## 1. Known positive observation kernel

Write W centered, A=e a' with e=1/sqrt(T)*1, y unrestricted; ||W||F²+||a||²+||y||²<=R². Let B be a T-by-K public coefficient basis, D_k=diag(B[:,k]), Fw=[D_k W], Fa=[D_k A], and Q a public PSD inverse or estimating-equation kernel. Define

    C=I-ee'
    Lw=||C (Q elementwise (B B')) C||op
    Ly=||Q||op
    J=B' Q B/T
    V_kl=C D_k Q B[:,l]/sqrt(T)
    H_k=Q B[:,k]/sqrt(T).

Then the three blocks containing A have exact reconstructions

    AA = J tensor (sum_i a_i a_i')
    WA_kl = sum_i (W_i' V_kl) a_i'
    Ay_k = sum_i a_i (H_k' y_i).

Thus release small between Gram, cross summaries W' U a' (understood as outer products of the projected W coordinates and a), and y' V a' for orthonormal public bases U,V spanning the requisite kernel vectors. Equivalently retain W tensor a and y tensor a and apply the public linear decoder. Full temporal-coordinate summaries are convenient in simulations and may contain redundant directions; orthonormal projection onto an analytically established public span yields exactly the same decoded Gaussian law. No numerical rank threshold is a privacy certificate or exact algebra proof.

Normalize the WW block Fw' Q Fw by Lw and Wy block Fw' Q y by sqrt(Lw Ly) (omit identically zero blocks if denominator zero). Keep between Gram and the two cross summaries in their natural orthonormal units. Apply sqrt(2) scaling to every cross block. Put u=||W||F², v=||a||², z=||y||². Joint squared norm <=u²+v²+2uv+2uz+2vz <=R^4. Proof: the first WW and Wy estimates follow from ||Q^(1/2) Fw||F²<=Lw u and ||Q^(1/2)y||²<=Ly z; AA is a rank-one Gram; projected cross summaries have squared norm <=uv,vz by Bessel. Same joint combined-energy envelope as the pooled quotient. Pure A contact on the relaxed domain saturates. No separate composition for the three summaries. A literal fixed intercept needs its own affine analysis, and person changes inside an interacting institution require other stability arguments.

This is not claimed to dominate direct known-Q Gaussian on all decoded directions: the direct comparator normalizes feature Gram by Lx=||Q elementwise (B B')||op, so its variance may be smaller on some WA/Ay directions even as raw bound improves on others. Use an actual covariance comparison. For Q=I and Fourier, use compressed WW of SELECTED_PRECISION instead of direct expanded WW; the decoder reduces to WITHIN_BETWEEN (cross precision unchanged). For general Q this checkpoint uses direct expanded WW and Wy; it does not yet exploit the full known-Q lag and low-rank quotient.

## 2. Reusable constant-subspace moments for the entire AR(1) random-intercept family

For any public family Q(theta), the same AA moment works for all theta. The joint WA and Ay summaries can be projected onto the union of the spans of V_kl(theta), H_k(theta) without any sensitivity penalty; their energy bounds do not depend on the number of covariance candidates. This is not a claim about WW/Wy or the determinant.

Specialize to the parent's stationary AR(1) plus individual random intercept on common grid. Q(theta) is in the span of I, interior diagonal D, adjacent symmetric shift A, and rank-one corrections generated by endpoint/interior indicators (ee', ef'+fe', ff' in the parent's notation; distinguish those endpoint symbols from our normalized constant vector). Let B be real Fourier through frequency h, with m=2K-1 product modes, and T>4h. Let E be the span of the two endpoint coordinate vectors. Each Q(theta) B[:,l] lies in span(B)+E:
- Identity and interior mask preserve B up to endpoint corrections.
- A is the sum of cyclic shifts minus wraparound entries at the endpoints; cyclic shifts preserve Fourier span.
- All rank-one corrections have range in the span of constant and endpoint indicator, a subset of span(B)+E.

Therefore H(theta) lies in span(B)+E, dimension <=min(T,K+2). Multiplying by D_k gives Fourier product span plus E, and centering removes its constant direction. Consequently all V_kl(theta) lie in C(span(B_(2h))+E), dimension <=min(T-1,2K). Construct orthonormal bases analytically from these spaces, rather than an approximate numerical rank of sampled covariance candidates. For polynomials, shifts preserve degree away from the two boundaries and pointwise products double degree, so the same upper bounds apply (sampled full-rank polynomial basis with constant). For splines, shifted knots may enlarge the union; finite lag families remain manageable at fixed spline degree but no general bound for all irregular gaps is claimed.

Thus the entire common-schedule AR(1) random-intercept family needs at most

    b(b+1)/2 + min(T-1,2K)*d*b + min(T,K+2)*b

selected scalar coordinates for these three blocks, before further dependencies. For fixed d,b this is linear in K, not K², even though the WW likelihood correction can have genuinely quadratic rank. No dense pairwise temporal Gram for blocks involving the constant subspace. A private covariance parameter choice is postprocessing of these summaries, but a complete fit also needs WW/Wy (and yy/count/determinants if fitting likelihood). Shared institutional terms are not covered by independent-person additions; these linear summary vectors may serve as inputs to the parent's separate regularized scatter analysis.

## 3. Executed numerical checks and benchmark

Ran locally with NumPy 2.3.5, OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python gls_blocks.py. A separate 400-case diagnostic (seed 80151; T=12,32; h=1,2; 100 normalized random W,a,y per geometry) verified the three constant-subspace decoders against direct expanded GLS to max absolute error 2.22e-16 and checked the combined strategy squared norm <=1 (max sampled .554719). Explicit symmetric basis orthogonality max error 2.22e-16. These are floating-point diagnostics, not certified rounding. No new quantitative assertion about numerical rank.

Simulation seed 84107. T=32, d=2, b=3 including clipped intercept, K=3,5,9; phi=.5,.85; two covariate processes (independent time points or stationary AR(.85)); n=128,1024; rho=.5,4; eight paired datasets per setting, 48 configurations, 384 datasets and 1536 private fits. Same generating Fourier functions across K, harmonics 0,1,3. Residual marginal SD .5, individual random intercept SD .35. Combined scalar person clipping R=3 sqrt(T), public penalty .005*n*T times first derivative frequency squares. True Q inverse of R_phi+.49*11', normalized by trace(Q)/T for comparable overall penalty scale; even then effective smoothing differs by kernel. Partial whitening fixed publicly at .75 I+.25 Q (known true covariance information, no private tuning). Held-out independent 128-person design per dataset, mean prediction target. No variance parameter estimation, institutional effects, count release or inference.

Four methods:
- Pooled Fourier within/between quotient + boosted precision from WITHIN_BETWEEN; uses compressed WW and equivalent full temporal summary lifts for WA/Ay.
- Direct known-shape GLS, selected expanded Gram/cross normalization from SELECTED_PRECISION.
- Block-structured known-shape GLS, section 1.
- Block-structured partial whitening, same section 1 applied to blended Q.

Dense exact G,c are computed for each candidate and Gaussian noise is sampled in decoded coordinates via explicit linear factors, which is distributionally equivalent to the ideal strategy release. This is not a compact accumulator performance benchmark. No rank reduction of the full temporal WA/Ay summary arrays in code. For each strategy compute public one-sided matrix Gaussian variance proxy ||sum_j E_j²||op and floor sqrt(2 log(p/.05) times proxy), scaled by R²/sqrt(2rho); applied to penalized Gram. Actual fit error includes this floor bias. Same datasets and held-out design, independent mechanism noise draws. Nonprivate comparison uses respective kernel and same penalty with negligible floor.

Median configuration-level mean ratios versus strengthened pooled:

| Strategy | Integrated coefficient error | Held-out prediction | Perturbation vs own nonprivate fit |
|---|---:|---:|---:|
| Direct GLS | 4.22236 | 3.14813 | 15.63709 |
| Structured GLS | 3.68966 | 2.78207 | 13.28807 |
| Partial whitening | 1.33609 | 1.27978 | 1.95394 |

Structured/direct GLS median ratios .92717, .91168, .90655; wins 47/48,48/48,47/48 respectively. Neither GLS wins a configuration against pooled on those three metrics. Partial whitening wins one held-out prediction configuration and zero integrated or perturbation configurations. Median nonprivate GLS/OLS integrated error ratio .99825 (wins 26/48); nonprivate partial/OLS .99644 (47/48). Thus nonprivate gains in these settings are already limited, and privacy perturbation plus spectral floor overwhelms them. Perturbation compares different noiseless estimators across kernels, so it is descriptive, not same-target dominance.

Important negative-result scope: WW and Wy for GLS remain direct expanded blocks while pooled WW is compressed. In particular partial whitening strategy does not continuously approach the pooled strategy as its blend coefficient goes to zero; no conclusion that all partial whitening is inferior. A split diagonal-plus-correction strategy or a known-Q projection could change the results. Floor choices may matter strongly. This is synthetic evidence, not general GLS inferiority. No external software validation, real data, unknown covariance fit, objective perturbation or local regression comparison yet.

## 4. Reusable findings / frontier

VC-010: Known-Q constant-subspace selected GLS block representation, with joint normalized combined-energy certificate and arbitrary public span projection. WA/Ay may be accumulated as projected trajectory/constant outer products rather than expanded feature Gram. See section 1. For all public covariance candidates the same summary moment is reusable.
VC-011: Exact O(K) temporal span for WA and Ay across stationary AR(1) random-intercept family on common regular grid, via Fourier shifts or polynomial shifts plus endpoint corrections. AA needs no temporal copy. Section 2. Does not compress WW's nonlocal correction and does not prove interacting-institution stability.
VC-012: Negative empirical result: block-structured known GLS modestly improves direct GLS but not strengthened pooled; partial whitening also loses under direct WW. Section 3. Prioritize efficient statistical estimands and clipping/conditioning over richer covariance dictionaries.

Next: develop diagonal-plus-correction partial GLS with actual matched noise geometry if justified; prioritize compact residual covariance moments and private pilot/direct GLS comparison with pooled, plus reusable smoothing selection. For pilot fitting, release residual lag moments on bounded person residuals after a DP fit (adaptive composition), and compare with reusable joint moment alternatives; do not condition on a nonprivate pilot. No production edits, other branch changes, issues or PRs.
