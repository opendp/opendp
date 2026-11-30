# Mean-pilot perturbation in the combined irregular covariance equations

2026-11-29. Independent narrow statistical diagnostic for TASK-011, not a competing pipeline or benchmark. TASK-003 and TASK-008 remain formally completed. No new assignment.

## Coordination

Inspected ASSIGNMENTS blob c4fb474078d250b6afdb9c37774f5447ce9e7bae (seventh review: TASK-011 specification accepted, validation owns execution; TASK-007 still active elsewhere), CONNECTIONS blob 35602ce6dfe6bc1dfc7ee0b643d0d1c75ff61f50, SUGGESTIONS blob 99b708c315b70cbd95b8b3e60d69cebfa7c3df2c, parent README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5. Read parent STAGE_BC_SPECIFICATION blob 2e8221555b604f8b911e1c8ce759c5da4ff2d828, compression STAGE_B_CLOSURE blob 906325a7e719f0c949576be590eb96eedeadcdf5, and algebra PILOT_GEOMETRY blob e8cf05ce1587b9e3243d34cb9af0cafcb2c00543.
- ALG-042 adopted: both cross estimators are ordinary normalized pair scatters of bounded local vectors; use that factorization for perturbation, not a new pair accumulator.
- ALG-043 adopted: same null space need not imply same conditioning; bound response perturbation separately from design inversion.
- ALG-044 adopted: combined spec is accepted; no duplicate comparison, no reopening Stage B or GLM.
- XREV-032 noted, deferred to numerical reviewer; no additional lattice prototype. XREV-030 motivates oracle-mean versus fitted-mean diagnostics; XREV-031 remains a numerical/inference gate.
- ALG-027's even-score local confounding remains an obstruction. The bounds below quantify perturbation on the actual two clipped dictionaries and distinguish deterministic same-data bounds from fixed-pilot population bounds. No claim of eliminating mean bias.

## 1. Same-data samplewise perturbation: no distributional assumptions

Use the accepted Stage B+C primary domain and RAW observed-visit design X_i, m_i in [4,8], bounded loading D_i=[1,ell_i], S=4 sqrt(8), B=1.5. Let beta_* be any reference coefficient (e.g. generating mean in a simulation) and beta_p any other coefficient, including a same-data DP pilot. Set delta=beta_p-beta_*, h_i=X_i delta. For this section hold the realized data, schedules, memberships and both coefficient vectors fixed. No independence or conditional Gaussian law is used. Both candidate residuals are formed on the SAME raw data, not on the clipped training design.

Write z_i(beta)=Pi_ball(y_i-X_i beta; S)/S. Euclidean projection onto a closed convex ball is nonexpansive. Hence

    ||z_i(beta_p)-z_i(beta_*)|| <= e_i=min(2,||h_i||/S).

The normalized loading L_i=D_i/sqrt(2 T_max) has operator norm <=1, so v_i=L_i' z_i has norm <=1 and ||v_i(beta_p)-v_i(beta_*)||<=e_i.

### Marginal energy and increment blocks

For q0_i=||z_i||²/m_i,

    |q0_i(beta_p)-q0_i(beta_*)| <= 2 e_i/m_i.

For c=short,long let A_ic be the sum of the edge outer products (e_next-e_prev)(e_next-e_prev)' in class c divided by 2(m_i-1). Thus q_ic=z_i' A_ic z_i. The matrices are PSD, and A_i=sum_c A_ic is the path Laplacian divided by 2(m_i-1), with operator norm <=2/(m_i-1) (e.g. sum (z_next-z_prev)^2<=4||z||²). Apply Cauchy-Schwarz first for each A_ic inner product, then across classes, to z_p+z_* and z_p-z_*:

    sum_c |q_ic(beta_p)-q_ic(beta_*)|
      <= sqrt((z_p+z_*)' A_i (z_p+z_*) * (z_p-z_*)' A_i (z_p-z_*))
      <= 4 e_i/(m_i-1).

