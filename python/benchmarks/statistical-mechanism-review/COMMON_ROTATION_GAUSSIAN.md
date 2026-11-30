# Common-rotation Gaussian precision for public partitions

2026-11-29. Ideal arithmetic, fixed linear Gaussian releases. Follows PARTITIONED_GAUSSIAN.md (independent rotations within each class), MULTIBLOCK_GAUSSIAN.md and WITHIN_BETWEEN_GAUSSIAN.md. Current staging head 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa, _moments/gaussian.py inspected: scalar factor supports pooled trace coupled to total mass, but not separate pooled/contrast vector and traceless Gram precisions. No production changes.

## 1. Complete invariant family

Hard row contribution in public class j is e_j tensor (1,x,xx^T), with ||x||<=1, k>=2 classes. Weights/soft responsibilities with L1<=1 lie in the convex hull of hard unit contributions and zero. A convex squared encoded norm takes its maximum over hard endpoints; for replacement maximize separately over the old/new endpoints. Include zero if attainable (or as a safe envelope). This covers mass but not separately unweighted count alongside weighted mass. If assignments derive from a pilot, endpoints need not all be attainable.

Under common O(d) rotations/reflections and class permutations, average feasible precision over the symmetry group. For a public invariant linear quadratic loss tr(W H^-1), convexity makes this nonworsening. In d>=2 the orthogonal irreducible factors are the standard feature vector, traceless symmetric matrix, and the trivial representation (mass and normalized trace). For the class index use P=11^T/k and I-P. Thus the complete invariant precision is:

    vector:       s_p P + s_c (I-P), tensor I_d
    traceless:    g_p P + g_c (I-P), tensor I_traceless
    mass/trace:   P tensor H_p + (I-P) tensor H_c

where H_p,H_c are symmetric 2x2 matrices; ten scalar parameters total. On the full nonpublic span all these blocks are PD. If a subspace is not requested, use the corresponding zero precision in the ambient representation (invert only on the retained query space); e.g. a pooled raw Gram is the pooled trace/traceless subspaces with the contrast Gram modes omitted. A genuinely public total mass is removed, not perturbed. A normalized pooled coordinate is sum/sqrt(k), so to express precision g on the raw sum use g_p=k*g. In d=1 the traceless representation is absent; set g_p=g_c=0. This is completeness for the specified common-rotation/permutation-invariant workload, not arbitrary directional losses, diagonal-only Gram, categorical feature constraints, or multiple interacting numerical fields.

Compare independent class rotations: they force s_p=s_c and g_p=g_c. Common rotation is needed for losses involving directional pooled sums or pooled Grams, and admits different weights on those modes. No dense O(k²d⁴) covariance is needed.

## 2. Exact addition and replacement oracle

Let local diagonal-block precisions be

    sl = sc+(sp-sc)/k;   gl = gc+(gp-gc)/k
    Hl = Hc+(Hp-Hc)/k.

Off-diagonal blocks are so=(sp-sc)/k, go=(gp-gc)/k, Ho=(Hp-Hc)/k. For energy u=||x||², put a(u)=(1,u/sqrt(d)). The local squared contribution is

    f(u)=sl*u+gl*(1-1/d)*u²+a(u)^T Hl a(u).

It is convex in u, so the exact addition radius squared is max(f(0),f(1)). Zero contributes nothing. For replacement of hard rows with energies u,v and inner product t, use (s*,g*,H*)=(sl,gl,Hl) for same-class or (so,go,Ho) for different-class replacement:

    F=f(u)+f(v)-2[s* t+g*(t²-uv/d)+a(u)^T H* a(v)].

For d>=2 the feasible triples have 0<=u,v<=1 and |t|<=sqrt(uv), all attainable. For d=1 require t²=uv. Rewrite

    F=A(u²+v²)+Buv+C(u+v)+D-2s*t-2g*t²
    A=gl*(1-1/d)+Hl[1,1]/d
    B=2*(g*-H*[1,1])/d
    C=sl+2*(Hl[0,1]-H*[0,1])/sqrt(d)
    D=2*(Hl[0,0]-H*[0,0]).

Here A>=0 and 2A+B>=0. For same-class 2A+B=2gl. For different-class it is 2*(gl-gc/d+Hc[1,1]/d), nonnegative since gl>=gc/2 for k>=2, d>=2. For d=1 with g=0 it is nonnegative by PSD as well. This is the reason a simple global reduction works even for non-diagonal H.

Fix r=|t|; choose the sign of t opposite s* (either sign if zero). Set h=u+v, p=uv. Feasible h ranges [2r,2], with

    max(r²,h-1)<=p<=h²/4.

The radial part is A h²+(B-2A)p+C h+D. At fixed h it is linear in p, so one endpoint suffices. On the upper endpoint it is convex in h by 2A+B>=0. On the lower endpoint it is piecewise convex in h by A>=0, with a breakpoint at h=1+r². Thus a maximum occurs at one of

    (u,v)=(r,r), (1,r²), (1,1),

up to exchange of old and new rows. For d=1 restrict p=r², so only the first two cases are needed (the third is feasible at r=1 only). No relaxation of the geometry or stationarity assumptions.

Substitute into F to obtain the exact maximum over three polynomials on r in [0,1]:

    P1(r)=D+2(C+abs(s*))*r+(2A+B-2g*)*r²
    P2(r)=A+C+D+2abs(s*)*r+(B+C-2g*)*r²+A*r⁴
    P3(r)=2A+B+2C+D+2abs(s*)*r-2g*r².

