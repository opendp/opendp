# Conditional innovations for unbalanced nested random effects

2026-11-29. Follow-up to README.md and FIT_STUDY.md. Ideal arithmetic, one protected person/trajectory, common public temporal covariance shape, fixed exogenous nesting structure per person, unbalanced and potentially private occupancies. Adding/removing one person leaves all other persons' records, memberships and covariance blocks unchanged. Independent Gaussian increments at tree nodes. No production code or statistical utility claim. Public covariance parameters may be selected by a separately accounted DP pilot.

## 1. Exact two-ball conditional GLS sensitivity

For one shared institution with n old people, use FIT_STUDY's L_n=C(A+nC)^-1, K_n=A+C-n L_n C, H=K_n^-1/2, J=n H L_n. For unit combined Frobenius trajectory clipping, the exact local-size radius of the conditional Gram increment is

    D_n = inf_(0<w<1) lambda_max(P/(1-w)+Q/w),
    P=H H^T, Q=J J^T.

For n=0 or Q=0 the radius is lambda_max(P) (boundary infimum). Multiply by physical R_clip^2. Globally maximize over public allowed occupancies, never calibrate at a private realized size.

Proof: write X for new trajectory, Y=S/n for mean old trajectories, both in unit Frobenius balls; any Y in the ball is attainable by identical old people. Delta=(HX-JY)^T(HX-JY), so ||Delta||_F<=||HX-JY||_F^2. Duality and weighted Cauchy-Schwarz bound the latter by f(w)=lambda_max(P/(1-w)+Q/w). If Q nonzero, P positive definite ensures f diverges at both boundaries, and f is convex (maximum over unit u of convex scalar functions). At an interior minimizer w*, zero belongs to the convex hull of the derivatives

    d(u)=u^T [P/(1-w*)^2-Q/w*^2] u

over unit u in the top eigenspace E of P/(1-w*)+Q/w*. This follows from the one-sided directional derivative of the largest eigenvalue, or the max-function derivative rule. The Rayleigh values of the derivative matrix restricted to E fill the closed interval between its extreme eigenvalues, including when E is one-dimensional. Thus there exists a real unit u in E with d(u)=0. For this direction a=u^T P u>0, b=u^T Q u>0 and w*=sqrt(b)/(sqrt(a)+sqrt(b)). Hence f(w*)=(sqrt(a)+sqrt(b))^2. Choose a common unit feature vector v, X=(H^T u)/sqrt(a) v^T and Y=-(J^T u)/sqrt(b) v^T. Both have Frobenius norm one and HX-JY has rank one. Its squared Frobenius norm is at least the squared projection onto u, exactly f(w*); the upper bound then forces equality. Its Gram Frobenius norm is the same squared norm. This proves sharpness even for one feature and noncommuting P,Q. For n=0 or Q=0 simply use a top singular vector of H. Restricting fixed intercept/design columns may destroy attainability.

No numerical optimizer is required to certify a *sufficient* radius: any publicly chosen interior w gives an analytic upper bound provided lambda_max is outward bounded. A public finite grid as in FIT_STUDY remains valid. Numerical minimization and the witness yield a diagnostic gap; a degenerate top eigenspace can require mixing directions (e.g. P=diag(4,1),Q=diag(1,4), optimum 10 at w=.5 and u=(1,1)/sqrt(2); either coordinate direction alone gives 9). Do not use a floating-point numerical optimum as a production certificate. Scope is one institution, whole-person add/remove; no claim of sharp replacement calibration.

## 2. Exact recursive elimination for arbitrary nested occupancy

Consider a tree of institutions/subinstitutions. Each node contributes an independent additive Gaussian temporal random effect eta_v with covariance C_v PSD; a leaf/person has residual covariance A SPD (can absorb personal random slopes). All trajectories share temporal coordinates. For multiple joint design/response columns Z_i, use the same scalar Gaussian quadratic algebra simultaneously for all column contrasts. Conditional on the cumulative parent latent vector s, represent the subtree likelihood by the message

    q(s)=s^T P s-2 s^T h+M, with logdet term ell.

