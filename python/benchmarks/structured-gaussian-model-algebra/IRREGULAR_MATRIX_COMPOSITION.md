# Combined irregular OU covariance and private matrix random effects

2026-11-29. Research-only ideal-arithmetic composition result following scoped Stage B and C milestones. This is a selected moment candidate, not a benchmark of an integrated B+C private estimator, an exact Gaussian likelihood representation, or a production mechanism.

## 1. Model and separate mean stage

Person i in institution g has m_i observed visits, 1<=m_i<=T_max, at distinct increasing private times t_ij. Each gap belongs to a public compact positive range [g_min,g_max]. Stable membership and whole-person add/remove, with public institution occupancy cap N (no displacement). Conditional on exogenous raw designs/schedules, assume independent institutions, individual effects and stationary Gaussian OU errors:

    y_i = X_i beta + D_i b_g + a_i 1 + e_i,
    D_i = [1,ell_i], |ell_ij|<=1,
    Cov(b_g)=G PSD, Var(a_i)=nu>=0,
    Cov(e_i)_jk=s exp(-lambda |t_ij-t_ik|), s>0, lambda>0.

For example ell=tanh(raw x); X includes a fixed public time basis and its products with the actual observed within/between decomposition. The mean can be estimated with a person-local bounded augmented Gram retaining the literal intercept: keep 1 of length m_i, jointly clip other columns and y to sqrt(R²-m_i), for public R>=sqrt(T_max). Release selected normal equations at safe Gram radius R², including the actual sum of visit counts in the intercept diagonal. The regular fixed-T/basis equalities need not hold on the observed schedule; do not decode this as T times persons, or transfer PRIMARY_BASIS's exact regular quotient. Private visit times and raw loadings stay person-local. The clipped working mean model differs from the raw model, particularly because the intercept is fixed. For any frozen private beta_p, apply the raw mean residual map then clip to public S>0 in L2, z_i=clip(y_i-X_i beta_p,S)/S. This conditional transform has ||z_i||<=1 and preserves old records on addition. Mean and covariance budgets compose sequentially. Statistical identities below hold at a correct fixed mean before residual clipping; a same-data pilot does not imply conditional Gaussian residuals.

Normalize physical parameters s0=s/S², nu0=nu/S², Gamma=G/S². Write L_i=D_i/sqrt(2 T_max), H_i=L_i'L_i, v_i=L_i'z_i. Then ||H_i||F<=tr(H_i)<=1 and ||v_i||<=1 on the bounded domain. Keep T_max fixed, not m_i, in this normalization.

## 2. A triangular selected covariance system

