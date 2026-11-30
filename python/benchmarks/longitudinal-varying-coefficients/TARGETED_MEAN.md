# Targeted mean updates with public reference curvature

2026-11-29. TASK-003 follow-up to HIERARCHICAL_MEAN. Local stopping criterion remains met for the regular-schedule common-intercept model; upstream assignment remains active. This checkpoint tests a different statistical workload, not further tuning of a fixed Gram representation.

## Coordination

At iteration start checked ASSIGNMENTS blob c9ee8559296339627959969252829bd611e423ac, CONNECTIONS blob aeddcf9f5eff2debcd2856de5214d7ab78d62b30, review SUGGESTIONS blob 9c86b72125785d9025ab141234179d42e5df9b77 and parent README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5. TASK-003 acknowledged/active in first post-issuance assignment review (which predates HIERARCHICAL_MEAN); no new assignments or closure. TASK-001 BENCHMARK_LADDER blob e68216fa57cfd7178516adf47c55a43f52e42f9a still describes a specification, not an executed shared generator. Continue the alternate regular common-loading fixture; private random slopes and identical shared-generator comparison remain separate dependencies.

ALG-025 adopted as motivation to release a directly calibrated mean update rather than a full reusable Gram. This is a conditional local score on bounded residuals, NOT a proof of the globally optimal linear estimator or identical noiseless objective after clipping. ALG-026 deferred: scalar contact certificate is relevant to a single contrast with public sampling covariance but does not directly solve joint coefficient-function loss with pilot-dependent clipping. ALG-023 local weighting remains relevant; no private empirical Jacobian used. ALG-024 implemented by keeping stability, mean update, covariance estimating equations and reconstruction distinct. Review XREV-021/025/026 relevant to public workload, held-out loss, and physical units; unchanged dispositions elsewhere.

## 1. Direct-target conditional query

Use the same model, public B with two orthogonal time basis columns, fixed public columns, unequal institutional sizes, and whole-person add/remove as HIERARCHICAL_MEAN. Write F=[B, diag(w) B, (a/sqrt(T)) B] per person, where w is centered and a=sqrt(T) times the within-person covariate mean. The actual clipped domain satisfies

    ||diag(w) B||F² + 2 a² + ||y||² <= r², r²=R²-2T.

Fix a DP pilot b, public SPD block-diagonal reference curvature H=diag(H_alpha,H_W,H_B), and symmetric PSD Q, either public or chosen from the preceding private covariance pilot. Q is a person-local marginal working precision, not the inverse joint institutional covariance. Let e_i=clip_S(y_i-F_i b) in Euclidean trajectory norm. Define the directly calibrated target

    z(D) = H^-1 sum_i F_i' Q e_i,
    b_new = b + (z(D)+N - H^-1 P_ref b)/n_ref.

Here P_ref is a public roughness penalty and n_ref=6G a public planned reference size (not a release of the actual count). N is independent isotropic Gaussian with SD Delta/sqrt(2rho_update). Conditional on fixed pilot and weighting kernel, all contributions are person-local, even though outcomes are statistically correlated inside institutions. Adding a person does not alter old centered covariates, residuals, or Q within a conditional query. Adaptive composition with the pilot and covariance query is valid in ideal arithmetic.

A safe explicit radius, with J=H^-1, is

    L_alpha = ||J_alpha B' Q||op
    L_W = ||Q||op max_t ||J_W B_t'|| / ||B_t||
    L_B = ||J_B B' Q||op / sqrt(2T)
    Delta = S sqrt(L_alpha² + r² max(L_W²,L_B²)).

Proof: split JF'Q into its three vertical blocks. The alpha block is fixed. For W use

    ||J_W B' diag(w) Q||op²
    <= ||Q||op² sum_t w_t² ||J_W B_t'||²
    <= L_W² ||diag(w) B||F².

The B block has operator norm squared 2a² L_B². The sum of the squared block operator norms bounds the squared operator norm of the vertically stacked operator. The domain energy and ||e||<=S then give Delta. This is a sufficient bound, not a sharp joint oracle; it intentionally does not exploit the zero-sum constraint on w. For wider feature blocks the same argument uses Frobenius energy across columns and blockwise repeated temporal preconditioners. For a generic non-block-diagonal preconditioner this particular formula does not apply; a coarser full operator norm bound is available. No transfer to the exact coupled institutional GLS score, whose old-person contributions can change.

