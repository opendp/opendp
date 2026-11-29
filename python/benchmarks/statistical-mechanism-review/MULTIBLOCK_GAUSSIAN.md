# Symmetry-reduced Gaussian precision for selected multiblock moments

2026-11-29. Ideal arithmetic, fixed Gaussian releases. Follows PARTITIONED_GAUSSIAN.md and NUMERICAL_ABSTRACTIONS.md. No production implementation, finite-precision certificate or general minimax statistical risk claim.

## 1. Exact trace amplification for a star workload

Let x be a unit-ball vector of dimension d>=2. Select its Gram with Frobenius precision g>0, optionally its first moment with precision s, and cross-products x z_j^T with independently unit-ball bounded leaves z_j and precisions w_j. No leaf sums/Grams, no private mass coordinate in this theorem. Put b=s+sum_j w_j. For replacement, after maximizing leaf rows and choosing the sign of the central inner product, the exact squared change with additional trace precision C>=0 is

    Q = g(u²+v²-2t²)+b(u+v+2t)+C(u-v)²,
    0<=u,v<=1, 0<=t<=sqrt(uv).

The t sign is chosen negative for a central first moment; each cross block attains its bound independently by choosing parallel or antiparallel leaf rows. This includes a single Gram+sum, OLS Gram+cross, IV instrument Gram and its two cross blocks. It is an exact envelope for independent full balls, and a safe bound for a restricted product domain. The one-dimensional central ball is not equivalent when the angle optimum is interior.

Baseline C=0 has squared replacement sensitivity

    R = 2(g+b) + max_{0<=t<=1}(2bt-2gt²)
      = 2g(1+b/(2g))², if b<=2g;
        4b, otherwise.

The earlier radial-slack theorem permits C=g+b. The largest possible C at fixed R is instead

    C* = R/(1-r*²)² - g - b/(1-r*)²,

where for b>0, h=min(1,b/(2g)) and r* is the unique root in (0,h) of

    2Rr = b(1+r)^3.

For b=0 use C*=g. For b>=2g the root is sqrt(5)-2, giving

    C* = ((11+5sqrt(5))/8)*b - g.

Proof: at any candidate C>=0, scale both central vectors up until one has norm one; the quadratic and quartic homogeneous parts of Q are nonnegative, so this cannot decrease Q. Let the second norm be r in [0,1]. The best t is min(r,b/(2g)). For r>=h with h<1 the ratio of remaining baseline slack to squared trace change is

    (g(1+r²)+b)/(1-r²),

increasing in r. For r<=h the ratio is

    F(r)=R/(1-r²)²-g-b/(1-r)².

Its derivative has the sign of 2Rr-b(1+r)^3. This strictly concave cubic is negative at zero and, if h<1, positive at h (substitute b=2gh and R=2g(1+h)^2). If h=1 it vanishes at one and is positive immediately to its left. Hence exactly one interior minimizer r*, and F(r*) is the global minimum. Substitution yields the stated expression. For b=0, evaluate one unit row versus zero and use u²+v²+(u-v)²<=2. The radial witness r*<1 attains the sensitivity with collinear opposite central rows; the baseline angular witness with u=v=1 also attains R. The current coefficient is strictly suboptimal for b>0: on r in (0,1), radial slack u²+v²+(u-v)²<2 or u+v+(u-v)²<2 in the proof with C=g+b, whereas at r=0 the baseline angular gain is strictly positive. As r tends to one, F diverges on the applicable branch. Thus C*>g+b.

At fixed block precisions and sensitivity R, raising C from g+b to C* strictly decreases the variance of trace and leaves all other invariant components unchanged. With equal unit weights for IV, b=2g, C*/g=4.54508497 versus 3. At d=20 the trace variance ratio is (1+20*3)/(1+20*4.54508497)=0.66376. For b/g=.5,1,2,4 the C*/g values are 1.57078345,2.31907786,4.54508497,10.09016994 respectively. The gains are analytical covariance gains, not measured IV or regression coefficient errors.

The final covariance is Pareto maximal in the full selected moment space, not just for the trace increment. At the collinear radial contact, Gram change is proportional to a rank-one projector, central sum change proportional to x, and each cross change proportional to x times an independent unit leaf direction. Flipping individual leaf signs and central signs isolates these blocks in the linear span of contacts. Rotating x and leaf directions spans each corresponding block, including trace. Thus any PSD precision increment annihilating contacts is zero. This applies when the row geometry really allows the witness, and does not assert optimality for a given non-isotropic workload. For b=0 the rank-one radial contacts span the Gram. If the central dimension is one, the same formula is a safe bound at R but R need not be exact when b<2g.

