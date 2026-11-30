# Adaptive covariance refinement and joint score sensitivity

2026-11-29. Follow-up to LOCAL_SCORE_STUDY.md and LOCAL_COVARIANCE_SCORES.md. Research-only ideal Gaussian arithmetic; one person add/remove, stable exogenous memberships, public occupancy cap for finite-grid calibration. No native privacy, outward rounding, inference or implementation claim.

## 1. Reusable result: convex hull and joint directional calibration

For fixed pilot parameters and occupancy n, write the p-dimensional score increment as c_n + (z^T Q_{nj} z)_j, with two independent unit residual balls x,y and z=(x,y), physical radii absorbed in Q. At n=0 only the first ball matters. The convex hull of these changes is exactly

    c_n + {(tr(Q_{nj} M))_j : M >= 0,
            tr(M_xx)<=1, tr(M_yy)<=1}.

Proof: the rank-reduction argument in LOCAL_SCORE_STUDY shows that every extreme point of this compact lifted feasible set has rank <=1, hence is an attainable residual pair. Its linear image is the convex hull of attainable score vectors. This holds jointly, including arbitrary signed quadratic kernels and the determinant offset; it does not require that separate coordinates have compatible extremizers. At n>0 any old mean is attainable by identical old persons. Fixed designs or restrictions coupling old/new residuals may invalidate exactness. For a public cap, take the convex hull of the union over all allowed n; taking a norm supremum over the hull is exact, but the convex norm maximization itself is not a convex optimization.

For any public linear score encoder T (including a DP-pilot-dependent encoder, conditional on its output), the directional support h(u) is max over public n of u^T T c_n + m(sum_j (T^T u)_j Q_{nj}), with m the exact two-ball scalar oracle. Thus the exact encoded radius is sup over unit u of h(u). A public direction net whose every unit vector is within angle theta<pi/2 of some net point gives a rigorous sufficient radius

    Delta <= max_(u in net) upper_h(u) / cos(theta).

For any actual nonzero change vector s, choose a direction within theta of s/||s||, so cos(theta)||s|| <= u^T s <= upper_h(u). Directional support upper bounds may themselves use the public finite Young-weight grid from LOCAL_SCORE_STUDY, and can include the constant c_n exactly. No numerical maximization over residuals. For p=2, 32 equally spaced circle directions give theta=pi/32. This does not scale well to unrestricted large p, and a sampled directional maximum without the angular correction is not a certificate. No claim of optimal Gaussian information design. Finite precision still needs certified eigenvalue bounds.

## 2. Dimension-efficient bound for full matrix-valued covariance scores

A separate analytic bound avoids direction nets and per-coordinate composition for unrestricted symmetric matrix scores at a single institution. Fix pilot A SPD and C PSD, residuals clipped to radius R. Whiten by A at the fixed pilot; transformed shared covariance D=A^-1/2 C A^-1/2. Use relative directions E=U and F=D^(1/2) W D^(1/2) in these fixed whitened coordinates with U,W symmetric. Use the concatenated isometric Frobenius geometry ||U||_F²+||W||_F²<=1. These are local tangent directions, not an assumption that the full parameter family is affine or positive definite under an arbitrary step. For original relative directions around C the whitened square root may differ by an orthogonal factor on its support, which preserves this ball. C may be singular; its tangent cannot turn on a new direction.

Put P=(I+nD)^-1, B=I-P, K=I+DP, e=x-B y and v=K^-1 e. Here x,y are whitened new residual and old mean (zero old contribution at n=0), each bounded by r0=R sqrt(||A^-1||op). At fixed pilot, the derivative of the conditional covariance is

    K' = U + B U B/n + P D^(1/2) W D^(1/2) P,

with the B U B/n term zero at n=0. This follows from the Schur complement envelope identity: derivative of the new/old covariance contracted by [I,-L,...,-L] gives E+n L E L^T+(I-nL) F (I-nL)^T. The predictor derivative is B'=-B U P+n P F P. Thus the relative determinant score has coefficient matrices

    M_A=K^-1+B K^-1 B/n,
    M_C=D^(1/2) P K^-1 P D^(1/2).

They are PSD, commute, and M_A+M_C=I. Indeed for an eigenvalue d of D and p=1/(1+nd), their scalar sum is [1+(1-p)^2/n+d p²]/(1+d p)=1, including n=0 by continuity. Equivalently the joint scale direction U=W=I differentiates K to K. Therefore

    ||(M_A,M_C)||_F² = tr(M_A²+M_C²)<=T.

The determinant contribution to the directional increment is bounded by sqrt(T), rather than T for each coordinate. For quadratic score terms, let a=||U||_F, b=||W||_F, g=max(a,b). The earlier relative tangent bound gives

    |quadratic increment| <= (4g+4a+b) r0².

