# Random slopes: matched-budget estimator study and direct GLS sensitivity

2026-11-29. Follow-up to README.md; independent research only. Common public schedule, one protected person, at most 16 persons per institution, add/remove adjacency, full combined Frobenius ball after clipping. Ideal Gaussian simulation, not a native measurement, outward-rounded calibration, inference guarantee or implementation recommendation.

## 1. Direct GLS sensitivity via conditional innovations

Let A be the individual SPD temporal covariance, C the PSD shared covariance, n existing persons, S their summed trajectory matrices, X the added trajectory. Write L_n=C(A+nC)^-1 and K_n=A+C-n L_n C. The joint quadratic Gram increment is exactly

    Delta=(X-L_n S)^T K_n^-1 (X-L_n S).

This follows from block Gaussian elimination/Schur complement of the old cluster, whose cross covariance with the new person consists of n copies of C. In particular Delta is PSD even for arbitrary signed feature columns, and the determinant increment is log det K_n. This eliminates the artificial cancellation in separately bounding individual and shared Gram changes. For n=0 take L_0 S=0 and K_0=A+C.

With ||X||_F<=1 and ||S||_F<=n, put H=K_n^-1/2 and J=n H L_n. Then ||Delta||_F<=||HX-J(S/n)||_F^2. By duality for the Frobenius norm, the maximal last squared norm over two unit balls equals

    max_(||U||_F=1) (||H^T U||_F + ||J^T U||_F)^2.

For any public w in (0,1), weighted Cauchy-Schwarz upper bounds this by

    lambda_max(H H^T/(1-w) + J J^T/w).

Also the triangle bound (||H||op+||J||op)^2 holds. Minimize over a finite public grid of w, then take the maximum over the public n cap, with n=0 treated separately. This is a valid ideal-arithmetic upper bound, not a claim of exact calibration. In A-whitened coordinates the conditional covariance is I+D(I+nD)^-1 and n times the prediction operator is nD(I+nD)^-1, D=A^-1/2 C A^-1/2. Both the inverse square root of the former and the latter are contractions. Therefore 4||A^-1||op is an independent universal bound; take the smaller of these two bounds. Multiply by physical R_clip^2. For arbitrary public finite covariance shapes or a DP pilot choosing a shape, conditional calibration of this direct query is valid (sequential zCDP composition); no need to release anchors. This proof also works for any public temporal C PSD, including full rank. It does not apply when the covariance design itself is private and changes on adjacency, or when a protected person affects multiple institutions without separate contribution bounds. A matrix spectral computation must be certified before production.

## 2. Covariance identification with projected residual moments

Let B orthonormal and Q_perp=I-BB^T. Random effects in col(B) vanish under both-sided projection. Use an orthonormal span of Q_perp, Q_perp A_1 Q_perp, Q_perp A_2 Q_perp, with A_h symmetric lag adjacency. For each candidate phi, the expected three residual scalar statistics are sigma^2 times their contractions with R_phi. The projected covariance estimator fits these three coordinates to a ray with nonnegative scale. This is identification on a finite public grid when the rays are distinct; it is not a general injectivity theorem for arbitrary basis and AR family. When r approaches T, the orthogonal residual directions disappear, and additional assumptions or alternative covariance moments are essential. Combine these three kernels with the three Sym(B) kernels and I (I is redundant) to get six independent marginal kernels for r=2. The cross-person moment uses three Sym(B) kernels only. The residual contrast uses the private pooled slope reconstructed from marginal moments, with no further privacy spending. Reconstruct G1 from cross-person scatter / (people-institutions), G0 from marginal B covariance minus residual covariance and G1. PSD-project each independently. As before, clipping and substitution of a private slope change expectations.

## 3. Executed benchmark

Run OPENBLAS_NUM_THREADS=1 python study.py 12 (NumPy only). Seed 291120. 24 configurations, 12 replicates, 288 datasets, 1440 private fits (counting pilot GLS as one composed estimator) plus the noiseless interpolated grid fit per dataset. T=8, two predictors, no fixed intercept, r=2 orthonormal constant/linear basis. Institutions independently sized 2,4,8,16, probabilities .2,.35,.3,.15. Groups 32,128,512; rho=.5,4; phi=.4,.75; two covariance orientations. True beta=(.5,-.3), residual SD=.5; G0/sigma^2=.6 times one SPD template, G1/sigma^2=2 times the other (templates [[2,.65],[.65,1]] and [[1,-.45],[-.45,2]]). Predictors independent of residual random effects with within and person components. Radius 2.5 sqrt(T) on combined trajectory, mean clipping fraction .0008368. Both covariance templates and phi grid [0,.4,.75] specified publicly; true ratio matrices deliberately included in anchored grid of 75 candidates. Compact moments fit unrestricted PSD matrices. Noiseless anchored fit is a grid reference, NOT dense nonprivate ML or REML. No uncertainty intervals, held-out prediction, private-covariate slopes, within/between fixed effects or real data. All loss relative to generating parameters. Budget allocations deliberately simple rather than optimized.

