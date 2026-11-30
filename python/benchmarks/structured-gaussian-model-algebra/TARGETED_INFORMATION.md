# Direct targeted information: statistical compression with privacy calibration

2026-11-29. Follow-up to COMPATIBILITY §4 and ALG-022/023. Independent ideal-arithmetic research; no novelty, finite-precision or production claim. Motivated by TASK-001/005 and the negative adaptive-mode-stack comparison in validation ADAPTIVE_WEIGHTS. The mathematical question is whether to estimate a target contrast directly rather than release an entire reusable moment dictionary.

## 1. Statistical experiment and actual change set

At a fixed public reference, write the linearized moment experiment as y=q(D)-mu0, E[y]=J h and Cov(y)=S, with h in R^p, J of full column rank, S SPD. Include nuisance parameters in J, and any private design/count statistics used in the moment equations in y. For example a target vector is A h, with A of size k by p; zero nuisance coefficients select just the target. Assume a fixed additive centered Gaussian mechanism independent of sampling. The statistical equalities are exact for this abstract linear experiment and only first-order proxies for the original nonlinear estimators. Affine public identities have been removed. The actual protected-unit change set C in R^m is bounded; use its compact closure. No additivity or sampling independence of persons is assumed in the privacy argument. S must include sampling institution dependence and the normalization actually used. Public references or a statistically independent pilot justify a conditional statistical interpretation; a same-data DP pilot alone does not.

## 2. Direct-target equivalence

Consider any fixed linear Gaussian upstream release E y+Z with covariance K, satisfying ideal rho-zCDP calibration, followed by linear estimate B(E y+Z) of A h. Put L=B E. Unbiasedness for every h is exactly LJ=A. Its error covariance is L S L' + N, N=B K B'. The same experiment can be obtained by directly releasing L y + N(0,N): it has exactly the same conditional law given the data, and is DP by postprocessing. Conversely every calibrated direct release is an admissible strategy. Thus optimizing only the final fixed linear target over arbitrary linear Gaussian representations is exactly equivalent to optimizing L,N for the direct release.

