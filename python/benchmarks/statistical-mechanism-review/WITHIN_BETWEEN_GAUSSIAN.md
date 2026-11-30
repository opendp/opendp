# Joint within/between scatter: full-block correlated Gaussian precision

2026-11-29. Ideal arithmetic. This is about unnormalized pooled scatter under individual row addition/removal, not balanced normalized group statistics, private group release, or fixed-membership row replacement. No production code or empirical model-utility claims.

## 1. Two simultaneously bounded matrix modes

Each row z lies in the radius-R Euclidean ball; observation weight w is in [0,1]. Existing group mass m and mean mu. Define unnormalized pooled within scatter W, between scatter B=sum_g mass_g mu_g mu_g^T, and T=W+B (raw weighted Gram). Group labels are not output. One insertion into an existing group changes the matrices by

    Delta T = w zz^T,
    Delta W = w a (z-mu)(z-mu)^T, a=m/(m+w) in [0,1],
    Delta B = Delta T - Delta W.

For an empty group use a=0 and any bounded mu; w=0 changes nothing. Removal reverses the corresponding insertion. The standalone Frobenius sensitivities are 4R² and 3R² for W and B, respectively. The latter follows by convex interpolation in a between zz^T and z mu^T+mu z^T-mu mu^T; each outer product is bounded by R². Both suprema are attained in the limit of a large group with all old rows antipodal to the new unit-radius row.

The central inequality is

    ||Delta T||_F <= R²,
    ||Delta W/2 - Delta T||_F <= R².                 (1)

The first is immediate. For the second, normalize R=1,w=1 and use convexity in a to check a=0,1. At a=1, write u=||z||²,v=||mu||²,t=<z,mu>. Direct expansion yields

    ||(z-mu)(z-mu)^T/2-zz^T||_F²
      = u² + (v-u)(3u+v-4t)/4.

If v<=u the bracket is nonnegative because 3u+v-4sqrt(uv)=(sqrt(u)-sqrt(v))(3sqrt(u)-sqrt(v)); the expression is <=u². If v>=u, the bracket is at most 5u+3v<=4(1+u), using 4sqrt(uv)<=2(u+v) and u,v<=1. The expression is then at most u²+(1-u)(1+u)=1. Scaling restores R² and w.

Consequently set U=W/4 and V=B+3W/4=T-U. For every r in (-1,1), the squared encoded change

    Q_r = ||Delta U||²+||Delta V||²+2r <Delta U,Delta V>
        = (1+r)/2 ||Delta T||²
          +(1-r)/2 ||Delta W/2-Delta T||²

is bounded by R^4. It is exact: new singleton group gives (Delta U,Delta V)=(0,zz^T) at unit radius; an arbitrarily large antipodal old group gives (zz^T,0) in the limit. Both endpoints are valid without a public group-size cap. The upper bound remains valid with a cap, but the second witness need not be attainable. Group creation must be allowed for the first witness. No assumption on independence of group labels and numerical rows.

The inverse transform is W=4U, B=V-3U. The resulting covariance in every isometric symmetric-matrix coordinate is

    Sigma_r = [R^4/(2 rho)] L [[1,r],[r,1]]^-1 L^T,
    L = [[4,0],[-3,1]].

Equivalently the encoder emits sqrt((1+r)/2)*T and sqrt((1-r)/2)*(W/2-T). There is no extra dimension and no need to sample correlated noise directly. Use ordinary Gaussian noise and inverse linear decoding. For row edit bound d_in, the triangle bound multiplies encoded sensitivity by d_in (and variance by d_in²); fixed-size row replacement is two edits, not one. This is not an exact replacement claim. Group pooling may align changes, so no square-root-in-number-of-groups claim.

## 2. Exact Pareto frontier within copy-isotropic precision, and a stronger maximality claim

