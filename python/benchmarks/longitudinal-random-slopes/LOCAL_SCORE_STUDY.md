# Local score refinement: boundary-aware covariance benchmark

2026-11-29. Follow-up to LOCAL_COVARIANCE_SCORES.md. Research-only ideal Gaussian arithmetic, one person add/remove, exogenous institution membership and public cap N=16. This study deliberately isolates covariance estimation rather than repeating the full regression experiment.

## 1. Reusable result: exact signed scalar quadratic sensitivity on two balls

For a fixed occupancy and fixed pilot, a directional covariance score increment is a constant c plus a signed quadratic on the new residual x and the mean of the old residuals y. Both independently attain their full Euclidean radius-R balls (old people may all equal y). Normalize the residuals to unit balls and absorb R into the symmetric matrix Q. Then the increment is c+z^T Q z, z=(x,y).

For any symmetric Q, the exact maximum of the quadratic over these two balls is

    m(Q) = min_{alpha,beta >= 0} alpha+beta
           subject to diag(alpha I,beta I) >= Q.

Proof: lift to a PSD variable M with the two diagonal-block traces <=1 and objective tr(Q M). The feasible set is compact. Every extreme M has rank at most one: if rank k>=2, write M=UU^T with U full column rank and find a nonzero symmetric k-by-k perturbation H annihilating both trace constraints (at most two linear equations in k(k+1)/2>=3 unknowns). U(I+-epsilon H)U^T are distinct feasible matrices for sufficiently small epsilon, contradicting extremality. Thus an optimizer can be taken rank at most one, and factors as z z^T with feasible x,y. The primal lifted problem has a strictly feasible positive definite M with both trace inequalities strict; strong SDP duality gives the stated two-scalar dual. This proof applies to indefinite Q as well as PSD Q, and allows zero vectors.

Equivalently,

    m(Q)=inf_{0<w<1} max(0,lambda_max(D_w Q D_w)),
    D_w=diag(I/sqrt(w), I/sqrt(1-w)).

To see this, write alpha+beta=t and w=alpha/t for t>0, take the smallest t>=0 satisfying the PSD constraint; boundary weights are limits (a feasible boundary dual can be perturbed with arbitrarily small positive slack). The zero dual gives m=0. The spectral objective need not be assumed convex in w for indefinite Q; the original two-scalar SDP is convex. Any finite public grid of w gives a sufficient upper bound. The minimum quadratic is -m(-Q). Hence the exact absolute directional change is max(|c+m(Q)|,|c-m(-Q)|); use upper bounds on both extrema to get a safe interval. For n=0 there is just one ball. A global calibration maximizes over publicly allowed occupancies, not observed ones. This is a scalar directional oracle; separate scalar radii give an enclosing box, not necessarily a sharp joint score radius. It also does not extend by rank reduction to arbitrarily many independent balls.

