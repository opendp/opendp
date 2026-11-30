# Matrix covariance identification and locally compressed scores — TASK-005

2026-11-29. Rank-two checkpoint for TASK-005 (P0). Independent research, ideal Gaussian arithmetic; not production privacy, inference coverage or a new API. Known zero residual mean, scalar observation per person, private exogenous bounded loading x in R² with ||x||<=1, normalized response z=y/R with |z|<=1 after person-local clipping, independent sampling institutions, stable IDs, one institution per person. Add/remove one complete person, including singleton creation/destruction; old records unchanged. Public occupancy cap N. The unclipped population model is z_i=x_i' b_g+e_i, b_g~N(0,Lambda), e_i~N(0,s), independently across institutions and of loadings/occupancies. s and Lambda are normalized covariance parameters (physical covariance is R² times these). Unknown mean, individual random effects, unknown residual whitening, arbitrary schedules and Stage B mean pilot are not solved by this scalar observation specialization.

## 1. Identification theorem and exact linear dictionary

Use isometric symmetric coordinates h_i=svec(x_i x_i'), u_i=(1,h_i), theta=(s,lambda) where lambda=svec(Lambda). For distinct persons let c_ij=svec(sym(x_i x_j')); c_ji=c_ij. Then ||h_i||,||c_ij||<=1, ||u_i||<=sqrt(2). Define pooled statistics

    J=sum_i u_i u_i',          b=sum_i u_i z_i²,
    C=sum_g (1/n_g) sum_(i!=j) c_ij c_ij',
    a=sum_g (1/n_g) sum_(i!=j) c_ij z_i z_j.

Cross sums are zero for empty/singleton institutions. Design matrices J and C are positive semidefinite; these are not released unnoised when contributing persons, designs or counts are private. Before clipping, conditional on exogenous designs and memberships,

    E[b]=J theta,             E[a]=C lambda.

The second equality follows from E[z_i z_j]=x_i' Lambda x_j=c_ij' lambda. In matrix notation C corresponds to the ordered cross-information operator sum H_i S H_j/n_g, H_i=x_i x_i'. This is PSD in Frobenius geometry even if individual ordered products are not symmetric: sum opposite order and test against S to obtain sum_(i!=j)(x_i' S x_j)²/n_g.

**Theorem.** Joint moment identification of (s,Lambda), as an unrestricted symmetric perturbation, is equivalent to full column rank of F=[J; 0 C]. Its null consists exactly of pairs (v,S) with

    v+x_i' S x_i=0 for every observed i,
    x_i' S x_j=0 for every i!=j in a common institution.

Indeed J and C are sums of positive outer products; their nulls are the simultaneous zero tests of their generating vectors. The PSD combined information G=J+diag(0,C) has the same null as F. This is global linear identification for the unclipped covariance model, including all interior points with s>0,Lambda>0. At a boundary, a null may not intersect the feasible tangent cone in both directions; full rank is sufficient but do not claim it necessary for every boundary point. Conditional Gaussian distributions themselves are identifiable under exactly the same unrestricted null test: the tests enumerate the diagonal and off-diagonal entries of each institution's conditional covariance. Thus these selected equations preserve conditional covariance identification in this setting, although they are not full likelihood sufficient statistics or necessarily efficient. The statement is not about identifiability of clipped Gaussian moments as a different parametric family.

Quantitative weak identification: for fixed SPD covariance V of the seven contrast errors, the least singular value of V^(-1/2)F governs local weighted linear noise amplification; target information with s nuisance is the Schur complement of its whitened column. Before repair, an additive contrast error e gives parameter error at most ||V^(-1/2)e|| / sigma_min(V^(-1/2)F) for weighted least squares with exact public F. For private F, noisy design errors also enter the residual; this fixed-design bound alone does not control ratios or inversion of noisy matrices. Alternatively, exact G solve has Lipschitz constant 1/lambda_min(G) in the combined score coordinates. PSD by itself gives no lower bound on that minimum.

Examples with rank two:
- All unit loadings in varying directions: marginal equation cannot separate residual variance from the isotropic part of Lambda, since ||x||²=1. Cross equation can restore rank.
- Axis-aligned loadings plus zero loadings: marginal tests cannot identify the off-diagonal covariance, but within-institution e1/e2 pairs do.
- Same axis directions segregated by institution: off-diagonal covariance is invisible to both workloads; even exact conditional Gaussian likelihood cannot identify it. For any two distinct PSD interior matrices differing only in the off-diagonal entry, these designs yield identical conditional Gaussian data laws.
- If each institution contains at most one nonzero loading, C=0. Sufficiently varied loadings can still identify covariance marginally, but cross-only cannot. No fixed choice of only marginal or only cross equations works uniformly over designs that are jointly identifiable. Any linear reduction to fewer than four estimating equations cannot retain all four unrestricted covariance parameters at an interior point.

