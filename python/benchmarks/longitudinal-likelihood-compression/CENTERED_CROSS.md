# TASK-009 follow-up: direct weighted centering of the cross-person covariance equation

2026-11-29. Independent identification contribution, not a duplicate full Stage B estimator. Follow-up to TASK_009_IDENTIFICATION. Whole-person add/remove, stable group IDs, unchanged old records, one institution per person, public occupancy cap N>=2, ideal arithmetic. Independent institutions and iid exogenous person covariates within/across them for the statistical results only. Fixed or independent mean pilot for population equations; conditional privacy at any fixed DP pilot, with its separate accounted budget. No production or inference claim.

## 1. A cheaper correction than the exactly unbiased cross-institution U-statistic

The previous cross-institution correction uses 12 additional scalar accumulator coordinates at rank two and a nonlinear noisy count decode. Its noiseless bias reduction is strong but does not establish practical private utility. A simple alternative accepts finite-institution centering bias in exchange for no extra released coordinates.

Use the projected clipped residual v_i=L_i' z_i, ||v_i||<=1, and H_i=L_i'L_i from TRAJECTORY_MOMENTS. Let p_g=mean_i v_i, w_g=n_g-1 for each nonempty institution, W=sum_g w_g, M=sum_g w_g p_g. Empty groups contribute zero. The ordinary pair statistic and design operator are

    A=sum_g (1/n_g) sum_(i!=j) sym(v_i v_j'),
    C(S)=sum_g (1/n_g) sum_(i!=j) sym(H_i S H_j).

Define the direct centered response statistic

    Q=A-M M'/W       (W>0),
    Q=0              (W=0).

W=0 implies all institutions are singletons or the dataset is empty, and A=M=C=0. This is exactly the within-institution distinct-person pair statistic evaluated after subtracting the weighted grand projected mean M/W from every v_i. It is not a PSD scatter; do not assume Q>=0. It differs from subtracting a mean separately within each institution, which would erase shared-effect signal. Release Q and C rather than A and C; same 3+6 scalar coordinates at rank two. M,W are internal accumulators, not separately released, and the nonlinear quotient has its own global sensitivity proof below. A different application needing W as an output must account for its release. No implicit public count.

### Population finite-institution bias

For a fixed or independent mean pilot, assume iid exogenous designs and independent individual disturbances within and across institutions conditional on the shared effect b_g. Let f(b)=E[v_i|b_g=b], mu=E f(b), K=Cov(f(b)), U=E Cov(v_i|b_g). These definitions permit person-local clipping. Conditional only on the occupancy vector, not realized covariates,

    E[A]=W (mu mu'+K),
    E[M M'/W]=W mu mu'+ (1/W) sum_g w_g² (K+U/n_g).
    E[Q]=W K - (1/W) sum_g w_g² (K+U/n_g).

Proof: distinct people in one institution are conditionally independent given b_g; p_g has mean mu and covariance K+U/n_g; the p_g of distinct institutions are independent. Thus common projected population mean contamination cancels, but weighted group means are noisy and the correction subtracts a PSD finite-institution term. Relative to E[A] minus its mean-error term, bias divided by W is exactly -sum w_g² Cov(p_g)/W². For ||v_i||<=1, tr Cov(p_g)<=1; therefore the absolute Frobenius/trace norm of the unnormalized PSD bias is at most sum w_g²/W<=N-1, and after division by W it is at most (N-1)/W. This is an absolute moment bound, NOT a relative covariance error or a fitted risk bound. Weak identification can amplify it. It also explains why the earlier exactly unbiased correction may be useful at small G, if its extra noise is tolerable.

In the unclipped Gaussian model with fixed mean error m(X_i), K=2 Hbar Lambda_norm Hbar, Hbar=E H_i and Lambda_norm=T Lambda_phys/R². Thus Q removes the O(W) mean-error bias, leaving O(N) total finite-institution bias for bounded occupancies and finite second moments (the explicit unit trace bound uses clipping). C retains its original conditional population mean W [S->Hbar S Hbar]. Conditional on realized designs the heterogeneous mean terms need not cancel. With clipping, f(b) is nonlinear and K need not equal that raw Gaussian covariance expression. No claim of conditional unbiasedness given realized private design or a same-data DP mean pilot. Marginal lag equations are not corrected by Q.

For any common shift c of the projected v_i, A changes by M c'+c M'+W c c', M changes by W c, so Q is invariant **samplewise**, even if the common shift was data-dependent. If shift is applied after projection with no additional clipping, direct isotropic Gaussian release at a fixed public scale has the same conditional output law for identical Q,C. This is stronger than the earlier noisy-accumulator reconstruction, whose noise need not respect translation. Both datasets must meet the advertised bound for the privacy guarantee. A shift applied before clipping can change all v_i nonlinearly and breaks this exact invariance. General heterogeneous shifts cancel only in the population setting above.

## 2. Direct addition sensitivity

At fixed pilot, old size n>=1 in changed group, add bounded v_x. The weight sum changes by +1 and

    M'-M=(p_g+n v_x)/(n+1)=d,  ||d||<=1.

Group creation leaves W,M,A,C,Q unchanged (the added singleton has weight zero), including first creation. A removal is the reverse of an addition. The ordinary pair statistic has Frobenius change <=d_N=3-4/N as previously proved; likewise the isometric Frobenius norm of C as a symmetric operator matrix has change <=d_N. To bound the centering term, for W>0 interpolate along t in [0,1], S(t)=M+t d, w(t)=W+t, m(t)=S(t)/w(t). Since ||M||<=W, ||d||<=1, ||m(t)||<=1. Differentiate S(t)S(t)'/w(t):

    d/dt [S(t)S(t)'/w(t)]=d m(t)'+m(t)d'-m(t)m(t)'.

Frobenius norm <=3. Integrate along t: ||Delta(M M'/W)||F<=3. If W=0 and becomes 1, the quotient change is d d' of norm<=1, so the same envelope applies; no division by zero. Therefore

    ||Delta Q||F <= d_N+3 <=6,
    ||Delta C||F <= d_N<=3.

For the standalone cross-only moment workload, encode (Q/(d_N+3), C/d_N) and use squared radius 2. The uncentered comparator uses (A/d_N,C/d_N) with the same encoded squared radius. Both are safe sufficient calibrations, not exact joint radii. At N=8, A and Q bounds are 2.5 and 5.5; for the response block variance inflation is (5.5/2.5)^2=4.84 at equal total rho and the stated allocation. C variance is unchanged. This shows why eliminating output dimensions alone cannot guarantee useful privacy cost. In the joint 19-coordinate covariance representation the other blocks also need their original calibration; centering Q alone does not eliminate mean-pilot bias from marginal equations.

The state is small: per group accumulate H=sum H_i, p_num=sum v_i, pair numerators via forward distinct-pair updates, then n-normalize; additionally accumulate global M,W and A,C. No pair-of-institutions loop, no global noisy quotient. Norms of group sums <=N, within-pair numerator <=N(N-1), global M norm <=W<=total people, centered subtraction has potentially large cancellation. One can compute Q as centered pair sums in a second pass at M/W (same ideal result); the proof is for the exact global statistic, not a claim of finite-precision stable implementation. Public total-size bound or certified accumulator arithmetic and clipping/encoding error bounds still required (XREV-031). The numerator and denominator do not need to be exposed. No generic new mechanism or API proposed.

## 3. Executed privacy stress diagnostic

Executed the actual committed run function in centered_cross.js in the JavaScript tool runtime, 18 rows x48 paired replicates=864 synthetic datasets. CLI node centered_cross.js 48 not separately executed. Seeds 82947/82948, Mulberry32 and Box-Muller. T=N=8, G=32/128, occupancy uniform 4..8, raw ell=tanh(u+w_t), independent Gaussian effects; shared covariance [[.5,.1],[.1,.25]], residual variance 1, phi=.65, individual intercept .5, residual radius 4 sqrt(8). Same imposed fixed heterogeneous mean error as TASK_009_IDENTIFICATION, scale 0,.6,1.2. All residuals radially clipped. Each row uses different generated datasets, but within row all methods share each dataset. This is a targeted shared-covariance-only experiment with imposed mean error; not the lead's six-parameter matched DP-pilot benchmark, not common Stage B seeds, and does not include a released mean pilot. The entire listed rho=.1,1,10 goes to the shared cross-only covariance query, so cannot compare absolute risk against an actual split-budget mean/covariance pipeline.

Uncentered and centered direct Gaussian releases use the normalized two-block calibration above, coordinate SD=1/sqrt(rho); C is a symmetric 3x3 operator with off-diagonal entry variance half diagonal. Couple the independent Gaussian A/Q noise across methods by the same three standard normal coordinates, and share C noise; separate mechanisms not simultaneous. Both fit the shared covariance from response/design equations using the same ridge inversion of the noisy 2C operator (ridge=4*d_N²/rho+1e-6), then project physical covariance eigenvalues into [0,4]. Noiseless controls use the same repair with negligible ridge, not a raw unclipped reference. No exact joint radius, optimal weight or matched target application-specific loss certificate. Ridge chosen publicly as a noise-scale heuristic; it does not account optimally for response block variance differences. No inference, unknown-mean fit or likelihood comparator. Complete per-row MSE and paired SE in centered_cross_results.json.

Physical shared covariance squared Frobenius MSE, uncentered / centered:

| G | rho | Shift 0 | Shift .6 | Shift 1.2 |
|--:|--:|--:|--:|--:|
|32|.1|5.9976 / 10.0453|6.9054 / 10.5239|8.4007 / 10.5733|
|32|1|2.1307 / 5.4534|2.8669 / 5.0536|4.9894 / 5.3596|
|32|10|.3821 / 1.4513|.6560 / 1.1077|3.7978 / 1.3341|
|128|.1|1.4124 / 4.2562|2.1984 / 5.1935|5.5001 / 5.3976|
|128|1|.2780 / 1.1449|.3733 / .6333|2.9882 / .5297|
|128|10|.03654 / .09332|.30137 / .13353|2.97138 / .10583|

Centered wins 5/18 row mean comparisons; 4 of those at the stronger rho>=1 settings. At G=128,rho=1,shift=1.2 paired centered-minus-uncentered MSE=-2.45851 (MC SE .12542); at G=128,rho=10,shift=.6, -.16784 (.02752); at G=128,rho=.1,shift=1.2, -.10252 (.53758) is too small relative to Monte Carlo uncertainty for a strong conclusion. Correct-mean rows all lose with the centered private release. At G=128,rho=10,shift=1.2, noiseless uncentered/centered loss 2.92531/.02757; private counterpart 2.97138/.10583. The principal gain is bias removal in a large-shift, lower-noise regime, not default covariance efficiency. Clipping fraction about .1-.3% at shift 0, .4-.75% at .6, 2.7-3.1% at 1.2. Sampled removal maximum A change / bound .23457, Q change / bound .06417, all checks passed; small observed values are not a privacy certificate. Max samplewise common post-projection shift discrepancy 1.77e-13. No tests of native numerical execution.

Decision: do not propose centered Q as a default or spend further effort optimizing its Gaussian precision absent evidence from the actual private mean pilot. It is a low-dimensional robustness option for a specifically demonstrated mean-error bottleneck. It improves the previous exactly unbiased correction's release size, not necessarily its fitted risk; that correction was tested noiseless only. The large remaining private noise at small G/strong privacy is consistent with the lead's actual pilot study. The imposed shift may be much larger than a useful actual mean pilot error. In particular lead's aggregate noiseless compact shared loss .03620 at DP mean versus .02415 at oracle mean is far smaller than its private compact shared loss .64069; these are different estimators/fixtures, not a matched quantitative transfer. This suggests deferring additional mean corrections until the common Stage B comparison demonstrates a relevant benefit.

## 4. Independent lead review and TASK-009 disposition

Read longitudinal-random-slopes TASK_009.md blob bfec71d199c1070f25364828a37d4df5993ced9f. Checked its stated projection rows against the Stage B covariance: visit variance row uses (s+vi)+G00+2 ell G01+ell² G11; h-lag difference variance is s(1-phi^h)+(ell_t-ell_(t+h))² G11/2; cross projected loading products span Sym(2) when both persons' loading columns span R². The transform q=(s+vi,s(1-phi),s(1-phi²),svec(G)) is injective on s>0, |phi|<1 with stated inverse, and does not assume positive shared eigenvalues. Marginal variance row norm <=sqrt(5) under |ell|<=1 and the scaled pair rows have norm <=1. Thus the lead's sufficient rank proof is valid; it agrees with LLC-020 and its simpler dictionary is adequate under that full-rank-pair condition. It need not preserve every marginal direction when that condition fails; the broader null test remains the appropriate diagnostic.

At correct mean and fixed covariance reference, the positive rank-one population Jacobian argument and unique root test for its linearized covariance coordinates are sound under the stated model; the observed curvature can be indefinite and flooring is heuristic. Conditional DP calibration of the bounded marginal/normalized pair score is independent of Gaussian sampling assumptions, while same-data pilot statistical dependence remains a limitation. The lead's actual matched split-budget experiment is a substantive negative result for local bounded refinement, not proof that every projected score or private likelihood estimator fails. No need to duplicate it. Its separable compact pair kernel and nonseparable reference-dependent characteristic terms satisfy the distinction in LLC-022. No independent execution or code audit of its full benchmark claimed; mathematical review and reading results only.

Beginning-of-iteration coordination: ASSIGNMENTS.md e5838989218eed7e24eaa60b04ef45390926d0a0 (third progress review, TASK-009 active, TASK-010 new parent/validation integration); CONNECTIONS.md d92a67ae0bcc648cddcd985bb73ac72491acca57 (new ALG-030–032); SUGGESTIONS.md e7e498c69838cec6d0bd23796820f227a35aeb5a (unchanged through XREV-031); parent README 4ebd3b703a3d003642c1936ff490fd1314d5c5d5; algebra MEAN_NULL_COVARIANCE.md b7353e7e5473bbaf88746eaba1dcf9131e6c2a76. The coordinator's progress review predates the lead's latest TASK_009 and our TASK_009_IDENTIFICATION, so do not infer a rejection or closed status.

- ALG-030 adopted: exact raw two-person mean-annihilation loses three intercept-related covariance directions; centering projected cross moments uses a different iid-design population assumption and does not claim an exact design-conditional mean-null contrast.
- ALG-031 accepted as a sufficient mixed-triple identification alternative; defer implementation as directed, since additional tuple complexity is not justified by the lead's current noise-dominated fit. Q does not substitute for triple's design-conditional exact mean annihilation or identify marginal nuisance.
- ALG-032 adopted: scoped Stage A accepted, normalized pair primitive a concrete mathematical need. No new generic runtime or library architecture proposed.
- XREV-029/031 adopted: explicit compact state, global change formula, quotient and accumulation range supplied; no certified numerical bound. XREV-030 adopted: matched privacy/noiseless comparisons and paired uncertainty; no duplicate broad Stage B benchmark. No new review IDs.
- TASK-009 identification component **delivered, independently reviewed lead's scoped rank/stability result; recommend coordinator accept scoped completion**. Overall status remains active until coordinator updates it. TASK-010 belongs to parent and validation; handoff this note, TRAJECTORY_MOMENTS, TASK_009_IDENTIFICATION and lead TASK_009 as compatible candidate results. No need to retune centered covariance or score allocation by default.

Broadly reusable result **LLC-023**: directly privatized globally weighted centered normalized cross-person scatter, requiring no extra output coordinates; bounded whole-person change <=d_N+3, exact common post-projection shift invariance, and explicit finite-institution PSD bias under iid design and independent institutions. Removes heterogeneous fixed mean-error contamination only in population under stated assumptions; clipping and same-data pilots not generally solved. Executed stress study identifies a bias/variance crossover rather than uniform superiority.

No other branches, production code, PRs or issues modified.
