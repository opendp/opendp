# Reusable nonlinear score moments on public parameter subspaces

2026-11-30. Moment algebra only; optional TASK-012 mathematical handoff, not a new assignment or full competitiveness benchmark. Ideal arithmetic. Existing strong adaptive quadratic and specialized estimators remain comparison targets.

## 1. A scalar-index representation with vector-valued scores

Take bounded local x in the unit Euclidean ball and binary y in {-1,1}, fold the label into u=y x. Let e be a fixed public unit direction (or frozen, accounted DP reference), v=e'u, w=u-v e. Logistic score for theta=t e is

    g_t(u)=-u sigmoid(-t v)
           =(-u + sign(v) u tanh(t |v|/2))/2.

Use public knots 0=k0<...<kK=1, maximum spacing h, and nonnegative linear hat functions p_j on [0,1] summing to one. Store

    q0=sum u, q_j=sum sign(v) u p_j(|v|), j=1..K.

Zero knot omitted because its decoder coefficient is always zero. The full vector score at ANY t is approximated by the public linear decoder

    ghat(t)=(-q0+sum_j tanh(t k_j/2) q_j)/2.

Only (K+1)d coordinates, not order-K tensors in d dimensions. For a scalar refit along e, only e' q_j needed (K+1 coordinates); for transverse score diagnostics preserve the vector blocks. Exact theta restricted to a line, not a representation of the entire d-dimensional logistic score family. Different public directions may require new accounted releases, unless already jointly encoded. Nonlinear reconstruction from this release has no further privacy cost. Fixed per-person bounded local averages also satisfy the same norm bound by convexity, but actual trajectory/weight semantics and statistical targets must be stated.

The local approximation error in vector norm is at most t² h²/(48 sqrt(3)). Indeed |d²/ds² tanh(t s/2)|<=t²/(3 sqrt(3)), from max |tanh(z) sech²(z)|=2/(3 sqrt(3)), and linear interpolation error <=h² times this bound /8. The factor 1/2 and ||u||<=1 give the stated result. For fixed public normalizer n0 and n actual rows, average score error <=(n/n0) R² h²/(48 sqrt(3)) on |t|<=R. No data-dependent choice of h or R from raw rows.

Along the ray, e'q_j=sum |v| p_j(|v|)>=0. The exact unnoised approximate score is monotone in t (all k_j positive), and is the derivative of a convex approximate objective

    -t e'q0/2 + sum_j (e'q_j)/k_j log cosh(t k_j/2).

With public quadratic penalty n0 lambda t²/2, lambda>0, constrained minimizer of normalized objective differs from the exact regularized constrained empirical fit by at most (n/n0) R² h²/(48 sqrt(3) lambda), by the one-dimensional variational inequalities and strong monotonicity of the true normalized derivative. This bound applies to noiseless approximation; noisy coefficients can be negative and need not define a convex objective. A public global grid evaluation is a valid approximate decoder with separate grid error, not an exact convex fit. No unpenalized or population parameter guarantee.

The same basic construction applies to a canonical GLM score x(b'(t e'x)-y): retain response cross moment and vector hat moments on the projected design, using the curvature of b' for interpolation error. Logistic folding above is an additional exact simplification specific to binary sign labels. Ridge has an exact degree-one score dictionary, so approximating that dictionary is unnecessary. Huber's residual-dependent coefficient does not generally reduce to a single projected design index; its response-dependent knots or another bounded local feature system need a separate proof. A finite higher-dimensional public subspace admits a multivariate local interpolation dictionary at the cost of growing basis size; no general efficient high-dimensional construction asserted.

## 2. Exact joint sensitivity geometry on a public ray

Under addition/removal of one unrestricted unit-ball u, define f(v)=(1, sign(v) p_1(|v|),...,sign(v) p_K(|v|)). The local vector atom is f(v) tensor u. For the unweighted isometric encoding its squared norm <=2 since sum p_j²<=1. Equality at u=+/-e, hence radius sqrt(2) independent of K; scalar projected version has the same contact. Noise dimension and decoder norm still grow with K, so there is no free arbitrarily fine grid.

More generally consider any PSD precision matrices A,B on the K+1 moment coordinates, acting on axial and transverse copies respectively (B tensor I on e-perp). The exact squared addition radius is

    max_{-1<=v<=1} [v² f(v)' A f(v)+(1-v²) f(v)' B f(v)].

Proof: for fixed v, transverse length <=sqrt(1-v²), and B PSD makes saturation optimal; for d>=2 every such length attainable, with arbitrary transverse orientation. For d=1 omit second term. The formula holds for any bounded scalar dictionary f, not just hats. In the present piecewise affine dictionary it is a piecewise polynomial of degree <=4 on each signed knot interval, so endpoints and roots of its cubic derivative suffice for exact real-arithmetic supremum. Outward numerical evaluation required for an implemented map. No general dense covariance optimizer needed for certification of a chosen A,B. Cross axial/transverse precision excluded by hypothesis; unrestricted optimality not claimed. Replacement needs actual difference-set proof. For a restricted feasible dataset, this full ball result is safe, not necessarily sharp. Conditional private reference requires adaptive composition and does not create statistical independence.

