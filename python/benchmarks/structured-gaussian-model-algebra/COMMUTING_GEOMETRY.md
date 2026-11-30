# Exact commuting-kernel addition and replacement geometry

2026-11-29. Ideal arithmetic; no production changes. Follow-up to README §6 and ALG-002. Common public observation geometry, whole independent protected person/trajectory or cluster, one combined Frobenius ball of radius R. Normalize R=1 in the proof; multiply squared Gram sensitivity by R^4 when no count coordinate is included.

## 1. Exact convex hull of the contributions

Let K_j be symmetric, pairwise commuting real observation kernels. Choose a public common orthogonal eigenbasis q_t, t=1,...,n, and let c_t=(q_t' K_j q_t)_j in copy space. For Z with ||Z||F<=1, write z_t=Z' q_t. Then the stack of moments is

    M(Z)=sum_t c_t tensor z_t z_t'.

Its convex hull equals the convex hull of the zero contribution and atoms c_t tensor vv' for all unit v in R^d. Indeed each contribution is their convex combination with coefficients ||z_t||² summing to at most one; every atom is attained by Z=q_t v'. This holds even for signed kernels. Repeated eigenvalue tuples may be collapsed. A convex squared encoded norm achieves its supremum on the atoms; for replacement, the difference hull is the Minkowski difference of the atom hulls, and the supremum is attained by a pair of atoms. No assumption about symmetry of the precision is necessary for this convex-hull statement. Actual structured designs such as fixed intercepts, temporal centering or occupancy bounds may have a smaller attainable hull; if they satisfy the combined ball the result remains an envelope, not necessarily exact.

## 2. Finite exact oracle for complete feature-rotation invariant precision

Assume d>=2, with arbitrary positive definite trace and traceless copy precision matrices O and T, respectively, in normalized trace and isometric traceless coordinates. This is the complete invariant family by README §6. In particular O-T need NOT be PSD. Put

    t_ij=c_i' T c_j, o_ij=c_i' O c_j,
    a_i=(1-1/d)t_ii+o_ii/d.

The squared add/remove radius is max_i a_i (or zero if all kernels vanish). A unit feature atom gives that value. For two atoms with feature directions v,w, squared distance is

    a_i+a_j-2[t_ij ( (v'w)^2-1/d )+o_ij/d].

The angle enters linearly in (v'w)^2; its complete range [0,1] is attainable. Hence the exact squared replacement radius is

    max{ max_i a_i,
         max_(i,j) [a_i+a_j-2((o_ij-t_ij)/d+min(0,t_ij))] }.

Equivalently impose both aligned and orthogonal contact inequalities for every ordered pair, and the single-atom inequalities for replacement against zero. This handles sign-changing kernels, arbitrary trace-copy correlations, old/new contributions in distinct eigenmodes and unequal radial energies (the extremes suffice by convexity). For d=1 omit T and only aligned pairs are possible; the expression is max{max_i o_ii, max_ij(o_ii+o_jj-2o_ij)}.

For d>=2, aligned same-mode replacement gives zero while orthogonal same-mode replacement gives 2 t_ii, independent of O. For different modes trace differences can dominate. For the single identity kernel this recovers max{(1-1/d)T+O/d, 2T}. The finite oracle therefore explains precisely how much trace amplification can be free in this particular replacement setting: O can increase until (1-1/d)T+O/d=2T, i.e. O=(d+1)T, holding T fixed. This is full combined-ball Gram only, no feature sum, fixed intercept, or response block; not a general regression default. At d=1 the radius is O, not 2T.

With independent protected-unit addition, a public invariant linear quadratic workload permits averaging precision over feature rotations without worsening risk. Under replacement the same argument applies to the rotation-invariant difference hull. The complete reduced Gaussian design optimization is thus convex with O(n²) linear constraints on T,O and objective tr(W H^-1), no private-data optimization or continuous trajectory separation. One may use the review branch's contact-mixture lower bound with actual aligned or orthogonal atom pairs (plus rotations). This is an exact optimization characterization for the fixed workload and unrestricted ball, not a recommendation to materialize large dense matrices or solve a runtime SDP. For noninvariant loss, the hull statement still holds, but the reduced invariant precision may be suboptimal.

## 3. Joint private count and trace

Keep normalized Gram M/R² and a private unit count. The actual convex hull of unit contributions is now conv{(1,0),(1,c_i tensor vv')}; absence contributes zero under add/remove. The invariant precision is one PSD copy block T on traceless Gram and a joint scalar precision B on (count, normalized trace vector). Define b_i=(1,c_i/sqrt(d)), b_empty=(1,0). Addition squared radius equals

    max{ b_empty' B b_empty,
         max_i [(1-1/d)t_ii+b_i' B b_i]}.

For fixed-size replacement count cancels; use differences (0,(c_i-c_j)/sqrt(d)) in B and the traceless expression from §2. A zero Gram is an actual present unit (count one), so include c_empty=0. Public total count should be removed before optimizing. The count cannot be treated as another normalized Gram copy or multiplied by R² without changing physical precision. This result is another direct finite oracle for count/energy contrast optimization, not a transfer of the parent's intercept corner proof.

## 4. Fixed-marginal extensions on the same atom hull

If baseline and proposed auxiliary statistics are both linear functions of the same commuting-kernel Gram stack (and optionally count), their joint convex hull is the corresponding linear image of the atoms. A fixed-marginal Gaussian extension with baseline precision A, residual map y-Cx and residual precision B is feasible exactly when

    x' A x+(y-Cx)' B (y-Cx)<=2 rho

on all atoms for addition, or all atom pairs for replacement. Convexity proves sufficiency and attainability proves necessity. For rotation-equivariant maps/precisions the continuous feature directions reduce to the aligned/orthogonal cases for Gram-only statistics, as above. With non-equivariant maps the continuous feature sphere still matters; do not claim a finite list of scalar constraints just because there are finitely many eigenmodes. A new nonlinear statistic (e.g. fourth moments) need not have this hull. This connects the fixed-marginal extension branch to an explicit family where checking saturation and near-contact slack can be replaced by exact convex quadratic constraints.

## 5. Executed numerical checks

Run OPENBLAS_NUM_THREADS=1 python check_geometry.py (NumPy/SciPy, seed 291129). 252 commuting configurations (n=2..8, d=1,2,5, 12 random instances each), four signed kernel copies, random common orthogonal bases and independently generated SPD trace/traceless factors. Construct the maximizing atom pair explicitly and compare encoded squared norm to the formula; test 10,080 random bounded trajectory pairs. Maximum relative witness discrepancy 2.67e-15; maximum sampled replacement ratio .812424. No violations. The random samples are not privacy certificates; analytic proof is independent.

Also verify the earlier two-ball theorem (210 noncommuting random square H,J; n=2..8) by public scalar minimization and constructed top-eigenvector witnesses, max relative upper/witness gap 1.19e-13. Degenerate example A=diag(4,1), B=diag(1,4) has optimum 10 at w=.5 and mixed contact u=(1,1)/sqrt(2), as independently identified by longitudinal-random-slopes NESTED_INNOVATIONS. Its coordinate-only contacts give 9.

Affine-pencil diagnostics: evaluate the explicit diagonal/tridiagonal full-span construction at random positive x,y and take numerical rank at relative threshold 1e-12. Exact rank reproduced for n=2..9; n=10 gives rank 53 instead of theoretical 55, relative smallest singular value 1.00e-13. This is expected ill-conditioning of sampled inverse values, not a counterexample to the polynomial proof. Do not use sampled rank at an arbitrary tolerance as an exact compression certificate.

## 6. Cross-branch review and scope

Compared all 16 named branch heads again. New longitudinal checkpoints inspected: random-slopes NESTED_INNOVATIONS (two-ball equality independently proved and executed checks; recursive tree messages, sharp commuting hierarchy rank bound), varying-coefficients SELECTED_PRECISION (Fourier lift spectrum and covariance-dominating cross precision), irregular-schedules REFERENCE_ENERGY (reference-whitened domain and interpolation), likelihood-compression UNEQUAL_INFORMATION (uniform public shape approximation and grouped stability), model-validation ALIGNMENT (corrected isometric noise; clipping and covariance alignment). The parent's head remains ancestral; reviewer REVIEW_FRONTIER and SUGGESTIONS blobs unchanged. This pass did not reread every broader branch file.

Important correction to ALG-009 and earlier synthesis: validation ALIGNMENT reports that earlier validation.py symmetric_noise had off-diagonal svec variance twice the intended variance; earlier README/SHRINKAGE tables are not current until rerun. Theoretical bounds survive. The new alignment study uses corrected Gaussian draws and observes clipping can dominate privacy. Do not extrapolate its results to all models.

For the varying-coefficients diagonal product kernels, §2 supplies exact full combined-ball replacement with arbitrary trace-copy precision. It does not cover their selected Gram/cross factor, fixed columns or centered actual domain without a fresh block proof. For general noncommuting observation kernels ALG-002 remains the relevant addition result; neither this convex hull nor the finite replacement oracle transfers. Future work: actual within/between quotient, independent feature bounds, noncommuting replacement, and joint conditional innovation plus determinant geometry. No production API, noise sampler, inference coverage, or novelty claim.

Sources: [random slopes NESTED_INNOVATIONS](https://github.com/opendp/opendp/blob/longitudinal-random-slopes/python/benchmarks/longitudinal-random-slopes/NESTED_INNOVATIONS.md), [varying SELECTED_PRECISION](https://github.com/opendp/opendp/blob/longitudinal-varying-coefficients/python/benchmarks/longitudinal-varying-coefficients/SELECTED_PRECISION.md), [irregular REFERENCE_ENERGY](https://github.com/opendp/opendp/blob/longitudinal-irregular-schedules/python/benchmarks/longitudinal-irregular-schedules/REFERENCE_ENERGY.md), [compression UNEQUAL_INFORMATION](https://github.com/opendp/opendp/blob/longitudinal-likelihood-compression/python/benchmarks/longitudinal-likelihood-compression/UNEQUAL_INFORMATION.md), [validation ALIGNMENT](https://github.com/opendp/opendp/blob/longitudinal-model-validation/python/benchmarks/longitudinal-model-validation/ALIGNMENT.md), [fixed marginal extensions](https://github.com/opendp/opendp/blob/gaussian-information-extensions/python/benchmarks/wishart-literature/frontier/gaussian-information-extensions/README.md), [review THEORY](https://github.com/opendp/opendp/blob/statistical-mechanism-review/python/benchmarks/statistical-mechanism-review/THEORY.md).
