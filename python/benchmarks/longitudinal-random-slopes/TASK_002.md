# TASK-002: private loading score obstruction and bounded pair alternatives

2026-11-29. TASK-002 (P0) accepted, active; first theoretical and empirical deliverables complete in a restricted model. This checkpoint redirects from unrestricted public-design covariance grids to private random-effect loadings. Independent research, ideal Gaussian arithmetic, one complete person add/remove, unchanged old records/designs/memberships, exogenous bounded loading and independent sampling institutions. No production mechanism, inference coverage, or claim of general estimator superiority.

## 1. Relative likelihood scores can be unstable strictly inside the covariance domain

Adopt the actual observed-data adjacent pair from longitudinal-likelihood-compression/RANK_DEFICIENT (ALG-020), not the earlier fixed-slot example. Embed it in a regular public schedule with two orthonormal whitened temporal directions b0,b1 (e.g. constant and linear over T>=2). The institution has independent Gaussian intercept and slope effects with known positive intercept variance and unknown slope variance c. Person i has loading matrix [b0,x_i b1], |x_i|<=1. Known individual residual covariance I, known zero fixed mean; restrict to the slope coordinate. The intercept and orthogonal complement are independent, and their likelihoods have zero derivative in c. Thus the scalar submodel is y_i=x_i d_g+e_i, Var(d_g)=c, Var(e_i)=1.

For n existing people take x_i=1/sqrt(n), y_i=1 in the slope coordinate; add x=1,y=0. The designs and outcomes remain bounded, even with a fixed intercept loading. The old and new slope quadratic are Q_old=n/(1+c), Q_new=n-c*n/(1+2c); determinants are log(1+c), log(1+2c). The change of the derivative of the negative twice Gaussian log likelihood with respect to c is

    n[(1+c)^(-2)-(1+2c)^(-2)] + 2/(1+2c)-1/(1+c).

At c=1 it equals 5n/36+1/6, also the derivative with respect to log c at that point. Thus full likelihood covariance scores have unbounded sensitivity even at an interior strictly positive relative direction, independent of the zero-variance raw-score obstruction in LOCAL_COVARIANCE_SCORES. For public occupancy cap N the witness gives a linear-in-N lower bound (at n=N-1), not an infinite sensitivity claim. Private pilot covariance selection does not remove the obstruction: conditional calibration at c=1 must account for this pair. This is a dataset-level query obstruction, not a population estimation lower bound. ALG-022 applies to fixed linear Gaussian approximations of this directional workload: a uniform absolute approximation error eta still leaves decoded Gaussian variance at least ((5n/36+1/6-2eta)_+)²/(2rho). No duplication of TASK-005's general matrix moment-identification work.

## 2. A sufficient conditional influence domain for relative scores

For general private whitened loading matrices D_i with ||D_i||op<=sqrt(K0), residuals ||y_i||<=R, fixed SPD shared covariance Lambda, define H=sum D_i^T D_i, C=(Lambda^-1+H)^-1, m=C sum D_i^T y_i. Conditional innovation for an added person x has e=y_x-D_x m and E=I+D_x C D_x^T. The exact increment of the negative twice likelihood is logdet E+e^T E^-1 e. Consider a fixed relative covariance direction F with -b Lambda<=F<=b Lambda and fixed residual whitening. Then C'=C Lambda^-1 F Lambda^-1 C obeys -b C<=C'<=b C because C Lambda^-1 C<=C. The conditional predictor derivative is D_x C' sum D_i^T y_i. This argument extends to singular Lambda when restricted to its fixed support with relative directions there.