The private payload is six scalar coordinates, with no additional Hessian or count release. The pilot may still have released its 17 reusable coordinates. The entire sequential method is not a six-coordinate mechanism; covariance adds its own six coordinates. This is a targeted update with a distinct privacy calibration, not a linear decode of the earlier noisy Gram. The residual clipping changes the estimating equation and is essential to the bound independent of b. With Q=I it is a radial Huber-like score. For arbitrary Q, Euclidean residual clipping followed by Q weighting need not be the gradient of a scalar objective. No claim of an unbiased raw-population estimate after clipping, or of same-data-pilot statistical independence.

## 2. Reference curvature and statistical limitation

For the public synthetic design law x_it=u_i+v_it with independent standard normals, define C=I-11'/T. The raw one-person expected weighted curvature is block diagonal:

    H_alpha=B'Q B,
    H_W=B'(Q elementwise C)B,
    H_B=(1+1/T) B'Q B.

The study adds .005 T diag(0,1,0,1,0,1) to H, matching P_ref/n_ref. This reference is public auxiliary distributional information; it is not an estimate of the actual clipped empirical curvature. Use the exact same reference in the reference-moment comparators below. In real applications such a reference may not exist or may be badly misspecified.

Without residual clipping, conditional on fixed Q the deterministic iteration on the clipped design solves the affine normal equations. For G_D=sum F_i'QF_i + P_ref and its unique minimizer b_*,

    b_new - b_* = (I-H^-1 G_D/n_ref)(b-b_*)

before score noise. The eigenvalues of H^-1/2 G_D H^-1/2 / n_ref must lie in (0,2) for strict contraction in the H norm. With damping eta the interval becomes (0,2/eta). Underestimating curvature can cause overshooting even with exact scores; overestimating gives slower corrections. With score clipping this identity no longer holds, and the residual clipping bias and conditional sampling behavior require separate analysis. A safe privacy radius holds regardless of this statistical issue. These conditions explain why reference quality matters more than simply saving released coordinates.

Q choices: I (no covariance required), .75 I+.25 Q_marginal, and Q_marginal, where the marginal shape uses AR(phi)+(vi+vg)/max(sigma²,.05) 11' with ratio capped at 20 and inverse normalized to trace T. It is NOT full hierarchical GLS. Q need not be chosen before the mean pilot; every choice has its own conditional radius. No unknown covariance is treated as publicly known.

## 3. Executed benchmark

Reproduce with OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python targeted_mean.py (NumPy 2.3.5, SciPy 1.17.0). 128 training datasets, 16 replicates for G=32,256 and A0–A3 regimes, repeated at rho=.1,1,10: 24 configurations, 384 dataset-budget pairs. Same generating law, basis, cap R=4sqrt(8), fixed-public-column alternate domain, residual cap S=2.5sqrt(8) and held-out institutions as HIERARCHICAL_MEAN. First 12 seeds of each setting overlap that checkpoint; noise seeds differ. Same Gaussian standard draws across paired alternatives; these are hypothetical separate releases, not jointly published outputs. 1000 independent normalized contribution diagnostics give max Gram/cross decode error 6.04e-14 and sampled score-bound ratio <=.916. The latter is diagnostic only; algebra above proves the bound. No certified finite precision.

Compared mean fits:

- All-budget 17-coordinate mean, no covariance.
- Split: .75rho reusable mean, .25rho compact residual covariance.
- Targeted: .25rho mean pilot, .5rho directly calibrated six-coordinate update, .25rho compact covariance. Covariance first for the weighted versions, before OR after update for the unweighted version (same mean output). Retain covariance output from its specified stage.
- Direct zero-pilot: .75rho direct target with b=0 and Q=I; .25rho covariance after mean. This clips the response itself, rather than a residual from a fit.
- Public curvature stress: same targeted unweighted update, with both private feature blocks of H multiplied by .5 or 2 (including their penalty curvature); radius recomputed. No private tuning or selection of stress cases.
- Equal-public-information mean comparators: .75rho reusable mean moments, then replace noisy penalized Gram by n_ref H or interpolate halfway between them. Same H as targeted OLS; scaled public spectral floor. These comparators only evaluate mean fits, reserving .25rho for covariance but not executing that final query. Thus their mean budget matches the split or targeted alternatives, not the all-budget mean. No covariance results imputed for them.
- Pilot-only (.25rho) is a diagnostic, not matched-budget final estimator.

All targeted means use full step, no private validation of convergence. Each printed row gives mean loss over the 16 paired datasets and Monte Carlo SE of the targeted-vs-split loss difference. The table below is the median across configuration-level mean MSE ratios to split (not ratio of pooled MSEs):