For the conditional innovation likelihood, set D=[I,-nL], D'=[0,-nL'], K as in LOCAL_COVARIANCE_SCORES. The signed quadratic is

    Q=R^2 [D^T K^-1 D' + D'^T K^-1 D - D^T K^-1 K' K^-1 D],
    c=tr(K^-1 K').

This is useful even at variance boundaries with a public occupancy cap, where an occupancy-independent relative-coordinate bound is unavailable. The numerical study uses 23 public grid weights and the above sufficient interval; no SDP solver and no assertion of certified floating-point evaluation. The theorem concerns signed directional changes rather than the two-ball PSD Gram norm theorem in ALG-001. It gives a broadly reusable simpler calibration for scalar local quadratic losses and scores.

## 2. Restricted but matched statistical experiment

In public-whitened coordinates, project onto a common orthonormal two-dimensional temporal random-effect basis. The mean is public and removed, and the residual covariance is known I on this span. Inactive residual directions carry no unknown covariance information and are not released. Thus this is a special case of random intercept/slope models with known public time basis, known AR shape and scale, and known mean, not a full longitudinal regression fit. Direct GLS is not a covariance estimator and is not included in this isolated comparison; the previous FIT_STUDY is the fixed-effect comparison.

Individual covariance A=I+a G0, institution covariance C=c G1, where

    G0=[[2,.65],[.65,1]], G1=[[1,-.45],[-.45,2]].

These positive definite templates do not commute. True a=.6; true c in {0,.05,2}. Unknown amplitudes restricted to [0,8]. Public institution-size law on 2,4,8,16 with probabilities .2,.35,.3,.15; number of institutions is private. Sample sizes 32,128,512 groups; rho=.5,4. Clip projected residual vectors to radius 6; mean clipping fraction .00856926. Clipping can bias covariance estimates relative to the unbounded generating model. No private data. 18 configurations x16 replicates=288 datasets; seed 291123.

Methods:
- Compact moments, all budget: marginal Gram radius R^2, normalized distinct-pair cross-person scatter radius <=3 R^2, two counts radius sqrt(2); 40/40/20 zCDP allocation. Estimate c by Frobenius projection of cross-person covariance onto G1, then estimate a by projection of marginal covariance minus I and estimated c G1 onto G0; clip amplitudes to [0,8].
- Pilot: same method at half budget, using paired Gaussian noise draws scaled to its own variance. Not released jointly with the full-budget comparator in a real mechanism.
- Local refinement: floor pilot amplitudes at .02, use log-coordinate directional scores for negative twice likelihood (two coordinates). Compute each scalar sensitivity bound from section 1 over all n=0..15. Normalize each coordinate by its own bound, release jointly with radius <=sqrt(2), using remaining rho/2; coordinate SD=sqrt(2/rho)*bound. No privacy spent on actual Fisher information: use PUBLIC expected size law with noisy pilot institution count for the expected objective Hessian. Per size n, the expected negative twice objective Hessian is (n-1)tr(A^-1 E_j A^-1 E_k)+tr((A+nC)^-1 (E_j+n F_j)(A+nC)^-1 (E_k+n F_k)). Add public .01 times noisy group count ridge, take one Newton-like step in log coordinates capped at +/-1.5, then clip amplitudes. The expected Hessian identity holds for the unclipped model at the pilot parameters, not for clipped data; this is a heuristic preconditioner. Known public size law is more information than arbitrary unknown size distributions; no actual private histogram is used by the local refinement. Median coordinate score bounds 20.40068 and 14.38385. Positive pilot floor cannot discover variance exactly zero.
- Noiseless local refinement: same private pilot and step but without score noise, diagnostic only, NOT a DP comparator.
- Anchored likelihood: individual Gram, scalar anchors with difference factor (parent exact sensitivity), size histogram (radius sqrt(2)); 40/40/20 budget. Public 3% relative PSD anchor approximation. No PSD repair because no fixed effects or profiled variance; directly minimize noisy objective on public grid 0,.02,.05,.1,.2,.4,.6,1,2,4,8 per amplitude. Truth on grid. Exact determinant count histogram. No private person count needed separately because scale is known. Noiseless exact grid likelihood uses dense 2x2 within and group-mean inverse weights at each size and actual clipped data; not continuous ML or REML.

Sufficient score bounds use public pilot outputs and all allowed occupancies; sequential ideal zCDP composition, not native library privacy. All ideal Gaussian matrix noises use isometric svec basis (off-diagonal variance half diagonal variance). In particular the earlier study.py noise() and current sym_noise() do not have the issue flagged by ALG-013 in the separate validation branch. No general claim about other benchmark scripts.

## 3. Executed results

Run OPENBLAS_NUM_THREADS=1 python local_study.py 16 (NumPy only, imports study.py helpers). It writes local_results.json with per-configuration component MSE. Executed locally. Error is squared Frobenius loss for G0*a and G1*c, summed before taking ratios of configuration MSEs. Median ratios relative to full-budget compact moments:

| Institution count | Half-budget pilot | Private local refinement | Noiseless local refinement | Anchored likelihood |
|---:|---:|---:|---:|---:|
| 32 | 1.57994 | 2.10666 | .57522 | 16.36932 |
| 128 | 1.28337 | 1.36151 | .49599 | 6.24437 |
| 512 | 1.06358 | 1.07619 | .69430 | .30641 |

| Shared amplitude | Private local / compact | Private local / half-budget pilot | Individual component MSE ratio to compact | Shared component MSE ratio to compact |
|---:|---:|---:|---:|---:|
| 0 | 2.07599 | 1.21373 | 3.23084 | 1.50029 |
| .05 | 1.68980 | 1.12811 | 2.35432 | .82352 |
| 2 | .66743 | .58660 | .57819 | .67706 |

Private refinement wins 6/18 configurations versus compact (5/6 at shared amplitude 2), anchored likelihood 6/18, noiseless refinement 16/18, exact nonprivate grid 17/18. Overall median joint MSE ratios 1.45700, 4.08836, .56236 and .01042 respectively. Ratios are descriptive; no confidence intervals or significance tests. Noiseless refinement shows local information can be valuable but the local privacy cost and budget split can erase gains. Near boundary the floor, weak identification and bounded log step limit refinement. At substantial shared covariance, private local refinement is promising. At the largest size anchored likelihood is competitive in this restricted model; no universal ordering. Exact grid benefits from public template/grid and inclusion of true parameters, so do not interpret its error as the general nonprivate benchmark.

Next compare a private pilot-dependent decision to spend budget on local refinement or compact information (ensure both possible branches and pilot composition are accounted), better score allocation and joint score geometry, more flexible templates and unknown mean/residual shape, and stronger direct alternatives. A single public log-floor choice is not justified for general estimation. A model-level benchmark should explicitly separate parameter bias from clipping, score linearization, privacy noise and grid error. Do not implement on these results.

## 4. Communication dispositions

Inspected all three coordination channels at start: SUGGESTIONS.md still through XREV-026; CONNECTIONS.md now ALG-001..013; structured-longitudinal-moments README remains at the parent checkpoint (no new relevant research checkpoint listed). Earlier dispositions in LOCAL_COVARIANCE_SCORES retained.

- ALG-010: deferred for independent commuting marginal Gram optimization; our signed embedded-person score is not a commuting whole-unit Gram stack.
- ALG-011: inapplicable to this interacting score; fixed-marginal extensions on commuting atom hulls do not supply a score sensitivity proof.
- ALG-012: adopted corroboration of exact two-ball result; section 1 extends the two-ball idea to signed scalar quadratic changes using a different rank proof. Numerical rank remains diagnostic only.
- ALG-013: adopted correction; do not rely on superseded validation tables. Audited own svec implementation: off-diagonal entries each have variance SD^2/2, as intended. Current study reports clipping and matched estimands.
- ALG-009: adopted via matched-budget covariance-only study; deliberately not a full estimator comparison.
- XREV-001: scalar directional exact sensitivity is a contact/calibration result, not a fixed-Gaussian workload-risk optimality certificate. XREV-004/006: no nonlinear PSD repair in this restricted amplitude study. XREV-022–026: public physical/whitened clipping radius and specific target loss retained; no regression block weights transferred.

## 5. Reusable mathematical result for synthesis/review

The signed quadratic two-ball oracle (section 1) gives exact scalar sensitivity for fixed-geometry directional covariance scores, including determinant offsets, even for indefinite kernels. It needs only two trace constraints, and its proof via rank reduction is distinct from the two-ball PSD Gram theorem. The finite-grid bound used in the study is sufficient, not asserted exact. The empirical boundary/interior split is an investigation lead rather than a theorem. No production changes, PRs, issues, or other branch modifications.
