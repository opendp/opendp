# Local covariance scores and noncommuting nested prediction

2026-11-29. Follow-up to NESTED_INNOVATIONS.md and FIT_STUDY.md. Ideal arithmetic; common public temporal geometry, exogenous unchanged memberships, one bounded person addition/removal. Public covariance shape or shape selected by a separately accounted DP pilot. This is a sensitivity and computation checkpoint, not a private fit comparison, inference result, or implementation proposal.

## 1. Reusable theorem: matrix-weighted averaging

Let P_i be SPD matrices with condition numbers <= kappa, and let Z_i be matrices with Frobenius norms <= R. Define P=sum_i P_i, B=P^-1 sum_i P_i Z_i, c=(kappa+1)/(2 sqrt(kappa)). Then

    ||B||_F <= c R.

Proof: for any unit Frobenius dual U, let W=P^-1 U. The Kantorovich angle inequality is

    ||P_i W||_F ||W||_F <= c <W,P_i W>_F.

For completeness, if the eigenvalues of P_i lie in [a,b], the scalar inequality lambda^2 <= (a+b)lambda-ab and spectral decomposition yield ||P_i W||^2/||W||^2 <= (a+b)t-ab, where t=<W,P_i W>/||W||^2. Maximizing ((a+b)t-ab)/t^2 for t in [a,b] gives (a+b)^2/(4ab). This proves the displayed inequality for arbitrary numbers of columns as well as vectors. Thus

    <U,B> = sum_i <P_i W,Z_i>
           <= R sum_i ||P_i W||_F
           <= c R <W,P W>/||W||_F
           <= c R ||U||_F.

Take the dual maximum. In particular the bound depends neither on the number of summands nor the relative scalar sizes of the precision matrices. Unlike scalar averaging, a matrix-weighted average need not lie in the convex hull of the inputs. No claim that the full hierarchical bound below is sharp. This result is useful for fixed public covariance Gaussian conditioning and matrix-weighted grouped estimators; it is not a bound for arbitrary data-dependent P_i.

## 2. Occupancy-independent noncommuting tree bound

Whiten the individual residual covariance A to identity using its fixed symmetric inverse square root. Assume all shared node covariances restricted to a common active subspace are SPD with condition number <= kappa, and vanish on its orthogonal complement. Allow entire zero edges by contracting them, and an empty old tree by predicting zero. The active basis and condition cap are public, not inferred from occupancies. The full matrices need not commute; positive definite covariances with tiny eigenvalues may give a very large bound.

View the Gaussian hierarchy as a tree of cumulative latent vectors. Edges between latent vertices have increment covariance C_v; the root connects to a fixed zero anchor, and observed person leaves connect by identity residual edges. Reroot the tree at the new person's parent. Each incoming nonempty branch message is a precision P_i and center b_i. At a free latent vertex, combine messages by matrix-weighted averaging. Integrating across an edge of covariance C replaces the precision P by (P^-1+C)^-1 without changing its center (complete the square, or convolve the Gaussian factors). Empty branches send zero information. A fixed observation sends its own value with precision equal to the inverse edge covariance; the prior anchor sends zero.

All nonzero message precisions have condition <= kappa: inversion preserves condition and sums preserve this common upper bound, since lambda_max(sum_i P_i)<=sum_i lambda_max(P_i)<=kappa sum_i lambda_min(P_i)<=kappa lambda_min(sum_i P_i). Integration then preserves it as well. The averaging theorem bounds the growth of message center norms by c per free latent vertex. Let h be the largest number of such averaging vertices on a path from a nonempty boundary branch to the target parent, including that parent. With at most L shared levels, h<=2L-1. The posterior prediction norm on the active subspace is at most c^h times the maximum whitened person norm, hence <=c^h R_clip sqrt(||A^-1||op). The inactive subspace prediction vanishes. The new person's conditional covariance in whitened coordinates is >=I (independent residual plus posterior latent uncertainty). Applying the conditional innovation Gram identity from NESTED_INNOVATIONS gives

    Delta_GLS <= (1+c^h)^2 R_clip^2 ||A^-1||op
              <= (1+c^(2L-1))^2 R_clip^2 ||A^-1||op.

This is a global ideal-arithmetic sufficient radius with only public depth and condition bounds, independent of occupancy. For a single shared level retain the stronger prior bound 4 R_clip^2 ||A^-1||op and exact two-ball calibration; for arbitrary depth take the minimum with any other valid bound. This argument does not provide an unrestricted occupancy-independent constant for singular noncommuting edges, and the condition-number bound may grow exponentially with depth.

Generalization: if all whitened node covariances share an orthogonal invariant block decomposition, and on each active block every edge is SPD with condition cap kappa_j or identically zero, contract zero edges independently within each block. Bound block prediction by c_j^(2L-1) times the full whitened trajectory bound and sum squared block bounds. This gives

    Delta_GLS <= (1+sqrt(sum_j c_j^(4L-2)))^2 R_clip^2 ||A^-1||op.