Weighted replacements without a separately released count or mass follow by the convex-hull endpoint argument, since the zero-vs-hard case is already a replacement of a zero central row. With a private mass coordinate, a unit row versus a zero-weight row additionally changes mass: use a separate bound. For example, for a mass-deficit augmentation C(m-tr G)^2 with baseline mass precision c, exact squared insertion envelope is c+max(C,g+b), while unit-unit replacement retains the above formula. Thus if the baseline weighted replacement budget is D=max(R,c+g+b), C<=min(C*,D-c) is safe. Do not transfer the unweighted trace-only optimum blindly.

Implementation: no new codec. The normalized orthonormal trace direction is scaled by sqrt(1+d*C/g) after the ordinary svec weight sqrt(g). For b>=2g the formula is explicit; for other ratios the exact cubic is a research target, and a numerical approximate root alone is not a certified production bound. Preserve g+b as the fallback until a simpler certified bound or outward enclosure is justified. The PCA special default currently uses a different allocation and should be compared at fixed actual precision, not assumed to already use g+b.

## 2. One addition rule for arbitrary selected quadratic blocks

For independent unit-ball blocks z_i, let a_i=s_i+g_i combine sum and full Gram precisions, w_ij be cross-product precisions, and c the baseline precision of private count or mass. Let u_i=||z_i||² and D_i=sum_j w_ij. The baseline squared insertion radius is K=c+sum a_i+sum_{i<j} w_ij. Assume the mass and the relevant Gram energy coordinates are actually requested.

Add the following squares with nonnegative precision coefficients:

    (a_i+D_i/2) * (mass-energy_i)^2
    (w_ij/2) * (energy_i-energy_j)^2  for every selected cross edge.

All quantities refer to normalized moment units. For unit weight a row has mass one. The resulting squared contribution is separately convex in u on [0,1]^k. At a binary corner each single-block term plus its deficit is a_i; each cross edge contributes

    w*(u_i*u_j + ((1-u_i)^2+(1-u_j)^2+(u_i-u_j)^2)/2) = w.

All corners therefore attain K. The precision PSD-dominates ordinary weighted-isotropic blocks with no increased sensitivity. The corner contacts span the selected query space: zero corner for mass, signed single-block unit rows for sum and Gram, double-block corners and sign differences for cross-products. Hence the design is Pareto maximal for positive retained precisions on the unrestricted domain. Diagonal-only squares obey the same upper bound and spanning proof using coordinate unit vectors. For a weighted insertion, the entire mass/energy contribution scales by weight in [0,1]. An ordinary unweighted row count can be included separately with its own squared unit contribution, but should not be substituted for mass in the deficits.

This generalizes the complete-augmented-Gram corner construction from multivariate-encoding README (specific equal weights), including selected rather than full workloads. Example: X/y joint covariance and OLS with residual covariance, or three-block regressions where all energies are selected. If an edge has only one requested energy, assign its entire deficit coefficient to that endpoint; if neither has requested energy leave the edge unchanged. Do not add unused Grams just to implement the encoder. Unrequested-energy blocks can be held at unit norm in the contact construction; averaging their signs isolates mass and the retained blocks. Use separate squared contributions for any block without an available energy. This variant is an upper-bound improvement; exact saturation at all corners is not claimed when missing-energy blocks vary. If mass/count is not requested, omit the deficit construction; contrasts may still offer slack but require their own proof.

This expresses the scalar precision as a short sum of outer products, i.e. a weighted graph Laplacian plus mass/energy deficits, but no graph class, new syntax, or runtime optimizer is needed. The selected moments already give the edges.

## 3. Stronger generic replacement radial certificate

The previous NUMERICAL_ABSTRACTIONS.md certificate uses C<=diag(a_i+D_i/2) on energy differences delta_i=u_i-v_i. For every selected cross edge, a stronger inequality is

    2-u_i*u_j-v_i*v_j
      >= (delta_i²+delta_j²)/2 + (delta_i-delta_j)^2/4.

Proof: subtract the RHS; the expression is separately concave in each of u_i,u_j,v_i,v_j, so its minimum is at one of 16 binary corners. Direct substitution gives nonnegative values. Equivalently, for the edge the radial budget matrix has diagonal 3/4 and off-diagonal -1/4. The equal and opposite unit energy changes saturate it.