Allow an arbitrary positive-definite 2x2 precision on (U,V), tensored with the identity on all isometric Gram coordinates. Normalize sensitivity budget to R^4. The two contact modes above require both diagonal entries of precision <=1. Increase each to 1, leaving the off-diagonal unchanged. This is a PSD increase, remains positive definite, and the resulting precision has off-diagonal r with |r|<1. By (1) every such matrix is feasible. Thus the family Q_r is the entire Pareto frontier within copy-isotropic precision, not a hand-selected sufficient subset.

Moreover for the single Euclidean-ball domain each Q_r is Pareto maximal even against arbitrary PSD precision increments on the full query space: the two contact families include every rank-one projector in each mode, and span the direct sum of two symmetric-matrix spaces. A feasible precision increment must annihilate each contact, hence is zero. This does not establish workload optimality against arbitrary anisotropic precision; trace/traceless or directional loss choices can yield incomparable covariances. For separately bounded product blocks the contact span may miss individual trace contrasts; see section 3.

For any positive-definite public copy workload M on (W,B), let M'=L^T M L, A=tr(M'), b=M'01. The variance objective, omitting the common scale and number of coordinates, is (A-2 b r)/(1-r²). Differentiation yields its unique minimizing correlation

    r = 2 b/(A+sqrt(A²-4 b²)).

The same expression handles single-block marginal objectives here; for a general PSD M the optimum can be an endpoint limit if A=2|b|. For equal squared Frobenius error M=I, r=-.11696311977549421, marginal variances 16.22192192 and 9.42718872 in units R^4/(2rho). For within-only utility r=0 gives 16 and 10; for between-only utility r=-1/3 gives 18 and 9. Compare standalone 16 and 9, or independent joint release at equal block precision and exact squared sensitivity 25, giving 25 and 25. Negative noise correlation is essential: the extremal within/between changes are antiparallel. Total raw Gram noise must be assessed using this covariance, not by adding marginal variances.

The r=0 design is also an exact optimal fixed-marginal extension of the standalone within release in PSD order on a full Euclidean ball: in (U,V) coordinates the baseline U marginal is identity in normalized covariance units; all (U-contact,0) force conditional correlation coefficient zero by the fixed-marginal criterion from gaussian-information-extensions. The V-only contacts then force conditional covariance at least identity by the rank-one constraints only in the sense of feasible precision on each projector; for arbitrary anisotropic Gram covariance these constraints do not force covariance >=I. Thus the strongest statement justified here is Pareto maximality in the full space and exact fixed-marginal optimum within copy-isotropic covariance, not a unique PSD-smallest arbitrary covariance. Analogous qualification applies to between-prioritized release. No need to release the second statistic if no downstream consumer needs it.

## 3. Product-ball extension and selected blocks

The same result transfers without a joint-ball relaxation to the actual numerical feature/target/instrument product geometry. Normalize each block independently to unit radius. For any selected Gram or cross-product block ij, use its Frobenius precision h_ij (with a symmetric full Gram convention giving off-diagonal block precision two). The two modes in (1) now have per-block norm <=1, including rectangular blocks. The diagonal block claim follows from the proof above.

For i!=j, at a=1 the second mode is

    [z_i,mu_i] J [z_j,mu_j]^T,
    J = [[-1,-1],[-1,1]]/2.

The squared Frobenius norm is convex separately in each of the four vectors (the expression is affine in each). Maximize at all four unit spheres. Write P_i=[[1,t_i],[t_i,1]] for the 2x2 row Gram of z_i,mu_i. Then J^T P_i J=diag((1+t_i)/2,(1-t_i)/2), so the squared norm tr(J^T P_i J P_j)=1. This includes scalar dimensions. For a=0 the mode is the negative raw cross-product, also bounded by one. Convexity in a completes the proof, and diagonal extraction is a contraction.

