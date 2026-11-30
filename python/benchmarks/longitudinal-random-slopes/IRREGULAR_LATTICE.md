# Exact accumulation handoff for combined irregular private-loading covariance

2026-11-29. Research-only post-TASK-009 handoff. TASK-010 is formally completed in the sixth coordination review. TASK-011 is assigned sequentially to parent (specification) and validation (execution); no new assignment targets this branch. This note does not reopen the completed tasks or supply an alternative estimator benchmark. It addresses the concrete XREV-029/031 numerical accumulation question for the algebra worker's IRREGULAR_MATRIX_COMPOSITION.md, extending LATTICE_ACCUMULATION.md and using ALG-036–038. Reviewer retains actual source extraction and production numerical proof ownership.

## 1. Variable-visit and private-gap exact rational state

Use the combined selected covariance dictionary, with public caps T_max=N=8, stable institution membership, one whole-person addition/removal, unchanged old records at a fixed (possibly DP) mean pilot. Person i has m_i in 1..8 visits, normalized bounded residual z and private loading ell in [-1,1]. Let B be a public positive integer. A person-local conversion gives integers j,k with sum j_t²<=B², |k_t|<=B; use zhat=j/B, ellhat=k/B. Integer checks enforce the actual cap even if upstream floating-point arithmetic is approximate. An arbitrary deterministic local bounded fallback preserves person adjacency but its statistical error needs separate analysis. Keep the loading intercept exact. Use L_i=[1,ellhat]/4 as in the combined model's fixed T_max normalization, NOT a normalization by sqrt(2 m_i).

Let LCM=lcm(1,..,8)=840. It clears every denominator m_i, m_i-1 (only when positive), and institution occupancy n_g. This handles person-weighted observed-visit means, per-person adjacent-gap averages, and normalized distinct-person pair sums. No padding of observations, rounding of group output, or approximation of occupancy denominators. Empty institutions contribute zero, singleton institutions contribute only additive statistics, single-visit people have no gap contribution. Deletion reverses addition and cannot displace old people through cap enforcement.

For a public gap class c and adjacent public rational grid knots d_k,d_(k+1), use exact represented gap d within this interval. Let a=(d-d_k)/(d_(k+1)-d_k) in [0,1]. For public positive integer A choose r=round(A*a) (nearest, fixed tie convention). The two integer hat weights are A-r and r, interpreted with denominator A. The class assignment uses the represented gap and public tie rule; all remaining hats zero. This is exact integer arithmetic on rational represented gaps and grid points. No need to represent the ratio a as a floating number. The integer weight vector is nonnegative, has L1 mass exactly A, and therefore retains the public bound after normalization. At a knot the exact unit hat is recovered. For each person with m_i>=2, sum these integer weights times LCM/(m_i-1). All gap histograms can be pooled as integers divided by A*LCM. The combined model still requires distinct sorted times and the stated positive-gap domain; a local conversion or fallback must enforce it. If schedules are supplied as finite binary floats, their represented values and differences can in principle be compared exactly as dyadic rationals; this note does not implement that upstream time conversion or certify actual physical times.

The two pair statistics use one ordinary normalized pair-scatter accumulator for each local vector: v=L_i'zhat and h=svec(H_i), H_i=L_i'L_i. In exact arithmetic, instead accumulate ordinary entries u=(B sum j,sum k*j) and p=(m_i B²,B sum k,sum k²). Their denominators are 4 B² and 16 B² respectively; isometric factors deferred until encoding. For old sums U,H and new u,p, update pair numerator matrices by Uu'+uU' and Hp'+pH'. Then update sums and n. Divide final pair numerators by n using LCM/n, with zero at n=0. Only upper triangles needed. This avoids sum-minus-self cancellation, is mergeable with the corresponding cross terms, and is insertion-order invariant in exact arithmetic. The pair design statistic is ordinary scatter M of h, not the directly encoded operator C. Decode C by the fixed reshuffle from ALG-036 after noise; its exact ideal noise law is anisotropic as in ALG-038. Do not silently use the direct isotropic C noise law.

## 2. Common denominator and safe rational encoder

Use the algebra candidate's eight blocks (P,q0,w0,q_short/long,w_short/long,all hats,a,M). With K_h public total number of knots this has 17+K_h coordinates. Let m=(1,2,1) encode the squared norms of ordinary symmetric 2x2 basis elements. The raw rational coordinates and positive ideal encoding factor squares are:

