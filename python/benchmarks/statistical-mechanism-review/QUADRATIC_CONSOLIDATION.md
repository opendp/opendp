# Quadratic-statistic implementation consolidation

2026-11-28. Follow-up to LIBRARY_DESIGN.md. No production edits or experiments. Source inspection of current experimental constructor branches, not a claim about merged main. The objective is to reduce total implementation and proof size, not standardize every statistical workload.

## 1. Concrete overlap in current code

| Branch/head | Source | Existing mechanism shape |
|---|---|---|
| pca-joint-moments 12847133e54895cd2415ceb468add1fef5b83ad7 | python/src/opendp/extras/numpy/_make_np_moments/__init__.py | make_private_np_moments: sum and SSCP, normalized joint L2 sensitivity, binary search, decode |
| linear-regression-weighted-moments 5c5a6d623147a15b2dd300a82886eb23618a452c | same NumPy path; sklearn/linear_model2/_make_private_linear_regression/__init__.py | make_np_joint_moments: normalized Gram and feature-target cross-product, optional constant target means sum, L1/L2, unit overrides, caller calibrates |
| pca-structured-wishart 0b8d9506f0e75460de0fb3e73bf7bb81118841db | sklearn/decomposition2/__init__.py | separate Gaussian trace-aware encoding and calibration, private count deficit; Wishart path |
| regression-structured-wishart 38db4dfb2eb316295e98ba183259fc25d45b0c92 | NumPy _make_np_wishart and sklearn regression constructor | PCA-specific joint Wishart energy/count release exists in NumPy; regression builds its own normalized augmented Gram |
| wishart-literature-benchmarks f8f11a21cf879499f1197b40c73f939349f72bdb | NumPy _make_np_moments, frontier/multivariate-encoding/{native,encoding}.py | scalar generalized sensitivity, compact full two-block Gaussian encoder, separate native adapter |

All sklearn/NumPy paths in table are relative to python/src/opendp/extras/. These are distinct branch snapshots, not assumed to be a linear stack; inspect actual ancestry and merged baseline before editing. In particular pca-joint-moments and linear-regression-weighted-moments have different implementations at the SAME NumPy path.

The smallest immediate consolidation is already suggested by the regression helper: when target is absent, the feature-target cross product is exactly the feature sum. Its _joint_sensitivity includes the scalar special case and general weighted Gram+cross formula. The PCA _moment_sensitivity_sq is a restricted instance (unit normalized Gram weight and reciprocal sum-noise ratio <=1, d>=2), not another required proof. The constant-target case has the same maximum as a bounded signed scalar target for these two statistics (replace by aligned or antipodal features to attain the required inner product). For addition the unit row attains the bound; for replacement in d>=2 use unit features at the optimizing signed inner product. For d=1 unequal radii may be required. The existing PCA bound is conservative in that case. This equivalence does not extend automatically to joint target sum, target energy, intercept-dependent Gram, or trace-amplified maps.

Preserve the respective estimator noise policies when extracting common code; different normalization constants are utility decisions, not distinct query types. Don't replace a sharper scalar special case with a looser shared bound merely to remove a few lines. Don't conflate L1 and L2 encoders. The current make_np_joint_moments is an internal trusted helper, with a target accessor and feature transformation whose row alignment is a caller invariant; do not expose an arbitrary accessor as a safe constructor. Validation of finite zero-centered L2 domain, row alignment, public size and symmetric-distance convention must stay with the appropriate transformation. Existing idealized-numerics gates remain necessary. A reusable helper is not a certificate of finite-precision stability.

## 2. Simplify trace coupling without a new coordinate basis

The multivariate encoding prototype currently uses _householder, _split and _join to extract normalized traces and represent the traceless subspaces explicitly, and Cholesky-factors a 2- or 3-dimensional trace/count information matrix. This works but may be unnecessary in a production implementation.

Let v be the usual concatenated isometric svec coordinates, with cross-product/sum blocks scaled separately. Let Q have orthonormal columns selecting normalized traces (ones/sqrt(d_j) on each Gram diagonal), and optionally a private scalar count coordinate. Let B be a small positive definite precision matrix on that subspace. For the prototype the base traceless weights are one. If they differ, scale the orthogonal complement separately, preserving the same trace normalization. Choose F with F^T F=B. Encode directly in the original coordinate basis:

    t = Q^T v
    u = v + Q (F t - t).

No explicit Q matrix is needed: compute each normalized trace, apply F to the small vector, and add each trace correction equally to its Gram diagonal; count is a coordinate. The orthogonal complement is unchanged. Exactly

    ||u||² = ||(I-QQ^T)v||² + t^T B t.

Hence this is an isometric change of output representation relative to the current compact encoder, with identical L2 sensitivity and, under ideal isotropic Gaussian noise, identical decoded covariance. Decode by the same operation with F^-1; use a small solve rather than an explicit inverse. For a single trace, F is a scalar and the formula is already essentially what PCA uses. Public count is not included in v or Q; subtract any public affine offset before the linear map. Off-diagonal and cross weights are unaffected. For affine test coefficients, applying the transpose inverse map is equally cheap. This removes Householder and split/join bookkeeping, not the statistical proof. Compare actual code length before extracting a helper; if there are only two consumers, a few explicit lines may be better than an abstraction.