When A has full row rank and the upstream noise is nondegenerate on the identifiable release subspace, N is SPD. For general singular cases restrict to the actual noisy image and require every change to lie in it; public deterministic contrasts need not be noised. For SPD N the equivalent convex mathematical problem is

    minimize  tr(W L S L') + tr(W N)
    subject to LJ=A, N>0,
               [[N,L delta],[(L delta)',2rho]] >= 0 for every delta in C.

Here W is the fixed PSD target loss matrix and rho>0. The Schur complement is exactly (L delta)' N^-1 (L delta)<=2rho. Convexity follows from S,W PSD and affine block constraints in L,N. This is a characterization, not a demand for a universal runtime SDP. For a finite change set the constraints are finite; for an interacting group or continuous domain one needs valid separation or safe envelopes. Any feasible L,N gives an actual upper bound on ideal linear-target risk. The equivalence only holds for the specified target and linear estimator, not for an upstream release also intended for inference, parameter adaptation, multiple unknown workloads or nonlinear reconstruction. It also does not justify privately selecting L from unaccounted data. Releasing a scalar target necessarily sacrifices information about other targets in general.

For scalar A=a', the optimal noise variance at fixed l is exactly gamma sup_delta (l'delta)^2, gamma=1/(2rho), since the scalar Gaussian radius is the support of the symmetrized change set. Thus

    V_* = min_(J'l=a) [l'Sl + gamma max_(delta in C)(l'delta)^2].       (1)

This gives a principled comparator against postprocessing a larger noisy moment release, sampling-optimal GLS followed by noise, or merely preserving moment Jacobian rank. It also generalizes the privacy-aware capped spectral weight result in validation OPTIMAL_WEIGHTS: that result exploits a specific diagonal sample covariance and max-weight sensitivity, whereas (1) is on the actual change geometry, with nuisance constraints.

## 3. Exact least-favorable change mixture certificate for a scalar target

Let M range over conv{delta delta': delta in C}. Then

    V_* = max_M a' [J'(S+gamma M)^-1 J]^-1 a.                        (2)

For any such M, H=S+gamma M is SPD. The unique minimizer of l'Hl with J'l=a is

    l_M=H^-1 J (J'H^-1 J)^-1 a,

and its value is the right side of (2). Because the max squared change dominates its expectation, every M gives a lower bound on (1). For equality, the coercive strictly convex objective in (1) has a unique constrained minimizer l_*. The subdifferential of the maximum of the smooth convex quadratics is the convex hull of their gradients at maximizing changes (compactness and the max-function subgradient theorem). First-order constrained optimality gives a convex combination M_* of these actual contact outer products and a multiplier nu with

    (S+gamma M_*) l_*=J nu,  J'l_*=a.

Thus l_*=l_(M_*). Every supporting contact has the same squared directional change, so the upper and lower bounds coincide. This proves (2) without assuming an optimizer for the privacy ellipsoid. If all changes vanish in the relevant direction, the same argument works with zero gradients.

The affine feasible subspace has dimension m-p. Project the contact gradients onto null(J'), then Caratheodory's theorem gives a certificate supported on at most m-p+1 actual contact changes. This support-size bound is for a scalar target, not the multivariate precision design. No requirement that the whole change set have small rank. In a known direction with no nuisance degrees of freedom (m=p), L is fixed and one maximizing change suffices. If S is only PSD, regularization or restriction to identifiable subspace requires additional care; no general assertion of attainment without coercivity.

Important distinction from the review branch's contact certificate for fixed moment-precision design: here the variable is the statistical estimating contrast itself, with a sampling loss and unbiasedness/nuisance constraints. The actual changes certify the optimal combination of sampling and privacy variance in a fixed linearized statistical experiment. A candidate feasible contrast and any feasible mixture give an upper/lower gap, so the same 1.05 stop rule can be applied to this particular proxy. A small gap does not bound nonlinear fit improvements.

## 4. Simple analytical example and why rank-preserving compression is insufficient

Take a two-moment local reference J=(1,1)', S=diag(1,4), a=1 and a change set consisting of the coordinate vectors and their negatives. This is a mathematical finite-change proxy, not a claim that these numbers describe a particular simulated longitudinal dataset. The unbiased contrast has weights (w,1-w). Sampling-only GLS uses w=.8. The combined objective is

    w² + 4(1-w)² + gamma max(w²,(1-w)²).

The exact minimizer is w=max(1/2,4/(5+gamma)). To see this, the minimum lies in [1/2,1] (swap weights to reduce sampling cost; outside the interval toward 1/2 reduces both terms); differentiate on that interval. The optimal estimator shifts from inverse-variance weighting toward equal sensitivity-limited weights as gamma increases. At gamma=10 the sampling-only contrast's combined variance is 1.92 times the targeted optimum. This is not a claim of a comparable gain for any longitudinal estimator. Both choices have rank one and identify the same local scalar; rank alone cannot distinguish their privacy-aware information.

A second useful distinction: compressing an already noisy moment experiment using its efficient contrast preserves local information (ALG-023), but calibrating the contrast directly may reduce its noise. Conversely if a moment stack is needed for several candidate reference values, target selection, or inference, the direct one-target equivalence does not decide which reusable experiment is more useful. The common benchmark should evaluate these as different estimators with matched privacy and public planning information.

## 5. Executed diagnostics

Run OPENBLAS_NUM_THREADS=1 python check_targeted.py. NumPy 2.3.5, SciPy 1.17.0, fixed seed 291132; actual local execution. Synthetic local proxies: m=3..8, two columns in J (one target, one nuisance), random SPD sampling covariance and 2m+4 finite candidate changes, 10 instances per m, gamma=.1,1,10. These are abstract finite-change problems, not real-data or model-fit studies. SLSQP solves primal epigraph and dual mixture problems. Reproject l onto J'l=a and recompute the true finite max for upper value; clip and renormalize mixture weights for lower value. All 180 calculated upper/lower ratios within 1.00001; maximum 1.000000005565. 15 cases returned at least one non-success solver flag; report bounds, not converged optimizer claims. Floating-point feasibility and bounds are diagnostics, not directed-rounding certificates. Sampling-only GLS risk divided by directly calibrated targeted risk: min 1.000002, median 1.298412, max 9.208390. This random example is not a statistical utility prediction. Four closed-form two-moment cases match numerical values. No cvxpy installed, so the multivariate characterization is not numerically evaluated in this checkpoint.

## 6. Worker progress and transfer

Recompared all 16 named branches. Reviewer SUGGESTIONS (through XREV-026) and REVIEW_FRONTIER unchanged. Four explicit assignment acceptances:
- TASK-001 [BENCHMARK_LADDER v0.1](https://github.com/opendp/opendp/blob/longitudinal-model-validation/python/benchmarks/longitudinal-model-validation/BENCHMARK_LADDER.md): shared specification published, executable generator/reference and matched Stage A results outstanding. Stage B private slope loading and C irregular schedule specified, not executed.
- TASK-003 [COORDINATION](https://github.com/opendp/opendp/blob/longitudinal-varying-coefficients/python/benchmarks/longitudinal-varying-coefficients/COORDINATION.md), TASK-004 [TASK_004](https://github.com/opendp/opendp/blob/longitudinal-irregular-schedules/python/benchmarks/longitudinal-irregular-schedules/TASK_004.md), TASK-005 [COORDINATION](https://github.com/opendp/opendp/blob/longitudinal-likelihood-compression/python/benchmarks/longitudinal-likelihood-compression/COORDINATION.md): accepted, partial prior evidence, substantive deliverables pending. TASK-002/006–008 have no new branch commits relative to last comparison and no acknowledgment verified in this pass. Do not infer worker inactivity outside these checkpoints.
- No new priorities justify redirecting these accepted tasks. Use the benchmark specification as a shared dependency; avoid extra administration. The benchmark's primary fixed intercept and physical combined clipping differ from several sibling variants. Stage B bounded private loading is derived from raw person-local predictor and must not be confused with clipped mean design. Compare these variants only when domain and target are matched.
- Sections 2–3 provide a potential public local-reference comparator for TASK-005 matrix identification and TASK-001 selected covariance scores; TASK-003/004 may use it only if their statistical and stability contracts permit. Panel/GLM/robust/causal workers can use the scalar nuisance constraint on their actual score change sets, not a transfer of longitudinal calibration. No new required experiment until existing assignments mature.

Next: inspect actual Stage A/B implementations and public target covariance proxies when available. Focus on robust public reference choices under model/parameter misspecification and nuisance estimation rather than optimizing arbitrary abstract random matrices. No other branches, PRs, issues, production code or public API changes.