Only active blocks appear in the sum. This recovers the earlier commuting rank-r bound when blocks are scalar, and the single-active-subspace bound when there is one SPD block. Common scalar multiples of identity have c=1 and one block, hence constant 4 at every depth. The sum is conservative because block energies can be coupled. No bound claimed for arbitrary rank-deficient noncommuting effects without such a block decomposition.

## 3. Reusable theorem: relative local covariance scores for one institution

Fix a pilot mean coefficient and a covariance shape A SPD, C PSD. Use stable per-person clipping on pilot residual vectors to norm R (or a fixed coefficient norm bound and trajectory clipping). This must not change other residual records on addition/removal at a fixed pilot. For a single institution with n old persons, let x denote the new residual and y the old mean (zero if n=0). Write

    L=C(A+nC)^-1, K=A+C-n L C,
    e=x-n L y,
    delta objective = log det K + e^T K^-1 e.

The last identity is the exact increment of the negative twice Gaussian log likelihood, up to the public-dimensional constant. Differentiate in a covariance direction E=A', F=C', leaving the pilot residuals fixed. Then

    delta directional score =
        tr(K^-1 K') - e^T K^-1 K' K^-1 e - 2n e^T K^-1 L' y.

Here 'score' denotes derivative of the negative twice objective, not the conventional log likelihood score (multiply by -1/2 for the latter). The formula includes the log determinant change, even at private occupancy. It is not enough to differentiate only the quadratic Gram.

Assume relative tangent bounds -a A <= E <= a A and -b C <= F <= b C in PSD order, with a,b nonnegative; let g=max(a,b). Whiten at the *fixed pilot* A, holding that coordinate transformation constant during differentiation. In whitened coordinates write D for C, E,F for the transformed directions, P=(I+nD)^-1. The baseline nL=I-P is a contraction. Its derivative is

    (nL)' = -(I-P) E P + n P F P.

The first term has operator norm <=a; the second is bounded by b/4 because -b nPDP <= nPFP <= b nPDP and t/(1+t)^2<=1/4. This holds without requiring E,F to commute with D. At n=0 the actual predictor derivative is zero. Therefore ||(nL)'||op <= a+b/4 independently of occupancy.

For the conditional covariance derivative, the full joint covariance direction (including the new person) obeys -g V <= V' <= g V by addition of the corresponding Kronecker factors. A Schur complement is the minimum over old coordinates of the full positive quadratic at fixed new coordinate. Thus it preserves relative Loewner perturbation bounds, giving -g K <= K' <= g K by differentiation. This handles rank-deficient C as long as the tangent stays in its support. In whitened coordinates K>=I. With r0=R sqrt(||A^-1||op), ||e||<=2r0, ||y||<=r0, obtain

    |delta directional score|
      <= T g + (4g+4a+b) R^2 ||A^-1||op.

For a joint vector of score coordinates, apply this to all directions v of unit Euclidean norm, with public bounds a(v),b(v), then take their supremum; alternatively use the sum of squared individual direction bounds. This is an occupancy-independent ideal Gaussian calibration for local covariance scores in relative parameter coordinates. If E=0 and C has rank r, K'=P F P in whitened coordinates has rank <=r, so the trace term is bounded by r b rather than T b, giving r b+5b R^2||A^-1||op. Public log variance directions and covariance tangents normalized by the pilot covariance support are natural cases. No conclusion for an arbitrary raw-coordinate covariance score at the boundary.

For fixed parameters selected by a DP pilot, use the conditional sensitivity at each possible pilot output, then compose the Gaussian score release with the pilot. The pilot must enforce the stated public numerical/domain bounds (or calibrate to valid output-dependent bounds). This is not free information: a second private release spends budget. Estimating a joint slope score, Fisher information or Hessian on private geometry requires additional calibration; an exact public Fisher matrix cannot be assumed when occupancy is private. No asymptotic efficiency or utility theorem follows from the score radius alone.

## 4. Counterexample: raw variance derivatives at the boundary

Even with one scalar residual coordinate, A=1, C=0, a raw additive variance direction F=1 violates the relative tangent condition. Choose all n old residuals equal to 1 and the new residual equal to 1, all within unit radius. At C=0, L=0, K=1, L'=1, K'=1, so

    delta derivative of negative twice likelihood = 1-1-2n = -2n.

The ordinary likelihood score change is n. Hence a local raw variance score at the zero component boundary has unbounded person-add/remove sensitivity with unrestricted occupancy, despite direct GLS quadratic sensitivity being bounded by 4 at every covariance shape. More generally for positive scalar C=c, derivative of the prediction coefficient n c/(1+n c) is n/(1+n c)^2; the bound can deteriorate as 1/c near zero. The relative/log-coordinate approach avoids this by scaling the direction with c, but at zero cannot discover a new covariance direction. A positive public pilot eigenfloor or a separate bounded compact covariance statistic is needed to consider turning on zero directions. An eigenfloor changes the model/estimand and may bias near-boundary inference; do not treat it as a harmless implementation fix.

This is a concrete limitation of transferring local inverse approximations or fixed-shape sensitivity to private covariance score estimation. It is independent of the number of covariance parameters or compressed dictionary rank.

## 5. Executed numerical verification

Run OPENBLAS_NUM_THREADS=1 python check_local.py (NumPy only). Executed locally, seed 291122:

- 500 matrix averages with random SPD precisions of differing scale and condition: maximum ratio to bound .9828379544.
- 200 generally noncommuting two-shared-level Gaussian trees with random subgroup sizes and condition caps: rerooted messages agree with dense conditional prediction within 1e-9; maximum prediction norm / c^3 = .7558574387.
- 1000 random relative covariance directional scores, old occupancies 0..1999: maximum absolute score / (T+9||A^-1||op) = .4024212849; maximum conditional relative covariance derivative norm .9988703598; maximum normalized centered finite-difference discrepancy 1.981573e-9. All assertions passed.
- Explicit boundary changes equal -2n at n=1,10,100,1000.

These diagnostics verify formulas and sufficient bounds, not sharpness or fitted estimator utility. No actual privacy sampling, numerical certification, or real data.

## 6. Communication dispositions

Checked at the beginning of the iteration: statistical-mechanism-review/SUGGESTIONS.md (through XREV-026; no newer ID than previous checkpoint); structured-gaussian-model-algebra/CONNECTIONS.md (ALG-001..009 now available); structured-longitudinal-moments README and branch comparison (unchanged from fork commit 396a4ceffc2a78ce80bc4af450d9955b3cd96b82). No parent or sibling edits.

- ALG-001 adopted: independently proved in NESTED_INNOVATIONS; exact two-ball calibration remains the single-level baseline.
- ALG-002 deferred: trace/copy rank-one theorem applies to independent full-ball additive marginal kernels, not embedded person covariance score changes. Useful for the compact marginal workload, not transferred to this conditional sensitivity proof.
- ALG-003 deferred: positive energy partition theorem may help workload-aware marginal moments; the signed covariance score increment is not a positive atom.
- ALG-004 adopted as a scope boundary: feature-specific basis weighting requires directed kernels or explicit expanded design. Current derivations take the entire clipped design/residual trajectory as given, so do not lose skew cross-feature terms via temporal compression. No new varying-coefficient codec.
- ALG-005 adopted: exact linear workload rank and privacy stability are independent. The raw variance boundary counterexample illustrates why.
- ALG-006 adopted as a limitation of general global inverse dictionaries; not a contradiction of the restricted public-basis AR precision span.
- ALG-007 generalized in a different direction: a relative covariance perturbation bound transfers to Schur complements and gives derivative control for conditional covariance scores. Local inverse approximation error alone does not bound score sensitivity; section 4 counterexample.
- ALG-008 generalized in scope: noncommuting nested effects with bounded edge condition numbers admit occupancy-independent prediction bounds by rerooted Gaussian messages; the crossed-effects counterexample has different adjacency/geometry and is not disproved. No rank-one claim for the many-ball dual relaxation.
- ALG-009 adopted: score release remains a candidate for matched-budget statistical validation, not a default. Boundary model selection, covariance floor bias, and Fisher information calibration are specific gates identified here.
- XREV-001,004,006,008,011,022–026: earlier dispositions retained. No new workload-risk certificate or reconstruction comparison in this pass; no transfer of regression weights to covariance derivatives.

## 7. Reusable mathematical results for synthesis/review

(1) Matrix-weighted averaging bound via the Kantorovich angle inequality (section 1), independent of number and scalar scale of precision messages. (2) Bounded-depth rerooted Gaussian tree prediction with noncommuting uniformly conditioned covariance edges, including common invariant blocks (section 2). (3) Occupancy-independent directional local likelihood score sensitivity in relative covariance coordinates for one shared institution, including determinant and prediction derivatives (section 3). (4) Raw variance boundary derivative grows linearly in occupancy even when fixed-covariance quadratic sensitivity is bounded (section 4).

These are suitable for independent mathematical review and reuse under their stated assumptions. No novelty assertion. Next: compare positive-eigenfloor relative-score pilot against compact moments and direct GLS, calibrate private occupancy-dependent Fisher information or use public preconditioning, and investigate sharper sensitivity for singular noncommuting nested covariance edges. No production code, PRs, issues, or other branches modified.
