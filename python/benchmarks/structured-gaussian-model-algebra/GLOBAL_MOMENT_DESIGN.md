# Global consolidation: moment spaces, contact geometry, and Gaussian design

2026-11-30. ALG-089/090. User objection: the research has produced an expanding collection of targeted proofs rather than a simple tight global design. This is a mathematical consolidation checkpoint, not a feature proposal. Pause feature implementation in the structured-np-moments draft; no edits to opendp-models or sibling branches. Agents remain paused, no new assignments. Scope: natural finite sufficient statistics and exact population moment regression.

## 1. Candidate final form

Separate three mathematical objects, not three new library frameworks:

1. Independent moment space: span of the actual statistical contrasts as functions on admissible datasets, modulo public constants. For fixed quadratic kernels use linear pullback and quotient, including directed lag orientations. With data-dependent shapes the function span includes shape factors; the span of a nominal fixed-size kernel is insufficient. Choose an exact useful population estimating system when full likelihood has a larger span or poor private utility. Accumulate independent coordinates directly (especially O(p d²) lag blocks); never build the expanded Gram to find its quotient.
2. Symmetrized adjacent-change body C=cl conv{±(q(D')-q(D))}. Gaussian design depends on this body, not the estimator name. A finite contact set or mathematically certified separation oracle/envelope is the input to one optimization. Whole independent-unit addition is distinct from partial edits inside shared groups.
3. Public statistical loss W on retained coordinates. For nonlinear estimators a Jacobian loss is a local criterion at a public reference, not a finite-sample risk guarantee. Include nuisance and design moments; do not choose a release using an unaccounted private Hessian. A reusable release needs a specified multi-target loss. TARGETED_INFORMATION covers joint linear estimator/noise design with sampling covariance.

With precision H normalized by sup_delta delta'H delta<=1, minimize tr(W H^-1); decoded covariance is H^-1/(2rho). Exact affine identities are quotiented before design. Symmetry and contact generation should reduce optimization to small blocks, not dense optimization of the full moment dimension. Replace hand-constructed precision factors by this principle if compatibility and computational gates below can be met.

## 2. Generic quadratic lift and exact support theorem

For a public observation shape stack numerical variables into z. Every selected bilinear moment is a linear image of zz' (symmetrize the full quadratic coefficient, not the directed feature block). For fixed old/new shape with shared unchanged rows, stack the common variables once, along with inserted/deleted variables: the change is itself a single linear map of the same rank-one PSD lift. This avoids treating endpoints as independent when rows are shared. Fixed columns can be included as fixed coordinates or by homogenization; shape-dependent kernels and normalization are known at a fixed-shape subproblem, not necessarily public in the mechanism.

**Exact support for two independent Euclidean energy budgets.** Partition z into b private blocks, each ||z_a||²<=1, with no other restrictions/fixed columns. For b<=2 the convex hull of zz' equals {S>=0: tr(E_a S)<=1 for all a}, where E_a selects block a. Proof: at an extreme point of rank r, symmetric perturbations supported on its range have dimension r(r+1)/2. If this exceeds the number of active scalar constraints, a nonzero perturbation in their nullspace has both small signs feasible. Thus r(r+1)/2<=b. For b<=2 every nonzero extreme point has rank one and is attained by z; compactness and the extreme-point representation prove equality. For a scalar contrast L the exact support is min sum_a lambda_a, lambda_a>=0, sum_a lambda_a E_a >= L by SDP duality and strict feasibility. Symmetrized addition support is max of positive/negative directed supports; replacement is their sum. Exact scalar support alone does not make maximization of an encoded convex norm easy.

For commuting kernels the lift is block diagonal in common eigenspaces; the same argument gives sum_j r_j(r_j+1)/2<=b at extremes. With two balls at most two rank-one occupied modes suffice. Fixed columns/additional constraints need further analysis. Three scalar fields |z_i|<=1 already give a gap: L=3I-11' has max z'Lz=8 at signs, but S=(3I-11')/2 has unit diagonal and objective 9, optimal for relaxation by L<=3I. Not a barrier to the restricted exact oracle below.

A universal cheap exact closed form for arbitrary quadratic kernels and slot caps is obstructed: one scalar trajectory |z_t|<=1, graph Laplacian K>=0, q=z'Kz. Convexity gives a sign-vertex maximizer. At signs the value is four times cut size. Whole-trajectory addition sensitivity is therefore four times MaxCut. Polynomial-time exact calibration of this unrestricted family would solve NP-hard MaxCut. This is already an exact scalar quadratic moment, not an arbitrary nonlinear approximation. It does not rule out efficient exact separation for structured temporal/nested regression kernels; those are the useful target.

## 3. Exact finite contacts for orthogonal modes (new theorem)

Let P_j be h nonzero orthogonal observation projectors, b private fields X_a of width d_a with independent total Frobenius caps ||X_a||_F<=1. Request selected self Grams X_a'P_j X_a and cross Grams X_a'P_j X_b plus optional constant unit count. Ordinary rows and IV are one mode; balanced within/between and nested covariance are multiple modes. Other kernels in their span are linear views, not additional releases.

Precision family: mode-local nonnegative t_ja on traceless self Grams and k_jab on vectorized cross Grams, arbitrary PSD scalar block O coupling normalized traces and optional count. Includes existing trace/count factors, selected block weights. Not the complete rotation-invariant family when cross-mode copy correlations are allowed.

**Theorem.** Enumerate (h+1)^b assignments of each field to zero or one mode. At an assignment e_ja in {0,1} has at most one 1 per field. Let u collect selected e_ja/sqrt(d_a), preceded by 1 if count measured. Exact squared add/remove radius is max of the finite linear precision scores
    u' O u + sum_ja t_ja (1-1/d_a)e_ja² + sum_jab k_jab e_ja e_jb.
No traceless coordinate for width one. k denotes actual vec precision (full augmented svec doubles the cross-block weight).

Proof: arbitrary e_ja=||P_j X_a||F² belongs to an independent unit simplex per field. Traceless Gram norm²<= (1-1/d_a)e_ja² by PSD; cross norm²<=e_ja e_jb by Cauchy-Schwarz. Scalar score exact. For fixed other field energies the upper bound is convex in a field's energies: PSD scalar block, nonnegative own quadratic and affine crosses. Maximize successively at simplex vertices. All vertex scores attained: choose a unit observation vector in each occupied mode, shared by its assigned fields, with arbitrary unit feature vectors. Self/cross inequalities are equalities. Count=1 even for zero private fields. In fact every feasible energy allocation attains these bounds using one shared observation direction per mode and rank-one mode-local fields.

This bypasses the trace-dominance assumption in PRODUCT_BALL_GEOMETRY and works for any number of fields. Fixed literal columns, rowwise caps, occupancy, nonorthogonal kernels and partial group edits need additional analysis. Where a whole-unit domain is contained in this Frobenius envelope it is a safe upper bound, not an exact oracle for the narrower domain. Do not replace a stronger replacement or leaf certificate by this result.

Source modal factor is one feasible point: O=(I+V'V)/5, t=1/5, k=2/5 (V is existing trace/count contrast factor); all vertex scores are one. Selected IV uses a single mode, three fields, instrument self and two cross edges. One contact builder for both, no separate proof or trace factor by model/depth. Scalar precision storage O((1+hb)^2), possibly smaller via public mode symmetry. Contact count (h+1)^b, reasonable for small b, not arbitrary many fields.

## 4. Common optimizer and independently checkable gap

For any finite oracle with scores tr(O C_i)+v_i't<=1, C_i PSD and v_i>=0, objective is tr(W_s O^-1)+sum_l w_l/t_l. W_s is scalar block of public loss, w_l is trace of loss on irrep l. Cross-block loss terms vanish in block-diagonal covariance. Assume positive loss and spanning contacts. In §3 C_i=u_i u_i'.

For a probability mixture pi, M=sum pi_i C_i, v=sum pi_i v_i, define
    s=tr sqrt(W_s^(1/2) M W_s^(1/2)) + sum_l sqrt(w_l v_l).
Exact optimum risk is max_pi s². Proof: finite convex precision primal has Slater; Lagrangian multipliers split into total mass and mixture. Minimize over precision blocks (matrix geometric mean and scalar square roots), then maximize over total mass. Equivalently matrix/scalar Cauchy-Schwarz gives s² as lower bound for every pi since average contact score<=1. Use continuous limit for singular M.

For nonsingular M and positive v set
    K=W_s^(1/2)[W_s^(1/2) M W_s^(1/2)]^(-1/2) W_s^(1/2)
    k_l=sqrt(w_l/v_l)
    g_i=tr(K C_i)+v_i'k, gmax=max_i g_i.
O=K/gmax,t=k/gmax is feasible for every contact; risk s*gmax, dual lower s², relative gap 1-s/gmax. At optimum positive-mass contacts attain g_i=s. Use multiplicative update pi_i <- pi_i*g_i/s from interior (normalize), or any concave optimizer of s. Correctness is explicit primal/dual gap and contact score, not a guaranteed iteration count. Initial SLSQP attempt failed gap check at h=2; discarded. Numerical prototype uses 1e-15 eigen floor; ideal certificate requires actual unfloored values, outward arithmetic not certified. Strong source feasible precision is immediate fallback upper bound. One active contact reduces to ordinary t_l proportional sqrt(w_l/a_l) for coefficients a_l. One optimizer, not separate model-specific factors.

## 5. Executed checks and negative statistical result

Executed local container with OPENBLAS_NUM_THREADS=1:
    python check_modal_contacts.py
    python check_modal_fit.py
Both committed blobs equal executed hashes b17ac452d7e3de8e7bfe002caf03bff0e1c200a3 and dc0856374d2f4c857e13289c6d8a25dd3704c48b. Ideal equations only. Seed 291182, 500 random Frobenius-ball checks, all passed, exact three-field relaxation gap 8 vs 9 checked. Widths (3,1), normalized augmented Gram Frobenius loss and count error, unit radius (risk factor 1/(2rho)). Cross loss doubles vec multiplicity.

    modes contacts source risk optimized risk ratio
    1     4        46.232877   34.969787     .75638
    2     9        91.896552   68.420156     .74453
    3     16       137.705394  101.519866    .73723
    5     36       229.495050  167.011084    .72773
    8     81       367.342276  264.117201    .71899

All contact scores <=1+1e-12; numerical relative gaps <1e-8. Improves total normalized moment risk 24–28% versus existing modal precision, without new factors. Not optimal over general noninvariant or copy-mixing designs. Same builder for one-mode selected OLS widths (3,1), X Gram and XY, and IV widths (4,3,1), Z Gram and ZX,ZY, gives 24 -> 23.547551 and 126 ->117.191078 versus unit precision selected block addition radius. Cross loss factor two both sides. These simple baselines are not universal strongest source OLS with intercept/count/fixed-row geometry. No fitted IV comparison.

Second script uses actual balanced RandomInterceptRegressor equations (source blob 20b002e50e3f7b6b8e0192ccacd85a0c7d602a32): physical PSD repair, private count floor, public ratio grid 1..256 (65 values), source spectral floor held fixed for both to isolate precision. Whole-group add/remove, T=8, two raw unit-clipped features and literal intercept, y clipped [-1,1], beta=(.35,-.2,.1), residual SD .2, intercept SD 0/.2, n=64/512 groups, rho=.25/2. Per-row balls imply relaxed Frobenius caps after normalization. Both releases safe on same relaxed domain; no quotient/conditioning, compare balanced source rather than new experimental nested fitter. Seed 291183, 480 paired datasets (8x60), 960 ideal fits, common normal draw in trace/traceless/cross coordinates. Clipping fractions .00068-.00856. Generating parameter targets.

    target                         optimized wins
    coefficient MSE                8/8
    residual variance MSE          0/8
    random-intercept variance MSE  4/8

At n=512,rho=2,tau=.2 coefficient MSE .000839685 -> .000754602 (paired diff -.000085082 SE .000028218); residual variance .0000126481 -> .0000139661 (diff +.0000013180 SE .0000006603); intercept variance .0000206873 -> .0000236631 (diff +.0000029758 SE .0000014097). At n=64,rho=2,tau=.2 coefficient .0176423 -> .0144414 (diff -.00320085 SE .00063882). Several low-budget differences uncertain. Do NOT adopt total-moment-risk precision as universal default. Need public target-loss criterion, not more bespoke factors. No external fitted comparator, native sampling or finite-precision certification.

## 6. Gating research, not feature backlog

[QUARTIC_SPECTRAL_CERTIFICATE](QUARTIC_SPECTRAL_CERTIFICATE.md) supplies a common sufficient convex geometry constraint for fixed-shape homogeneous quadratic changes: R_H(X)=sum H_ij Q_i X Q_j; require R_H<=sum lambda_g E_g, sum b_g lambda_g<=1 on independent block-pair energy spaces. This replaces nonconvex direction separation by one PSD majorant, not necessarily exact. Fixed-source numerical reference (one scalar predictor, T8, M128, two lags) supports .616 versus .668744 with explicit public weights and full PSD checks; not outward certified. [JOINT_PRECISION_DESIGN](JOINT_PRECISION_DESIGN.md) (ALG-096/097) then demonstrates restricted scalar target-loss optimization with 185-dimensional sign-character blocks and 23 precision directions, local risk ratio .50383 and numerical relative primal-dual gap .000102; 480 paired ideal fits improved five parameter MSEs in all 12 settings and correlation in 11/12. [ROTATION_REDUCED_CERTIFICATE](ROTATION_REDUCED_CERTIFICATE.md) (ALG-098/099) now proves full feature-rotation reduction into slot-only scalar/traceless/skew/cross blocks, and exact rank-one split-pair energy inequalities that repair the width-dependent relaxation gap. For the fixed source longitudinal precision the congruence-scaled comparison is affine in reciprocal predictor width: two endpoints plus scalar give numerical candidate radius .620 for all widths, with maximum block 601 even at 128 features. No new multi-feature target optimization or fit in ALG-098/099. The next gate is common invariant target-loss design across strong ordinary/panel/IV/temporal comparisons and slot/shape complexity, rather than more scalar tuning. Retain exact modal contacts and stronger source fallback; uniform deeper shapes and broader domains remain open.

Candidate global strategy materially smaller: independent moment space, structured change body, public target loss, one Gaussian design algorithm. Exact modal contacts are concrete simplification; two-ball theorem and MaxCut obstruction establish boundaries. Not yet the final general regression design.

- Partial edits: [TRANSITION_CONTACT_GEOMETRY](TRANSITION_CONTACT_GEOMETRY.md) now proves exact simultaneous path/bulk reduction for fixed shapes and a two-field bulk rank reduction (at most two rank-one atoms per sector), plus exact raw occupancy step contacts. These use the same energy-budget PSD lift as whole-unit geometry. The remaining gate is public uniform normalized shape/design separation with useful certified upper/lower bounds; do not calibrate to private realized shape or claim raw contact equality for floor normalization. Current leaf constants remain fallback comparator.
- Temporal and normalized partial edits: [LONGITUDINAL_TRANSITION_CONTACTS](LONGITUDINAL_TRANSITION_CONTACTS.md) extends the same path/bulk and PSD rank reduction to arbitrary common time kernels on equal-length trajectories, including oriented noncommuting lags. One shared institution and two private fields need only three reduced trajectories; occupancy maximization conditional on these is exactly endpoints plus roots of a polynomial of degree <=6. Uniform tail truncation follows from raw/whole-group certificates and a public witness. Remaining gates are certified continuous trajectory separation, deeper shape maximization and rowwise relaxation gap, plus standalone temporal/irregular domains not covered by common relative-time kernels. Preserve packed occupancy and calendar replacement reference cases; no dense expanded lag Gram. No improvement in certified upper radius asserted.
- Public statistical Jacobian/multi-target loss with justified defaults and matched coefficient, prediction and covariance risks. Same objective with loss tradeoffs, not one new precision factor per target. Keep strongest source policy absent dominance or justified tradeoff. Then decide offline solution via small symmetry orbits or analytic factors.
- Measure complexity: number of irreducible geometry certificates, code paths, physical state/release dimension, optimization dimensions and cost. Common wrapper with bespoke certificate per model is not successful consolidation. Production rewrite waits for temporal/partial-edit gates and fitted-utility comparison. No feature expansion to substitute.

Arbitrary-kernel slot-capped exact separation cannot be universally cheap unless P=NP. Identify a small exact family sufficient for useful regression and a common certified mechanism-design approach for the remainder. Moment-only scope and O(p d²) temporal storage remain controlling. No production edits, other branch changes, new assignments, or universal optimality claim.