It follows that the exact sensitivity of Q_r with selected weighted blocks is sqrt(K), K=sum_ij h_ij, with both contacts attained in the closure by new groups or antipodal groups with every block of unit norm. For diagonal-only extraction use coordinate-unit vectors. This recovers the full separate-X/y Gram baseline K=4 and the selected regression workload (feature Gram weight 1, cross-product weight 2) K=3. No target Gram is needed for the latter. The same covariance formulas apply with R^4 replaced by K and original unit restoration by the decoder. If different relative precision allocations are chosen, the optimum is only within the family using those same within/between block weights.

There is a further compatible scalar improvement: since T is an ordinary additive product-ball Gram, use the existing trace/energy contrast encoding on T whenever independently certified at unchanged insertion radius. For full separate X/y Gram,

    ||Delta T||² + 3(tr Delta T_xx - tr Delta T_yy)² <=4

in normalized units (convex corners of (u+v)²+3(u-v)²<=4). Therefore add precision 3(1+r)/2 on the corresponding raw-energy contrast to Q_r without increasing sensitivity. This does not transfer to the signed second mode by mere analogy, nor does it establish full Pareto maximality on the product-ball space. For selected Gram+cross only, the response Gram/energy is absent; do not release it merely to use this enhancement.

## 4. Scope against balanced group and fixed-membership research

Reopened wishart-literature-benchmarks f8f11a21cf879499f1197b40c73f939349f72bdb, gaussian-mixed-effects REPLACEMENT.md, ROW_REPLACEMENT.md, USER_ADDITION.md, UNEQUAL.md, UNBOUNDED.md and earlier README. The existing balanced group-addition full augmented workload has a spanning-contact certificate for its scalar precision: no additional PSD precision is possible there. Repeated rotational representations nevertheless permit incomparable block-correlated allocations for different public workloads. Fixed-membership row replacement already has a free raw-Gram correlation proved in ROW_REPLACEMENT.md; it is a different geometry from this note. Do not replace it or transfer the unnormalized formula to the normalized balanced or variable-size likelihood workloads.

Reopened opendp-models main 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa, _moments/_grouped.py and panel/__init__.py. Current unnormalized joint full scatter uses independent blocks (sqrt(8²+6²)=10). The actual fixed-effects and between-effects estimators select only one scatter (regression=True) with tighter selected workload and do not benefit from adding an unneeded second scatter. The balanced RandomInterceptRegressor uses normalized group contributions; not covered. A concrete future joint consumer is a model that needs within, between and raw moment comparisons, e.g. a public blend of within and between quadratic objectives, or reuse of the same private grouped statistics for both estimators. No established need to change defaults.

## 5. Minimal implementation direction and diagnostics

If a joint consumer warrants it, apply an ordinary two-mode linear map to the two same-shaped packed blocks in the existing codec. It is the same small factor/inverse/adjoint operation as the scalar codec, applied to matching coordinates rather than a scalar trace direction. No arbitrary dense covariance matrix, metric, general expression language or model-specific noise sampler is needed. Consider a tiny pure helper for matching-coordinate factors only after two real consumers justify the reuse; the direct formula is simpler for one. Existing one-block grouped sensitivity and scalar encoding remain unchanged.

Independent NumPy diagnostic: seed 47239, 60,000 sampled common-ball pairs with d=1,2,10 and random a,r in [0,1] and [-1,1]; max Q_r/R^4=.999232514175387. Seed 48290, 60,000 sampled rectangular product-ball cases with dimensions (1,1),(2,3),(7,2) and random a; maximum squared second-mode block norm .976389274288896. Both passed. Calculated the public copy-workload optimum and covariance matrices independently with NumPy. Analytical proofs and explicit contacts, not random samples, are the certificates. No native OpenDP tests, model-level benchmark, finite-precision analysis or production edits.

Next research: determine when unequal group-size knot workloads and public-partition common-rotation objectives have useful repeated nontrivial subspaces; avoid adding generic full-block factors for cases where the existing scalar scheme is already adequate or a joint workload lacks a real consumer. Evaluate public loss-specific covariance tradeoffs against the strong correlated baseline; preserve independent research agendas.