In P3 the last g denotes g* (the same/different transition coefficient). Evaluate endpoints and real stationary points in the interval. For d=1 evaluate P3 only at 1. For replacement take the maximum of the two transition types and, if zero is permitted, the addition radius squared. For a soft/weighted envelope this is a safe bound and exact when hard endpoints and zero are all attainable. Fixed public total row count does not itself imply that weighted or in-universe mass is public. For arbitrary numbers of row edits telescope through the appropriate domain; this is a local one-replacement theorem, not a general user-level packing theorem.

This strengthens the previous same-class quartic oracle to common rotations and correlated different-class changes. It also includes pooled-only and mixed pooled/partitioned raw workloads without inventing a separate geometry. A generic root solver is a research evaluator, not a floating-point privacy certificate. Use closed-form/specialized certified bounds for production when simpler.

## 3. Concrete utility tradeoff with no runtime optimization

For partitioned feature sums alone, put L=(sp+(k-1)sc)/k. Addition radius squared is L, and replacement radius squared is exactly 4L (same class antipodal rows; any different class pair is bounded by 4L using the triangle inequality). Thus all positive allocations with fixed L have identical calibration.

For public invariant squared error with pooled and contrast weights wp,wc>0, minimize

    wp/sp+(k-1)*wc/sc
    subject to sp+(k-1)*sc=k*L.

By Cauchy-Schwarz the exact optimal allocation is sp/sc=sqrt(wp/wc), with

    sp=k*L*sqrt(wp)/(sqrt(wp)+(k-1)*sqrt(wc)),
    sc=k*L*sqrt(wc)/(sqrt(wp)+(k-1)*sqrt(wc)).

This is globally optimal within fixed Gaussian covariance for this invariant loss by section 1. For the objective sum_j ||noise_j||²+||sum_j noise_j||², wp=k+1,wc=1. At k=10,L=1, sp=2.6929, sc=.8119; pooled-sum variance is ~.371 of isotropic, contrast variance ~1.232, and total weighted risk ratio (sqrt(11)+9)²/(10*(11+9))=.75850. The stronger pooled accuracy is a tradeoff, not PSD dominance. If only the pooled sum is needed omit class contrasts altogether.

For addition of full mass/sum/Gram, the same sum allocation preserves the local diagonal precision and hence preserves the entire existing addition sensitivity, including existing scalar deficit enhancements. The sum noise subspace is independent of the others; one may optimize a matching sum loss without changing their covariance. More generally each positive precision block can be split into pooled and contrast multiples holding its local diagonal fixed; when the corresponding public losses are proportional between modes, the same square-root rule applies. No automatic extension of this addition result to full-workload replacement: different-class cross terms may increase the radius, so use section 2.

Implementation requires only z -> sqrt(sc)*(z-mean(z)) + sqrt(sp)*mean(z) for a batched block; inverse and adjoint use reciprocal weights. A scalar block may instead use existing small factors on class mean and deviations. No need to materialize P. A general covariance optimizer in the library is not warranted. First identify model consumers with genuine public pooled-direction losses, rather than optimizing an arbitrary loss solely to use the new factor.

## 4. Unequal-size knots and the hard-envelope boundary

The previous unequal-group-size research (wishart-literature-benchmarks f8f11a21cf879499f1197b40c73f939349f72bdb, gaussian-mixed-effects/UNEQUAL.md) uses public hat weights on size knots and normalized group moments. If an interpolated group contribution is sum_j r_j (e_j tensor phi), r>=0, sum r=1, then *any* fixed linear encoder has its addition radius bounded by the maximum hard-knot radius; for group replacement the same convexity applies to each endpoint. This is not limited to independent Gaussian noise across knots. Exactness needs the maximizing hard-knot moment to be attainable at its own public group size; differing group-size domains may invalidate that claim. For row edits that move existing groups between knots, the old/new statistics are coupled and the whole-group envelope may be very loose; retain the dedicated row-edit analysis.

With only a separable per-knot quadratic loss and hard addition envelope, cross-knot precision cannot improve the optimum: independently sign-flip whole knot-coordinate blocks, preserving squared norm on a hard contribution (no sign symmetry of within-knot feature values is required), then average precision. This preserves feasibility and cannot worsen the separable loss. If each knot's moment domain has the same envelope and all hard endpoints are attainable, the argument is exact. If only an outer hard envelope is used it is an optimum for that envelope, not necessarily the actual soft domain. Cross-knot correlations are worth studying for pooled likelihood-grid reconstruction, whose loss is not separable; sizes and knot weights are public but not permutation-symmetric. Do not apply the ten-parameter exchangeable-class formula to unequal knots. A general k-by-k covariance per representation may be warranted in research, not yet in the implementation.

## 5. Diagnostics and scope

Independent NumPy checks executed in this pass (seed 1729): 500 randomized positive precision configurations, 100 each at (k,d)=(2,1),(2,2),(3,3),(10,20),(20,2). Vector and Gram weights log-uniform exp(U[-3,3]); each scalar matrix Q Q^T+.1 I for a standard normal 2x2 Q. Both same- and different-class transitions, 1,000 random energy/angle triples each (uniform energies and cosine, sign endpoints for d=1). A total of 1,000,000 sampled changes compared with the polynomial oracle; maximum sample/oracle .9995361656074495. For each transition independently reconstructed an actual pair of vectors and directly evaluated the block precision inner products; maximum normalized discrepancy 4.9511938960485815e-15. Oracle used NumPy Polynomial.deriv().roots() and endpoints. These are diagnostics, not an outward-rounded proof or coverage/utility experiment. The analytic reduction is primary.

No native OpenDP tests, downstream estimator benchmarks or numerical covariance optimization were run. No production code or other branch modified. Suggested sequence: implement only the previously justified deficit/pooled-mass improvements first; consider vector/Gram class-mode weights when a real public workload needs them. Compare any such candidate with existing optimized encodings, not generic isotropic noise. Preserve independent agent agendas and review branch conventions.
