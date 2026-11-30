# Trajectory covariance moments with serial nuisance — TASK-005 follow-up

2026-11-29. Ideal arithmetic, person add/remove, one stable institution per person, public common schedule T>=3 and occupancy cap N, unchanged old records. This extends MATRIX_MOMENTS from scalar observations to regular trajectories with private random-slope loadings, individual intercepts, and unknown AR(1) residual covariance. Known fixed mean in the experiment; no full Stage B integration, likelihood approximation or inference coverage claim.

## 1. Nineteen coordinates for a global covariance workload

For a known mean (or a fixed conditional private mean pilot), define residual vector z_i=y_i/R with ||z_i||<=1 after radial clipping. The unclipped conditional model in physical units is

    y_i = D_i b_g + 1 a_i + e_i,
    D_i=[1,ell_i], |ell_it|<=1,
    b_g~N(0,Lambda_phys), a_i~N(0,vi_phys),
    e_i~N(0,s_phys AR(phi)), |phi|<1.

Independent institutions, independent individual effects/residuals and exogenous loadings/sizes. The notation a_i for the latent individual intercept in this display is distinct from the cross-response vector a below. For the rest use normalized variance parameters s=T*s_phys/R², vi=T*vi_phys/R², lambda=T*svec(Lambda_phys)/R². Write L_i=D_i/sqrt(2T), H_i=L_i' L_i, v_i=L_i' z_i. Both ||v_i||<=1 and H_i>=0,tr(H_i)<=1. All person-level loadings and realized membership are private; do not confuse a public loading law with public realized design.