Consequently, with full energy selection, C may be as large in PSD order as

    diag(a_i+D_i/2) + L_w/4,

where L_w is the weighted cross-edge Laplacian. This is a PSD increment over the old symmetric radial certificate and leaves the same angular box maximum valid. Exactness of the angular maximum requires dimensions >=2 (or the relevant angle maximizer attainable). If only one edge endpoint's energy is selected, the full w_ij delta_i² is also safe since u_i*u_j+v_i*v_j<=u_i+v_i and u_i+v_i+delta_i²<=2. Thus one-sided existing amplifications need not be weakened. The symmetric certificate trades off precision relative to a one-sided allocation when both energies are available; do not describe it as PSD-dominating that different baseline.

For arbitrary proposed PSD energy increment C, the complete radial-cancellation test is to check

    delta^T C delta <= sum_i [s_i*(2-u_i-v_i)+g_i*(2-u_i²-v_i²)]
                       +sum_edges w_ij*(2-u_i*u_j-v_i*v_j)

at the 4^k pairs of binary energy corners. Separate concavity of the slack (PSD C has nonnegative diagonal) makes this necessary and sufficient for the radial-cancellation inequality on the entire cube. It is sufficient, not necessary, for preserving the actual full replacement sensitivity: section 1 exploits angular slack and exceeds the radial certificate. Use only small block counts in research; general angular optimization is NP-hard for arbitrary graph as established earlier. Neither a matrix solver nor corner enumeration needs to run on private data.

## 4. Symmetry explains why this codec is enough for ordinary moments

For independent O(d_i) action on each bounded numerical block, selected vector sums, traceless symmetric Grams and cross-products are distinct nontrivial orthogonal representations (including one-dimensional sign representations). The Gram traces and mass/count carry the trivial representation. For invariant public quadratic loss, average precision H over the product group; feasibility and convex objective tr(W H^-1) are preserved/improved. Thus the most general invariant precision has one positive scalar per nontrivial retained block and a dense PSD/PD form on at most k+1 scalar energy/mass coordinates. When both unweighted count and weighted mass are requested these are separate trivial directions and add one more dimension. Exact public identities should be quotiented first. This is the same parameterization already implicit in the earlier selected-block grammar, now with its completeness conditions stated. It does not cover repeated equivalent irreducible copies (e.g. within/between Grams), independent rotations that fail for coupled scores, one-hot domains or non-invariant directional losses. For those, other symmetry decompositions may permit additional correlations.

For library design: use the existing scalar Cholesky factor and block weights; section 2 and the radial certificate generate its small precision directly from selected workload names and public weights. A model-dependent choice of weights is fine, but no universal solver is required. Joint covariance reconstruction and decoder contrast covariance continue to use the existing factor/inverse/adjoint. Do not force a model to release an unnecessary energy just to fit this algebra.

## 5. Validation and next work

Reopened opendp-models main 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa _moments/gaussian.py, confirming feature and instrument one-sided amplification and existing scalar codec. Reopened the IV and balanced mixed-effects notes from wishart-literature-benchmarks f8f11a21cf879499f1197b40c73f939349f72bdb, and prior review partition/selected-block notes. No novelty claim.

Executed independent NumPy/SciPy diagnostics: 160,000 random feasible (u,v,t) samples across eight b/g values .01,.1,.5,1,2,4,10,100, seed 83152. Max q/R=.9941569879585019; constructed radial contacts agreed with R to 2.2e-16 relative. Checked all 16 binary corners of the new cross inequality (minimum slack zero). Tested 100 random three-block weight configurations, all 8 addition corners and 64 replacement radial corners each, seed 83153; max addition discrepancy and most negative radial slack both 3.56e-15 in magnitude. Independently checked the previous partitioned same-class quartic oracle for 300 random positive precision configurations and 300,000 sampled feasible triples (k,d)=(2,2),(5,20),(10,3); max sampled/oracle=.9962153115. These are diagnostics, not numerical certificates. No native OpenDP execution, model utility benchmark or global numerical covariance optimization.

Next: prioritize coupled within/between Grams, whose repeated representations allow 2x2 precision matrices on entire traceless and cross-product subspaces, not only scalar energies. Review whether the existing balanced group addition Pareto certificate already precludes all free precision additions there (it does for its complete augmented workload), then compare a small number of public loss-weighted incomparable allocations. Separately investigate correlated scores conditional on pilots only where utility justifies the model family. Maintain review-only research, existing branch conventions, and independent agent agendas.