For iid axis loadings e1,e2 each with probability p, zero otherwise, and public expected institution size 6, G0 institutions in expectation as simulation reference, the off-diagonal svec direction has marginal information zero and expected C eigenvalue 5 G0 p². The factor p² is the probability cost of informative pairs. The same off-diagonal direction in the whitened reference Jacobian has signal proportional to G0 p², so for fixed additive noise its squared local error amplification grows as 1/(G0² p⁴), despite full rank for p>0. This is a workload conditioning statement, not an arbitrary-mechanism minimax lower bound.

### Remove exact identities before Gaussian noise

Rank two has h=(x1²,x2²,sqrt(2)x1 x2), so 2 J_12=J_33 on the three h coordinates (indexing the full u starting at 0). Define U in Sym(4) by U_12=U_21=1/sqrt(3), U_33=-1/sqrt(3), zero otherwise. Then <U,J>=0, ||U||F=1. Keep an orthonormal nine-dimensional basis of U-perp, not a redundant tenth scalar. J spans precisely nine dimensions: its entries are independent monomials of degrees 0,2,4 (1+3+5) modulo this relation on the full loading ball. C spans Sym(3): c=svec(sym(x y')) ranges over an open subset of indefinite symmetric 2x2 matrices after suitable bounded scaling (diagonalize an indefinite matrix and write it as sym of sum/difference of scaled eigenvectors), so c c' spans Sym(3). a spans R³ and b spans R⁴. For N>=2 these are also independent linear blocks on the full dataset domain: varying responses and their signs on two-person institutions isolates cross-response terms, singleton responses isolate marginal response terms, singleton zero responses isolate J, and regrouping two zero-response singletons into one institution isolates C. Thus the full selected dictionary has 9+4+6+3=22 scalar coordinates, with no additional universal homogeneous linear identities on that domain. A fixed public design/support can have more identities; remove them if certified. This is minimal for exact linear recovery of these particular four blocks, not a lower bound on all identified or efficient estimators. Indeed their sum into four estimating equations retains null spaces; the local compression below is smaller still.

A public fixed conditional design and membership may supply J,C without spending privacy; otherwise even a public loading distribution gives only expected J0,C0, not realized information matrices. No private population count supplied to the estimator below.

## 2. Stable person-level calibration

The additive blocks have Frobenius/Euclidean sensitivity bounds ||Delta J||F<=2, ||Delta b||<=sqrt(2) since ||u||<=sqrt(2) and z²<=1. For either cross block with a symmetric ordered pair atom P_ij of norm<=1, adding a person to n existing people changes the normalized group statistic by

    Delta F=(2 sum_i P_ix - F_old)/(n+1).

The old contribution has norm<=n-1, so radius <=(3n-1)/(n+1). Creation contributes zero. Let d_N=(3N-4)/N for N>=2. Then ||Delta a||,||Delta C||F<=d_N. This proof applies directly to c_ij c_ij' and c_ij z_i z_j, even though the former is a design tensor, not a raw response scatter. The C bound is conservative because its pair atoms are PSD; no joint sharpness claim. For N=1 omit both cross blocks. All norms are isometric, and the marginal projection to U-perp cannot increase change norm.

Scale J by 1/2, b by 1/sqrt(2), C and a by 1/d_N. Their concatenated squared sensitivity is <=4. Ideal Gaussian variance per encoded coordinate is 4/(2rho). For multiple contributions or changed old records this certificate does not apply. Unlike the full observed Gaussian likelihood obstruction LLC-006, these queries have size-independent sensitivity even with arbitrarily weak private loadings. They target selected covariance equations rather than a uniform likelihood approximation.

## 3. Four-coordinate direct local score (ALG-023)

Choose a public covariance reference theta0=(s0,lambda0), s0>=0,Lambda0>=0, and public design reference F0=[J0;0 C0], full column rank. J0,C0 can be expected totals under a public exogenous design law and planned institution count; not private empirical matrices. Define the seven-dimensional contrast

    e=(b-J theta0, a-C lambda0).

Let V be the covariance of e induced by the full raw scaled-coordinate release if its encoded noise has unit variance (so actual contrast covariance is 4 V/(2rho)). Using independent isometric Gaussian blocks,

    V_m=2 I4 + 4[(||theta0||² I4+theta0 theta0')/2
                         -(U theta0)(U theta0)'],
    V_c=d_N² [I3+(||lambda0||² I3+lambda0 lambda0')/2],
    V=diag(V_m,V_c).

The subtraction is essential: the J noise is projected to U-perp. These formulas follow by applying an isotropic symmetric Gaussian matrix to a fixed vector; diagonal noise variance one and off-diagonal variance 1/2. V_m>=2I and V_c>=d_N²I as they include independent response noise.

Write V=L L' (public Cholesky) and let columns of Q span L^-1 F0 orthonormally. Set W=Q' L^-1, B=W F0. W V W'=I4. Then the four-coordinate score W e preserves all local linear information of the seven contrasts with respect to the **privacy error covariance** and the public reference Jacobian (ALG-023). It does not assert optimal weighting for the combined sampling and privacy experiment. The one-step estimator is theta0+B^-1 W e, projected to s>=0,Lambda>=0 in physical isometric coordinates. If actual design follows the public reference law, E[F]=F0 and the linear expectation before clipping and repair equals truth, not only its first derivative, since the covariance moment model is linear. Conditional on a different realized F, expectation is theta0+B^-1 W F(theta-theta0); it is exact at theta0 but not generally away from it. A wrong public design reference can therefore bias the estimator. A DP pilot may be used conditionally, with explicit composition, but is not used here.

Important: one can first release 22 coordinates and decode W e, which has covariance 4 I/(2rho), or release the four coordinates directly. The latter needs its own stability proof. The marginal contrast has change norm <=sqrt(2) r_m, r_m=max(1-s0,s0+||Lambda0||op), because a new term is u_i [z_i²-s0-x_i'Lambda0 x_i]. The cross contrast has pair atoms c_ij[z_i z_j-c_ij'lambda0] with norm<=r_c=1+||Lambda0||op. Its change norm is <=d_N r_c by the same normalized pair argument. Thus, using ||Q'||op=1 and V_m>=2I,V_c>=d_N² I,

    ||Delta W e|| <= sqrt(r_m²+r_c²).

Also <=2 from contraction of the original scaled raw query (W times its linear contrast map has orthonormal rows), so take the minimum. An alternative triangle bound using the norms of W's two blocks is included in the diagnostic but is weaker in the reference tested. This is a genuine direct compressed-query certificate, not treating a reduced-dimensional output as free additional privacy. For small reference covariance the subtraction of design terms does not consume the full separate-design noise allocation, producing nearly a factor-two noise variance improvement. At a different physical radius or reference covariance the bound may not improve; no general minimax claim. We do not have a valid <=1.05 gap certificate versus the best possible direct score design, and do not use observed maxima as such a certificate.

The actual pre-repair parameter privacy covariance in the reference is (Delta²/(2rho)) B^-1 B^-T. This follows from the independent score noise; it is not simply a function of dimension. It exposes weak identification even when score compression exactly preserves the rank. For a global fit with private design information and no correct public design law, the reusable 22-coordinate release may be preferable: one can solve noisy J,C equations with PSD/rank safeguards, rather than freeze the curvature to F0. That nonlinear fit is not benchmarked here. Nor is this an efficient Gaussian likelihood score: it is a locally whitened selected-moment score. Exact likelihood and TASK-002 local Gaussian scores are complementary comparators, not duplicated in this experiment.

## 4. Executed numerical validation

Executed the committed run function in matrix_moments.js in the JavaScript tool runtime (seeds 71582/71583, Mulberry32 + Box-Muller). The node CLI itself was not separately executed; run node matrix_moments.js 40 to reproduce. Final revised run after adding the whitened-block certificate: 24 configurations x 40 paired datasets = 960. Results in matrix_moments_results.json. Reference parameters normalized theta0=(.04,.04,.025,sqrt(2)*.008); physical R=5, hence residual variance 1, shared covariance [[1,.2],[.2,.625]]. Alternative normalized truth (.05,.024,.046,sqrt(2)*.004), same public reference. The design law is public as additional modeling information, not realized memberships: n uniform {4,...,8}, independent of covariates/effects; G0=32 or 256 planned/actual institutions in generation (estimators use only public planned G0 for curvature, no actual person count). Public cap N=8. Angular: equiprobable e1,e2,(e1+e2)/sqrt(2),(e1-e2)/sqrt(2). Axis: probabilities .25,.375,.375 on 0,e1,e2. Sparse: .8,.1,.1 on same. Signs not randomized here. Gaussian y generated in normalized units and clipped at 1; all mechanisms use full loading ball bound, not narrower support calibration. rho=.5 or 4; every method uses full rho on its own release. No simultaneous release or additional pilot budget. Exact score covariance and shared Gaussian draws are used to simulate only the decoded score of the full dictionary (the discarded Gaussian directions do not affect this estimator). A and b are isometric vectors; exact V includes projected symmetric J and C noise as above. Same noisy and noiseless data, same public decoder, PSD projection on Lambda and nonnegative s, no artificial upper bound on covariance loss.

Reference ranks (J,C,F): angular (3,3,4), axis (3,3,4), sparse (3,3,4), segregated-axis example with zero groups (3,2,3). 960 sampled deletions: maximum raw-change / bound .645402; maximum compressed-change / bound .478496; identity residual <U,J> zero in the computed cases. These are diagnostic, not certified maxima or floating-point privacy. Public ||Lambda0||op computed from 2x2 matrix; direct radius 1.4178931528 versus full radius 2; exact pre-repair decoded privacy variance ratio .5026052482 for this certified comparison. The first run using only the looser triangle and projection certificates gave radius 2 in every configuration; it was superseded by this improved proven bound and actual rerun.

Mean squared physical shared covariance Frobenius error, pooled across two rho values and two truths within each design/size (equal replicate weights):

| Design | Institutions | Full 22, score decode | Direct 4 | Noiseless score |
|--|--:|--:|--:|--:|
| Angular | 32 | 4.32565 | 2.57026 | .51946 |
| Angular | 256 | .178162 | .119820 | .051337 |
| Axis | 32 | 9.82005 | 5.35516 | .44470 |
| Axis | 256 | .388447 | .232446 | .058019 |
| Sparse | 32 | 1744.9917 | 880.1776 | 1.90284 |
| Sparse | 256 | 33.1710 | 17.1522 | .24879 |

Physical residual variance MSE:

| Design | Institutions | Full 22, score decode | Direct 4 | Noiseless score |
|--|--:|--:|--:|--:|
| Angular | 32 | 1.77476 | .98519 | .02786 |
| Angular | 256 | .05158 | .02729 | .002690 |
| Axis | 32 | 1.81250 | 1.02385 | .02865 |
| Axis | 256 | .04693 | .02478 | .003558 |
| Sparse | 32 | .26134 | .15217 | .01583 |
| Sparse | 256 | .007236 | .004796 | .002380 |

At G0=32,rho=.5 and reference truth, full pre-repair physical covariance privacy MSE (trace of parameter covariance on shared coordinates only) is 13.351 angular, 43.928 axis, 6146.304 sparse. At G0=256 it is .208609,.686377,96.0360 respectively. Direct values are these times .502605. The huge sparse numbers are not a typo: off-diagonal information is proportional to p², and no upper covariance cap was applied. For example, in the angular 256,rho=.5,reference-truth row, paired direct-minus-full shared loss mean -.11447 (MC SE .01934); in sparse 256 corresponding row -31.37196 (SE 8.44392). Full per-configuration paired differences/SEs in JSON; pooled descriptive averages are not confidence intervals or universal statistical rankings. Clipping fractions .009%–.046% across pooled regimes. No raw unclipped control, so clipping bias is not separately quantified. No actual sampling covariance estimated or used in weights; the noiseless score measures sampling, reference-design fluctuation, clipping and reconstruction together. No test institutions, likelihood reference, or fixed-effect prediction because this scalar fixture tests covariance only. No external software cross-check or native Gaussian mechanism. These limits prevent comparison of absolute MSE to other branches or earlier scalar experiments.

The finding is a scoped positive result: if a public exogenous design reference is suitable, a direct four-coordinate selected score gives the same local target information as the decoded larger release and materially reduces calibrated privacy noise. However the sparse design remains unusable for shared covariance at these settings, even though rank is full. This is precisely the weak-identification blocker TASK-005 requested. Do not try to solve it by further determinant or anchor tuning. A stronger public design restriction, more informative loading pairs, a lower-dimensional covariance target, or explicit uncertainty about the unidentifiable direction is needed. Full global moment reconstruction, conditional sampling weights, mean pilot and actual Stage B trajectory loadings need additional work.

## 5. Trajectory extension and handoff scope

For known person-local whitening and a multirow design D_i, let H_i=D_i'D_i and a_i=D_i' y_i. Cross pairs still obey E[a_i a_j']=H_i Lambda H_j, so the existing symmetric operator proof generalizes. The covariance derivative of the individual observation matrix is D_i S D_i'; marginal testing via its Frobenius inner products gives the corresponding positive Gram operator. With extra individual random intercept or serial covariance nuisance, append their individual covariance derivative matrices to the marginal observation-space dictionary; cross-person means only isolate shared components under independent individual effects. Conditional full identification requires no nonzero feasible perturbation vanishing on every marginal covariance block and every cross block. Selected projected moments may lose some of those tests unless their span is proved. The multirow privacy calibration must include person-local Frobenius bounds, e.g. ||H_i||F<=||D_i||F², and explicit residual/mean pilot bounds; do not claim the scalar radii carry unchanged. TASK-002 owns local Gaussian score sensitivity, TASK-006 integration; this checkpoint supplies the selected-moment identification and compression alternative. No broad architecture request.

## 6. Coordination and assignment progress

Beginning-of-iteration checks: ASSIGNMENTS.md c41f6288796a83314388b084afe27f8cd7c3e58a (TASK-005 remains active, no changed status); CONNECTIONS.md 3c6be1a61ab15fa13fe4b26b36eef90a733ca435 (through ALG-024, no new identifiers since acknowledgment); SUGGESTIONS.md 9c86b72125785d9025ab141234179d42e5df9b77 (through XREV-026); parent README 4ebd3b703a3d003642c1936ff490fd1314d5c5d5 (same indexed checkpoints). TASK-001 BENCHMARK_LADDER.md e68216fa57cfd7178516adf47c55a43f52e42f9a now available; Stage B is specified but generator and fits pending. This diagnostic is deliberately a scalar-observation rank-two fixture with N=8 (shared occupancy cap), not the common T=8 Stage B experiment. Its separate residual clipping and known mean differ from the ladder's joint physical clipping. It therefore does not claim common-benchmark comparability.

TASK-005: **core mathematical stopping criterion met in rank-two scalar-observation model; candidate completion for coordinator review**, not a Stage B integration or global efficiency theorem. Delivered null-space equivalence, counterexamples, quantitative weak identification, stable exact selected representation with removed identity, public-reference direct score calibration, and executed matched-budget comparison with actual variance amplification and paired SEs. Remaining optional extension: multirow Stage B mean/covariance model and private design curvature, in coordination with TASK-002/006. Further likelihood-anchor or determinant tuning deferred as assigned. No attempt to reassign other workers or edit assignment status on their branch.

Relevant dispositions: ALG-023 adopted and strengthened with direct compressed-query sensitivity, separating privacy-only information from total statistical information. ALG-005/006 adopted (linear dictionary rank is not efficiency); ALG-020/022 adopted as reason not to approximate unrestricted full likelihood. ALG-024 adopted for model/representation/stability/decoding layer separation. ALG-014/015/017–019 remain inapplicable as sharp nonadditive cross-block calibration. XREV-001/021 adopted: actual calibrated public score comparison first, no optimizer or unsupported small-gap claim. XREV-026 physical radius semantics applied. No new review suggestions; no direct communication with siblings beyond these notes.

Broadly reusable results:
- **LLC-014:** Conditional covariance identification by the joint marginal/cross-information null test, exactly equivalent to conditional Gaussian covariance identification for scalar observations under exogenous designs and known mean; explicit p² cross-information weak-identification example. Rank alone does not certify privacy or accuracy.
- **LLC-015:** Exact 22-coordinate rank-two selected moment dictionary, with an explicit orthogonal public identity removal and occupancy-independent person-addition calibration via normalized pair atoms. Minimal for linear recovery of these blocks on the full scalar domain, not all estimators.
- **LLC-016:** Direct local score compression after whitening the actual full-release contrast covariance. Residual-block envelope yields radius <=min(2,sqrt(r_m²+r_c²)), preserving local privacy-noise information while improving the certified comparison. Requires public local reference; not a full sampling-efficiency or global-fit guarantee. Empirical comparison confirms substantial noise reduction but severe remaining sparse-direction amplification.

No other research branches, production code, issues or PRs modified.