| Block | Raw coordinate denominators | Factor squares |
|---|---|---|
| P | 1 | 1 |
| q0 | B² LCM | 1 |
| w0 | B LCM, B² LCM | 1/2 each |
| q_short/long | 2 B² LCM each | 1 each |
| w_short/long | 2 B² LCM each | 1/4 each |
| hats | A LCM each | 1 each |
| a upper triangle | 16 B^4 LCM | m_a/d_N² |
| M upper triangle | 256 B^4 LCM | m_a m_b (1 if a=b else 2)/d_PSD² |

Here d_N=5/2, d_PSD²=29/8 for N=8 (ALG-037, safe not necessarily sharp). The latter applies to PSD local H atoms (all local h inner products nonnegative); quantized H remains PSD exactly. The table includes every isometric factor in both h and the symmetric 3x3 scatter M. A factor may exceed 1 in ordinary raw coordinates, but the following approximation is a contraction relative to its ideal positive factor.

For fixed precision b bits take fhat_i=floor(2^b sqrt(f_i²))/2^b by integer square root of floor(2^(2b) f_i²), with b large enough all positive. Let Q=2^b*lcm(all raw denominators). Every encoded group is now an integer vector in units 1/Q. Person-add/remove sensitivity in integer units has exact squared bound 8 Q², because the combined algebra block certificate is valid on the actual quantized domain (hats retain mass) and coordinatewise rational contraction cannot increase the ideal norm. No inflation from summing rounding errors across groups. In real encoded units radius <=sqrt(8). Actual ideal decoder must divide by the actual rational factors, then apply the pair reshuffle. Relative to the same quantized query with ideal factors, the pre-reshuffle ideal noise covariance is increased in PSD order by at most max_i(f_i/fhat_i)²; fixed public linear decoding retains this multiplicative bound. It is not a bound comparing to the original unquantized statistical estimator or to a differently optimized direct C mechanism.

A true implementation still needs an actual exact or certified lattice-compatible noise law and privacy map, not merely floating Gaussian draws on large integer coordinates. Global sum ranges scale with person count, Q may exceed i64 even at group level, and a fixed-width implementation needs explicit intermediate and total caps without unstable overflow or displacement. Arbitrary precision integer arithmetic is a research option. This note does not certify upstream floating-point residual/clip/tanh/time conversion, any sampler, or a finite-precision fit.

## 3. Approximation error and the gap-class boundary

For exact local truncation as in LATTICE_ACCUMULATION, let e_l bound per-coordinate loading error and e_z bound per-person L2 residual error (<=1/B and sqrt(T_max)/B respectively). Conditional on unchanged gap classes and exact represented gaps, the deterministic uncontracted dictionary errors satisfy

    |Delta q0| <= 2 P e_z,
    ||Delta w0|| <= sqrt(5) P e_l,
    ||Delta(q_short,q_long)||_1 <= 2 P e_z,
    ||Delta(w_short,w_long)||_1 <= 4 P e_l,
    ||Delta a|| <= 2 Wpair (e_z+e_l/sqrt(2)),
    ||Delta M||F <= 2 sqrt(2) Wpair e_l,

where Wpair=sum_g(n_g-1)_+, P total persons, all matrix quantities in isometric coordinates. Delta here is quantization error, not adjacency. For the difference response bound use the linear adjacent-difference map normalized by sqrt(2(m_i-1)); its op norm <=1 on each m_i>=2 (m=2 direct; m>=3 from unnormalized op norm<=2). Sum absolute differences of squares on its disjoint class components by Cauchy-Schwarz. Loading difference squares have per-edge error <=4 e_l. The pair errors follow from ||L-Lhat||F<=e_l/sqrt(2), ||H-Hhat||F<=sqrt(2)e_l and ||v-vhat||<=e_z+e_l/sqrt(2), followed by product expansion. These are conservative raw-sum errors and not parameter-risk bounds.

At an unchanged represented gap d in interval width h, nearest integer hat rounding has |r/A-a|<=1/(2A). For F_c(lambda)=sum p_i [1-exp(-lambda d)] with p_i=1/(m_i-1), let mass_c be the total weights in class c. Combining algebra's interpolation error with weight rounding,

    |F_c-Fhat_quant,c| <= mass_c (lambda² h²/8 + lambda h/(2A))

