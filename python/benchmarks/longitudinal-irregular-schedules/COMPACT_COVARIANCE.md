# Compact irregular OU covariance moments and private-pilot GLS

2026-11-29. Research only, ideal arithmetic. Follow-up to REFERENCE_ENERGY.md and COORDINATION.md. Executed paired synthetic study in compact_study.js (standalone JavaScript, node compact_study.js); compact_results.json contains all 24 configuration summaries. No production changes.

## 1. Selected estimating equations instead of a likelihood

For stationary OU residuals with marginal variance s=sigma² and decay lambda, no random effects/nugget, exogenous schedules and regressors, at the true beta the residual contrast v=(-beta,1) obeys

    E[e_j² | schedule,design]=s,
    E[(e_(j+1)-e_j)²/4 | schedule,design]=s(1-exp(-lambda*g_j))/2.

Use G=sum Z_i' Z_i and D=sum_edges b(lambda0,g) M_g, with M_g=(z_next-z_prev)(z_next-z_prev)'/4 and b=coth(lambda0*g/2). For genuinely unclipped data, conditional expectations of residual quadratic contrasts are s*n_obs and s*sum_edges f_lambda(g), where

    f_lambda(g)=(1-exp(-lambda*g))/(2*tanh(lambda0*g/2)).

The second is strictly increasing in lambda for positive g. For fixed s>0 and at least one edge it identifies lambda in the noiseless population moment model, though sensitivity of the inverse is poor when all gaps are long relative to the correlation scale. Small gaps are useful: f_lambda(g) tends to lambda/lambda0 as g->0, rather than vanishing. A reference-energy bound is essential for the corresponding weighted data contribution. If gaps or lengths depend on outcomes, the conditional moment equations may fail. Person-local radial clipping generally changes these expectations even with exogenous schedules; no unbiasedness claim for clipped data. In this model no separate intercept is fit, and random intercepts would alter G's expectation but cancel in D; identifying a random intercept variance additionally requires at least one other independent covariance moment.

Estimate beta from G, marginal s by v'Gv / n_obs, and lambda by minimizing (v'Dv - s*sum f_lambda(g))² over a public candidate grid. This is not Gaussian ML, does not target a log determinant, and does not require any noisy parameter-dependent quadratic matrices. Matrix payload is two symmetric d-by-d blocks (d(d+1) coordinates), independent of the number of gap or parameter anchors. The histogram of gap weights is a separate scalar payload; it can be replaced by a smaller direct schedule workload if warranted. For fixed true covariance, known-covariance GLS may need just one Gram, so don't always release even these two.

## 2. Privacy and approximation

Use the same domain as REFERENCE_ENERGY: per-person ordinary Gram trace <= U and reference precision Gram trace <= V. D is a positive sub-sum of the reference Gram. Hence joint add/remove squared radius <= U²+V², using Frobenius-isometric symmetric coordinates. Joint replacement squared radius <=2(U²+V²) by PSD inner-product nonnegativity. With copy weights w_G,w_D >=0, the analogous bounds are w_G U²+w_D V² and twice that quantity. Not claimed sharp jointly (G,D are coupled); no dependence on number of visits or bins beyond chosen caps. If a user is represented by multiple paths, both caps must apply to the entire protected user.

Release fractional hat gap counts H and nonempty person count N independently as in previous work, with n_obs=N+sum H. Per person ||H||_2 <= L-1. Normalize H by L-1 and release with N at radius sqrt(2) for add/remove. Private times and visit counts protected, fixed public dictionary. No disclosure of which bins are occupied. Exact scalar schedule function sum f_lambda(g) is approximated using H; unlike using mean gap or exponentiating a noisy average, this evaluates a linear functional of the distribution.

A useful generalization of INTERPOLATION.md: f_lambda has relative curvature <=2 in log gap, uniformly for all lambda,lambda0>0. Indeed for u=log g, log f derivative is q(lambda*g)-p(lambda0*g), with q(x)=x/expm1(x), p(x)=x/sinh(x). Both in [0,1]. Their derivatives in u both in [-1,0], by the earlier determinant and tanh derivative proofs. Thus |(log f)'|<=1, |(log f)''|<=1, |f''|<=2f. Nonnegative log-gap hat interpolation at spacing h yields pointwise relative error <=h² exp(h)/4, hence same bound on sum over observed edges, without an absolute minimum-gap factor in the relative bound. At h<=.33 the bound is <=.038. This controls the expected moment, not the fitted decay, especially when weakly identified. The candidate derivative is sum g exp(-lambda*g)/(2*tanh(lambda0*g/2)), positive on nonempty schedules; an explicit public lower bound on it over bounded gap and lambda ranges gives an inverse-Lipschitz estimate, often extremely conservative. Noise and clipped-data bias still need separate accounting. No assumption that negative noisy hat counts maintain monotonicity; grid-search squared error works without monotonicity.

## 3. Executed experiment

384 paired synthetic datasets (24 configurations x 16 replicates), seed 862201. Reproduce with Node.js using the checked-in standalone compact_study.js; no dependencies. Randomness is noncryptographic and only for simulation. The original physical-scale model from REFERENCE_ENERGY is retained: lengths uniform integers 3..12, independent OU predictor with rate .7 and OU residual of variance 1, beta=.7, true lambda=.5 or 2. Gaps log-uniform .05..5 or .5..5; N=128,512,2048; rho=.25,2. All schedules and counts private. Public U=V=48, lambda0=1, shared person-local clip to both energies, realized mean clipping fractions 2.04%..4.87% across configurations. All methods share clipped data but independent Gaussian draws across mechanisms (not common noise); 25-point log lambda grid .25..4 including both true values. Beta clipped to [-3,3], variance to [.25,4], noisy pooled and likelihood Gram eigenvalue floor 1, noisy total count floor 1. No clamping individual histogram coordinates. The compact moment uses unprojected noisy D in its contrast (not an additional PSD correction). The nonprivate compact comparator uses clipped data and noiseless interpolated schedule counts.

