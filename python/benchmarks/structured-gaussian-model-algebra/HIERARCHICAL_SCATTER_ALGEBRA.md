# Exact hierarchical quadratic moment algebra

2026-11-30. Research only. The controlling scope is natural finite sufficient statistics and exact moment identities for regression, not approximation of arbitrary nonlinear objectives. Other agents are paused; this is direct algebra work. Source-aware exact composition and an ideal Gaussian known-variance coefficient comparison, not production implementation.

## 1. The source specializations and the common object

Read actual opendp-models default-branch source, not a conjectural API: panel/__init__.py blob 0d33460368cf1e0dc4228933393a5dbd0de9ce3e; mixed_effects/__init__.py blob 20b002e50e3f7b6b8e0192ccacd85a0c7d602a32; _moments/_grouped.py blob f31260c72a3bc2dd452e9a2356ceefe369e659e1. FixedEffectsRegressor and BetweenEffectsRegressor already select one pooled scatter, Gram precision 1 and cross precision 2, row-add sensitivity 4 sqrt(3) and 3 sqrt(3). The balanced RandomInterceptRegressor releases count and two normalized scatters, applies a scalar trace/count precision factor, repairs each scatter separately and profiles a public ratio grid. It includes a literal intercept; it excludes groups not of the public size. It is not an arbitrary unbalanced Gaussian model.

The common exact mathematical object is a profiled quadratic form. Each observation has augmented normalized row z_i=(x_i,y_i), with separately bounded feature and response blocks, nonnegative public-or-row-local weights w_i<=1, and a node g(i) of a rooted forest. Fixed coefficients theta appear in the scalar residual r_i=z_i'v(theta) (e.g. v=(-theta,1)). Each node has a latent scalar intercept b_g. Penalize differences along edges with fixed public precision lambda_g>=0, with root parent equal to zero. Consider

    min_b sum_i w_i (r_i-b_{g(i)})²
          + sum_g lambda_g (b_g-b_parent(g))².

A zero edge precision disconnects an unpenalized component; infinite precision means equality to parent. An anchored forest with positive finite edge precisions is a convenient initial domain. This is an exact penalized least squares objective, and with Gaussian errors/random increments and fixed covariance parameters its profiled residual quadratic equals the GLS quadratic obtained by Gaussian marginalization. The likelihood determinant is not in the quadratic: for fixed variance parameters and design it is constant in theta, but cannot be dropped when fitting variance parameters. No free estimation of unknown covariance or private design.

The profiled objective equals v' G v for a single symmetric scatter G. A public penalty on fixed coefficients adds to its Gram without a new statistic. Selected feature Gram and feature-response cross alone suffice for coefficient reconstruction when the objective constant is irrelevant. Keep response Gram only for a real variance, loss, or other consumer. No requirement for new tensor moments.

## 2. Exact bottom-up composition

A subtree sends a quadratic message to its parent intercept a,

    v' C v + eta (a-mu'v)².

For each node gather local rows and child messages. Local rows are mass w_i and vector z_i; child messages supply mass eta_c and vector mu_c, plus their constant scatter C_c. Form the usual additive state

    M = sum masses,
    s = sum mass times vector,
    P = sum mass times outer product,
    C = sum child constant scatters + P-ss'/M,
    mu = s/M.

