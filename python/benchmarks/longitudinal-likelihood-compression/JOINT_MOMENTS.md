# Joint marginal and cross-person covariance moments

2026-11-29. Follow-up to INFLUENCE.md. Independent research, ideal Gaussian arithmetic. One scalar observation per person, known zero mean, exogenous bounded scalar loadings, one institution per person, stable institution IDs, person add/remove, public occupancy cap N. Shared random slope variance and residual variance unknown. This is intentionally a smaller target than general longitudinal ML. No production mechanism, inference coverage or finite-precision privacy claim.

## 1. Seven reusable coordinates and an exact diagonal sensitivity certificate

Use normalized response z=y/R, with |z|<=1, |x|<=1. Write h=x², a=xz. Let
    P=sum_i 1, H=sum_i h_i, H2=sum_i h_i²,
    G=sum_i z_i², J=sum_i h_i z_i²,
    A=sum_g [(sum_i a_i)²-sum_i a_i²]/n_g,
    C=sum_g [(sum_i h_i)²-sum_i h_i²]/n_g.
An empty group contributes zero; singleton cross terms vanish. Write s=sigma²/R², t=tau²/R². Before clipping, conditionally on exogenous designs and group sizes,
    E[G]=sP+tH, E[J]=sH+tH2, E[A]=tC.
Only seven scalar coordinates are needed for both moment families. The design coordinates are private when membership or loadings are private; all seven are released jointly. No private preliminary decision about which model to use.

The five additive coordinates change by at most one per person. The cross denominator C has absolute change <=1 (INFLUENCE.md). For A, the exact old-size n>=1 bound is a_n=(3n-1)/(n+1), by the parent's cross-person scatter argument; n=0 has zero change. Define a_N=(3N-4)/N for N>=2 (here subscript N denotes the cap, not the old size). For N=1 set a_N=0 and remove both cross coordinates, which are identically zero. For nonnegative diagonal precision weights w=(wP,wH,wH2,wG,wJ,wA,wC), the exact squared person-addition radius for N>=2 is
    Delta²(w)=wP+wH+wH2+wG+wJ+wC+a_N² wA.
Proof of upper bound: sum separate squared bounds and maximize a_n over public n<=N-1. Simultaneous attainment: take N-1 old people with x=z=1; add x=1,z=-1. All five additive changes are +1, C changes by +1, A changes by -a_N. Thus every diagonal weight simultaneously attains its upper bound, including zero weights (omitted coordinates). This is an exact finite-cap result under the full scalar domain, not for a fixed restricted design or person contributing to multiple institutions. For unbounded size take the supremum a_N ->3. If a particular model uses fixed h=.49, this full-domain bound is conservative; use the actual public design domain if it is truly invariant.

Under independent Gaussian noise on sqrt(w_i) m_i, variance after decoding is Delta²/(2rho*w_i). For isotropic cross-only coordinates [P,H,G,A,C], radius² R_c=4+a_N². For marginal-only [P,H,H2,G,J], radius² R_m=5. Joint isotropic R_j=6+a_N². A simple benchmark downweights the expensive A coordinate with wA=1/a_N, all others one, yielding R_w=6+a_N for N>=2. This is a public choice, not a privately optimized covariance.

### An explicit minimax diagonal price for supporting both workloads

A useful separate design objective is worst-coordinate marginal-variance inflation versus either standalone isotropic release, at the same rho. For shared coordinates use the smaller standalone variance; for exclusive coordinates use their own standalone variance. For N>=2, R_c>=5 (equality N=2). Let T_i=5 for P,H,H2,G,J, T_i=R_c for A,C, in units 1/(2rho). For a diagonal precision normalized to Delta²<=1, require decoded marginal variance <=gamma*T_i. Equivalently w_i>=1/(gamma*T_i). The exact sensitivity contact above gives the necessary lower bound
    gamma >= sum_i d_i²/T_i = 1+(1+a_N²)/(4+a_N²) = 2-3/(4+a_N²),
where d_i=1 except d_A=a_N. It is attained by weights proportional to 1/T_i, i.e. w=1 on the five marginal coordinates and w=5/R_c on A,C (before normalizing). No optimization is needed. At N=32, a_N=2.875, R_c=12.265625, gamma=1.755414. The full-occupancy limit is 23/13=1.769231. This certificate is for diagonal Gaussian mechanisms and coordinatewise marginal variance relative to the specified standalone baselines, not general correlated Gaussian optimality, scalar contrast variance, or fitted-model loss. In particular the joint estimator combines contrasts and has noisy denominators. The minimax diagonal candidate is analytical only; it was not one of the executed strategies below. Compare it if it serves a concrete workload rather than tuning another generic codec.

## 2. Identification and reconstruction from one noisy vector

For P>0 let a_bar=H/P. Define
    D=H2-H²/P, M=J-(H/P) G.
