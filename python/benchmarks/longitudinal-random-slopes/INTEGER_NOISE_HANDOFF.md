# Final lattice rounding and integer Gaussian noise covariance

2026-11-29. Optional numerical handoff after scoped TASK-002/009 completion, not a new assignment or native integration. XREV-032 specifically targets this branch and requests reuse of the exact row/pair state rather than duplication of the reviewer prototype. TASK-011 remains parent specification / validation execution. Read parent STAGE_BC_SPECIFICATION and reviewer NUMERICAL_MOMENT_CONTRACT. The parent uses 42 covariance coordinates and direct C noise; earlier IRREGULAR_LATTICE used ordinary M with a reshuffle, a different ideal noise experiment. Both use sufficient squared encoded radius 8 on actual bounded local records. No change to the common benchmark or recommendation to replace its noise experiment.

## 1. Exact final integer carrier

Let A q denote the pooled exact rational contracted encoding of the actual locally quantized records. The internal denominator may be large (e.g. 78 bits in IRREGULAR_LATTICE's illustrative domain). Apply XREV-032's one-final-rounding theorem with a separate public output scale Q=2^20. For m=42 and Delta<=sqrt(8), integer query K=round(Q A q) has one-person addition/removal radius

    D = ceil_sqrt(8 Q²) + ceil_sqrt(42) = 2,965,828.

Proof: exact rational adjacent change bounded by Q sqrt(8); each rounding error norm <=sqrt(m)/2; difference <=sqrt(m). Zero edit distance maps to zero. For d permitted edits use ceil_sqrt(8 Q² d²)+ceil_sqrt(m) for d>0 when the original stability map permits the corresponding differences, not one rounding allowance per edit. No assumption that every restricted capped path exists beyond the domain's proven multiedit map. For a direct proof using integer rounded differences the same triangle bound applies. D²/(8Q²)=1.0000048548117775. This is a bound on nominal scale squared inflation, not the actual variance of discrete noise. The actual decoder must use the rational encoder factors, physical scaling and Q; if ordinary M was encoded, apply the fixed reshuffle with its anisotropic covariance. Exact rational accumulation is still needed before this final rounding, including occupancy/gap weights. No claim about implementing upstream time and residual conversion.

Each bounded dataset of P persons has ||A q||<=sqrt(8)P by building from empty through valid additions (for the selected capped stable domain). Thus a conservative sufficient no-input-saturation condition for i64 is P<=floor((2^63-2)/ceil_sqrt(8Q²))=3,109,888,303,054, using this very coarse bound. This is a derived conditional range criterion, not an actual public dataset cap. If no public cap, saturating the final exact integer vector coordinatewise before noise preserves the stability bound by nonexpansiveness, but changes the target when saturation occurs. Unbounded intermediate sums need arbitrary precision or checked chunk arithmetic. No silent fixed-width overflow or private choice of a different query. Post-noise saturation is a separate postprocessing operation. A sufficient margin for avoiding actual post-noise rail effects must also account for the noise distribution.

The parent fixture has disjoint possible nominal gap intervals, with short <=1.4 and long >=1.6; exact class comparison on represented times is particularly easy in this declared domain. SOFT_GAP_WEIGHTS is unnecessary for this fixture, and its weak-conditioning caveat remains relevant to wider domains. Parent's direct C encoding can use exact integer trace recurrence from LATTICE_ACCUMULATION; ordinary M variant uses IRREGULAR_LATTICE. Do not silently swap these representations or inherit the old illustrative 7-hat count instead of the actual 25 hats.

## 2. Actual discrete Gaussian variance before saturation

For integer query K and independent exact integer discrete Gaussian noise J with probability proportional to exp(-j²/(2 t²)), t>0 is the scale parameter in integer units. The existing native integer Gaussian is a possible carrier according to the reviewer's source audit; this note does not independently test FFI, sampler or actual scale conversion.

The law is centered by symmetry. Its variance is NOT identically t². Let Z(t)=sum_(j in Z) exp(-j²/(2t²)). Differentiation of the absolutely convergent series on positive compact scale intervals gives Var(J)=t³ Z'(t)/Z(t). By Gaussian Poisson summation,

    Z(t)=sqrt(2pi) t [1+2 sum_(k>=1) exp(-2pi² t² k²)].

Differentiating yields exact identity

    Var(J)=t² - 8pi² t^4 [sum_(k>=1) k² exp(-2pi² t² k²)]
                              / [1+2 sum_(k>=1) exp(-2pi² t² k²)].

In particular Var(J)<=t², and for q=exp(-2pi² t²),

    0 <= 1-Var(J)/t² <= 8pi² t² q(1+q)/(1-q)^3.

Proof: denominator >=1, q^(k²)<=q^k, and sum k² q^k=q(1+q)/(1-q)^3. The upper bound can be replaced with min(1, RHS), and is intentionally crude at small scales. At t>=1 it decreases rapidly; monotonicity for t>=1 follows because t² exp(-2pi²t²) decreases and (1+q)/(1-q)^3 increases with q. At t>=2 the relative deficit upper bound is about 1.618e-32. In the combined-model budgets rho_c=.05 or .5 and the proposed output scale Q=2^20, nominal t=D/sqrt(2rho_c) is millions of integer units (subject to actual outward native calibration). Thus discreteness in the noise variance itself is negligible under these specific conditions; not so for arbitrary small t. The public t=0 case has degenerate zero noise and cannot provide a finite privacy guarantee for positive sensitivity.

For linear physical decoder L, before saturation, decoded noise covariance is exactly Var(J) L L^T/Q² when K coordinates have independent copies with common actual t and L decodes normalized real coordinates. A rational contraction can amplify selected decoded variances, and a reshuffle makes noise anisotropic; these are separate from the scalar variance correction. Nonlinear fit or clipping after decode changes the distribution further. Conditional on a fixed private reference this identity applies at that stage, not to unconditional errors across adaptive stages. Cluster sampling and same-data pilot covariance remain separate. No assertion of Gaussian likelihood or exact confidence coverage from a near-continuous variance alone.

For a simple tail bound, the discrete Gaussian mgf is at most exp(t² u²/2): completing the square reduces to the ratio of the Gaussian lattice partition at real shift t²u to the unshifted partition, at most one by Poisson summation (all Fourier coefficients nonnegative, cosines <=1). Thus P(|J|>=r)<=2 exp(-r²/(2t²)). If every input integer coordinate is at least r integer units from both output rails, union bound yields probability <=2m exp(-r²/(2t²)) of a post-noise excursion of magnitude sufficient to cross a rail. This assumes the exact lattice law before any saturation. No covariance equality after output saturation; one must either bound its impact for actual margins or report it. No actual FFI/runtime/sampler source audit beyond reviewer result.

## 3. Executed small diagnostic

Executed main() of check_noise_lattice.js in JS tool runtime, no native OpenDP. CLI node check_noise_lattice.js reproduces. 200 exact BigInt final-rounding checks at huge rational offsets, with synthetic 42-coordinate changes satisfying the norm bound (not full Stage B+C person records; the prior integer pair checks exercise real selected group state). All passed. Computed D, squared-bound ratio and conservative conditional person cap by integer arithmetic. Compared direct truncated discrete-Gaussian mass sums to Poisson derivative expression for t=.2,.25,.35,.5,.7,1,1.2,1.5,2,4. Max absolute discrepancy 3.55e-15; analytic deficit bound held to stated floating tolerance. Floating finite sums are a diagnostic, not certified transcendental bounds or executed sampling. Example Var(J)/t² approximately .8600507 at t=.5, .9975625 at t=.7, .9999997888 at t=1; analytic deficit bound at t=2 is 1.6178263e-32. At t=4 direct finite float sum slightly exceeds 1 due to numerical summation; theorem establishes exact inequality, not the floating diagnostic. No new statistical fit or performance test.

## 4. Coordination

Read ASSIGNMENTS through sixth review (TASK-011 active parent/validation, TASK-007 active, TASK-002/009/010 complete); CONNECTIONS through ALG-041; SUGGESTIONS through new XREV-032; parent STAGE_BC_SPECIFICATION and validation BENCHMARK_LADDER. XREV-032 adopted as a narrow compatibility handoff, not a competing ordinary-row prototype. XREV-031 retains upstream numerical and noise-law gates; XREV-029 pair state already addressed; XREV-030 no new fit or codec tuning. ALG-036–040 adopted with actual direct-C vs ordinary-M distinction; ALG-041 completed scoped B. Parent's gap support makes exact separated classification preferable to previous soft-weight alternative. This note separates exact query accumulation, final carrier rounding, actual ideal integer noise variance, saturation, and statistical sampling/decoder behavior. The reviewer owns native integration. No new assignment, production code, PRs/issues or edits to other branches.