This connects the earlier joint Gram/cross geometry to nonlinear adaptive score moments without mandating a particular Gaussian codec. For a canonical GLM with response y not folded into u, additional response contribution and its coupled domain must be calibrated; the displayed exact formula does not automatically apply.

## 3. Small executed comparison

Run OPENBLAS_NUM_THREADS=1 python check_ray_moments.py. Actual local container execution. Seed 291144. 100 PSD precision pairs x1000 actual three-dimensional ball atoms checked against the dense-grid proxy for the analytic supremum, max sampled/grid squared ratio .9999925946 (grid not a certified supremum). At 101 candidate rates on [-4,4] and 20001 v points, maximum interpolation error / analytical bound .87668762. Analytical proof independent of these checks.

Scalar logistic fixture x uniform [-1,1], binary sign labels from sigmoid(beta*x), beta=.5 or 3, public normalizer n0=n planned 128 or 2048, rho=1, lambda=.02, |t|<=4. Actual synthetic n equals public planned n0, privacy comparison uses add/remove with fixed denominator, not public realized count. 80 replicates per configuration (320 paired datasets). Five folded moments with knots 0,.25,.5,.75,1 (zero knot omitted), joint radius sqrt(2). Compare two reusable first-order moments (sum v,sum v², radius sqrt(2)), and nine directly released scores at symmetric t=-4..4, radius sqrt(sum sigmoid(-t_j)^2)=1.876462158: pair t,-t gives (1+tanh²(tv/2))/2, increasing in |v|, and the v² factor is increasing. Direct score grid decoded by trapezoidal integral of linearly interpolated scores. All use same grid of 1601 candidate parameters and same penalty; independent noise draws for each method, paired data. No extra tuning, no actual native mechanisms, no source adaptive quadratic or literature comparator. This compares two reusable dictionaries and one direct joint score workload, NOT strong specialized logistic competitiveness. No timing or uncertainty estimate. Squared coefficient displacement from exact regularized sample grid minimizer:

| n | beta | folded no noise | folded noisy | first order noisy | direct grid no noise | direct grid noisy |
|---:|---:|---:|---:|---:|---:|---:|
|128|.5|.0000021875|.001471875|.0014625|.0001353125|.006501875|
|128|3|.00018719|.00862|.07253219|.00042969|.00952125|
|2048|.5|.000000625|.0000103125|.000018125|.000169375|.0001903125|
|2048|3|.000175|.0001959375|.063279375|.0000659375|.000143125|

Mean probability prediction squared errors against scientific sigmoid(beta*x) on public test grid: folded/linear/direct-grid .00172953/.00169717/.00177588, .00582234/.00979657/.00600478, .00029937/.00030813/.00025656, .0052225/.00932017/.0052942, in same row order. No boundary fits. At small beta simple two moments already work well; at large beta linearization is badly biased. Folded vs direct-grid sample-target error wins three rows, loses large-n strong-signal row where interpolation bias dominates. Prediction loss does not rank sample-target displacement identically because regularization bias also matters. Fixed h does not yield consistent exact target at increasing n; public finer grid or improved approximation may be necessary, but no optimization campaign justified by this diagnostic. Full gradient (transverse) usefulness untested. Neither candidate claims to be a default or statistically superior to actual staging. This is an optional candidate/reference for TASK-012 if its lead finds a concrete use.

## 4. Coordination

Reviewed current longitudinal frontier. TASK-013_IV (blob bbe6ac7708ba396d37ad8dc7f8c3e3d80f16831d) accepts revised scope, derives public projected IV moment system and within-IV composition; source-style comparisons show joint Q wins all 16 strong rows but only 6/16 weak rows. Remaining harmonized shrinkage, reference mismatch, loss and timing checks retained by lead; no completion yet. TASK_012_PREFLIGHT verifies source equations and public data availability, waits for lead; no independent fit benchmark. Varying lead has no new checkpoint as of initial comparison (first missed substantive review after clarified assignment); retain grace. Parent TASK_011_CLOSURE and irregular TARGETED_MARGINAL_VARIANCE add target-identification guidance, not new tasks. Reviewer XREV-035 RANK_ONE_CODEC narrows exact rational encoder for two ordinary workloads; native integration blocked in reviewer runtime. No sibling experiments independently rerun here. No new assignments or branches, no production code or sampler work. DP-SGD research remains separate handoff; this note is confined to moment algebra.