| Mean estimator | Integrated coefficient | Held-out prediction | Alpha | Within | Between |
|---|---:|---:|---:|---:|---:|
| All-budget reusable mean | .878 | .884 | .963 | .798 | .919 |
| Targeted OLS | .563 | .604 | 1.338 | .186 | .910 |
| Targeted 25% marginal GLS blend | .603 | .664 | 1.458 | .205 | .966 |
| Targeted marginal GLS | .803 | .829 | 1.976 | .287 | 1.323 |
| Direct zero-pilot | .603 | .668 | 1.663 | .258 | 1.548 |
| Targeted, half curvature | 2.368 | 2.361 | 2.849 | 2.434 | 2.019 |
| Targeted, double curvature | .905 | .907 | 1.042 | .808 | .969 |
| Reference moments | 1.131 | 1.142 | 1.255 | .747 | 1.550 |
| Half-reference moments | .865 | .896 | 1.043 | .759 | 1.100 |

Unweighted targeted OLS improves integrated and held-out risk vs split in 23/24 configurations each, also vs all-budget reusable mean in 23/24. Median ratios vs all-budget mean .642/.703; vs equal-information half-reference moments .534/.564 (22/24 wins each); vs full reference moments .475/.506 (24/24). Not a universal improvement: alpha MSE worsens, and understated curvature can overturn gains. The large improvement is concentrated in within-function error. Public curvature comparators reduce the confounding from additional public information, but the targeted release differs in residual clipping, adaptivity, and reconstruction; do not attribute the entire improvement to dimensionality or Gaussian calibration alone.

Covariance-aware weighting did not reliably help relative to the directly targeted unweighted estimator: the blend integrated and held-out ratios are 1.058/1.059 (4/24 wins each). Median conditional score radii across configurations: 10.98, 12.64, 17.75 for I, blend and full marginal precision respectively (before division by n_ref). Mean residual clipping fraction .0133 at the pilot, .0220 at zero. Better coefficient estimates did not materially improve covariance estimates after the update:

| Covariance pilot | phi RMSE | sigma² RMSE | vi RMSE | vg RMSE |
|---|---:|---:|---:|---:|
| .75rho split mean | .1700 | .2002 | .1827 | .0920 |
| Early .25rho pilot | .1700 | .1961 | .1813 | .0920 |
| Direct zero-pilot mean | .1700 | .2084 | .1880 | .0924 |
| Late targeted OLS mean | .1700 | .2094 | .1876 | .0921 |

These are medians of configuration-level RMSE. Late covariance MSE median ratios to split are 1,1.053,1.005,1.006. Late vs early: .998,1.038,.993,1.000. Not a systematic improvement. The grid, residual clipping, mean error and noise all influence these results. Covariance risks are similar enough that the main distinction is mean risk, not a claim of strictly better joint risk.

## 4. Decision and reusable findings

The prior full-Gram GLS refit negative result should not be generalized to every second-stage mean query. A direct conditional score update is a useful candidate with public reference curvature. In the tested setup an unweighted correction is preferable to paying extra score noise for a stronger marginal precision. Retain reusable mean moments as a baseline and for other tasks (e.g. smoothing/alternative objectives); do not substitute the reference-dependent update without validating curvature. A useful next comparison would use a calibrated private preconditioner derived from the already released pilot Gram, with public eigenvalue bounds and damping, so that the method does not assume a known covariate law. Its changed sensitivity and statistical risk would require new evaluation; no production recommendation yet.

VC-019: Fixed-public-basis conditional residual score preconditioned before Gaussian release, with an explicit block operator/Frobenius bound using the actual shared private energy; no new Hessian or count query. Useful to TASK-006 integration and ALG-025 direct-target investigations. Scope: independent additive person scores, conditional on accounted DP pilot, not coupled full GLS.
VC-020: Reference-quality sensitivity of targeted updates. Exact unclipped contraction criterion, and empirical failure under half reference curvature; safer calibration cannot fix a bad statistical preconditioner.
VC-021: Executed evidence that targeted OLS correction can outperform both full-budget reusable moments and public-reference postprocessing comparators in a common-loading hierarchical varying-coefficient fixture, with broadly unchanged covariance risk; marginal precision weighting did not consistently add benefit. Public reference is an important extra assumption.

TASK-003 remains ready for coordinator review with this additional workload comparison. No shared-generator or private-random-slope Stage B claim, no inference/coverage, no production DP or external software comparison. No edits to siblings or parent, no PR or issue.