If the *public admissible domain* enforces H>=n mu I on that support for n>0 (mu>0), then ||C||op<=1/(n mu), giving both ||D_x m||<=R K0/mu and ||(D_x m)'||<=b R K0/mu. More generally a uniform block-row influence bound on both the prediction and its derivative suffices without an information floor. Since E>=I, -b E<=E'<=b E, and rank(E')<=r=dim Lambda, the absolute score change is bounded by

    b [r + R² (1+K0/mu)² + 2 R² (1+K0/mu) K0/mu].

At n=0 prediction vanishes and the same envelope holds. This is sufficient, occupancy-independent, and not asserted sharp. It applies to a covariance direction only, with fixed mean/residual whitening; not a proof for scores differentiating A or private group centering. Individual full rank unnecessary, but a floor on observed private H cannot be used to set the noise. Hard discarding a large institution on a private floor test is unstable. The full Stage B domain includes near-collinear and zero loadings, hence cannot assume this condition. The pair alternatives below instead work on the full bounded-loading domain.

## 3. Normalized pair composite estimating equations

For symmetric scalar kernel k_p(record_i,record_j) in a public interval [l,u] at fixed pilot p, define

    S_p=sum_g (1/n_g) sum_(i!=j in g) k_p(i,j),

zero for empty/singleton groups. Each pair kernel uses only its two unchanged person-local records. Adding a person to n>=1 old persons changes the sum by

    [2 sum_i k_p(i,x) - (1/n) sum_(i!=j old) k_p(i,j)]/(n+1).

Thus the increment is in [(2n l-(n-1)u)/(n+1),(2n u-(n-1)l)/(n+1)]. Take maximum absolute endpoints over public n=1..N-1, zero at n=0. Without a cap, 3 max(|l|,|u|) suffices (for vector kernels replace interval by a norm bound and triangle inequality). This is a safe envelope, not exact sharpness; dependence between old/new pairs can prevent simultaneous extremes. It is dimension-independent for bounded kernels, does not discard unstable groups, and does not make pairs independent sampling units. Complexity O(sum_g n_g²) kernel evaluations; with public cap N this is O(N times total people), streaming accumulator possible. No new generic runtime infrastructure proposed.

In the scalar submodel, define t=x_i²+x_j² and v=x_i y_i+x_j y_j. Conditional on exogenous designs, v ~ N(0,t+c t²). For a public/pilot reference p>=0, the pair negative twice likelihood derivative for c is

    k_G=t/(1+p t)-v²/(1+p t)².

Before clipping, E[k_G]=(p-c)t²/(1+p t)², so its root identifies c if at least one informative pair. For clipped |y|<=R, t<=2 and v²<=2R² t. Hence a sufficient interval is [-2R² t*/(1+p t*)², 2/(1+2p)], with t*=min(2,1/p) and t*=2 at p=0. Plug into pair sensitivity. The Gaussian composite objective changes the likelihood weighting, ignores larger-than-pair dependence, and clipping changes its population root.

An alternative bounded characteristic estimating function is

    k_B=[t/(1+p t)] [cos(v/sqrt(t(1+p t)))-exp(-1/2)],

defined zero at t=0. This uses RAW outcomes, no radial outcome clipping. Under the assumed Gaussian model for a fixed reference p,

    E[k_B | designs] = w [exp(-(1+c t)/(2(1+p t)))-exp(-1/2)],
    w=t/(1+p t).

This vanishes at c=p, is strictly decreasing in c for t>0, and its derivative at c=p is -exp(-1/2) w²/2. Equivalently the derivative in the reference p at the true parameter is positive exp(-1/2) w²/2 (the derivative of the outer weight multiplies a zero moment). The conditional expectation identity is for fixed p, not conditioning on a same-data private pilot and pretending the sample remains Gaussian. The estimator uses a one-step root approximation, not a guaranteed unbiased estimator. The score is bounded for arbitrary real y, including at p=0, with interval

    [-(1+exp(-1/2))*2/(1+2p), (1-exp(-1/2))*2/(1+2p)].

Its root is preserved without clipping under Gaussian exogeneity. It is not a likelihood or a robust guarantee under arbitrary non-Gaussian errors; its efficiency, local linearization and identification conditioning need separate analysis. Floating-point cos, argument formation and private input range require implementation-level review even though mathematical range is bounded. No claim about numerically evaluating unbounded arbitrary IEEE inputs. The experiment clips only the compact and Gaussian pair methods; the cosine query deliberately changes the outcome transformation but targets the same raw Gaussian covariance.

## 4. Reusable rank-two/matrix extension for TASK-005 and TASK-006

For a pair of whitened trajectories, choose a nonzero projection a=(a_i,a_j) depending only on exogenous designs and public rules, never on outcomes. Let v=a_i^T y_i+a_j^T y_j, d=D_i^T a_i+D_j^T a_j, v0=||a||², and v_p=v0+d^T Lambda_p d for a fixed PSD pilot Lambda_p. Conditional variance at true Lambda is v0+d^T Lambda d. Then

    w = svec(d d^T)/v_p,
    k = w [cos(v/sqrt(v_p))-exp(-1/2)]

is a bounded vector estimating function in raw symmetric covariance coordinates. Since ||D_i||op<=sqrt(K0), ||d||²<=2K0 v0, giving ||w||<=2K0 even at Lambda_p=0. Thus pair-sum radius <=6K0(1+exp(-1/2)) with no occupancy dependence, no coordinatewise composition factor and no information floor. For relative covariance tangent coordinates replace w by svec(Lambda_p^(1/2) d d^T Lambda_p^(1/2))/v_p, whose norm <=1; this gives a smaller bound but cannot discover zero-support directions. If residual whitening is fixed at the correct value, the fixed-reference population equation vanishes at the true covariance, with local Jacobian in the true covariance direction equal to -exp(-1/2) w w^T/2 at the reference. Identification needs the projected design outer products to span the target symmetric directions; boundedness does not fix rank deficiency. One can average multiple public/design-defined projections per pair with nonnegative weights summing to one, preserving the norm envelope. The projection choice and local Jacobian condition are not claimed optimal; choosing them is a natural interface to TASK-005's identification work and ALG-023. Unknown individual covariance, fixed-effect pilot error, and serial whitening are distinct nuisance issues. This is an analytical extension, not yet a tested full matrix estimator.

## 5. Executed matched-budget private pilot comparison

Run OPENBLAS_NUM_THREADS=1 python private_loading_study.py 24 (NumPy only). Executed in the local container; seed 291126. 24 configurations x24 replicates=576 datasets. Known zero mean and residual variance one; use the scalar informative slope projection of the regular-schedule model in section 1 (public intercept independent and known, irrelevant to unknown c; not simulated). True shared variance c=0,.05,2; G=32,256 independent training institutions; iid uniform sizes 4,8,16,32; public cap N=32; rho=.5,4. Private exogenous loadings dense signed uniform magnitudes [.4,1] or sparse signed {0,.1,1} with probabilities .5,.4,.1. Both mechanisms calibrate on full [-1,1] domain, not observed distribution. This is not the common Stage B fixture: that spec is now available in BENCHMARK_LADDER v0.1, but Stage B generator/reference are deferred pending Stage A. Here known mean and known whitening deliberately isolate the single variance target, constant scalar per-person private slope loading along a public temporal direction rather than tanh(time-varying covariates), cap/rho differ, no held-out mean prediction. Absolute risks must not be compared to Stage B.

Compact reference (adapted from TASK-005 JOINT_MOMENTS with known residual variance): clip y to [-5,5], normalize z=y/5, h=x², a=x z. Release four scalars J=sum h(z²-1/25), H2=sum h², A=sum_g (sum a_i squared minus sum a_i²)/n, C=sum_g (sum h_i squared minus sum h_i²)/n. Before clipping E[J]=c H2/25 and E[A]=c C/25. Bounds [1,1,3,1] on absolute changes (C bound from LLC INFLUENCE). Encode by dividing each coordinate by its bound; joint radius <=2, not sharp. Fit both equations with denominator floor 1, initial inverse-privacy-noise weighting then add denominator noise using the noisy pilot ratio, clip c to [0,8]. The first release spends rho/2, another independent same release averaged in raw coordinates gives full-budget comparator. Both private refinements use the same first release, then spend rho/2 on one scalar pair score (Gaussian clipped or bounded raw cosine). Public design and size law preconditioner estimates group count from first noisy H2 divided by E[h²]*E[n]; no exact private count passed in. Expected pair information is proxy ng*(E[n]-1)*E[t²/(1+p t)²], via public quadrature (dense) or exact discrete law (sparse); floor at 1. Bounded score uses corresponding exp(-1/2)/2 derivative factor, with floor 1. One-step update clipped to +/-2 and parameter range [0,8]; all such choices are public design/heuristics, not optimized. Same Gaussian scalar noise direction across score methods; each uses its own certified sufficient ideal radius. No simultaneous release of alternatives. Noiseless updates at the same private pilot (including full likelihood score with actual design information) are nonprivate diagnostics, not DP competitors. Mean clipping fraction of clipped methods .000263213.

Final executed median per-configuration MSE ratios to full-budget compact, grouping by true c:

| Shared variance | Half-budget pilot | Private Gaussian pair | Private cosine pair | Noiseless Gaussian pair | Noiseless cosine pair | Noiseless full likelihood step |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1.86951 | 3.36529 | .39104 | .29915 | .30162 | .09053 |
| .05 | 1.66731 | 2.24476 | .51462 | .37461 | .37906 | .24036 |
| 2 | 1.11672 | 1.05593 | 1.14481 | 1.01974 | 1.13986 | .63521 |

Overall median ratios: Gaussian pair 1.18672 (6/24 strict wins), bounded cosine .531903 (18/24), half-budget pilot 1.34121 (3/24). Noiseless full step wins all 24 but is not private. Median cosine ratios dense .53190, sparse .60492, G=32 .52989, G=256 .55844. Average score radii by c=0,.05,2 are Gaussian 160.41684,147.33087,17.31172; cosine 6.15395,5.86804,1.57312. All ratios computed from configuration mean squared errors, not pooled raw MSE. No significance claims, continuous nonprivate fits, inference, or independent test institutions. The first exploratory Gaussian-only run used public nominal group count; final results above use the noisy-design-count proxy for both refinements and include the cosine alternative. Score calibration for clipped Gaussian uses sufficient interval rather than optimizing sensitivity. Near boundary bounded cosine markedly improves privacy utility compared with clipped pair Gaussian and compact pilot; at substantial variance compact remains competitive. Changed estimating objective incurs efficiency/non-Gaussian robustness costs. No claim of universal improvement.

## 6. Assignment and communication dispositions

At start inspected ASSIGNMENTS.md (TASK-002 active P0, first progress review; no redirection beyond original task), CONNECTIONS.md through ALG-024, SUGGESTIONS.md through XREV-026, parent README (no newer relevant checkpoint). Read TASK-005 RANK_DEFICIENT, INFLUENCE and JOINT_MOMENTS; read TASK-001 BENCHMARK_LADDER v0.1. TASK-002 accepted and active; obstruction, sufficient influence domain, changed bounded objective, matched-budget private pilot comparison completed in restricted scalar target. Full Stage B correlated intercept/private time-varying loading and unknown mean/AR remains pending integration; no assertion of completion of TASK-001/005 or edits to their files. Request algebra coordinator consider this restricted result as satisfying the stated stop criterion for first subproblem, then prioritize shared Stage B matrix projection validation rather than further scalar score tuning. TASK-005 owns matrix marginal/cross-moment identification; section 4 gives complementary local score and sensitivity, not a duplicate derivation.

- ALG-017/018: deferred/inapplicable to interacting private loading scores; actual pair/change geometry differs from independent coupled-energy or positive-kernel replacement.
- ALG-019: adopted scope boundary; private loadings invalidate fixed public two-ball reduction for full likelihood; no extra tuning of the exact fixed-design oracle.
- ALG-020: generalized to strictly interior relative directional scores, section 1.
- ALG-021: adopted as status update; no transfer of sibling utility claims.
- ALG-022: adopted for fixed linear Gaussian approximation cost of the new adjacent score witness.
- ALG-023: adopted as a potential matrix projection/local information criterion; section 4 identifies explicit Jacobian; no assertion direct compressed release has same experiment as decoding.
- ALG-024: adopted compatibility layers; pair objective/identification, person stability, Gaussian release and reconstruction distinguished.
- XREV-001/004/006/008/011/022–026: earlier dispositions retained; no new fixed-Gaussian optimality certificate or runtime design. Physical radius and actual score loss compared. No transfer of unrelated row-level intercept weights.

Reusable mathematical results for synthesis/review: interior relative-score sensitivity lower bound under private loadings; sufficient influence and derivative criterion; normalized bounded pair-kernel person sensitivity including private occupancy; characteristic-function score for raw covariance directions with dimension-independent vector norm bound and explicit local Jacobian. The latter is a candidate interface to bounded local score work (TASK-008), not a common API. Continue only on this branch. No production changes, PRs or issues.