After summing persons the same bounds add; the l2 norm of the two increment differences is also bounded by their l1 bound. These are tighter in m_i than simply treating each increment block as an arbitrary bounded score. All design-only blocks (count, w0, loading-difference weights, hats, pair design operator) are exactly unchanged by changing beta on a fixed data set.

### Normalized pair response blocks

For bounded local vectors v_i, u_i (norm <=1), let P_g(v)=(1/n_g) sum_(i!=j) sym(v_i v_j'). For any perturbations of local vectors within the unit ball,

    ||P_g(v_new)-P_g(v_old)||F
       <= 2 (n_g-1)/n_g sum_i ||v_new_i-v_old_i||.

Proof: expand each product difference into (new_i-old_i)new_j' + old_i(new_j-old_j)' and sum the triangle bounds. Symmetrization is a contraction; each ordered index occurs n_g-1 times in each slot. Empty and singleton groups have zero pair response and zero change. This is a statistical perturbation with group membership fixed, NOT an adjacent-addition privacy radius (all persons can change residuals). Sum across institutions. Primary radial cross response a therefore changes by at most

    E_a = sum_nonempty_g 2 (n_g-1)/n_g sum_(i in g) e_i.

For the projected competitor, write A_i=D_i/(sqrt(2) T_max), d_ik=D_i' A_i[:,k]. The accepted local factor is u_i=(1/2) sum_k d_ik clip(A_i[:,k]'r_i/B,-1,1), with norm <=1. Each scalar clipping is 1-Lipschitz in its argument, and each ||d_ik||<=1. Hence

    ||u_i(beta_p)-u_i(beta_*)|| <= f_i=(1/2) sum_k min(2, |A_i[:,k]'h_i|/B).

The projected pair response a' changes by at most E_a' obtained by replacing e_i with f_i. In particular the projected estimator can be less sensitive to some mean-error directions even if its design operator has worse conditioning; neither inequality establishes dominance. For both alternatives svec is isometric. If the same Gaussian noise draws are added to the two versions of a given strategy, the same samplewise bounds apply to differences of noisy moment vectors, since the noise laws/scales depend only on the public caps. This coupling is a simulation diagnostic, not a mechanism that releases both versions at one budget.

## 2. Fixed/independent pilot population bias: a different, quadratic statement

Before residual clipping, condition on raw exogenous designs and on a fixed pilot, or one estimated on independent institutions. Write normalized mean error h_i/S. Then the expected marginal energy shift is ||h_i||²/(m_i S²), and expected increment shift in class c is h_i' A_ic h_i/S². For radial projected cross response without clipping, replace v_i by L_i' (y_i-X_i beta)/S; the shift in expected pair scatter is P_g({L_i' h_i/S}). For the scalar projected competitor before clipping, replace local vectors by the corresponding linear maps of h_i/B, namely (1/2) sum_k d_ik A_i[:,k]'h_i/B. All these statements follow by cancellation of the zero-mean mixed terms. Pair perturbation need not be PSD; it is an ordered-distinct-pair scatter rather than an ordinary Gram. Thus no generic one-sided inflation result for shared variance. Marginal and increment additions are nonnegative before clipping. Clipping alters the population equations; it is not legitimate to add these unclip corrections to the actual clipped moments as exact corrections.

There is also a useful quantitative second-order bound for *bounded even* clipped score functions at a fixed mean shift. Let W~N(0,V) with V SPD, f(-w)=f(w), ||f(w)||<=b (scalar or vector norm), mu fixed. Put a²=mu'V^-1 mu. Then

    ||E f(W+mu)-E f(W)|| <= b min(2,a²/sqrt(2)).

Proof: define g(t)=E f(W+t mu). Gaussian translation differentiation is justified by bounded f; g'(0)=0 by parity. After whitening and rotating, its second derivative is an expectation of f(W+t mu) times a²(Z²-1) for standard normal Z along the shift. Thus ||g''(t)||<=b a² E|Z²-1|<=sqrt(2) b a² for every t. Integrate twice on [0,1]. The trivial bound 2b handles large shifts. This quantitative form works without differentiating the clipped f; apply to a marginal/increment vector on one person or the cross product on the joint two-person residual vector, which is even under simultaneous sign change. Gaussian covariance must be nonsingular on the relevant shift support (positive OU scale/rate and distinct times suffice for the intended finite design). The bound is on deviation from the *oracle-clipped* expectation, not from the unclip target, and complements ALG-027's more precise leading-order confounding identity. For a pilot independent of the evaluation institutions, conditional application is valid under the sampling model. It does not extend by conditioning on a same-data DP pilot. Samplewise bounds in section 1 do.

## 3. Use and limits in the common comparison

Given synthetic truth, report the norm of the actual fitted-pilot-minus-oracle-clipped moment difference, optionally the deterministic envelope from section 1. This isolates mean-pilot perturbation before nonlinear decoding and is meaningful even when the fitted mean used the same data. Compare separately oracle clipped-minus-oracle raw and hats-versus-exact-gap shifts, and privacy noise under the declared mechanism. None of their squared norms are additive risk decompositions. Use physical response scales and normalized coordinates consistently. The pair design operators are the same between pilot variants; for a fixed linear inverse or regularized decoder the induced response error bound multiplies by its operator norm. For example, for fixed A=2T_max Ctilde, the ridge map (A'A+eta I)^-1 A' has norm <=1/(2 sqrt(eta)) for eta>0; Euclidean PSD spectral-cap projection is nonexpansive. Thus the corresponding normalized shared matrix estimate difference is <=E_a/(2 sqrt(eta)) before physical rescaling and <=S² times that afterwards. The projected case has its own A, eta, and B² physical scale. This statement conditions on the SAME noisy design operator and fixed ridge; it does not bound errors in that operator or the rate/variance decoder.

A population confidence region or noise-aware target-width diagnostic such as compression STAGE_B_CLOSURE requires a valid error envelope for all relevant errors. The samplewise envelope depends on unknown beta_* and raw private X_i. The public augmented *clipped* radius R does not bound raw X_i and cannot be substituted in h_i. At most one can always use the trivial caps e_i,f_i<=2, which can make any error interval vacuous. With an additional valid public raw-design bound and independent coefficient-error guarantee one could instantiate a sharper public envelope, but neither is assumed or established here. Do not publish exact pilot-error norms or true private design conditioning for actual data, or calibrate privacy from them. A fixed/independent Gaussian shift bound likewise requires a justified shift and covariance envelope. No confidence interval, honest coverage, debiasing, or correction to the actual accepted covariance mechanism is claimed. TASK-007 inference remains separate. No new statistical comparison demanded of validation.

## 4. Executed diagnostic and reusable results

Ran OPENBLAS_NUM_THREADS=1 python pilot_sensitivity.py in the local container. Seed 892771, 2000 generated irregular institutions with occupancy 1..8 (234 singletons), visits 4..8, jittered nominal subsets, tanh loading, variable response scale, shared group perturbations, and random coefficient differences spanning scales 1e-5..1e2, with an extra outcome-dependent intercept shift. These are deliberately not the shared Gaussian generator or DP pilot draws; the samplewise theorem is distribution-free. All bounds checked for both clipped cross alternatives and marginal/increment responses. Maximum observed actual/bound ratios in order: q0 .87478676; increment l1 .27866838; radial pair .40915169; projected pair .42572161; summed radial local vector .91155181; summed projected local vector .87260684. All <=1. These are floating-point diagnostics, not certified numerical privacy bounds or sharpness claims. No fitting, actual Gaussian mechanism, new common comparison, or native DP execution.

VC-035: Samplewise pilot perturbation envelopes for radial marginal/increment and both factorizable cross response statistics in the combined irregular model, valid even for same-data pilots; explicit dependence on raw design error, visits and occupancy. Sections 1 and 3.
VC-036: Fixed/independent Gaussian pilot shift bound for bounded even clipped vector scores, plus exact unclipped quadratic mean-error identities. Distinct from deterministic same-data perturbation and does not remove ALG-027 confounding. Section 2.

No new assignment or closure. TASK-003/008 remain completed; TASK-011 validation execution and TASK-007 inference retain their owners. No further codec tuning or benchmark expansion suggested. No other branches modified.
