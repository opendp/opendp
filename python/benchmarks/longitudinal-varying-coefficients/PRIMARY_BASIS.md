# Primary Stage B clipped-basis moment contract

2026-11-29. Independent compatibility deliverable for XREV-028, useful to TASK-009/010; completed TASK-003 remains closed at its scoped level. Ideal arithmetic research. No new statistical fit benchmark or production API. This note supplies a concrete fixture rather than a generic temporal kernel framework.

## Coordination and scope

Inspected at iteration start ASSIGNMENTS blob e5838989218eed7e24eaa60b04ef45390926d0a0, CONNECTIONS blob d92a67ae0bcc648cddcd985bb73ac72491acca57, review SUGGESTIONS blob e7e498c69838cec6d0bd23796820f227a35aeb5a, parent INTEGRATED_MODELS blob 35dbefd02f0ccabcd66a4b9b5336d85923894f25. TASK-001–006 are scoped completed, TASK-007–010 active; TASK-009/010 target other branches. No mandatory new assignment here.
- XREV-027 adopted: selected local encoding, no second framework.
- XREV-028 adopted and locally addressed by sections 1–4 and primary_basis.py: actual primary Stage B clipping, fixed intercept, count, temporal shared energy, selected Gram, directed lags and nonzero skew test.
- XREV-029 acknowledged, deferred to the grouped-pair workers; this is a purely additive person contribution. Do not transfer the person-local radius to an interacting institution statistic.
- XREV-030 adopted as a stopping principle: no repeated covariance allocation or fit benchmark without a new utility target.
- XREV-031 adopted: section 5 separates ideal arithmetic from the actual adjacent error budget and range assumptions. Not a certified floating-point implementation.
- ALG-030 adopted: mean-null pair annihilation loses intercept-related covariance directions in generic distinct-mean Stage B. Clipping mean design does not establish a new raw Gaussian identification model.
- ALG-031 noted, deferred to TASK-009 as optional mixed-triple alternative. This branch does not implement tuples or duplicate their statistical investigation.
- ALG-032 adopted: stable person-local selected moments and normalized group pair accumulation are distinct operations. No new primitive proposal.

## 1. Actual primary clipping domain (not HIERARCHICAL_MEAN's alternate)

T=8 public visits in regular order, B=(1,b), b_t=(t-3.5)/sqrt(5.25). Thus 1'b=0 and b'b=T. Exogenous group memberships, all old persons unchanged on adding/removing a complete person; cap N=8 persons per institution with no displacement. The mean encoding does not need institution keys. Independence of institutions is a statistical assumption only. Raw x,y and occupancy private. Compute raw w=x-mean(x)1 and a=sqrt(T) mean(x), then

    Z_raw=[b,w,w*b,a*1/sqrt(T),a*b/sqrt(T),y].
    r²=R²-T, f=min(1,r/||Z_raw||F), Z=f Z_raw, A=[1,Z].

R is public, either 2.5 sqrt(T) or 4 sqrt(T) as in BENCHMARK_LADDER. R>=sqrt(T); this normalized codec requires r>0. For r=0 there is only the fixed intercept/count, a degenerate separate case. ||A||F<=R, ||Z||F<=r. The time column is PRIVATE after clipping because f depends on x,y, even though its shape b is public. Both time-varying mean covariates and y are clipped by the same f. Do not reserve a second public-column energy T, and do not decode time-time Gram as T times person count. Raw private random loading [1,tanh(x)] is a separate person-local field for the covariance workers; this mean proof neither uses nor privatizes it. The raw exogenous model and clipped working target generally differ. In particular the fixed intercept is not clipped, so clipping does not preserve the raw mean equation.

## 2. Exact 20-coordinate affine/count codec

Index the six private columns 0: time, 1: W0, 2: W1, 3: B0, 4: B1, 5: y. Let G=Z'Z/r². In exact arithmetic:
- G03=G13=G34=0 (centering and b orthogonality).
- G14=G23 (same pointwise product).
- G33=G44 (equal time-basis energy).