Here the notation is scalar for a residual contrast; h is T x d and M is d x d when evaluating all contrasts jointly. A leaf without extra node random effect starts with P=A^-1, h=P Z_i, M=Z_i^T P Z_i, ell=log det A. Combine children by summing all four message entries (conditional independence). To integrate the node increment C, set U=C^(1/2), J=U(I+U P U)^-1 U. Complete the square in the standard normal latent variable to obtain

    P_new=P-P J P,
    h_new=h-P J h,
    M_new=M-h^T J h,
    ell_new=ell+log det(I+U P U).

This works also for singular C, including a zero variance component. At the root fix the external parent state to zero; M and ell are the exact joint inverse Gram and log determinant. Multiple independent roots add. This eliminates arbitrary private occupancy tree structure without constructing the full nT x nT covariance. It is a deterministic computation at a fixed covariance candidate, not itself a DP release or a finite sufficient statistic for unknown covariance. With dense temporal T x T messages, costs per node O(T^3+T^2 d+Td^2) time and O(T^2+Td+d^2) state, with streaming postorder aggregation possible. If C_v=B_v G_v B_v^T low rank, use a T x r_v square root factor U and I of size r_v, reducing update arithmetic; messages P may still be dense. In a common whitened random-effect span of rank r, all integrated corrections live in that span and orthogonal residual terms are additive; one can perform latent elimination in r dimensions plus independent residual Gram terms. This is a computational result, not a new general-purpose runtime abstraction.

## 3. Conditional increment and general safe bounds

For an added leaf, let V be existing cluster covariance, B_cross be new-to-old covariance, A+C_path be new marginal covariance (C_path=sum of shared covariances on its ancestor path). Let L=B_cross V^-1, K=A+C_path-B_cross V^-1 B_cross^T. Schur complement gives the exact Gram change

    Delta=(X-L Z)^T K^-1 (X-L Z) >= 0,
    determinant increment=log det K.

The old covariance is a principal submatrix because memberships/covariance of all old records are unchanged. The same formula holds for crossed effects at a fixed public shape if the principal-submatrix condition holds, but the tree recursion does not. If adding a record triggers reclassification, group centering in design columns, private covariance recalculation or changes other records, the principal-submatrix/data-stability condition needs its own proof.

For fixed public topology with n old persons, split L into T x T blocks L_i and H_0=K^-1/2, H_i=K^-1/2 L_i. For unit per-person balls, triangle and weighted Cauchy-Schwarz give sufficient radii (squared operator scale, not squared privacy radius)

    (sum_i ||H_i||op)^2
    inf_(w_i>0,sum w_i=1) lambda_max(sum_i H_i H_i^T/w_i).

Include the new person as i=0. The latter is convex in the public weights. Do not assert equality for arbitrary many balls: a common rank-one contact with all derivative conditions need not exist; no optimizer infrastructure proposed. Identical prediction blocks can be combined into a single ball scaled by their multiplicity. For a public cap N on old cluster size, the following coarse bound needs no topology enumeration. Whiten A to I; use tildes for whitened covariances and predictors. Since Vtilde>=I, Ltilde Ltilde^T<=Ltilde Vtilde Ltilde^T<=C_path_tilde, and Ktilde>=I. The old stacked whitened trajectory norm is at most sqrt(N)||A^-1||op^(1/2). Therefore

    D <= R_clip^2 ||A^-1||op (1+sqrt(N lambda_max(C_path_tilde)))^2.

Maximize the public path covariance bound over admissible path types. This is a finite safe bound even for noncommuting covariance increments, but may scale poorly with cap. A substantially better general noncommuting occupancy-independent bound remains open; do not silently reuse the single-level constant 4.

## 4. A sharp occupancy-independent bound for commuting whitened hierarchy

Suppose all shared node covariances after whitening by A^-1/2 commute, so a common orthogonal basis diagonalizes them. Let r be the dimension of the union of their ranges (public). In each scalar coordinate, the posterior prediction of the new latent effect is a nonnegative weighted sum of old observations, with total weight <=1. Proof: the scalar posterior means of cumulative latent states minimize a sum of squared differences along tree edges weighted by inverse increment variances, leaf-to-observation squared errors weighted by residual precision, and a root-to-zero edge. Each free node is a weighted average of neighbors. The scalar graph maximum principle, or inversion of the grounded graph Laplacian, gives positivity of the linear prediction weights (set each boundary observation separately to one and all others zero), and sum <=1 (all observed values one, root zero). Zero variance edges are contracted; empty new branches have no observations. Apply the argument to each feature column with the same scalar weights. For each random-effect coordinate j, the norm of the predicted feature row is bounded by max_i ||(A^-1/2 Z_i)_j|| <= R_clip ||A^-1||op^(1/2). Other coordinates have zero shared prediction. Thus total prediction Frobenius norm <=sqrt(r) R_clip ||A^-1||op^(1/2). Whitened conditional covariance is >=I, so

    D <= (1+sqrt(r))^2 R_clip^2 ||A^-1||op.

