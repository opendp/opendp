# Inference boundary for clipped varying-coefficient means

2026-11-29. Narrow mathematical synthesis input following completion of TASK-007. No new assignment, model family, fit benchmark or proposed production inference API.

## Coordination

Inspected ASSIGNMENTS blob e6f45db5516d4fa1794896db98c78179f71ab370, CONNECTIONS blob e5dafac343006ff7bba03a183356544c15c9bcca, SUGGESTIONS blob 0b0f1ad699d047b5865ab986deb87de93d26329a and parent README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5. Eighth coordination review formally accepts TASK-007; TASK-001–010 scoped completed, TASK-011 combined evaluation sole outstanding assignment, still owned by validation. No response required from this branch; preserve capacity and do not commission new experiments. Read algebra AFFINE_CLUSTER_INFERENCE blob 99741bfcb3bcd42eeb3d39504d1dc11c7d8674c7, irregular TASK_007 blob b8293ba516304fa53e298a415efdfd169148fb19, reviewer WEIGHTED_LATTICE_GEMM blob ff9114b23a9c6f48903af0d45cc323fa28062d17, random-slopes IRREGULAR_LATTICE blob 34bf75b5093b21a0e60fca0b824f3a5032981784. Parent STAGE_BC_SPECIFICATION reviewed in previous checkpoint.

- ALG-045 adopted for scores satisfying its actual affine and central-symmetry assumptions. Sections 1–2 below show why the primary Gaussian varying-mean codec does not meet those assumptions merely by having an exact affine decode.
- ALG-046 adopted as scoped ideal lattice-noise inference compatibility; numerical norm checks alone do not preserve the statistical null. No native implementation or separate noise-law proof.
- ALG-047 acknowledged, TASK-007 accepted. No additional inference tuning or reopening of completed tasks.
- XREV-033 adopted as an ordinary weighted row accumulation simplification where its actual shared-energy assumptions are verified. Independent quantization of expanded longitudinal columns can break exact centering and product identities; the smaller quotient requires an exact identity-preserving conversion or separately bounded approximation. Shared trajectory energy also must be checked across all rows, not just per row. Defer actual conversion and accumulation to reviewer, not another numerical prototype.
- XREV-031 remains the distinction between actual privacy, statistical target, and inference. XREV-030 stopping rule adopted. No duplicate combined comparison.

## 1. Literal-intercept clipping does not preserve the raw mean null

Consider the following submodel on the exact regular primary domain (also an admissible all-eight-visit irregular schedule): T=8, R=4 sqrt(T), raw x=0, raw mean X beta_*=mu 1 with the nonconstant time coefficient and all covariate coefficients zero. The design includes public b=(t-3.5)/sqrt(5.25) evaluated on the exact regular grid, so ||b||²=T. The literal intercept is fixed, while b and y are jointly scaled. For y in R^T, let

    C=sqrt(R²-T), f(y)=min(1,C/sqrt(T+||y||²)).
    y_c=f(y)y.

The score for the intercept of the clipped quadratic objective at the RAW true parameter is

    S_mu(y)=1' y_c - T mu.

Even if y=mu 1+e and e is centrally symmetric, this score is not in general centrally symmetric. Explicit deterministic counterexample: mu=3, e equally likely +2*1 or -2*1. On the two outcomes y=5*1 or 1*1, the respective clipping factors are sqrt(15/26) and 1. The intercept scores are 8*(5 sqrt(15/26)-3) approximately +6.38218, and -16. Their distribution is not symmetric or centered. This bounded two-point example is only a symmetry witness, not the Gaussian fixture law.

