# Phase inference with deterministic local approximation error

2026-11-29. Narrow numerical/statistical handoff for GAUSSIAN_PHASE_INFERENCE.md. TASK-007 formally accepted by coordinator; this is not a reopened assignment, new model family, or production implementation. Derive a coverage correction for an actual bounded approximate local feature map rather than assuming exact null symmetry survives lattice conversion.

## Coordination

ASSIGNMENTS.md e6f45db5516d4fa1794896db98c78179f71ab370 (eighth review: TASK-007 completed, TASK-011 sole active assignment, no mandatory additional inference tuning). CONNECTIONS.md e5dafac343006ff7bba03a183356544c15c9bcca: ALG-045 adopted for group sum/meat and nuisance projection; ALG-046 generalized here to include local approximation, not only final output rounding; ALG-047 adopted as stopping/synthesis gate. Read AFFINE_CLUSTER_INFERENCE.md 99741bfcb3bcd42eeb3d39504d1dc11c7d8674c7; its local symmetry caveat is the concrete issue addressed here. SUGGESTIONS.md 0b0f1ad699d047b5865ab986deb87de93d26329a: XREV-032 adopted for exact accumulation, one final rounding and ideal integer Gaussian proxy; XREV-033 acknowledged, no duplicate weighted GEMM prototype or transfer of its arithmetic guarantees to trig conversion. Parent GAP_INFORMATION_REVIEW.md 9e58658290262c9d7deae24ea2d9260ab7cddf40 read: adopt diagnostic distinction between local information and fitted risk, preserve TASK-011 separated gap specification and owner. Other dispositions unchanged. No other branch edits.

## 1. Local feature error is not output rounding

Let p_i=(sin(omega W_i),cos(omega W_i)) denote ideal phase features of the raw scalar contrast, and let an actual deterministic person-local lattice map produce pbar_i with norm <=1 and ||pbar_i-p_i||<=epsilon uniformly, for PUBLIC epsilon. Correctly truncated exact coordinates at integer scale B have epsilon<=sqrt(2)/B. Approximate evaluation of sine/cosine or initial contrast may require extra error, particularly for unbounded outcomes and argument reduction; no certified trig routine assumed. A norm check with arbitrary fallback suffices for privacy, but does NOT by itself prove small epsilon. Candidate projection a_theta=(cos(omega theta),-sin(omega theta)) is ideal unit vector; numerical decoder needs its own error bound or outward enclosure.

At the true raw Gaussian location theta (more generally joint sign symmetry), ideal group scores s_g=sum_i a_theta'p_i are independently symmetric conditional on exogenous design and occupancy. The corresponding actual approximate scores sbar_g need not be symmetric. Write N=sum n_g, public max group size M. For every dataset and candidate,

    |Ubar-U| <= epsilon N,
    |sqrt(Vbar)-sqrt(V)| <= epsilon sqrt(sum_g n_g²) <= epsilon sqrt(M N),

where U=sum s_g, V=sum s_g² and bars denote actual local map. First bound follows by triangle inequality. Second follows from reverse triangle inequality of the vector of group scores; each coordinate error <=epsilon n_g. This root-meat correction is sharper than adding a uniform O(epsilon M N) bound to V, especially for near-zero actual score meat. These are deterministic approximation bounds, not DP sensitivity charges. At fixed epsilon, score error may grow faster than sqrt(N), so a nominal fixed precision is not universally adequate for arbitrarily large populations.

## 2. One actual bounded query, private count and conservative confidence set

Use actual pbar, pooled Pbar=sum pbar_i, Hbar=sum_g Pbar_g Pbar_g', Pbar_g=sum in g pbar_i, m=2M-1. If no public total cap is used, append the person count N. In ideal isometric coordinates q=(Pbar,svec(Hbar)/m,N) is six-dimensional with addition radius <=sqrt(3), attained for full unit-vector domain at aligned addition into M-1 group. Five-coordinate no-count version retains sqrt(2) if using a public N upper bound. Stable IDs, one person in one institution, actual norm cap, no displacement of other records. No group-size histogram needed.

Consider exact q with actual bounded local map; optionally round once at scale Q using nearest integer in each coordinate and release ideal independent discrete Gaussian at integer sensitivity ceil(Q sqrt(3)+sqrt(6)), scale t0=integer sensitivity/sqrt(2 rho). Decode dividing by Q; write qhat=q+e+Z, |e_j|<=1/(2Q), and independent coordinates of Z have MGF proxy d²=(t0/Q)² by ALG-046 (not actual covariance equality). Continuous Gaussian alternative has d²=3/(2rho) and zero rounding. If using rational instead of ideal svec factors, use actual radius, decoder norms and deterministic error bounds; do not assume irrational sqrt(2) implemented exactly on a lattice.

