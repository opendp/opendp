# Selected-star contact geometry and statistical-loss design

2026-11-30, ALG-100/101. Follow GLOBAL_MOMENT_DESIGN. Test the common precision-design strategy against strong source ordinary, panel, and IV estimators, not add production features. No production/sibling edits or new assignments. Ideal arithmetic.

## 1. A common exact geometry, including replacement

The ordinary regression and IV workloads without intercept/count/sums are a star: one self Gram xx' of a center field x in the unit Euclidean ball of width d>=2, and selected directed cross products xy_j' with separate unit-ball satellite fields y_j (any positive widths). For IV the center is Z and satellites are X,Y. Use invariant precision h=(o,g,k_1,...,k_b) on normalized trace, isometric traceless Gram and each vec cross, respectively, all positive. The statistical objective need not itself be invariant; an orbit-averaged public target loss justifies this restriction. This includes all tuned source precisions for these selected no-intercept workloads. It is not the entire moment algebra with sums, fixed constants, other self fields or arbitrary cross-edge graphs.

Addition: the exact squared radius is o/d+(1-1/d)g+sum_j k_j. Every block can attain its unit-bound maximum simultaneously. The single linear constraint and reciprocal-risk objective are the one-mode specialization of the finite modal-contact optimizer; in particular for positive weights w_i and contact a_i, h_i proportional sqrt(w_i/a_i), subject to the common guard if used.

Replacement: let u=||x||²,v=||x'||², t=|<x_old,x_new>|, 0<=t<=sqrt(uv). The self score is
    g(u²+v²-2t²) + (o-g)(u-v)²/d.
Each satellite cross squared norm is at most u+v+2t, attained with saturated old/new satellites and inner-product sign opposite to the center inner product. This is simultaneous for all satellites. Put B=sum k_j. Scaling both center vectors together until one has norm one cannot decrease the total: the nonnegative self score scales as the fourth power, the cross score as the square. WLOG u=1; t fixed, v in [t²,1]. The score is convex in v since its quadratic coefficient g+(o-g)/d>0. Thus only v=1 (two saturated centers at angle) and v=t² (collinear smaller center) are needed. Both are attainable in width d>=2, including t=0. Every actual change is dominated in any such precision by one of these contacts. The exact squared radius is the maximum on t in [0,1] of two polynomials:
    P(t)=2g(1-t²)+2B(1+t)
    Q(t)=[g+(o-g)/d](1-t²)²+B(1+t)².
The corresponding linear-in-precision contact vectors are
    (0,2(1-t²),2+2t,...)
    ((1-t²)²/d,(1-1/d)(1-t²)²,(1+t)²,...).
Check endpoints and real derivative roots (linear or cubic). This is a single exact separation routine independent of field widths and number of satellite edges. Width one has a restricted angle domain, so do not claim exactness there. No generic dense quartic SDP is required for this common special case. It explains the earlier hand-derived row-star angular and radial trace factors as feasible precision choices, not distinct privacy mechanisms. Numerical root evaluation is diagnostic, not outward-certified; exact algebraic root isolation or safe interval bounds are needed for trusted implementation.

Within-panel row addition: with separate row balls and stable group labels, the exact raw within-scatter increment is t (z-mu)(z-mu)' with t in [0,1]. Its selected star moment is 4t times a valid row atom because each field of (z-mu)/2 is unit bounded. Thus addition contacts multiplied by 16 bound squared encoded norm, and this is tight in supremum by an arbitrarily large old group of saturated antipodal rows and a saturated inserted row. This uses the same star geometry, no new mechanism or panel precision factor. No claim for person edits inside an arbitrary normalized hierarchy; no between-panel comparison in this iteration.

## 2. A common public target loss and guarded design