This uses the conditional relative derivative bound and ||B'||op<=a+b/4; since operator norms are bounded by Frobenius norms, it holds throughout this joint direction ball. For a>=b the coefficient is 8a+b<=sqrt(65); for b>=a it is 4a+5b<=sqrt(41). Taking the dual maximum over the concatenated unit ball gives an occupancy-independent joint score sensitivity radius

    Delta_full <= sqrt(T) + sqrt(65) R² ||A^-1||op.

For the ordinary log likelihood score (rather than negative twice log likelihood) divide by two. There are T(T+1) scalar score coordinates for the two unrestricted symmetric matrices, yet no separate sqrt(number of coordinates) composition multiplier is needed. If only projected relative tangent directions are released, a contraction in the isometric relative direction metric retains this bound. If all directions vanish outside a common active subspace in the whitened geometry, the determinant bound improves to sqrt(r) on that subspace; full-model residual scale directions may not satisfy this restriction. This is a sufficient, not necessarily tight radius, and dimensionality still affects total Gaussian noise energy. It is a one-shared-level theorem, not a general nested hierarchy score guarantee. A full unrestricted covariance estimator has not yet been benchmarked.

For direct verification, the quadratic coefficients of U,W are

    Q_A = -vv^T - (Bv)(Bv)^T/n + 2 sym((Bv)(Py)^T),
    Q_C = -(D^(1/2) Pv)(D^(1/2) Pv)^T
          -2n sym((D^(1/2) Pv)(D^(1/2) Py)^T).

Use zero terms containing B/n at n=0. The complete joint change consists of (M_A+Q_A,M_C+Q_C). This explicitly avoids a dense feature-coordinate Jacobian.

Executed OPENBLAS_NUM_THREADS=1 python check_joint_score.py, NumPy, seed 291125. 1500 random configurations, T=1..8, n sampled 0..999, varying rank including singular D. Maximum normalized finite-difference discrepancy 1.44513e-7; maximum actual joint score norm / bound .342284; maximum determinant norm / sqrt(T) .9999999962. All final assertions passed. The initial finite-difference implementation had cancellation from evaluating K=A+C-n L C at large occupancy/variance; switched to the algebraically identical K=A+L A, symmetrized, and epsilon=1e-4. This is a numerical diagnostic, not a floating-point sensitivity certificate.

## 3. Matched-budget adaptive allocation experiment

Same restricted covariance model as LOCAL_SCORE_STUDY: known public mean and residual covariance, noncommuting public templates G0,G1, two unknown nonnegative amplitudes, true a=.6, c in {0,.05,2}, public size law and cap 16, R=6. Groups 32,128,512; rho=.5,4; 18 configurations x32 replicates=576 datasets, independent seed 291124. Mean clipping .0091920143. All noise in isometric coordinates. This does not benchmark fixed slopes, unknown AR shape, unrestricted covariance directions, or a full model.

First release: same compact marginal Gram, distinct-pair scatter and person/institution counts as LOCAL_SCORE_STUDY at rho/2, with 40/40/20 internal allocation. If second query is another compact release at rho/2, average *raw noisy summaries*, not clipped parameter estimates. Independent equal-variance noise then gives exactly the same unconditional law as a single full-budget compact release. This is the matched reference; conditional on the adaptive branch choice, the law need not be the unconditional one.

If second query is local scores, use same log-coordinate pilot floor .02, public expected Fisher preconditioner using private noisy institution count, ridge .01 and clipped log step +/-1.5 as before. Compare three conditional encoders: separate scalar sensitivity box (radius sqrt(2) after normalization); directional joint calibration (32 directions and 23 public weights, angular correction, take min with box); direct score transform T=diag(||G_j||_F p_j) info^-1, intended to isotropize noise in linearized physical covariance-update coordinates. All second releases consume rho/2; preconditioning depends only on pilot and public quantities.

Selection rule: estimate a proxy standard error for c using the first noisy cross-person scatter and counts, plus sampling variance from the pilot and public size law. For k people, within/mean decomposition gives variance of the projected cross-person statistic tr(G1 D_g) equal to

    2[(1-1/k)^2 tr(G1 (A+kC) G1 (A+kC))
       +(k-1)/k² tr(G1 A G1 A)].

