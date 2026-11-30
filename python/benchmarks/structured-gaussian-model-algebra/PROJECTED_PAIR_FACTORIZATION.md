# Factorization and conditioning of projected covariance pair moments

2026-11-29. Mathematical review of the parent TASK-011 alternative, not an additional estimator benchmark. Ideal arithmetic; stable person add/remove with public visit and occupancy caps. This note shows that both combined-model competitors use the same ordinary pair accumulator, and identifies a conditioning cost of the projected representation.

## 1. General separable projection lemma

For person i, let a finite local probe family have nonnegative weights p_ik summing to one, design vectors d_ik in R^r and bounded scalar response scores x_ik. All are functions of that person and fixed public/conditional reference only. A pair (i,j) has the product probe law p_ik p_jl. Define w_ik,jl=svec(sym(d_ik d_jl')). The projected numerator and design matrix per ordered pair are

    a_ij=sum_kl p_ik p_jl w_ik,jl x_ik x_jl,
    C_ij=sum_kl p_ik p_jl w_ik,jl w_ik,jl'.

Define the local states

    u_i=sum_k p_ik d_ik x_ik,
    Q_i=sum_k p_ik d_ik d_ik'.

Then exactly

    a_ij=svec(sym(u_i u_j')),
    C_ij(U)=sym(Q_i U Q_j), U in Sym_r.

The first identity follows by distributing products. For the second, <w,svec(U)>=d_ik' U d_jl; hence the matrix action is the symmetrization of sum_kl p_ik p_jl d_ik d_ik' U d_jl d_jl'. The equality holds even if x_ik uses arbitrary person-local nonlinear clipping; no assumption on the response distribution is needed. Neither identity holds for arbitrary pair-dependent weights, projected differences that depend on both persons, or a joint nonlinear pair score. Positive local probe weights are needed for PSD Q; the algebraic identities alone do not require positivity.

After normalized ordered pair aggregation, use the ordinary pair scatter of u_i and of svec(Q_i), followed by ALG-036's fixed reshuffle. No pair enumeration or special operator accumulator. If ||d_ik||<=1 and |x_ik|<=1, then ||u_i||<=1, Q_i PSD, tr Q_i<=1, so ALG-037's tighter safe PSD design radius applies while signed response radius stays d_N. The same proof covers any finite rank and variable number of local probes at fixed known dimension. Fixed separable probe weights need not be identical across persons, but old weights must be unchanged on adjacency. This is an exact query identity, not a population approximation or new API.

At correct fixed mean with unclipped linear scalar probes, E[x_ik x_jl | design]=d_ik' G d_jl / B² for distinct persons in the same institution and public response scale B. Then E[a]=C svec(G)/B². Clipping or an imperfect same-data pilot changes this population equation, but not the deterministic factorization or conditional privacy bound.

## 2. Specialization to combined B+C comparator

The parent STAGE_BC_SPECIFICATION §6 uses D_i=[1,ell_i], L_i=D_i/sqrt(2T_max), H_i=L_i'L_i, probe vectors a_ik=D_i e_k/(sqrt(2)T_max) for k=0,1, design d_ik=D_i'a_ik=sqrt(2) H_i e_k, and scalar x_ik=clip(a_ik' r_i/B,-1,1). Weights 1/2. Thus

    Q_i=H_i²,
    u_i=H_i x_i/sqrt(2).

Since H_i PSD with tr<=1, ||H_i||op<=1 and Q_i PSD with trace<=1. Also ||u_i||<=1 since ||x_i||<=sqrt(2). This proves exact equality to the four-pair-probe construction, including response clipping. Unlike the original global a,C block, the projected numerator's input is not L_i' z_i with radial trajectory clipping; do not conflate the two statistical targets. The conditional population normalizations differ: original E[a]=2T_max C svec(G/S²), projected E[a_proj]=C_proj svec(G/B²) before respective clipping and at correct mean.

Consequently the parent's 42-coordinate projected comparator has an alternative implementation as the very same two ordinary normalized pair scatters used in the global comparator. Its design block safely admits d_PSD(N) instead of d_N. N=8: sufficient squared radius 3.625 instead of 6.25. This does not make the entire release's squared radius smaller if each of eight blocks is rescaled separately to radius one; it reduces the decoded design-block noise variance at the same normalized noise and budget. The original comparator using d_N is safe and remains the declared initial common benchmark; optional stronger calibration must be labeled, not silently substituted. Because the exact query is unchanged by factoring the pair loop, validating the identity need not require another fit experiment. Ideal real arithmetic identity does not imply bitwise equality of floating summation.

For general rank r, if d_ik is proportional to H_i e_k and weights equal across an orthonormal feature basis, Q_i is a known scalar multiple of H_i². Check the normalization and bounds for that specific rank rather than transferring the rank-two scale.

## 3. Identifiability is unchanged, conditioning need not be

Let C and C_proj be the normalized pair design operators built from H_i and H_i² respectively, on Sym_r. For every U in Sym_r,

    <U,C U>=sum_(g,i!=j) ||H_i^(1/2) U H_j^(1/2)||F²/n_g,
    <U,C_proj U>=sum_(g,i!=j) ||H_i U H_j||F²/n_g.

The kernel of H_i equals the kernel of H_i^(1/2). The two displayed norms vanish for exactly the same U for each pair, by restricting to their ranges and using invertible positive factors there. Every weight is positive on an actual distinct pair. Hence ker(C)=ker(C_proj) for every realized design, with no generic-position assumption. They identify exactly the same linear functionals of the shared matrix in the ideal known-mean untruncated cross equations. The entire model's identification can additionally depend on other marginal moments; this is only the cross block.

For 0<=H_i<=I, H_i²<=H_i. On the full tensor space use the elementary PSD tensor-order implication A<=B, D<=E -> A tensor D<=B tensor E (difference is sum of PSD products). Compress to Sym_r and sum over pairs. It follows that

    0<=C_proj<=C.

If every H_i>=mu I for some mu>=0, then H_i²>=mu H_i and

    mu² C<=C_proj<=C.

The lower bound can instead use each pair's local product of lower eigenvalue bounds before summing. A lower bound on the actual private H_i or C is not public merely because a simulation reports it; this is a mathematical conditioning comparison, not a license for private calibration or unaccounted data-dependent selection. A public uniformly positive lower bound on H_i is false for the permitted nearly collinear and zero loading domains. In those cases the lower inequality with mu=0 remains valid but uninformative. When H_i share eigenvectors with a weak common eigenvalue eps, the weak-weak covariance direction's C eigenvalue can be order eps² while its C_proj eigenvalue is order eps^4. This follows directly by choosing identical diagonal H=diag(a,eps) for a>0, a+eps<=1, and the corresponding coordinate U=e2 e2'. It is an example on the PSD design domain, not an assertion that every such H occurs on the fixed-intercept fixture.

A useful rank-independent extension: if person-local probe covariance Q_i obeys l_i H_i<=Q_i<=u_i H_i, then the pair operators have corresponding pairwise lower/upper weights l_i l_j and u_i u_j, by the same tensor argument. If Q_i,H_i have identical kernels, the null spaces agree even absent a uniform lower bound. This separates the ability to retain covariance directions from numerical strength of their estimating equations.

These inequalities compare raw design operators in the exact normalizations above; the physical response scales, sampling covariance, clipping, encoded sensitivity, noise and reconstruction differ. C_proj<=C neither establishes that the global estimator has lower risk nor contradicts common Stage B evidence favoring projected shared covariance. It does caution against interpreting that empirical benefit as better-conditioned design or a general information monotonicity theorem. Report component-specific risk and noisy-identifiable target width (LLC-026), rather than exact rank or raw eigenvalues alone. No further optimization of these encoders is necessary before the combined fit.

## 4. Executed diagnostics

Run OPENBLAS_NUM_THREADS=1 python check_projected_pair.py (NumPy, seed 291141). Actual local container execution. 300 synthetic variable-visit group additions (100 ordinary tanh, 100 .8+.01*tanh, 100 zero loading). T_max=N=8, m=4..8, scalar B=1.5, synthetic residuals; no common fixture, fitting or Gaussian mechanism simulation. Compare explicit four-probe loops and factorized response/design operators, test contraction inequalities and safe PSD addition bound.

Maximum response discrepancy 1.5531346546082258e-16, design Frobenius discrepancy 1.149764460151469e-15, sampled PSD design addition radius ratio .23468756293032914. Smallest numerical lower-order residual -2.340651203897505e-17 (floating roundoff); upper-order minimum zero. All assertions passed. Median minimum eigenvalues, in the raw design normalizations of this experiment:

| Loading | C | C_proj |
|---|---:|---:|
| ordinary | .07365734 | .00261295 |
| near-collinear | 2.23387482e-10 | 4.67733583e-13 |
| zero | 0 | 0 |

These eigenvalues are diagnostic, not a certified numerical lower bound or statistical information estimate. Analytic identities and order bounds are independent of the experiment. No claim of sharpness of the safe radius. The explicit diagnostic accumulates full symmetric matrices in floating arithmetic; exact rational or otherwise certified upstream conversion, bounded accumulation and actual sampler law remain separate.

## 5. Coordination and stopping

Compared all sixteen branch heads and inspected new substantive longitudinal files, ASSIGNMENTS and CONNECTIONS. TASK-011 parent [STAGE_BC_SPECIFICATION](https://github.com/opendp/opendp/blob/structured-longitudinal-moments/python/benchmarks/structured-longitudinal-moments/STAGE_BC_SPECIFICATION.md) supplies reviewed fixture, 42-coordinate global and projected covariance comparators, exact population reductions, explicit clipping and privacy. Validation [LAG_BOX_AUDIT](https://github.com/opendp/opendp/blob/longitudinal-model-validation/python/benchmarks/longitudinal-model-validation/LAG_BOX_AUDIT.md) checks exact edge enumeration on the same 192 original Stage B releases: no changed parameters/objectives at stated thresholds. Real heuristic issue, no effect on that comparison. Validation accepted TASK-011, previously gated on the now available parent spec. Combined execution outstanding.

[Varying IRREGULAR_MEAN](https://github.com/opendp/opendp/blob/longitudinal-varying-coefficients/python/benchmarks/longitudinal-varying-coefficients/IRREGULAR_MEAN.md) proves optional 25-coordinate Gram/visit-mass deficit codec and sharp normalized envelope; retain parent's simpler full Gram baseline for common comparison. [Random slopes IRREGULAR_LATTICE](https://github.com/opendp/opendp/blob/longitudinal-random-slopes/python/benchmarks/longitudinal-random-slopes/IRREGULAR_LATTICE.md) gives exact rational accumulation for variable visits and private gap hats, not actual input conversion certification. [Compression STAGE_B_CLOSURE](https://github.com/opendp/opendp/blob/longitudinal-likelihood-compression/python/benchmarks/longitudinal-likelihood-compression/STAGE_B_CLOSURE.md) resolves mean quotient 20/21 discrepancy and provides weak-identification width diagnostic (not sampling confidence). The reviewer advanced with check_lattice_moments.py exact weighted row moment reference; reviewed source, not independently run, SUGGESTIONS through XREV-031 unchanged. Treat this as substantive activity. Irregular-schedules unchanged for second consecutive review since TASK-007 reassignment; retain owner until three-cycle rule. No new assignments, transfers, other branch edits, production changes or PRs/issues. This theorem is a narrow simplification for validation/parent/reviewer, not another required experiment.