Use rotation-averaged local squared coefficient error at a public isotropic well-conditioned reference with coefficient norm .4. For OLS or within regression, d beta=G^-1(dc-dG beta). With G proportional I and beta uniformly rotated at fixed norm, each orthonormal self Gram direction F has expected squared derivative proportional ||beta||²/d, since ||F||F=1. Every vec cross direction has equal loss. Discarding the common positive scale, scalar objective weights are (.16/d, (d(d+1)/2-1)*.16/d, d) for scalar y. This is local public loss, not estimation of a private Hessian.

For IV at an exact full-column-rank reference satisfying C=A beta, G=Z'Z, A=Z'X, C=Z'y, derivative is D(dC-dA beta), D=(A'G^-1 A)^-1 A'G^-1. The derivative in dG vanishes at this reference; it is not generally zero with sampling noise, misspecification, or weak identification. The traces of derivative losses for A and C are ||D||F² ||beta||² and ||D||F². Averaging under independent rotations and using a common positive scale gives weights (0,0,.16*d,d) on the two Gram sectors and cross edges. This is not a claim that instrument Gram is unnecessary or its error harmless. Use one public conditioning guard h_i>=h_source,i/4 for every workload, i.e. no coordinate sector noise variance exceeds four times the source. The guard is a design decision, not a privacy requirement or established default; it prevents zero derivative sectors from becoming singular and permits a direct comparison. The source is always feasible, so the mathematical optimum cannot worsen the specified local design objective, but fitted nonlinear risk may increase.

Optimize sum_i w_i/h_i subject to contact constraints c'h<=1 and the common source-relative guard. Use the same cutting-plane solver for every workload, exact contact separation as above, and a feasible interpolation toward the strictly feasible guard if necessary. No per-model optimizer or precision factor. For any nonnegative multipliers on finite contacts, lower bound is sum_i inf_{h_i>=lo_i}(w_i/h_i+(A'lambda)_i h_i)-sum lambda. The infimum is computed by clipping sqrt(w_i/c_i) at lo_i (with zero coefficient handled by limit). Numerical primal and dual checks rather than trusting solver status. Fixed replacement problems hit the 100-cut iteration cap at stringent 1e-9 separation tolerance; final feasible interpolation and small gaps reported. This algorithm is not the prescribed production solver; addition is analytic and replacement might use direct small polynomial constraints. No need to introduce the larger lifted Loewner certificate for these exact-contact workloads.

## 3. Source audit and matched experiment

Pinned opendp-models main:
- _moments/gaussian.py 78e6164a7325b7053a8edd3078603d2c4b01c0b8: row star replacement radius, energy and radial trace factors.
- linear_model/_make_private_linear_regression.py source: selected Gram/cross, no intercept cross weight 1 for variable size, .5 for fixed size; no mass when unpenalized.
- linear_model/_quadratic.py a6e9dea59d3a96e046476a6a04df37c98df89709: svec Gaussian spectral bound and eigenvalue floor.
- panel/__init__.py 0d33460368cf1e0dc4228933393a5dbd0de9ce3e, _moments/_grouped.py f31260c72a3bc2dd452e9a2356ceefe369e659e1: selected within regression Gram precision one, cross precision two, row-add squared radius 48.
- instrumental_variables/__init__.py 8a842f47218f1f9932f55bbb7a18cf36aa48bb4b: instrument Gram, ZX, ZY, all unit weights and source whitening/SVD floors.

For fixed-size replacement with total edge weight B and base self weight one, source D=2(1+B-t²+B*t), t=min(1,B/2); trace weight 1+d*(1+B), plus d*((3+5 sqrt(5))*B/8-2) when B>=2. Normalize by D. This includes the sharp source radial amplification for IV. No weakening to an isotropic replacement baseline. For addition divide by 1+B, and for within divide by 16*(1+B). These are actual source no-intercept workloads with unweighted bounded input, public-size replacement or variable-size one-row addition as stated. A replacement is a two-edit fixed-size symmetric-distance change, not an unqualified add/remove guarantee. Every source precision verified by the common oracle. No intercept, known count or sample weights; those remain important separate acceptance gates.