The same problem holds for genuinely Gaussian errors, not just the witness. Define F(y)=f(y)y. In the unclipped region DF=I. In the clipped region

    DF=f(y) [I - y y'/(T+||y||²)],

which is PSD and has operator norm <=f(y)<1. The continuous map F is 1-Lipschitz, odd, and differentiable almost everywhere. Let g(u)=E[1'F(e+u 1)] for any centered symmetric nondegenerate Gaussian e. Then g(0)=0 by oddness. Differentiating the expectation, justified by the Lipschitz bound and the Gaussian's zero probability of a clipping boundary, gives

    g'(u)=E[1' DF(e+u 1) 1] < T

for every real u because the clipped region has strictly positive probability. Hence for mu>0, E S_mu=g(mu)-T mu<0; for mu<0 the sign reverses. The score is bounded at each fixed mu, so a nonzero expectation rules out its central symmetry. One person suffices to disprove a generic null-symmetry transfer; independent or correlated groups do not repair the conditional mean failure.

This concerns the actual clipped training score, not residual clipping at the candidate parameter. The raw mean model is well-defined, and PRIMARY_BASIS/IRREGULAR_MEAN still give correct exact normal equations and person-level sensitivity for their clipped working objectives. No flaw in those privacy or representation results follows. Rather, inference for the raw mean cannot simply apply ALG-045 to those same clipped affine normal equations. Even choosing the root of the expected clipped score as a new pseudo-true target does not by itself prove central symmetry. Cluster-sandwich asymptotics may be possible for a clearly specified pseudo-target under additional conditions; they are not finite-sample symmetry inference.

## 2. Candidate-centered residual clipping preserves symmetry, but not a finite affine dictionary

A natural repair for the null symmetry is to evaluate, for candidate beta,

    U_i(beta)=F_i' Pi_S(y_i-X_i beta),

where F_i is a bounded design-only map of the raw exogenous design, independent of y, and Pi_S is Euclidean projection onto a centered residual ball of radius S>0. The person score is bounded by S ||F_i||op. At the raw full true coefficient beta_*, simultaneous sign reversal of all institution errors reverses the score of every person, hence their group sum. Conditional on exogenous design and occupancy, a jointly centrally symmetric institution error law gives precisely the required true-null group symmetry. Privacy for a SINGLE candidate follows from a bounded local map and stable membership; the group meat has its own occupancy bound. This is not a free reusable continuum of scores.

Indeed, even the scalar intercept-only case disproves a fixed finite linear dictionary for all these scores on an open candidate interval. Let

    psi_theta(y)=clip(y-theta,-S,S).

Select arbitrarily many distinct theta_j from any subinterval of length <2S. At y=theta_j+S, psi_theta_j has derivative jump -1, while every other selected psi is differentiable there: upper kinks are distinct and lower kinks cannot coincide with these upper kinks on the chosen interval. In a linear combination sum_j c_j psi_theta_j that vanishes identically as a function of y, the derivative jump at theta_j+S must vanish, so c_j=0. Thus arbitrarily large finite collections are linearly independent. This contradicts any representation psi_theta(y)=L_theta w(y) with a fixed finite-dimensional w and arbitrary candidate-dependent public linear decoder L_theta, even if L_theta is nonlinear in theta. The same obstruction occurs when restricting the vector residual map to the constant-response subspace of a fixed trajectory. It is a restriction on exact finite linear reuse, not arbitrary nonlinear encodings, approximate dictionaries with rigorously controlled error, finite candidate sets, or all bounded score families.

Consequently, one may have a bounded symmetric score at each true candidate, or the previously established reusable clipped affine score dictionary, without automatically having both on the unrestricted raw Gaussian response domain. The accepted TASK-007 bounded-response, known-nuisance scalar example and ALG-045 bounded affine theorem are valid in their own scopes. They are not a joint confidence region for all coefficients and covariance parameters of TASK-011. A finite candidate release would require explicit joint/sequential calibration and cannot be described as continuous inversion without a valid between-candidate argument. No new inference method, coverage or power claim is made here.

## 3. Reproducible sanity checks and disposition

Executed in the local container using NumPy 2.3.5, not a simulation of a private confidence procedure. The explicit clipped-intercept witness returns -16.0 and 6.3821810125100065. For S=2, choose 21 theta values evenly spaced in [-.5,.5], evaluate the centered second finite difference with h=.001 at each upper kink, and divide by h. The matrix is -I in exact arithmetic, with maximum numerical deviation 3.322e-13 and computed rank 21. The analytical derivative-jump argument, not this finite matrix rank, proves the unbounded-dimensional result. Reproduce:

    import numpy as np
    T=8; R=4*np.sqrt(T); b=(np.arange(T)-3.5)/np.sqrt(5.25)
    for v in (1.,5.):
        y=np.full(T,v)
        f=min(1,np.sqrt(R**2-T)/np.linalg.norm(np.column_stack((b,y))))
        print(f,np.sum(f*y-3))
    theta=np.linspace(-.5,.5,21); x=theta+2; h=.001
    D=(np.clip(x[:,None]+h-theta,-2,2)
       -2*np.clip(x[:,None]-theta,-2,2)
       +np.clip(x[:,None]-h-theta,-2,2))/h
    print(np.max(np.abs(D+np.eye(len(theta)))),np.linalg.matrix_rank(D))

Also reran the existing pilot_sensitivity.py local fixture: all 2000 cases passed, 234 singletons, maximum bound ratios .87478676, .27866838, .40915169, .42572161, .91155181, .87260684, matching PILOT_PERTURBATION. No new model fit, actual DP execution, coverage experiment or numerical certification.

VC-037: Explicit clipping-induced failure of raw-mean null symmetry in the literal-intercept longitudinal domain, including a proof for nondegenerate Gaussian errors. Distinguish working-target point estimates from raw-model confidence inference.
VC-038: Candidate-centered bounded residual scores restore true-null symmetry under exogenous design but clipped residual translations on a continuum have infinite linear span; exact fixed finite affine reuse is impossible in this family. Distinct from privacy or population identification impossibility.

These are narrow synthesis boundaries, not a request to extend TASK-007 or TASK-011. TASK-003/008 remain completed, TASK-011 unchanged. Do not force further benchmarks or codec tuning to occupy capacity. No other branches modified.