This is independent of number of persons and depth. It is sharp as a universal bound over commuting hierarchies of rank r when depth >=r and occupancies unbounded. Take A=I, r active coordinates, and r nested levels; level j node has covariance c e_j e_j^T for fixed c>0. Along the new leaf's path, let shell j contain m_j existing people in level-j group but outside level-(j-1) group (shell 1 is innermost). N_j=sum_{k<=j} m_k. Each shell-j person has trajectory e_j v^T for unit feature v. Then the new conditional mean has coordinate p_j=c m_j/(1+c N_j), and conditional covariance diagonal k_j=1+c/(1+c N_j). Let m_1 grow without bound and each successive shell grow much faster than the previous total. Then p approaches the all-ones vector, K approaches I. Choose new X=-p/||p|| v^T. The increment norm tends to (1+sqrt(r))^2. This is a supremum across admissible hierarchies, not a claim of sharpness for a fixed depth or finite cap. For r=1 recovers constant 4. For r=0 no shared effects and exact direct Gram radius R_clip^2||A^-1||op.

Concrete counterexample to extending constant 4: A=I_2, inner covariance diag(100,0), outer covariance diag(0,100), 20 old people in the target inner group with trajectory e_1, 2000 outside it but in outer group with trajectory e_2. Then p=(2000/2001,200000/202001), K=diag(1+100/2001,1+100/202001). New X=-p/||p||, all unit bounded. Delta=5.652443060981099 > 4, below sharp universal rank-two bound 5.82842712474619. Even commuting covariance components do not justify dimension-independent constant 4 beyond one shared level. In the single shared level the scalar prediction coefficients are common across persons (within each mode), which permits a much stronger bound; that geometry is absent in nested shells.

## 5. Executed diagnostics and implications

Run OPENBLAS_NUM_THREADS=1 python check_innovations.py (NumPy/SciPy), seed 291121. Executed locally: 300 randomly generated one-level positive definite A, shared PSD C, varying T=2..8 and old occupancies 1..19. Maximum relative gap between public scalar numerical upper bound and constructed simple-eigenvalue rank-one witness 1.80e-15. Min/median/max exact radius divided by universal 4||A^-1|| bound .319527/.772948/.919919. This is a sensitivity diagnostic, not an estimator MSE comparison; the prior study already used tighter finite-grid bounds, so do not attribute this whole improvement to switching from its grid to exact minimization. Also 120 random unbalanced two-level configurations (rank-two generally noncommuting shared covariances, T=4, d=3, three groups, target sometimes new group). Maximum relative dense-vs-message Gram discrepancy 1.22e-15, logdet 8.12e-16, increment 6.65e-15; all assertions pass. Explicit degenerate two-ball contact and rank-two counterexample verified. No simulation of fitted models in this pass; no finite-precision DP claim.

Re-inspected SUGGESTIONS.md through XREV-026 and REVIEW_FRONTIER.md. XREV-001: this is an exact radius/contact certificate, not a workload-risk optimality certificate; no dense covariance optimizer. XREV-008/011: direct conditional innovations give a compact quadratic workload with a nonadditive grouped computation, distinct from ordinary protected-unit summed score outer products. XREV-022–026: keep physical clipping radius and actual sensitivity in subsequent utility experiments; do not transfer fixed-size/intercept weights to this adjacency. Other dispositions unchanged. Parent/siblings can reuse the two-ball theorem, tree recursion, and rank-dependent lower-bound construction without changing their branches.

Next: characterize sharper noncommuting bounds or show when they cannot be occupancy independent; investigate compression of unknown covariance scores via local pilot and differentiation of tree messages; compare to compact covariance moments and direct pooled regression with actual calibrated noise. Deep hierarchy fixed-shape likelihood now has a small deterministic representation, but unknown covariance estimation remains a separate privacy/utility problem. No production changes, no PRs/issues.