Use the symmetric isometric basis for Sym(2) (diagonal and sqrt(2) times off diagonal). Let C be the symmetric 3-by-3 matrix of the operator

    C(S)=sum_g (1/n_g) sum_(i!=j) sym(H_i S H_j),
    a=sum_g (1/n_g) sum_(i!=j) svec(sym(v_i v_j')).

It is enough to accumulate within each group sum H_i and sum v_i and the self-product sums; the ordered-pair sums are their total outer/operator products minus self products. Thus no quadratic loop over people or private schedule histogram is required. The operator is self-adjoint PSD because <S,sym(H_i S H_j)>=||H_i^(1/2) S H_j^(1/2)||F². Conditional on exogenous design, before clipping,

    E[a]=2 C lambda.

The factor two is from D_i=sqrt(2T)L_i and variance normalization. Individual intercepts and AR errors do not enter this distinct-person equation, even though their variance is unknown. If membership or individual effects are correlated across people beyond the stated shared effect, this identity must be rederived.

For l=0,1,2, let k_l=(T-l)/T, use lag moments and private loading coefficients

    q_l=sum_i sum_(t=0)^(T-l-1) z_it z_i,t+l,
    w_l,1=sum_i sum_t (ell_it+ell_i,t+l)/(sqrt(2) T),
    w_l,2=sum_i sum_t ell_it ell_i,t+l/T.

Let P be person count. Then

    E[q_l]=P k_l (s phi^l + vi + lambda_00)
                      + w_l,1 lambda_off + w_l,2 lambda_11,

where lambda_off is the isometric off-diagonal coordinate. This is an exact selected population-moment equation before clipping. No dense T-by-T response covariance or inverse kernel span. Keep P (1), w (6), q (3), C (6), a (3): total 19 scalar coordinates, independent of T and number of people at fixed random-effect rank two. The repeated constant-intercept loading information is factored into P k_l, rather than separately released in each lag. No claim of universal minimality of this dictionary; special public loadings may provide additional identities. More lags or loadings can improve identification but incur their own privacy and dimension costs.

## 2. Identification and conditioning

If C is positive definite, shared covariance lambda is identified from the cross equation alone. Sufficient conditions: two different people in a common institution have positive definite H_i,H_j, or the sum of pair tests has no common null direction. A quantitative bound is

    lambda_min(C) >= sum_g (1/n_g) sum_(i!=j)
                         lambda_min(H_i) lambda_min(H_j).

It can be loose or zero when H_i is rank deficient, even when pair-direction diversity identifies every symmetric parameter. The necessary/sufficient unrestricted cross null test is H_i^(1/2) S H_j^(1/2)=0 for every ordered within-group pair, by PSD sum. A fixed constant loading ell for all people makes intercept and slope inseparable. Near-collinear loadings give weak rather than absent identification. Private realized C is not public; its conditioning cannot be used to calibrate the mechanism.

If P>0 and shared covariance has been identified, subtract its contribution from each lag and divide by P k_l:

    r_l=s phi^l+vi.

Then for s>0 and |phi|<1,

    phi=(r_1-r_2)/(r_0-r_1),
    s=(r_0-r_1)/(1-phi),
    vi=r_0-s.

The Jacobian of (r0,r1,r2) with respect to (s,phi,vi) has absolute determinant s(1-phi)^2. At s=0, phi is unidentified; as phi approaches 1 the individual intercept and serial variance become hard to separate. This result is global injectivity in the stated open domain, not merely local rank. Sensitivity to perturbations depends on the Jacobian inverse, not the number of released moments. For a fixed design, combine the 3-by-3 lag Jacobian (scaled by P k_l), the lag shared-covariance coefficients, and the lower block 2 C to form a six-by-six Jacobian. It is block triangular and full rank iff both diagonal blocks are. This equivalence is for the **six selected equations**; if C is singular, the three lag equations cannot recover all six parameters locally. Other marginal observation-space tests may restore shared directions and should be considered before declaring the entire Gaussian model unidentified. The scalar result LLC-014's full identification equivalence used all marginal/cross generating directions, not just these three selected lag tests.

When C is poorly conditioned, a public lower-dimensional shared target may be appropriate, rather than estimating every covariance entry. E.g. for exactly constant ell=c, only (1,c) Lambda (1,c)' is observed as a shared variance. A global PSD repair does not supply missing information. An independent covariance pilot or fixed public reference can provide weighting but cannot resolve a nonidentifiable covariance direction.

## 3. Stable raw and direct score representations

For addition of one complete trajectory the additive blocks have bounds

    |Delta P|<=1, ||Delta w||F<=3, ||Delta q||<=sqrt(3).

Each lag quadratic has operator norm <=1 (diagonal or symmetric shift/2), so absolute change <=1. Each person's w coordinates have |w_l,1|<=sqrt(2) k_l and |w_l,2|<=k_l. The stated bound sqrt(3*3)=3 is safe. For each cross atom, ||sym(v_i v_j')||F<=1; the operator S->sym(H_i S H_j) on Sym(2) has Hilbert-Schmidt norm <=||H_i||F||H_j||F<=1 by compression of the full Kronecker operator to the symmetric space. Thus the normalized pair sensitivity proof from MATRIX_MOMENTS gives radius d_N=3-4/N on each cross block, N>=2; n=0 creation contributes zero. For N=1 omit both cross blocks and do not claim cross identification. Scale raw blocks by (1,1/3,1/sqrt(3),1/d_N,1/d_N) respectively; joint radius <=sqrt(5). Safe, not sharp. All design noise is isometric; C is a symmetric 3-by-3 operator matrix, not an arbitrary dense independent-entry array.

Now fix public reference theta0=(s0,phi0,vi0,lambda0), with nonnegative covariance, |phi0|<1. Define vector contrast e=(e_m,e_c) where

    b_l=k_l(s0 phi0^l+vi0+lambda0_00),
    e_m=q-P b-w [lambda0_off,lambda0_11]',
    e_c=a-2 C lambda0.

Conditional on realized design, e has mean zero at the unclipped reference. Choose public planned/expected Jacobian F0, invertible, from exogenous design law, not observed private design. With normalized raw encoded noise unit variance, e noise covariance is V=diag(V_m,V_c),

    V_m=3 I + 9 (lambda0_off²+lambda0_11²) I + b b',
    V_c=d_N² [ I + 2 (||lambda0||² I + lambda0 lambda0') ].

Here V_m and V_c are 3-by-3. The C action on lambda0 has Gaussian covariance (||lambda0||² I+lambda0 lambda0')/2; multiplying by 2 squares the factor. V_m>=3I, V_c>=d_N² I. The direct whitened six-score V^-1/2 e is a public linear map of the raw encoded coordinates with orthonormal rows (use Cholesky instead of symmetric root if desired). Its sensitivity is <=sqrt(5) by contraction. A stronger certificate uses residual atoms: let L0 denote the 2-by-2 PSD matrix with svec lambda0. A marginal per-person residual contrast satisfies ||Delta e_m|| <= sqrt(3)*(1+s0+vi0+2||L0||op): each reference expected lag has absolute value at most s0+vi0+2||L0||op, using lag counts<=T and |ell|<=1. Each cross residual pair atom has norm<=1+2||L0||F if one only uses Hilbert-Schmidt norm, but the sharper bound 1+2||L0||op holds by ||H_i L0 H_j||F<=||H_i||F||L0||op||H_j||op<=||L0||op, with sym contraction. Thus

    Delta_direct <= min(sqrt(5), sqrt((1+s0+vi0+2||L0||op)^2
                                           +(1+2||L0||op)^2)).

This proof includes group creation and deletion and does not require a group information floor. No private conditioning-based calibration. It is for a fixed public (or conditional DP) reference and clipped residual vectors. The six-coordinate score here has exactly as many rows as the six parameters, so no additional rank reduction of the contrast; the actual compression is from the 19-coordinate raw dictionary. Decode theta0+F0^-1 e with independent Gaussian noise on the whitened score and public covariance projection. It is a one-step local estimator, not a global linear estimator because phi is nonlinear. It uses public expected curvature; conditional on mismatched design or reference, bias can occur even without noise. Public reference constructed by numerical expectation approximation adds another small deterministic discrepancy (or large one if ill-conditioned). The global raw dictionary retains realized design information, enabling nonlinear lag fitting and regularized cross-operator inversion without a second query. Both are different estimators of the same physical components under the same model, not equal-information experiments for global fitting.

For fixed local linear decoder, pre-repair privacy covariance is Delta²/(2rho) F0^-1 V F0^-T, and direct-to-full local covariance ratio is Delta_direct²/5. This adopts ALG-025's direct-target equivalence for a fixed estimator. It says nothing about global nonlinear reconstruction or sampling-optimal contrasts. ALG-026 scalar contact-mixture optimization is a useful future comparator when a single scientific target is chosen; not pursued here because the key unresolved issue is weak identification and local/global fit, rather than marginal fine tuning of a fixed score. No <=1.05 certificate claimed.

## 4. Executed trajectory diagnostic

Executed the actual run function in trajectory_moments.js in the JavaScript tool runtime, 24 configurations x 24 paired replicates =576 synthetic datasets. CLI node trajectory_moments.js 24 not separately run. Full results and paired direct-minus-full Monte Carlo SEs in trajectory_moments_results.json. Seed 11829/11830 (data/noise, Mulberry32 and Box-Muller). Public T=N=8, occupancies independently uniform {4,...,8}, planned G0=32/256, rho=.1,1,10, physical residual clip R=4 sqrt(8). The true residual variance is 1. Interior truth phi=.65, vi=.5, shared [[.5,.1],[.1,.25]]; alternative phi=.52, vi=.03, shared [[.5,0],[0,.01]]. Same public interior reference for every truth. Ordinary loadings ell=tanh(u+w_t), independent standard normals u,w. Collinear stress: ell=tanh(.7+.08(u+w_t)). The reference H and w means are computed from 8192 public synthetic trajectories (seed 15941), same independent public generating design law, then scaled by planned 6G0 and 5G0 for cross pairs. C0 uses the product of expected H_i because independent people have exogenous iid loadings; realized counts/designs are private. Numerical approximation of reference means is not claimed exact.

Known zero residual mean; generation uses only the residual covariance part of the Stage B specification. It has the Stage B time/occupancy cap, loadings and interior shared covariance, with the weak-variance/off-grid variant as stress; no six mean columns, raw vs clipped mean model or private slope pilot. Response clipping is a separate residual clip, not the common ladder's augmented design clip. Thus no common benchmark absolute risk comparison. All methods use matched rho; each is a separate alternative. Full raw Gaussian on 19 coordinates is generated with correct symmetric C off-diagonal variance half diagonal; direct local score noise is paired by scaling full contrast noise by Delta_direct/sqrt(5). This has the correct ideal score covariance and does not release the raw moments as well. No covariance optimizer. All repairs use the same public bounds s,vi in [0,8] physical, |phi|<=.95, shared eigenvalues in [0,8] physical. The global estimator regularizes inversion of 2 C using (A'A+ridge I)^-1 A'a (ridge=4*d_N²*5/(2rho)+1e-6), projects Lambda, then fits the three corrected lags by a .025 phi grid with nonnegative residual/individual variance candidates and public bounds. This is a heuristic, not exact constrained ML or a proof of optimal GMM. Its candidate clipping can miss the exact box-constrained least-squares solution; no assertion of exact optimization. Noiseless global uses same grid and negligible ridge, noiseless local same reference and projection. Count floor 1. No raw unclipped control, no explicit separation of sampling and clipping error; mean clipping fraction .075%–.109%. No sampling-covariance weighting. No external package, likelihood oracle, held-out prediction or actual inference.

Diagnostic bound checks on one deletion per dataset: max raw norm / bound .634778, max whitened direct norm / bound .438785; all passed. No sharpness inference. The code's meanIdentity diagnostic field is reserved/unused and is not a numerical check of the population equations. The identities are proven above. Public normalized covariance scale T/R²=1/16. Direct radius 1.5764885511 vs raw sqrt(5); certified local decoded variance ratio .49706323. Same reference at both truths, no private covariance knowledge.

Pooled physical shared covariance squared Frobenius loss:

| Loading design / institutions | Full local | Direct local | Full global | Noiseless local | Noiseless global |
|--|--:|--:|--:|--:|--:|
| Ordinary 32 | 8.6918 | 6.1606 | 4.5070 | .05250 | .05370 |
| Ordinary 256 | .36804 | .19187 | .36172 | .00616 | .00616 |
| Collinear 32 | 28.4781 | 27.8136 | 10.5745 | 11.5158 | 6.9688 |
| Collinear 256 | 29.1074 | 28.8727 | 9.6398 | 5.9336 | 5.9093 |

Pooled residual variance / individual intercept variance MSE and phi MSE (separate targets, lower better):

| Loading design / institutions | Full local s / vi / phi | Direct local s / vi / phi | Full global s / vi / phi |
|--|--|--|--|
| Ordinary 32 | 8.275 / 15.252 / .8633 | 5.831 / 11.986 / .7553 | .5266 / .2548 / .9736 |
| Ordinary 256 | .8156 / .6011 / .1245 | .4525 / .3289 / .0711 | .0837 / .0805 / .0538 |
| Collinear 32 | 21.600 / 34.154 / 1.3965 | 21.455 / 33.989 / 1.3965 | .6190 / .1502 / 1.2342 |
| Collinear 256 | 19.739 / 28.910 / 1.2033 | 17.554 / 28.096 / 1.1959 | .3590 / .0925 / .6862 |

Equal-weight pooled descriptive means across three rho values and two truths; not a significance test or universal superiority. For ordinary 256, rho=.1, reference truth, paired direct-minus-full shared loss -.67675 (MC SE .22256). Pre-repair local phi variance normalized numerator at ordinary 32 is 9.67488 (full, divide by 2rho; phi has no physical variance rescaling), illustrating severe lag contrast amplification. Collinear pre-repair variances are far larger, and upper projection caps dominate realized loss. Noiseless collinear shared covariance loss remains enormous relative to ordinary, even with 256 institutions. Half the privacy variance does not rescue this. Full global fit can strongly improve residual/individual variance loss over local linear decoder, especially at low G/high noise; it also sacrifices some shared covariance accuracy in ordinary 256. Neither target or method uniformly wins. A simple global moment fit with actual private curvature is a stronger comparator than using full raw release solely to decode the same local score. This extends, rather than reverses, MATRIX_MOMENTS' direct-score result. Do not tune another anchor grid to address this failure. An efficient targeted low-dimensional shared estimand or stronger design is needed for near-collinear cases. The model's fixed mean integration and improved sampling/clipping analysis remain distinct tasks.

## 5. Coordination and disposition

Beginning-of-iteration: ASSIGNMENTS.md c9ee8559296339627959969252829bd611e423ac (first progress review, TASK-005 accepted/active, optional TARGETED_INFORMATION scalar comparator; review predates MATRIX_MOMENTS); CONNECTIONS.md aeddcf9f5eff2debcd2856de5214d7ab78d62b30 (new ALG-025/026); SUGGESTIONS.md 9c86b72125785d9025ab141234179d42e5df9b77 (unchanged through XREV-026); parent README 4ebd3b703a3d003642c1936ff490fd1314d5c5d5 unchanged; TASK-001 BENCHMARK_LADDER.md e68216fa57cfd7178516adf47c55a43f52e42f9a unchanged Stage B spec. ALG-025 adopted as direct fixed linear target principle with explicit calibrated score; ALG-026 deferred (scalar targeted proxy, requires sampling covariance and actual change set; not optimality certificate for this six-parameter problem). ALG-023 adopted as local compression, ALG-024 separation of model/stability/reconstruction retained. XREV-021/026 priorities retained, no new quantitative transfer. No mandatory new assignment.

TASK-005 remains active per coordinator; **candidate completion submitted for coordinator review in MATRIX_MOMENTS and strengthened by this trajectory checkpoint**. This is an integrated covariance-only regular-schedule extension with private rank-two loadings and unknown serial/individual nuisance, and a concrete global alternative to local score compression. The assignment's core stopping criterion is satisfied under known mean; Stage B mean integration and actual common benchmark remain pending and should be coordinated with TASK-002/003/006 rather than duplicated. Propose that further work focus on robust covariance targets or explicit weak-identification diagnostics and a conditional mean-pilot contract, not new determinant/anchor refinements, unless coordinator redirects.

Reusable results:
- LLC-017: bounded-lag plus normalized cross-information operator dictionary (19 scalars at rank two) for shared covariance, individual intercept and AR(1), with a global identification formula and explicit block-triangular local Jacobian. Independence of individual effects and exogenous designs essential; known or fixed conditional pilot mean; clipping changes equations. Does not claim every Gaussian identifiable design is identified by only three lags.
- LLC-018: direct six-coordinate covariance score under an explicit public reference, with residual-block sensitivity certificate and exact pre-repair privacy covariance comparison; global dictionary is more useful for nonlinear reconstruction when curvature/identification uncertain. No general efficiency or runtime optimizer.
- LLC-019: near-collinear private loadings create severe shared-covariance uncertainty even before privacy; selected cross operator conditioning and lag difference conditioning are separate bottlenecks. Full global regularized moment reconstruction and local compression have distinct componentwise utility.

No other branches, production code, issues or PRs modified.