This is the exact conditional variance of the unclipped Gaussian group statistic for fixed size, before count noise or random size effects. Average over public size law, multiply by noisy number of groups, scale by the squared denominator used in moment reconstruction, and add the known Gaussian noise variance. This is a heuristic proxy, not a calibrated CI: ignores clipping, pilot error, random size and noisy denominator uncertainty. Choose local iff pilot c>2 proxy SE and c>.15 (public absolute threshold on this specific amplitude scale). These thresholds are design choices, not fitted or claimed transferable. Two adaptive comparators use the same decision: direct preconditioned score or joint-normalized score. The pilot-dependent choice and second mechanism compose sequentially to rho because every possible first output selects a rho/2 mechanism; do not expose both second-stage releases. Both potential branches are generated only for paired simulation.

Run OPENBLAS_NUM_THREADS=1 python adaptive_study.py 32 (NumPy, imports local_study.py). Executed locally; writes adaptive_results.json. Median ratios of per-configuration mean joint covariance Frobenius MSE to full-budget compact:

| Groups | Always box | Always joint | Always direct | Adaptive direct | Adaptive joint | Fraction local |
|---:|---:|---:|---:|---:|---:|---:|
| 32 | 1.92094 | 1.75546 | 2.16402 | 1.00001 | 1.02488 | .27083 |
| 128 | 1.46542 | 1.38135 | 1.68661 | 1 | 1 | .34896 |
| 512 | 1.03846 | 1.03699 | 1.26984 | 1 | 1 | .33333 |

| Shared amplitude | Always box | Always joint | Always direct | Adaptive direct | Adaptive joint | Fraction local |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1.93958 | 1.82459 | 2.38818 | 1 | 1 | .00521 |
| .05 | 1.31684 | 1.27520 | 1.37585 | 1 | 1 | .02083 |
| 2 | .71190 | .68625 | .69983 | .69983 | .68625 | .92708 |

Overall median ratio and strict wins out of 18: box 1.42114 (5), joint 1.37925 (6), direct 1.53472 (4), adaptive direct 1 (5), adaptive joint 1 (5). Adaptive has many exact ties because it chooses the very same compact reference in nonswitching trials. Median of ratios equal to one is not a guarantee of no degradation; some individual configurations worsen. No statistical significance, held-out selection validation or general minimax claim. Mean joint/box sensitivity radius .9598376 (mean radius ratio, not mean squared ratio); mean direct/joint linearized covariance noise trace ratio 1.381941. Direct preconditioning worsens this particular workload and estimator, despite its appealing interpretation. The adaptive joint method retains the local advantage at the large shared amplitude and avoids most loss at the boundary. No proof of optimal switch rule or default thresholds. The earlier anchored benchmark remains a separate comparator; no new paired anchored simulation this pass.

## 4. Communication dispositions

Checked SUGGESTIONS.md through XREV-026 (no new identifier), CONNECTIONS.md through ALG-016, and latest parent README (no new relevant checkpoint) at the beginning. Previous dispositions retained.

- ALG-014 adopted for understanding independent whole-unit Gram changes; inapplicable as a direct proof for signed interacting scores. Section 1 instead gives a two-ball lifted convex hull with exact rank reduction, even for signed kernels and determinant offsets.
- ALG-015 deferred for a future joint regression/covariance workload with independently bounded blocks and fixed public columns. The present residual score is a two-ball *embedded person* change; the theorem's independent-unit energy corners cannot be transferred.
- ALG-016 adopted as a coordination status update; reverified full relative matrix score formulas and kept the statistical gate. No claim of reproducing the irregular-schedule results.
- ALG-009 continued: adaptive allocation is tested against full-budget compact and always-refine at matched privacy, restricted estimand; no inference from earlier corrected validation tables (ALG-013).
- XREV-001: directional support gives sensitivity certification, not a fixed-Gaussian workload-risk gap certificate. XREV-004/006 and 022–026: actual reconstruction/loss and physical radius matter; directly preconditioned noise is an empirical negative result, not a general impossibility. No transfer of row-level regression weights.

## 5. Reusable mathematical results for synthesis/review

(1) Exact convex hull for vector-valued signed quadratic two-ball changes, including constants, arbitrary public linear encoder, and finite public direction-net calibration with explicit angular correction (section 1). (2) Occupancy-independent joint sensitivity for *unrestricted* relative symmetric covariance scores at one institution; determinant coefficient matrices form a PSD partition of identity, yielding sqrt(T) determinant radius and no separate coordinatewise composition multiplier (section 2). (3) Adaptive second-query selection based only on a private pilot is a straightforward composition strategy; repeating and averaging raw compact releases recovers the single full-budget compact law unconditionally. Empirical selection performance is specific to the tested model and public thresholds.

Next: actual unrestricted covariance estimator with matrix relative updates and boundary-rank selection, joint regression/AR covariance evaluation, compare compact pilot and local refinement to stronger matched direct estimators. Improve calibration rather than add generic runtime optimization. No production code, PRs/issues or modifications to any other branch.