Use the ordinary normalized ordered distinct-pair response scatter a and shared design operator C:

    a=sum_g (1/n_g) sum_(i!=j) svec(sym(v_i v_j')),
    C(U)=sum_g (1/n_g) sum_(i!=j) sym(H_i U H_j).

Empty/singleton groups contribute zero. The same conditional expectation as the regular trajectory dictionary holds even for unequal visit schedules:

    E[a | designs]=2 T_max C svec(Gamma).

No matching times needed. The design operator is PSD; its null consists exactly of U with H_i^(1/2) U H_j^(1/2)=0 for all ordered within-group pairs. Positive definiteness of C is a sufficient condition for identifying G from this block (not necessary for identification by every possible marginal statistic). The proof and ordinary pair-scatter decoder from ALG-036 apply directly.

Let P be person count; define marginal mean energy and design statistics

    q0=sum_i (1/m_i) sum_j z_ij²,
    w0=sum_i (mean_j ell_ij, mean_j ell_ij²).

Then E[q0]=P(s0+nu0+Gamma00)+2 w0,1 Gamma01+w0,2 Gamma11. This is person-weighted, not visit-weighted. For each person with m_i>=2, let d_ij=t_i,j+1-t_ij. Split positive gaps into public short/long classes c with every short gap strictly less than every long gap; boundary ties assigned consistently. Per-edge weight p_i=1/(m_i-1). Single visits give zero edge contributions. Define

    q_c=sum_(i,j in c) p_i (z_i,j+1-z_ij)²/2,
    w_c=sum_(i,j in c) p_i (ell_i,j+1-ell_ij)²/2,
    F_c(lambda)=sum_(i,j in c) p_i (1-exp(-lambda d_ij)).

The individual and shared intercepts cancel in the differences, but the shared random slope does not. Thus

    E[q_c]=s0 F_c(lambda)+Gamma11 w_c.

The term w_c is private design information and cannot be dropped even though the OU kernel depends only on gaps. Shared intercept-slope covariance cancels from these increments because the first loading difference is zero. General rank r uses the symmetric outer product of the full loading difference (bounded by the public loading cap), without changing the logical triangular reconstruction.

**Exact population identification theorem with full design functions:** If C is positive definite, P>0, s0>0 and each gap class has positive mass, the six parameters are globally identified by the equations above. First solve G from a,C. Correct the increment expectations by subtracting Gamma11 w_c. Their ratio is F_short(lambda)/F_long(lambda), strictly increasing by the irregular worker's separated-gap proof: F'_c/F_c is a positive weighted average of d/expm1(lambda d), strictly decreasing in d. Determine lambda, then s0, then nu0 from q0. This is a global conditional-population result for full exact F_c, not for fitted noisy ratios. If classes separated by a<b, a public lower bound on d log(F_short/F_long)/d lambda over [lambda_min,lambda_max] is min_lambda [a/expm1(lambda a)-b/expm1(lambda b)]>0. Near collinear loadings, slow/fast decay, missing pair or gap classes and s=0 are explicit gates. An exact population identity for raw residuals is not a claim that clipping or a DP mean pilot preserves it.

## 3. Compact private gap representation and bounded approximation

Actual gap functions are private. Do not use exact F_c in reconstruction unless the schedule is certified public. For each class choose a public grid including endpoints, with piecewise linear nonnegative hat functions summing to one on that class, and aggregate H_c,k=sum p_i hat_c,k(d_ij). Use separate grids so the class discontinuity is never interpolated across. The total hat mass per person is at most one. If K is the total number of grid coordinates, approximate

    Fhat_c(lambda)=sum_k H_c,k (1-exp(-lambda d_c,k)).

On any interval of width h, concavity in gap and |second derivative|<=lambda² give

    0<=F_c-Fhat_c<=mass_c lambda² h²/8.

For lambda in [lambda_min,lambda_max] with positive g_min, uniform relative error epsilon<=lambda_max² h²/[8(1-exp(-lambda_min g_min))]. For epsilon<1, Fhat is positive on nonempty classes and the log ratio error is <=-log(1-epsilon) because both relative errors are one-sided. If one solves Fhat ratio=exact ratio, the true rate error <=-log(1-epsilon)/kappa where kappa is the separated-support lower slope bound above. If constrained fit minimizes absolute log-ratio error on the public interval and the exact target is within the true range, a safe 2 factor follows by comparison at the true lambda. Noise, clipping, pilot error and design-matrix conditioning are additional, potentially larger terms. This bound is conservative; existing log-gap relative interpolation may be sharper. Do not require exact gap functions for global identification after approximation; only an approximate estimating equation is released.

No fixed-dimensional exact *linear additive* gap dictionary can represent F_c(lambda) for every lambda in an open interval and every continuous private gap measure even when total mass is public: distinct positive rates give linearly independent functions 1-exp(-lambda d) on any nonempty open gap interval (differentiate once and use independence of exponential functions, e.g. Vandermonde at an interior point). The same argument applies to arbitrarily many rates. This restriction is on exact linear recovery, not arbitrary nonlinear encodings, finite public time alphabets, or selected estimating equations. It explains why the combined model is simple while its global exact reusable representation is not.

## 4. Complete safe joint calibration using existing operations

Encode the following eight blocks by their indicated addition radii on the actual normalized residual domain:

| Block | dimension | safe radius |
|---|---:|---:|
| P | 1 | 1 |
| q0 | 1 | 1 |
| w0 | 2 | sqrt(2) |
| q_short,q_long | 2 | 1 |
| w_short,w_long | 2 | 2 |
| H (all class hats) | K | 1 |
| a | 3 | d_N=3-4/N |
| C or M before reshuffle | 6 | d_PSD(N)=sqrt(4(N-1)^2+(N-2)^2)/N |

For q increments, each nonnegative per-person pair energy is weighted by 1/(m_i-1). The total <=1: when m_i=2, (z_2-z_1)^2/2<=||z||²; when m_i>=3, sum differences squared <=4||z||², and division by 2(m_i-1) suffices. For w increments each (ell_next-ell)^2/2<=2, so total <=2. Positivity of the partition implies L2 norms bounded by total mass. H weights also have L1<=1. q0<=1 and w0 norm<=sqrt(2). The pair bounds are ALG-037 and the general signed radius; singleton creation changes neither. N=1 requires dropping the pair blocks and shared covariance identification cannot be assumed. If using M, decode C with K from ALG-036 (symbol K there is the operator, not the number of hats). Apply before or after noise with explicitly different covariance laws.

Total dimension 17+K, joint encoded squared radius <=8. Standard ideal Gaussian SD sqrt(8/(2 rho_c)) in the joint normalized coordinates. One can drop or combine coordinates on a specific actual domain; no sharpness or precision-optimality assertion. Per-person statistics are additive, and both pair blocks use ordinary normalized group pair scatter. Thus this combined B+C covariance candidate requires no new aggregation primitive or higher-order tuple operations beyond bounded local maps, weighted sums, existing stable pair scatter and public decoders. Computational complexity linear in visits and persons for fixed rank and hats; group state O(r^4) at general rank. Production needs actual bounded arithmetic, grouping/cap, exact/rational accumulators or certified error bounds and sampler law; the lattice work on regular schedules is an input, not a proof for the new private hats.

Reconstruction: use only noisy P, w0, w_c, q_c, H, a,C; public count floors, projected nonnegative hats, bounded covariance PSD reconstruction, public decay interval and constrained small fit. No use of actual private gap histogram, C condition number, realized counts or raw data to choose noise or model. Rank failure needs explicit fallback/estimand choice based on permitted public or DP information. A first benchmark should use a simple sequential decoder and match the strongest regular projected/compact alternatives. Conditional Gaussian population equations and public exogenous design assumptions do not guarantee utility under strong privacy. No additional benchmark requirement until the fixture is agreed.

## 5. Executed local diagnostics

Run OPENBLAS_NUM_THREADS=1 python check_irregular_matrix.py (NumPy/SciPy). Actual container execution, seed 291137, T_max=N=8. 300 adjacent variable-visit and occupancy datasets, signed residuals, PSD design atoms, normalized 8-block encoding; max sampled change/radius .6806469061. The script flattens the symmetric C matrix in full Frobenius coordinates for the diagnostic (redundant 9 entries instead of isometric 6, norm unchanged); production/benchmark should use the stated 6-coordinate representation.

80 synthetic conditional-population cases, eight institutions with occupancy 2..8, visits 1..8, gaps in [.2,.8] or [1.2,3], rate uniform [.2,1.8], public search interval [.1,2], random PSD shared G. Compute exact Gaussian covariance expectations, compare direct a,C solve and corrected gap ratio. Maximum absolute recovered rate/s/nu error 9.4436e-13, min C eigenvalue .15200769. On class grids [.2,1] (9 knots) and [1,3] (21 knots), max absolute interpolated rate error .00684847; across 19 candidate rates per case maximum interpolation error divided by analytic mass*lambda²*.1²/8 bound .729611. Tests concern unnormalized physical population expectations (equivalent to normalized parameters by setting S=1 for identities, without imposing a raw Gaussian cap), not a noisy fit or a common B+C generator. No assertion of uniform conditioning, confidence coverage, runtime numerical certification or empirical superiority. All algebraic bounds independent of diagnostic maxima.

## 6. Coordination and scope

Compared 16 branches, inspected ASSIGNMENTS and CONNECTIONS and reviewer SUGGESTIONS through XREV-031 (unchanged, second cycle since architecture synthesis). New milestones:
- [STAGE_B_INTEGRATION](https://github.com/opendp/opendp/blob/longitudinal-likelihood-compression/python/benchmarks/longitudinal-likelihood-compression/STAGE_B_INTEGRATION.md) supplies coherent 21/19/27-coordinate spec; its 21 mean quotient is valid but not maximal (equal between-column diagonals from PRIMARY_BASIS can remove one further coordinate in regular T=8). Its fixed-phi exact edge decoder is an explicit alternative to the executed heuristic.
- [STAGE_B_COMPARISON](https://github.com/opendp/opendp/blob/longitudinal-model-validation/python/benchmarks/longitudinal-model-validation/STAGE_B_COMPARISON.md) executes the common paired comparison with 28-coordinate mean, 19 global and 27 projected covariance workloads. Global better residual variance, projected better shared G; no universal winner; hybrid not a convincing default. [STAGE_B_REVIEW](https://github.com/opendp/opendp/blob/structured-longitudinal-moments/python/benchmarks/structured-longitudinal-moments/STAGE_B_REVIEW.md) identifies box clipping vs actual edge optimum. Benchmark explicitly labels heuristic; scoped TASK-010 can close without claiming exact solver or quotient utility. A small same-noisy-draw decoder check is desirable, not a prerequisite to the next model proof.
- [TASK_008](https://github.com/opendp/opendp/blob/longitudinal-varying-coefficients/python/benchmarks/longitudinal-varying-coefficients/TASK_008.md) delivers marginal logistic score/curvature, Taylor remainder and Huber kink/noncomposition evidence; accept scoped completion, not latent logistic mixed effects.
- [LATTICE_ACCUMULATION](https://github.com/opendp/opendp/blob/longitudinal-random-slopes/python/benchmarks/longitudinal-random-slopes/LATTICE_ACCUMULATION.md) exact rational regular covariance accumulation and rational contraction, still upstream transform/noise-law blockers.
- Irregular-schedules has no new checkpoint this cycle; TASK-007 first missed substantive review, grace period unchanged. Existing [RANDOM_INTERCEPTS](https://github.com/opendp/opendp/blob/longitudinal-irregular-schedules/python/benchmarks/longitudinal-irregular-schedules/RANDOM_INTERCEPTS.md) and [SHARED_STAGE_C](https://github.com/opendp/opendp/blob/longitudinal-irregular-schedules/python/benchmarks/longitudinal-irregular-schedules/SHARED_STAGE_C.md) are the direct source of the separated gap and irregular comparison ideas.
No other branches edited. The assignment ledger decides whether to test this combined model; do not duplicate regular Stage B or Stage C comparisons or expand the finite worker pool.