- Compact: six orthonormal marginal kernels (radius 1), three shared cross-person kernels (radius <=3), person and institution counts (radius sqrt(2)). Budget 40/40/20. Project estimated covariance matrices to PSD. Floor residual variance at .01. Reconstructed slope uses augmented Gram eigenfloor 2 times pre-reconstruction coordinate SD. Note marginal I decoding incurs sqrt(T) amplification of noise, whereas direct OLS has sensitivity 1. This is one reason not to force all workloads into a single orthonormal kernel representation.
- Anchored grid likelihood: 12 individual kernels and 13 scalar anchors each with 10 correction kernels; adjacent difference factor with exact full-ball radius from parent. Same 40/40/20 split. Joint histogram and separate person count radius sqrt(3). Exact determinant from noisy histogram; no histogram projection. Candidate-specific augmented Gram floor 2 times combined coordinate SD, then profile scale. Numerical repair is heuristic and may distort likelihood.
- Pilot GLS: half budget compact covariance, half direct Gram at pilot-selected covariance shape. Eigenvalue cap 10 on random-effect covariance ratios; apply section 1 public calibration for each pilot output. No additional privacy cost for decoding or shape selection.
- Public covariance GLS: true covariance ratios and phi supplied as public; all budget direct Gram at same section 1 bound. Privileged comparator, not an attainable unknown-covariance estimator.
- Private pooled OLS: direct Gram radius 1; full budget. All methods use symmetric-isometric Gaussian coordinates; privacy noise independent across methods on paired datasets.

Median ratios of per-configuration mean squared errors:

| Institutions | Compact/anchor slope | Compact/anchor phi | Compact/anchor residual variance | Compact/anchor joint random covariance | Pilot/OLS slope | Anchor/OLS slope | Public GLS/OLS slope |
|---|---:|---:|---:|---:|---:|---:|---:|
| 32 | .47872 | .60816 | 1.00033 | 3.61404 | 9.59194 | 13.47657 | 4.02967 |
| 128 | .45834 | .84105 | 1.02284 | .92308 | 5.04825 | 10.85499 | 1.79861 |
| 512 | .50935 | 0 | .96917 | 1.04912 | 1.94098 | 5.39329 | .88826 |

Denominators floored at 1e-30 for compact/anchor; discrete phi ratios need caution. Median repaired/raw joint covariance error ratios for compact are .49591, .76638, .98370 at 32,128,512 groups. PSD repair substantially helps the small-sample covariance estimates, but the anchored grid has a strong public-template advantage. No uniform covariance winner. Slope results do not justify full joint likelihood by default, even with compact parameter representation. Private pilot GLS is better than anchored ML but still loses to direct OLS in median at every tested size. Better joint allocation, alternative direct score release, restricted covariance models and less conservative calibration could change these results. Do not infer impossibility from this benchmark.

## 4. Reproducible algebra checks

Run OPENBLAS_NUM_THREADS=1 python check.py. Seed 291119, 144 configurations, polynomial r=4, Fourier r=3 and quadratic truncated-power spline r=4, T=8,16,32,64. Numerical ranks 23,17,30 respectively reproduced for all T. Fresh executed maxima: relative kernel reconstruction 7.383e-13, dense quadratic 9.003e-15, relative determinant discrepancy 3.100e-15, generalized relative PSD approximation error .014303. All assertions passed. These are a fresh reproducible run, not exactly the same diagnostics reported in README section 7, and supersede its unarchived numerical summary. Does not verify exact arithmetic or sampler implementation.

## 5. Review disposition and next steps

Re-inspected SUGGESTIONS.md through XREV-026 and REVIEW_FRONTIER.md. XREV-004/006: report covariance raw versus PSD-projected risk here, consistent with repair affecting utility. XREV-001: still defer fixed-design risk certificate until choosing the concrete workload; direct GLS bound is a public analytic certificate, not an information-optimality certificate. XREV-022–026: physical trajectory radii and coefficient loss matter; no transfer of fixed-size regression weighting to these trajectory/group changes. XREV-008/011: the conditional innovation identity gives another concrete bounded-block quadratic query with group-specific stability; not a new general mechanism abstraction. Next: tighten exact direct GLS sensitivity (two-ball dual problem), improve marginal kernel precision for pooled coefficient estimation, and derive hierarchical conditional innovations for deeper unbalanced nesting; benchmark stronger direct pilot/score competitors and compare to correctly specified dense ML/REML. No production, PR, issue, parent or sibling edits.