At zero mass take the centered contribution zero and use zero mean. Profiling this node through its edge gives the message with constant C, mean mu, and eta=M lambda/(M+lambda), with eta=0 for lambda=0 or M=0, eta=M for lambda=infinity. This follows by completing the scalar square M(b-mu'v)²+lambda(b-a)². Evaluate root messages at a=0 and sum the root scatters C+eta mu mu'. All states are mass, vector sum, and ordinary weighted scatter; no representation growth with nesting depth. Arbitrary tree branching and unequal group sizes are allowed. Depth costs arithmetic; this is not a claim that arbitrary crossed effects fit this tree recursion.

Special cases, exact in real arithmetic:
- No random or fixed group effects: infinite edges identify all intercepts with zero, so G=T=sum w_i z_i z_i'.
- Unpenalized group intercepts: one root per group with lambda=0, G=W=sum group centered scatter. This is exactly the source within regression objective with the same bounded rows and weights.
- A finite random-intercept precision lambda: G=W+sum_g [lambda/(M_g+lambda)] B_g, where B_g=M_g mu_g mu_g'. For equal unweighted public size m this is W+B/r with r=1+m/lambda, precisely the source balanced coefficient objective at a fixed ratio, up to its common 1/m normalization. The mean-square factor is group-specific for unequal mass, so a single pair of pooled W,B does not determine the general unknown-ratio likelihood.
- Between scatter is the complementary T-W for unpenalized group intercepts. This is an exact different objective, not a special Gaussian covariance inverse on its own.
- For fixed public variance components on a nested hierarchy the same recursion profiles every level. Combining with an actual public feature/time-basis map, multivariate response, or fixed coefficient penalty preserves this quadratic identity. Arbitrary lagged private observations or group-changing preprocessing have their own stability obligations.

This is the same additive moment state and public scalar finalization throughout. It is a mathematical description, not a mandated runtime/API or proof of native numerical stability. For a general fixed graph, elimination may require matrix-valued messages even though the next row sensitivity result still holds.

## 3. Exact row insertion update and a depth-independent bound

For finite positive edge precisions, let D be the observation-to-node one-hot design and A=D' diag(w) D+L_lambda be the node penalty normal matrix. L_lambda is the anchored graph Laplacian; A is symmetric positive definite. Let B=D' diag(w) Z and T=Z' diag(w) Z. The profiled scatter is G=T-B' A^-1 B. Inserting a row z of weight omega in [0,1] at node j gives

    a = (A^-1)_{jj},
    mu = e_j' A^-1 B,
    Delta G = omega/(1+omega a) (z-mu)(z-mu)'.

This follows by the rank-one Sherman-Morrison formula, or the Schur complement of the new scalar squared residual. It is a PSD rank-one increment; deletion is its reversal. No assumption of public group sizes.

Key property of nonnegative difference penalties: A has nonpositive off-diagonal entries and nonnegative row sums; A^-1 is entrywise nonnegative. For completeness, solve A b=f>=0; a negative minimum at node j has (Ab)_j<=0, with strict inequality if the node has positive anchor/mass or a neighbor above the minimum. Equality forces propagation of the negative minimum through its positive-edge connected component, contradicting a positive anchor/mass. Thus b>=0. Also A 1 = D' w + anchor, so A^-1 D'w <=1 entrywise. The node prediction mu is a *subconvex combination* of old rows: coefficients h_i=w_i (A^-1)_{j,g(i)}>=0 and sum h_i<=1. Equivalently a convex combination including the zero row. Consequently each normalized feature/response block of mu is still in its unit ball.

Put t=1/(1+omega a) in [0,1]. Then the profiled change is omega t (z-mu)(z-mu)', raw change Delta T=omega zz'. For every selected normalized Gram or rectangular cross block, ||Delta G_block||F<=4. For selected feature Gram precision 1 and feature-response cross precision 2 this gives sensitivity 4 sqrt(3), the same as source fixed-effects regression, independent of depth, branching, or group size. For fixed nonzero finite penalties the bound may be conservative. Over an unbounded one-root group with many unit old rows antipodal to a unit new row in each field, t->1 and mu->-z, so the uniform 4 sqrt(3) supremum is necessary across this class. Ordinary regression alone has a sharper sqrt(3) radius and should use it; do not impose the hierarchical worst-case calibration on every specialization.

The same argument handles any fixed anchored graph of pairwise nonnegative difference penalties. Zero-precision edges are disconnected. An unanchored connected component with old positive observation mass still has invertible A and sum h=1. An empty unanchored component contributes zero, and the first positive-weight observation can be fit exactly by a constant, so its profile increment is zero. Infinite edges can be contracted before applying the result. No general fixed-coefficient random slope or crossed-loading claim: arbitrary private loadings or penalties with signed graph weights can break the subconvex property. Privacy requires that inserting one row changes only its observation term and stable group membership; the forest/graph penalty template must remain fixed or be a stable occupied portion of a fixed template with empty branches eliminable without affecting old terms. Arbitrary private topology or regrouping is not justified by the update identity.

## 4. Joint raw and profiled scatter, with the same existing geometry

This transfers the reviewer's WITHIN_BETWEEN_GAUSSIAN result beyond a single within-group residualization. For each normalized block define Delta U=Delta G/4 and Delta V=Delta T-Delta U. Since mu is subconvex and t in [0,1], the existing product-ball proof gives both ||Delta T_block||F<=1 and ||Delta G_block/2-Delta T_block||F<=1. To see the latter, by convexity in t check t=0,1. At t=1 the block is [z_i,mu_i] J [z_j,mu_j]' with J=[[-1,-1],[-1,1]]/2. Rectangular independent-block supremum is one, by separate convexity and unit-vector Gram matrices; diagonal blocks are a restricted instance of the same bound. Multiplying by omega cannot increase it.

For any common copy correlation c in (-1,1), the squared encoded change
    ||Delta U||²+||Delta V||²+2c <Delta U,Delta V>
      = (1+c)/2 ||Delta T||² +(1-c)/2 ||Delta G/2-Delta T||²
is at most K, where K is the sum of selected normalized block precisions. This is exactly the already-studied two-mode linear factor, now for an exact deeper hierarchy. A single source-style selected Gram/cross workload has K=3. No general new covariance optimization, no claim of sharpness or Pareto maximality for every particular forest. This is useful if a genuine consumer needs both marginal and conditional slopes; otherwise release only the intended profile. The metric here is one row add/remove, not replacement or arbitrary user contributions.

For whole independent groups of fixed public size m and normalized scatter G_g/m, profiling gives 0<=G_g<=T_g in PSD order. Each normalized field's diagonal-block trace is <=1. Thus selected feature Gram has Frobenius norm <=1 and the cross block has Frobenius norm <=1 (PSD block factorization/Cauchy-Schwarz), giving radius sqrt(3) in the same precision-1/2 selected coordinates. A single eligible group insertion/removal is a single bounded contribution, exactly as source balanced eligibility. The bound holds also when one row toggles inclusion of one group at size m, assuming the source's exact eligibility semantics. This is a different change set from arbitrary unnormalized row edits. A private arbitrary normalization cannot be substituted without deriving its stability and statistical effect.

## 5. Executed diagnostic and narrow source comparison

Executed check_hierarchical_scatter.py in the local container, NumPy, seed 291152 (local and committed script git blob verified identical: 96ca5377d148e08a7f512f49fd2d879390a16996), OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1. 500 random forests of 1--12 nodes, 0--49 observations, positive finite edge precisions, separate unit-ball feature and target blocks (3 and 2 dimensions), weights in [0,1]. Compared actual recursive state against dense Schur complement and against insertion formula. Max recursion discrepancy 1.80412e-14, insertion discrepancy 1.79857e-14, minimum interpolation weight 0, largest sum .9999999079. Max sampled block norm in second common mode .928888; maximum selected change / bound .304507. All assertions passed. 200 additional balanced fixtures x3 exact specializations (ordinary, within, known-ratio) passed, max error 1.77636e-14. Floating diagnostics, not numerical privacy certification or proof by sampling.

Narrow known-variance coefficient-only comparison: public group size 4, feature dimension 3, separate feature unit ball and response cap 1, truth (.4,-.25,.15), residual SD .08, random intercept SD .08 sqrt((ratio-1)/4). n_groups 32/256, rho .1/1, public ratios 1/5, 80 paired datasets per cell (640 instances). All groups eligible, one whole-group add/remove, not a row comparison. No literal intercept in either comparator (explicit adaptation of source mixed-effects codec/decoder to a fixed public zero intercept), no fitted ratio, no unknown variance estimator claim. Response clip applied to both; test loss against true mean on fresh bounded design. Empirical reference is exact clipped-data known-ratio GLS.

Source-style comparator releases count,W/m,B/m with actual source trace/count precision factor and radius sqrt(5), independently PSD-repairs both scatter blocks, then solves at the granted ratio with source spectral floor. It does not perform the source's unknown-ratio grid fit or release residual/random-intercept variance estimates. Direct selected comparator releases G/m feature Gram and cross with Gram precision 1 and cross precision 2 and radius sqrt(3), then uses corresponding source-style Gram floor. Also apply the direct floor to source-style decoder as a postprocessing control. Direct noise and source noise independent conditional on paired data. Each alternative separately calibrated; not simultaneously released. Exact ideal Gaussian source factor reproduced in isometric coordinates; no native calls, no independent public dataset, no empirical comparison of deeper hierarchy fits.

| Groups | rho | ratio | Source-style sample coefficient MSE | Direct sample MSE | Source common-floor MSE | Paired direct-source diff (SE) |
|---:|---:|---:|---:|---:|---:|---:|
|32|.1|1|.220735|.105084|.246450|-.115651 (.015898)|
|32|.1|5|.175697|.164815|.182805|-.010883 (.018419)|
|32|1|1|.057765|.039915|.060734|-.017850 (.008322)|
|32|1|5|.061758|.059022|.076583|-.002736 (.008687)|
|256|.1|1|.012218|.005790|.012218|-.006428 (.001243)|
|256|.1|5|.011373|.007263|.011373|-.004111 (.001264)|
|256|1|1|.001429|.000468|.001429|-.000961 (.000120)|
|256|1|5|.001117|.000902|.001117|-.000215 (.000127)|

Prediction mean MSE source/direct in row order: .068004/.032434, .052981/.049908, .017624/.011759, .018807/.018007, .003681/.001783, .003441/.002231, .000456/.000162, .000347/.000276. All eight means favor direct, but several paired differences are small relative to Monte Carlo SE. Different reconstruction (full PSD repairs vs selected Gram floor) also affects outcomes; no claim that sensitivity alone explains the differences. Direct uses 9 coordinates vs source 21 in this fixed no-intercept example. Both use a single traversal in principle; no timing benchmark. This is a useful specialized comparison of *known-ratio coefficient estimation* with a source-style reusable joint release, not evidence that direct moments replace the unknown-ratio mixed-effects estimator or fit arbitrary nested covariance better. The source fixed-effect objective and sensitivity are recovered losslessly, not just approximated.

## 6. Consequence for the narrowed research

The useful shared abstraction is a quadratic moment algebra with scalar elimination: additive weighted Gram/cross states, exact centered-scatter identity, public scalar shrinkage, hierarchical composition, and the actual protected-unit change geometry. A single public-parameter specialization can retain only the selected quadratic coefficient workload; an estimator for unknown covariance may need richer exact moments. For unknown ratios and varying group sizes, derive a natural exact size-stratified or population-moment representation if it is statistically useful, not an arbitrary polynomial approximation of the likelihood. Existing source balanced ratio-profile estimator and previous selected pair covariance identities remain meaningful comparators. No separate generic optimizer, full covariance engine, or tensor abstraction required by this theorem.

Paused all agent coordination; no nonresponse assessments or new assignments. TASK-014 withdrawn from scope; prior results preserved. Direct research focus next: identify which exact grouped moments give competitive estimates of unknown variance components under unequal occupancy and mixed-effects composition, benchmark against actual source special cases with identical information. Do not equate success at known variances with complete mixed-model competitiveness. No production or sibling branch edits.