Executed OPENBLAS_NUM_THREADS=1 python check_star_design.py, NumPy 2.3.5/SciPy 1.17.0, seed 291192; committed and executed blob 837e2cd138dce3728bf70522cda4cba4c2f7ccc5. Five designs, 1500 random bounded row score checks (scaled for panel), all pass. Numerical design results:
    workload                  source-risk ratio new/old    relative gap
    OLS addition                 .77981637                 2.6e-14
    OLS replacement              .70943499                 4.35e-7
    within panel addition        .95310889                 roundoff
    IV addition                  .61442006                 2.9e-14
    IV replacement               .84482759                 roundoff
Gaps are relative to guarded invariant design on the stated geometry, ordinary floating point. Local risk loss ignores sampling covariance and the nonlinear reconstruction. No global statistical optimality claim.

Fitted study: 2240 paired datasets, 4480 ideal Gaussian fits, 28 settings x80. OLS and panel 4 features, beta norm .4, unit Rademacher rows, residual SD .2; panel group size 4 and random intercept SD .2, demean after clipping response [-1,1]. IV six instruments, three endogenous regressors, unit Rademacher Z and e, X=strength*Z[:,:3]+.4e, radial clip at one, y=X beta+.2e_0+independent SD .1, clip [-1,1]. Instrument strengths .15/.65. n=128/1024, rho=.25/2. Compare common source-equation postprocessing with common Gaussian draws in orthonormal trace, traceless and cross coordinates. Use source spectral/IV second floors unchanged in both arms, deliberately isolate precision allocation rather than confound with floor tuning. Those floors are not claimed to be the new precision's spectral tail bounds; this is a fixed public reconstruction heuristic and same data/target. No native DP sampler invocation. Report errors relative to generating coefficients including clipping bias.

    workload                  mean coefficient MSE wins
    OLS addition                    4/4
    OLS replacement                 4/4
    within panel addition           3/4
    IV addition                     8/8
    IV replacement                  8/8
Selected paired results:
- OLS replacement n128 rho.25: .06682516 -> .05406925, diff -.01275591, SE .00143594.
- OLS replacement n1024 rho2: .00075246 -> .00071614, diff -.00003632, SE .00000755.
- Within panel n128 rho.25: .13056423 -> .11871842, diff -.01184581, SE .00114569.
- Within panel n1024 rho.25: .00792299 -> .00797688, diff +.00005389, SE .00012462 (uncertain, not superiority).
- IV addition n128 rho.25 strength .15: .79136962 -> .47792186, diff -.31344776, SE .03970194.
- IV replacement n1024 rho2 strength .65: .00160827 -> .00150243, diff -.00010583, SE .00002269.
Some weak-identification risks remain very large; this is not weak-IV-robust inference. IV replacement n128 rho.25 strength .65 improvement has substantial uncertainty (diff -.06457756 SE .05422453). No external estimator comparator or native timing. Results do not establish dominance for every coefficient norm/reference, intercept, target width, weighted sample, domain or sample size. Guard and reference norm are public but not yet justified universal defaults.

## 4. Consolidation decision

Exact contact geometry plus the same target-loss objective recovers and improves the tuned source precision on several genuine distinct estimators. The strongest positive result is that replacement does NOT require a generic SDP or new case-specific trace factor here: a common selected-star contact rule suffices. Within-panel geometry reduces to the same atom via an exact innovation. The larger quartic majorant is a fallback for noncommuting or interacting geometry when exact contacts are unavailable, not a replacement for easy exact cases. This is a narrower but tangible final-form design component.

Do not infer from 27/28 mean MSE wins that the full design is complete. Remaining gates: literal intercept and public mass/sum geometry (fixed and variable size); standalone oriented multivariate time series with actual source window or lag target and matched strong calibration; multivariate longitudinal target precision and uniform deeper shapes; public reference/guard robustness and cost. Avoid extending scope or writing production code until these tests show the unified representation can preserve the strongest source estimators. No new workers or edits outside this research branch.