using maximum class grid spacing h and the function's Lipschitz bound lambda. A sharper rounding term uses the actual adjacent knot value difference divided by 2A. Nearest rounding can break the original one-sided concavity guarantee; for the corresponding relative error epsilon<1, use log((1+epsilon)/(1-epsilon)) as a safe two-sided log-ratio error rather than the original one-sided -log(1-epsilon). Alternatively use floor(A*a) (toward the lower knot), with rounding term lambda h/A. Since f(d)=1-exp(-lambda d) is increasing, this retains the one-sided underestimate and permits the original one-sided rate-error analysis. Neither quantization choice changes sensitivity. Public grids/weight resolutions and rate intervals remain statistical design choices, not fit-dependent hidden private selection.

Important boundary: class-specific hat mass is discontinuous at the short/long threshold. For a two-visit person, a gap changing from threshold-epsilon to threshold+epsilon changes total mass in each class by 1, however small epsilon is. Thus a uniform O(time-quantization error) bound on the full class histogram, class response and design moments is false without exact class assignment on represented times or a public separation margin. This does NOT threaten privacy of bounded local maps, but it can invalidate claims of approximation to a different real-valued gap dictionary. Use exact class comparison on the actual numerical data domain or explicitly account for mass near the boundary; do not transfer a continuous within-class interpolation bound across it. No claim that actual raw times have a positive separation from the threshold. This distinction is especially relevant to TASK-011 with private continuous schedules.

## 4. Executed diagnostics

Run OPENBLAS_NUM_THREADS=1 python irregular_lattice.py. Actual local container execution, seed 291140, NumPy and Python arbitrary-precision integers/Fraction. Illustrative public millitime grids [600,1000,1400] and [1400,2000,4000,7400], threshold 1400 assigned to short; not a proposed common fixture choice, nor a claim that the sampled gap sequences satisfy a fixed total observation-window duration. They exercise the algebraic bounded-gap domain; tighter schedule domains retain the bounds. B=A=1024, b=20, 7 hats, 24 coordinates. 300 group additions; all occupancy/visit counts 1..8 observed. Checks:
- exact integer group recurrence equals explicitly enumerated rational pair dictionary, with no floating comparator;
- exact insertion order reversal invariance;
- encoded squared change <=8 Q² in integer arithmetic on every sampled addition;
- exact nonnegative mass preservation and hat rounding error <=1/(2A), including knots/threshold boundary tests;
- exact rational factor contractions.

All passed. Max sampled radius ratio .6528361782 (not sharpness evidence); max hat weight error .000487132353; Q bit length 78; max encoded-coordinate ideal decoded variance inflation 1.0000019073513613 (about .000191%). All calibration claims are from analytic bounds, not these sample maxima. Input residual conversion in the test uses floating normalization followed by integer norm check; no closeness certificate for actual upstream transforms, native noise or statistical utility. No new private estimator simulation.

## 5. Coordination

Read ASSIGNMENTS through sixth substantive review, CONNECTIONS through ALG-038 in retrieved file, review SUGGESTIONS through XREV-031, parent STAGE_B_REVIEW and validation STAGE_B_COMPARISON, algebra IRREGULAR_MATRIX_COMPOSITION (ledger's ALG-039/040 dependency). TASK-002/009/010 complete; TASK-011 active with parent/validation ownership, no new assignment here. Common Stage B comparison qualifies the earlier independent fixture results: global better residual variance, projection better shared G, no universal winner. Do not reopen a losing local-score representation or duplicate common validation. ALG-036 adopted via ordinary PSD design scatter and fixed reshuffle; ALG-037 adopted for its smaller safe PSD block radius, not transferred to signed response pairs; ALG-038 adopted with explicit decoded anisotropic covariance distinction. XREV-029/031 addressed narrowly with exact variable-visit/occupancy denominators, rational hat weights, bounded local domain and rounding/approximation distinction; XREV-030 retained, no new utility tuning. This optional handoff is for TASK-011 specification and independent numerical reviewer, not a new primitive or implementation instruction. The research branch remains at its scoped stopping point unless a new concrete assignment arises. No production changes, PRs/issues or other branch modifications.