- Compact: allocate .8rho to G,D jointly at squared radius 2U² (since U=V); .2rho to the normalized histogram and count at squared radius 2.
- Full reference likelihood: same .8/.2 split, full reference-weighted edge hat Grams at radius U, with log determinant and total count from its own independently noised histogram. Same knot count/spacing and reconstruction as previous study.
- Pooled: spend all rho on G at radius U. No covariance estimate.
- Oracle GLS: spend all rho on direct known-lambda Gram, radius U*min(max(lambda,1/lambda),coth(lambda*g_min/2)). Oracle uses true public covariance, not an unknown-covariance solution.
- Private pilot GLS: run compact at rho/2 (including its counts), then release direct GLS at selected grid lambda with remaining rho/2 and the same public conditional calibration formula. Adaptive zCDP composition valid in ideal arithmetic for every selected candidate. Not a split of people: the second query uses the same bounded dataset. Pilot lambda and s reported as fitted; no re-estimation after GLS. This is a simple matched-budget baseline, not optimized allocation or shrinkage.

Median over the four lambda/budget configurations at each N and gap range, population slope RMSE:

| g_min | N | pooled | compact | full reference | private pilot GLS | oracle GLS |
|---:|---:|---:|---:|---:|---:|---:|
| .05 | 128 | .0670 | .0857 | .7244 | .1369 | .1093 |
| .05 | 512 | .0316 | .0359 | .1256 | .0398 | .0321 |
| .05 | 2048 | .0154 | .0166 | .0250 | .0122 | .0111 |
| .5 | 128 | .0593 | .0745 | .3152 | .1156 | .1007 |
| .5 | 512 | .0198 | .0249 | .0721 | .0328 | .0233 |
| .5 | 2048 | .0091 | .0103 | .0177 | .0116 | .0090 |

Median log-lambda RMSE:

| g_min | N | compact | full reference | private pilot | nonprivate compact |
|---:|---:|---:|---:|---:|---:|
| .05 | 128 | .2541 | .9559 | .3350 | .0912 |
| .05 | 512 | .1044 | .5086 | .1118 | .0646 |
| .05 | 2048 | .0144 | .1070 | .0408 | 0 |
| .5 | 128 | .5533 | .7715 | .6865 | .1414 |
| .5 | 512 | .1921 | .4679 | .2042 | .0661 |
| .5 | 2048 | .0433 | .1011 | .0558 | .0144 |

Compact wins 23/24 configurations for log-lambda RMSE against full reference, 22/24 for slope. Compact wins 6/24 against all-budget pooled slope; private pilot GLS wins only 3/24. In wide-gap N=2048 case private pilot GLS median slope improves pooled .0154 -> .0122, but not consistently across regimes. Do not interpret selected-count wins as statistically significant; small per-configuration repetitions and independently drawn Gaussian noises. Near-zero nonprivate log-lambda error partly a grid artifact; true lambda lies exactly on grid. Model well specified before clipping. Different covariance reconstruction/allocations could change ordering. No inference, external data/software, random effects, missingness dependence, joint PSD optimality or certified finite precision. No rerun of earlier dense diagnostics in this pass. The purpose is to test whether a much smaller statistical workload is worth pursuing, not to establish universal superiority.

## 4. Reusable synthesis and review notes

All communication source revisions checked at start; review SUGGESTIONS.md 9c86b72125785d9025ab141234179d42e5df9b77, REVIEW_FRONTIER.md 4f34e3df49bf10bb902d6069d970e7c0518d2d18, algebra CONNECTIONS.md 1560a7ff4cfccbc10ecd611a7ff15e88c4b526e6 unchanged, parent README/TRAJECTORY_LAGS/PERSON_HIERARCHY/ANCHOR_DIFFERENCES/FIT_STUDY unchanged (revisions in COORDINATION.md). No new IDs. ALG-009 adopted and tested, extending parent FIT_STUDY to irregular private schedules. ALG-003 generalized: reference-weighted PSD difference sub-sum bounded by a reference-energy cap; the two selected moments need no general copy optimizer. ALG-005 adopted: functional rank of the full likelihood is not a lower bound for a smaller identifiable moment workload. ALG-007 deferred as comparator for random effects; not needed for these equations. XREV-021/025/026 adopted: physical radii, common estimand and fit-loss comparisons before mechanism tuning. XREV-002 remains inapplicable to whole-person add/remove. Other dispositions unchanged.

Broadly reusable result: a weighted increment covariance estimating equation can divide out the small-gap singularity by using a reference-energy domain and bounded scalar moment ratios. It separates the estimation problem from the inverse-covariance family rank, and positivity permits a simple sensitivity certificate. Requires correct conditional increment expectations, stable domain, identifiable covariance parameters; not a general state-space result. For an irregular random intercept, differences cancel the intercept, suggesting two weighted differences at different gap scales plus ordinary marginal energy to identify the residual variance, decay and intercept variance. This is the next independent research direction: derive identifiability and sensitivity for those selected moments, then separate individual and institutional random intercepts using stable cross-person scatter of person summaries. Check clipping bias, short/long gap allocation and public pilot shrinkage. No other branch modified.