For the stated ideal normalized encoding, decoded projected score and meat noise proxies are d² and m²d² because unit a and isometric aa' have norm one. Count proxy d². Deterministic final rounding contributes r_U<=sqrt(2)/(2Q), r_V<=m sqrt(3)/(2Q), r_N<=1/(2Q); all zero without rounding. Define tail allowances t(alpha)=sqrt(2 log(1/alpha)) and choose alpha_N+alpha_V+alpha_S=alpha, positive. From the released count construct

    Nplus=max(0,Nhat+r_N+d*t(alpha_N)).
    Vbarplus=max(0,Vhat+r_V+m*d*t(alpha_V)).
    Vplus=(sqrt(Vbarplus)+epsilon sqrt(M*Nplus))².

With probability >=1-alpha_N-alpha_V, simultaneously Nplus>=N and Vplus>=V at the true theta. Indeed count and meat noise have one-sided sub-Gaussian lower tails, and deterministic local and final rounding corrections are already included. No assumption of independence between count/meat events required. On the good event, ideal noisy score U0=U+decoded score noise satisfies
    |Uhat| <= |U0|+epsilon*Nplus+r_U.
Conditional on ideal group score magnitudes at truth, U0 has MGF proxy V+d², using exact ideal symmetry and independent fresh noise. Hence accept candidate if

    |Uhat(theta)| <= epsilon*Nplus+r_U
                   + sqrt(2 log(2/alpha_S)*(Vplus(theta)+d²)).

At truth rejection probability <=alpha by union bound; do NOT condition on the good event to invoke the tail. The ideal sign argument applies to U0, not the approximate score. This yields genuine coverage of the raw target in the ideal exact-query/ideal-noise mathematical experiment despite possible symmetry violation in the actual local features. Replace noisy count upper bound by a public cap and drop alpha_N if appropriate. For two disjoint binary strata, allocate failure probabilities across strata as before and project to beta; privacy radius of concatenated blocks unchanged. Exact same reasoning applies to a bounded scalar candidate score approximate by any local stored feature contraction with a uniform error certificate. General vector e-mixture extension not derived.

No general analytic sinusoidal-root formula asserted after this new padding. One can conservatively enclose the continuous acceptance set by certified interval evaluation; finite-grid acceptance alone is not coverage of off-grid truth. No interval solver implemented. If actual output rails observed, returning full public domain is conservative as ALG-046; pre-noise overflow or private-dependent fallback outside valid local domain not solved. The sampling assumptions of the ideal raw model, actual input conversion error certificate, noise-law proxy, carrier range and outward decoding all remain separate. This does not prove native DP or native statistical coverage.

## 3. Executed deterministic-bound diagnostic

Run node check_phase_quantization.js. Seed 91187, 3000 random synthetic datasets, B in {32,256,65536}, 1000 per scale, 1..32 institutions, sizes 1..8, random phases and fixed candidate per dataset. Ordinary floating trig and coordinate truncation (NOT certified conversion). Checked score and root-meat inequalities at every draw. Maximum observed absolute score-error/bound .6417881, root-meat-error/bound .3456090. All passed. Analytic proof does not depend on these tests. No private sampling, coverage benchmark, or native lattice carrier execution in this pass.

Illustration at public N upper bound 1536, M=8:

| B | epsilon*N | epsilon*sqrt(M*N) |
|---:|---:|---:|
|32|67.8823|4.8990|
|256|8.4853|.6124|
|65536|.03315|.002392|

These are worst-case local-map allowances for the ideal coordinate truncation alone, not actual errors or recommended precision defaults. At larger N or additional trig error reassess; using a private count upper bound increases the allowances. Final output rounding/noise allowances are distinct. No new continuous-covariate approximation experiment: the coordinator explicitly prioritizes synthesis and completion of TASK-011, and no concrete consumer currently requires an approximate phase dictionary.

## 4. Handoff / stop

TASK-004 and TASK-007 accepted completed. Explicit reusable result for reviewer/algebra: deterministic local feature approximation can be propagated through cluster score and root-meat geometry, then combined with the actual decoded noise proxy and one final rounding to preserve raw-target finite-sample coverage, without assuming quantized null symmetry. This closes a mathematical compatibility question, not a production gate. Existing exact group sum/Gram accumulation suffices; no new operation or inference framework. Preserve prior negative small-cohort power and scope restrictions. No new assignment, no further broad tuning, no changes outside longitudinal-irregular-schedules.