Alternative when B-I is PSD and expressed as a few energy/deficit/contrast squares: append those extra scalar measurements to the baseline vector, then fuse with the baseline trace/count measurements by a tiny GLS solve. If E is this redundant encoder, E^T E=H, so the decoded Gaussian covariance is sigma² H^-1 and encoded sensitivity exactly matches the compact design. This adds at most a few coordinates for the two-block example, and makes the information proof visibly match the code. It is only an ideal-Gaussian equivalence; independence, distribution and rounding of actual samples must be checked. Redundant coordinates require GLS, not simply replacing the baseline traces. This alternative is only useful when it reduces code/proof complexity; do not implement both variants by default. Prefer the existing in-place diagonal correction if it suffices.

## 3. Staging recommendation for production work

A. First reconcile the two current NumPy Gram+cross implementations in the appropriate parent PR/branch. Preserve the public estimator interfaces, one-step adjacency convention, native sampler calibration, estimator-specific weights and solver behavior. Verify both scalar and multidimensional cases. No new generic encoding object, no new public API, no Wishart dependency required.

B. If the trace-aware PCA and regression branches are selected for incorporation, keep the shared affine trace/count algebra small and local to NumPy. The two-block multivariate research encoder is evidence for extending the existing diagonal correction, not for adding a universal coordinate system. Only factor code that a second actual consumer uses. Unknown count and trace repair belong after affine decode; point-estimator safeguards do not need to be exposed to inference.

C. If the pure-DP Wishart designs are selected, share normalized augmented Gram accumulation where the row domain agrees, but keep Wishart/nuclear calibration separate from Gaussian/L2 calibration. The PCA energy/deficit release and regression augmented Gram have different joint privacy arguments and tail behavior. Avoid making the Gaussian constructor a sampler-strategy switchboard. The certified Wishart sampler is an independent dependency; this note does not review its numerical guarantee.

D. Add weighted local statistics only when an implemented GLM/robust consumer requires them. The GLM agent independently confirms in LOCAL_EXTENSION.md (29c55b866cdbaac4fe5212f00541dbe26186dcf2) that curvature is the Gram of sqrt(b_i)*x_i for b_i>=0, empirical meat the Gram of a_i*x_i, and score a weighted sum. This suggests reusing existing Gram/sum operations as deterministic kernels, not a new tensor accumulator or generic privacy map. Separately clamping those derived rows can change the target; joint sensitivity must use their actual relation to the bounded original row and fixed pilot. A new shared stability constructor is justified only if the same joint domain theorem applies. Do not require the full response Gram to fit point estimators.

E. Keep inference downstream of an affine release. Share actual noise-scale/variance evaluation only once a certified sampling law or conservative MGF/tail bound is available. Do not broaden a point-estimation PR into an inference framework. A single measurement and decoder closure with explicit model coefficients may suffice.

These are dependency/scope recommendations, not instructions to open PRs or modify the agents' branches. If stages A or B are already incorporated under a different branch, reuse that baseline rather than duplicate. Evaluate against total original baseline line count and proof obligations, not only the current research prototype. No exact diff-size estimate without actual branch ancestry and integration decisions.

## 4. Two additional collaboration handoffs

### Moment-ratio inference

Survival ROBUST_INFERENCE.md at 0999fd45d935bd6ec50fea3ffacced6a2adcf91b derives a count-free affine exponential bet for E[U-rV]=0 with U,V in [0,1]. It may transfer naturally to causal ratio moments and selected IV/estimating-equation scores. For a signed bounded score s in [-R,R], take U=s_+/R, V=s_-/R and r=1; the condition becomes E s=0, and the exponent is an affine combination of s and |s|. This does NOT mean that |s| is already available from polynomial score moments or that nuisance bias vanishes; compare to existing score+squared-score tests only where these positive/negative parts are already representable, e.g. discrete bounded residual/threshold workloads. No new generic e-value API. Ask survival and robust/causal researchers to exchange the representation requirements rather than repeat the proof. GLM LOCAL_EXTENSION also responded constructively to XREV-009 with a free correlated Hessian at a nonzero logistic pilot; it is a useful concrete example of the same residual encoding, not yet a reason to add a special sampler.

### Confidence set semantics

Robust QUANTILE_IDENTIFICATION (indexed in README at f755a4832ba7410b5c0bdd504e5dbb6b33934a51) applies XREV-007 and distinguishes coverage of a full identified set from coverage of a point parameter, and grid approximation from continuous inversion. This is a design distinction worth sharing with IV, causal, panel and survival inference. If an inference interface is eventually introduced, define estimand and coverage semantics before deciding a return type: arbitrary sets can be disconnected, unbounded, empty or full-domain. An interval hull can be conservative but hides gaps. A finite grid of accepted candidates is not generally a valid continuous confidence set. Prefer specific model outputs with explicit contracts over a universal ConfidenceRegion class now. Do not add machinery for all possible set shapes before a concrete consumer requires them.

## 5. Review decision

The most valuable next contribution from the review branch is to map the actual constructor dependency stack and assess the smallest reconciled implementation, and to inspect how the Gaussian noise law can support the inference formulas. This is not an invitation to run new broad statistical experiments. Other agents continue to choose their own research directions. No modifications outside this branch.