Use the orthonormal symmetric Frobenius basis E_j of the 16-dimensional linear subspace specified by these five independent identities: for each group of equal upper-triangular entries, put ones in that group and its transposes and divide the resulting matrix by its Frobenius norm. Omit zero groups. Ordinary off-diagonal singleton factors are 1/sqrt(2); repeated off-diagonal pairs have entries 1/2. Repeated diagonals have entries 1/sqrt(2). These factors, not unweighted unique entries, are isometric. This is a valid exact quotient; no claim that every vector in that linear subspace is achievable or that 20 is minimal over all representations.

Let e=1/sqrt(T) times the constant vector. Only the W1, B0 and y components of Z'e can be nonzero. Encode the person by

    q_j=<E_j,G> (16)
    l=(Z'e/r)[2,3,5] (3)
    d=tr(G), deficit=1-d (1).

The exact sum decodes to private Gram r² sum_j q_j E_j, cross with fixed intercept sqrt(T) r l in the three indicated entries, and intercept-intercept T n with n=sum deficits+sum_j q_j tr(E_j). This includes yy, enabling the pooled quadratic objective. Count is not supplied or inferred from an external private statistic. With ideal coordinate SD s, the decoded count variance is 7 s², since ||I_6||F²=6 and I_6 belongs to the quotient; covariance with each q_j is s² tr(E_j), and l is independent of those coordinates. This is not an independent noisy count. Other covariance follows from the full linear decode. No claim of covariance dominance over direct Gram or workload-specific precision designs.

Joint add/remove squared sensitivity <=2: 0<=d<=1, ||q||²=||G||F²<=d² and ||l||²<=d by Bessel. Hence d²+d+(1-d)²<=2. This is sharp as a supremum even on the exact primary radial clipping image: take raw x=0, y=M 1, M->infinity. Then f->0, Z tends to a sole response column r e, giving d->1, q norm and l norm ->1. The finite raw inputs do not need to attain the limit. Independent ideal Gaussian SD 1/sqrt(rho_mean) is sufficient for person addition. Use no extra composition for the fixed intercept or count. Relative to the dense augmented Gram's 28 scalar entries, this is a reduction to 20 exact strategy coordinates including count, not a claim of automatic fit improvement. For coefficient-only objectives other selected representations may be better.

## 3. Directed lag contractions and a safe lag-stack radius

Use unexpanded row vector X_t=(1,f,f w_t,f a/sqrt(T),f y_t), a stable person-local quantity. Its energy is <=R²: replacing f b by f 1 preserves energy and dropping the W1/B1 columns cannot increase it. Each augmented expanded column A_tk is one of these five columns times 1 or b_t. On a directed noncyclic lag h>0, the expanded product weight is b_t^p b_(t-h)^q, p,q in {0,1}. Since b_(t-h)=b_t-h/sqrt(5.25), its sampled span is contained in degree <=2 polynomials on the valid pairs. Take a public orthonormal basis U_h of this restricted span (at most three columns); do not use global cyclic wraparound. Release candidate

    M_j(h)=sum_(t=h)^(T-1) U_h[t,j] X_t X_(t-h)'.

It reconstructs the full expanded directed lag Gram A[h:]' A[:-h] by contracting with public product expansion coefficients. Reverse lag is its transpose. The orientation matters: raw x=(1,-1,0,...,0), y=0 yields the intercept-to-W0 lag-one entries 0 and -1 in opposite directions (f=1 at the larger R). A symmetric lag-only codec loses this difference; directed cross terms cannot silently be replaced with their symmetric parts.

A safe single-lag addition radius for the entire unexpanded Frobenius-isometric rectangular stack is R²/2. By orthonormal projection in the pair-time index,

    sum_j ||M_j||F² <= sum_(t=h)^(T-1) ||X_t||² ||X_(t-h)||².

The lag graph is a disjoint union of paths, hence bipartite; write total energies in its two color classes u,v (include isolated vertices in either class). The edge sum is <=u v<=(u+v)²/4<=R^4/4. This certificate applies to the full directed matrix entries in ordinary Euclidean/Frobenius coordinates, not symmetric svec. It is safe on the actual structured domain, not asserted sharp on that domain. More generally any public bipartite simple pair graph with no duplicate edges gives the same energy argument before orthonormal projection. Different h may use separate or joint calibration, e.g. concatenated p lags has safe squared radius p R^4/4. This lag query is OPTIONAL and not part of the 20-coordinate release; no claim of free lag privacy or complete covariance inference. It is a reusable exact linear contraction with public schedule; irregular or missing visit patterns need separate domains and kernels.

## 4. Executed shared fixture

Run OPENBLAS_NUM_THREADS=1 python primary_basis.py. Executed locally in NumPy, seed 91127. For each of the two primary benchmark R values, 1000 randomly generated person trajectories with varied scales (2000 total, 1138 clipped), and h=1,2 (4000 directed-lag checks). Both public basis orthogonality and exact mean identities are tested by reconstruction, including private count; check norm cap, contribution squared radius <=2 and each lag stack radius <=R²/2. Also checked accumulation of 1000 strategies and independent dense Gram sum at each R. Results:
- maximum normalized mean contribution squared norm 1.4569334710; limiting response-only witness 1.9999999999999996;
- max single mean Gram/count absolute discrepancy 2.132e-14;
- max directed lag reconstruction discrepancy 5.685e-14;
- max summed Gram/count discrepancy 6.549e-11;
- minimum clip scale .1466184591;
- skew witness lag entries approximately 0 and -1, as predicted.

These are deterministic seeded floating-point diagnostics of the algebra, not certified rounding, actual DP execution, statistical risk or a common Stage B fit. No covariance simulation duplicated, no oracle comparisons made. Exact proof does not rely on numerical ranks or randomized witnesses. The fixture uses public orthonormal QR on fixed low-degree basis to exercise contraction; a production basis requires its own representation/numerical guarantee.

## 5. Numerical and transport boundary (XREV-031)

All normalized q,l and deficit coordinates are in [-1,1] (deficit [0,1]); sum over n people has absolute coordinate magnitude <=n. Physical decoded bounds follow from r², sqrt(T)r and T count scale; no public global person-count cap in primary statistical specification. Occupancy cap N limits one institution, not total accumulated range. If an exact person-local encoder were rounded deterministically to a public lattice of step eps>0, each coordinate's error would be <=eps/2. An exact integer accumulator storing sums of rounded coordinates would require signed range at least n_max ceil(1/eps+1/2) for a public maximum n_max (or arbitrary precision). Under stable person addition, only the new rounded contribution changes. Thus actual encoded change norm is <=sqrt(2)+sqrt(20) eps/2, not a bound growing with all old persons' rounding errors. Decoded aggregate approximation error can grow with n; count errors in particular accumulate along the correlated trace/deficit direction. This is a conditional construction, not a proposed production path. More generally a proven uniform per-person local error <=delta gives addition bound sqrt(2)+delta for exact additive accumulation; if old terms change through floating-point reduction order, that reasoning is invalid. Clipping, orthonormal factors, preprocessing and encoding errors have not been bounded here, and a final nextafter on ideal sensitivity is insufficient. A production proof must also account for finite range and actual sampler output/noise law. No certified native Gaussian or inference assertion.

## 6. Reusable handoff

VC-025: Exact primary Stage B selected mean quotient with one literal fixed intercept and privately clipped time basis, 20 normalized coordinates and sharp squared addition radius 2 including private count. See sections 1–2. This fills the domain mismatch in INTEGRATED_MODELS without changing clipping or requiring two fixed public columns. TASK-010 may choose it as a mean-only candidate, not a proven utility improvement.
VC-026: Directed lag polynomial contraction fixture on the same actual primary domain, explicit nonzero skew witness and single-lag safe bipartite-energy radius R²/2 for the orthonormal unexpanded directed stack. Section 3. May inform reviewer XREV-028 and panel/time-series consumers.
VC-027: Conditional per-person quantization-error accounting for exact additive accumulation; explicit global range issue distinct from occupancy cap, and separation of diagnostics from certified numerics. Section 5.

XREV-028 is addressed at the mathematical fixture level; reviewer decides implementation scope. TASK-003 stays complete; no new obligation for TASK-009/010 to benchmark this codec. No more tuning without a concrete statistical target. No sibling changes, production code, PR or issue.