Then conditional mean identities give E[M]=D*t, E[A]=C*t. D is the sum of squared centered h and is zero for constant loading magnitude. C is nonnegative and can be zero when every institution has at most one nonzero loading. With both moments available the two variance components are identifiable at the moment level whenever P>0 and D or C is positive. More generally the normalized shared-variance row of the estimating matrix has signal (D,C); weak identification arises when both are small relative to sampling and release noise. This is an algebraic statement before clipping and does not guarantee accuracy or independence of the two equations.

Use noisy counts/coordinates, with public floors and clamps. Estimate a provisional t0 from nonnegative least squares on the two scalar equations (unweighted), clip to [0,tmax], set s0=max(smin,G/P-a_bar*t0). For independent coordinate noises with variances v_i, the first-order privacy noise variance of M-tD, evaluated at the unclipped population means, is
    V_m = vJ + a_bar² vG + (s-a_bar*t)² vH + (a_bar*s)² vP + t² vH2.
This is the delta-method gradient with respect to (P,H,H2,G,J), not an exact distribution after clamping or division. The variance of A-tC is exactly
    V_c = vA + t² vC
at fixed t. Its privacy perturbation is independent of the marginal contrast's privacy perturbation before data-dependent weighting. Replace parameters with noisy pilot values in the variance formulas, and compute
    t_hat = clip((D M/V_m+C A/V_c)/(D²/V_m+C²/V_c),0,tmax),
    s_hat=max(smin,G/P-a_bar*t_hat).
If both information contrasts are tiny use the public denominator-floored pilot instead. All selection and reweighting is postprocessing of one release. This is a simple errors-in-variables heuristic; it does not establish an unbiased estimator, conditional independence after estimating weights, or inference validity.

A sampling-covariance comparator: conditional on exogenous designs and Gaussian unbounded y, for symmetric quadratic forms K,L,
    Cov(z^T K z,z^T L z | design)=2 tr(K V L V).
Here V has group blocks sI+t x_g x_g^T. For the marginal contrast K=diag(h-a_bar), tr(K²)=D. For the cross contrast L block diagonal with (x_g x_g^T-diag(h_g))/n_g, tr(L²)=sum_g C_g/n_g<=C/2 because singleton groups have C_g=0. The spectral bound ||V||<=s+N*t thus gives
    Var_sampling(M)<=2(s+N*t)² D,
    Var_sampling(A)<=2(s+N*t)² C/2.
The two sampling contrasts generally have nonzero covariance. A tested heuristic adds these upper-envelope expressions with noisy plug-in values to the privacy variances, neglecting sampling correlation. The resulting weights are not certified variance estimates; even if the unclipped model were exact, envelopes may be quite loose. Exact conditional covariance, shrinkage or public reference weights may work better. An additional private design-moment release to estimate full sampling covariance would require its own utility and calibration argument. No evidence that this is necessary.

## 3. Executed matched-budget experiment

Executed the actual committed run function in joint_moments.js in the JavaScript tool runtime, 36 configurations x 80 replicates=2880 synthetic datasets; seeds 921517 (data) and 921518 (noise), seeded Mulberry32 and Box-Muller. Run locally with node joint_moments.js 80; full per-configuration results in joint_moments_results.json. The node command itself was not separately executed, but the same function was executed before commit. All results below are taken from that run.

Designs: dense signed uniform loadings [.4,1]; sparse signed {0,.1,1} with probabilities .5,.4,.1; constant signed .7 (no marginal identification of t). Independent uniform institution sizes {4,8,16,32}, institutions 32 or 256, rho=.5 or 4, physical tau²=.25,1,4, true sigma²=1; y_i=x_i b_g+e_i with Gaussian shared b_g and independent residual. Response clipped at R=5, average clipping .075%–.24%. All estimators project tau² to [0,8] physical units and floor normalized residual variance at 1e-6. Same datasets and shared per-coordinate Gaussian draws across alternatives; unused simulated coordinates in standalones are not part of their release or reconstruction. Every private alternative uses full rho on its own vector, not simultaneous composition. All mechanisms use the full scalar domain radius even for constant design. No tuning on the generated data beyond postprocessing the noisy vector.

Cross-only and marginal-only use their standalone radii, clamped design coordinates and denominator floors 1. Joint isotropic and joint weighted (A weight 1/a_N) use the privacy-noise-only combination above. Joint sampling proxy uses the weighted release and adds the public-envelope sampling proxies. Nonprivate controls reconstruct the same clipped moments without added noise; the constant-design marginal control cannot identify tau² and is included only to show that failure. No nonprivate ML, unknown beta, or matrix-valued fit here. This compares selected moment alternatives, not all mechanisms from INFLUENCE.md. New seeds and 80 replicates mean the tables should not be spliced into its earlier 40-replicate comparison.

Pooled physical shared variance MSE over six configurations per design/size, equal weighting of configurations and trials:

| Design / institutions | Cross only | Marginal only | Joint iso | Joint weighted | Joint sampling proxy | Joint noiseless |
|---|---:|---:|---:|---:|---:|---:|
| Dense 32 | .817923 | 2.303057 | .817219 | .935334 | .942835 | .578453 |
| Dense 256 | .092974 | .168140 | .094009 | .098483 | .098374 | .087950 |
| Sparse 32 | 13.211985 | 1.561900 | 2.611848 | 2.033165 | 3.455422 | .719551 |
| Sparse 256 | 1.915600 | .114599 | .137544 | .124389 | .228064 | .100429 |
| Constant 32 | .819434 | 18.712925 | .865687 | 1.107712 | 1.101652 | .497817 |
| Constant 256 | .091794 | 20.830309 | .092717 | .097481 | .097811 | .085555 |

Pooled physical residual variance MSE:

| Design / institutions | Cross only | Marginal only | Joint iso | Joint weighted | Joint sampling proxy | Joint noiseless |
|---|---:|---:|---:|---:|---:|---:|
| Dense 32 | .079687 | .427401 | .095588 | .127186 | .127854 | .007709 |
| Dense 256 | .002389 | .021676 | .002702 | .003596 | .003570 | .001017 |
| Sparse 32 | .164262 | .024556 | .057133 | .038473 | .055057 | .004604 |
| Sparse 256 | .020673 | .000841 | .001291 | .001030 | .002149 | .000633 |
| Constant 32 | .102243 | 1.281082 | .115013 | .148004 | .150448 | .004756 |
| Constant 256 | .002213 | 1.222146 | .002465 | .003442 | .003527 | .000634 |

Mean D,C for 32 institutions: dense (28.38,120.75), sparse (42.51,4.79), constant (approximately zero,107.35). Hence the moment identification diagnostic correctly separates the three regimes. In dense and constant designs the joint isotropic shared variance risk is near cross-only; in sparse designs joint weighted substantially improves over cross-only but still loses to marginal-only. For sparse 32 its MSE is 1.30x the better standalone, vs 8.46x for cross-only. For dense 32 joint weighted is 1.14x cross-only, and constant 32 1.35x. These are descriptive pooled ratios, not formal minimax or statistical significance claims. The sampling-envelope weighting is worse in the sparse cases; loose envelopes are not accurate sampling covariance estimates. The joint release is a robust representation for unknown design regimes, not a free improvement over a public oracle that already knows the appropriate moment family. If the design family is public and one estimating equation is sufficient, release only its coordinates. No need to pay for a universal moment representation.

## 4. Next research direction

The exact calibration makes the diagonal robust allocation a simple comparator if future fit loss warrants it. More importantly, extend the identification decomposition to matrix covariance: combine marginal operator sum_i H_i S H_i with cross operator sum_(g,i!=j) H_i S H_j/n_g, retaining the independent residual-variance column. Investigate a joint kernel dictionary after eliminating exact public identities, without treating PSD of the covariance operator as a guarantee of positive minimum eigenvalue. Unknown regression beta, private design tensors, clipping bias and constrained reconstruction remain separate. A private pilot+direct local score is also a valuable comparison, but no direct likelihood sensitivity can be inferred solely from a private pilot (LLC-006). This iteration does not settle practical matrix-valued estimators or full likelihood compression. No claims about inference or estimator consistency after clipping.

## 5. Coordination and reusable results

Beginning-of-iteration checks: SUGGESTIONS.md blob 9c86b72125785d9025ab141234179d42e5df9b77 (unchanged through XREV-026), CONNECTIONS.md ce6dad22ae043988d1758fef017613bf734b6468 (new ALG-014–016), parent README 4ebd3b703a3d003642c1936ff490fd1314d5c5d5 (unchanged indexed checkpoints). ALG-014/015 inapplicable as sharp calibration for the nonadditive cross-person statistic; the exact scalar joint contact above instead handles this particular geometry, with coupled h=x² and a=xz. Product-ball oracle may serve separately additive public temporal moments, not private loadings without proof. ALG-016 adopted as a lead toward selected moment identification and private local scores; its cited tree prediction assumptions are not transferred to arbitrary unequal designs. ALG-013 correction retained; scalar Gaussian draws avoid the off-diagonal svec issue. ALG-009 adopted: matched-budget results favor compact moments and show the cost of generality. XREV-001/021 generalized in a restricted diagonal workload certificate; XREV-025/026 adopted as evaluation priorities, not as quantitative transfers of the regression regret bounds. No new review identifiers.

Broadly reusable results for synthesis/review:
- LLC-012: exact diagonal sensitivity for joint marginal and cross-person scalar covariance moments, attained by a single common occupancy/contact witness; closed-form minimax coordinatewise variance inflation versus either standalone isotropic release. Scope: bounded scalar loading/response, one institution, addition/removal, full domain, independent diagonal precision; not a correlated Gaussian or fit-risk optimum.
- LLC-013: jointly identifiable marginal/cross covariance contrast pair (D,C), with one-release postprocessing that adapts to their signal and Gaussian coordinate noise. Empirical benefit is robustness to unknown design regimes, not dominance over a design-aware standalone; noise-only weighting outperforms loose sampling envelopes in sparse cases. Scope: known zero mean, exogenous scalar loading, pre-clipping identities, no inference guarantee.

No other branches, issues, PRs or production code modified.
