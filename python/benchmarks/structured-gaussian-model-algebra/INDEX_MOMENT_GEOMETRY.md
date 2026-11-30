# Rotation-invariant geometry of selected index-weighted linear and quadratic moments

2026-11-30. Moment algebra only, optional mathematical handoff for TASK-012 and related regression workloads. Extends ALG-056 scalar-index vector addition geometry to joint linear/quadratic dictionaries, arbitrary fixed public low-dimensional index subspace, and exact replacement sensitivity. No general optimizer, new assignment, statistical competitiveness claim, or native numerical certificate.

## 1. Local moment family and common rotations

Let u be a unit-ball record in R^d (possibly a bounded transformed row, or a folded binary label row). Choose a fixed public orthonormal frame splitting u=(z,w) with z in R^r and w in R^m, m=d-r>=1. The reference may also be a frozen, accounted DP output, with the proof conditional on every such output. Consider selected local constant, linear and quadratic moments whose scalar coefficients depend only on z. Examples: weighted score u f(z), weighted curvature uu' h(z), bounded mass f(z), and separate public copies of these blocks. Coefficients are public functions of the index, not raw-data-dependent global statistics. The index may include an observed response only if the actual bounded row representation and desired target justify that choice. Do not silently replace independently bounded design and response by a joint unit ball or transfer this bound to a private global transformation.

Use orthonormal decompositions under common rotations/reflections of w: invariant scalar coordinates (including axial coordinates of vectors, axial-axial symmetric Gram entries, and normalized transverse traces), transverse vector copies (including axial-transverse Gram blocks), and traceless transverse symmetric matrix copies. Standard isometric sqrt(2) cross-block and trace factors are included in coefficients. For example a weighted quadratic h(z) uu' has axial block h(z)zz', mixed block sqrt(2) h(z) z_j w per axial index j, trace coordinate h(z)||w||²/sqrt(m), traceless block h(z)(ww'-||w||² I/m). Linear and quadratic moments may share precision across vector copies or across scalar copies. The full normalized atom can therefore be written

    a(z,q),  b(z) tensor w,  c(z) tensor (ww'-q I/m),   q=||w||²,

where a(z,q)=a0(z)+q a1(z), and b,c are finite vectors of scalar coefficients. Dropping coordinates or applying a fixed equivariant linear quotient preserves this form. For m=1 the traceless component vanishes. For m=0 there are only axial coordinates and no angular problem.

Choose arbitrary PSD precision matrices A,B,C on the scalar, vector-copy and traceless-copy spaces respectively, with B and C acting as identity within the transverse representation. This is the class of common O(m)-invariant self-adjoint precision operators on these moment blocks: orthogonal reflections separate vector parity from scalars/quadratics, and the traceless symmetric representation has no nonzero invariant vector and is irreducible for m>=2. One can also take the displayed block precision as an explicit hypothesis without using this characterization. Additional non-invariant selected directions must be included in the public index frame, or handled by another proof. A non-invariant target loss does not automatically justify restricting the encoder to this precision class. Singular PSD factors are allowed for selected workloads, with decodability of intended targets a separate requirement.

All inner products below are in actual encoded Euclidean coordinates (the PSD precision defines the induced bilinear form). Cross-copy correlations are allowed; arbitrary independent coordinate allocations are not the only possibility.

## 2. Exact addition geometry

Define

    E(z,q)=a(z,q)' A a(z,q) + q b(z)' B b(z)
                       + (1-1/m) q² c(z)' C c(z).

Then E is exactly the squared encoded atom norm. This follows from ||w||²=q and ||ww'-q I/m||F²=(1-1/m)q². For fixed z, E is convex in q: the first term is a PSD square of an affine map, the second linear, and the third a nonnegative quadratic. Thus on the full unit-ball domain, the exact squared add/remove radius is

    max_{||z||<=1} max { E(z,0), E(z,1-||z||²) }.

For discontinuous bounded coefficient functions replace max with sup as appropriate. Both transverse energy endpoints are attainable for every feasible z when m>=1, so this is not just an upper bound. On a restricted domain use the appropriate feasible endpoint or retain a safe enclosing-ball bound. No claim that the full record must lie on the sphere: q=0 may be the better endpoint for an interior z, e.g. when the trace is used in a deficit contrast. For a fixed number of public indices, the nontrivial global search dimension is r, not d. A piecewise polynomial dictionary permits certification by polynomial methods in this reduced dimension; a numerical grid is not a supremum certificate.

The theorem includes ALG-056 as the no-quadratic r=1 specialization, but allows mixed linear/quadratic vector-copy precision and correlated scalar trace/axial blocks.

## 3. Exact replacement geometry

For two feasible indices z,z', fix q in [0,1-||z||²], s in [0,1-||z'||²]. Write a=a(z,q), a'=a(z',s), b=b(z), b'=b(z'), c=c(z), c'=c(z'), and t=w'w_other (ordinary transverse dot product). Then the atom inner product is

    a' A a_other + t b' B b_other + (t²-q s/m)c' C c_other.

Here a' in the bilinear expression denotes transpose, not a derivative. The traceless term follows by expanding the two rank-one outer products with their traces removed. Let beta=b(z)' B b(z'), gamma=c(z)' C c(z'), and

    D=E(z,q)+E(z',s)-2 a(z,q)' A a(z',s)+2 q s gamma/m.

The squared distance is D-2(beta t+gamma t²).

For m>=2, every t in [-sqrt(qs),sqrt(qs)] is feasible at the given lengths (construct w along the first axis and w_other in the first two axes). If q s=0 only t=0 is feasible. For m=1 only the two endpoints are feasible and the traceless contribution is zero, including its cancelling constant in D. Thus the exact angular maximum is obtained by minimizing the scalar quadratic over that interval: inspect endpoints and, if gamma>0 and m>=2, the clipped stationary point t*=-beta/(2 gamma). For gamma<=0 endpoints suffice. If gamma=0 and beta=0 all angles equivalent.

The full squared replacement radius is the supremum of this exact angular maximum over z,z',q,s in their actual domain. In the full ball the remaining search has dimension 2r+2, independent of ambient transverse dimension. Do not discard q,s interior points or assume both records saturate energy without a separate proof. On the fixed-size sphere domain substitute q=1-||z||² and s=1-||z'||². For a single addition followed by an unrelated deletion, a triangle bound is safe but can be considerably looser than this exact reduction. This is a characterization of actual record replacement, not a new privacy metric or a group-displacement proof. If stable group transformations alter old records, their change set must be derived separately.

A simple witness against antipodal-only arguments: with z=0, m=2, only unit-weight traceless quadratic block and q=s=1, the largest distance is attained by orthogonal transverse vectors (t=0). Its squared value is 2; antipodal vectors have identical outer products and distance zero. More generally beta and gamma can have either sign even though B,C PSD; the quadratic minimum may be interior, and one cannot infer the best angle from PSD alone. This extends the earlier commuting quadratic trace/traceless geometry to mixed vector/quadratic index-dependent moments.

## 4. Statistical uses and limits

At a fixed public pilot theta in the axial subspace, logistic folded score is -u sigmoid(-theta'z), curvature is uu' sigmoid(theta'z) sigmoid(-theta'z). Canonical GLM conditional score/curvature can be treated using the same geometry if the response contribution is a valid index-dependent coefficient on the actual bounded record (e.g. an additional bounded index), or with separate product-ball geometry. Huber score and curvature at a fixed pilot require residual-index weights and an actual valid response domain; unrestricted raw y cannot be included in a bounded joint ball by fiat. Ridge exact selected moments have constant coefficients. Reusable hat/basis dictionaries on the public subspace simply stack these moments, with no change in angular reduction. Smoothness/interpolation error, statistical identification, target-aware precision and actual reconstruction remain separate from exact sensitivity. Public or conditionally private index selection must be accounted; sample independence does not follow.

For high-dimensional models with a small public reference span, this provides one common sensitivity calculation for score, curvature, and their selected correlated encodings, including replace-one domains. It is not a claim that a small public span always retains sufficient statistical information or that an optimal covariance is invariant for an arbitrary target. Do not increase dictionary size or tune precision just because the new reduced geometry is available. Existing specialized methods may win. The theorem is optional for TASK-012; lead's strong comparative evidence remains the actual priority. TASK-013 is independent and need not adapt IV to this geometry unless a genuine index-weighted workload arises.

## 5. Executed diagnostic

Run OPENBLAS_NUM_THREADS=1 python check_index_geometry.py. Actual local container execution, NumPy, seed 291145. 600 cases: m=1,2,3,8,32, 120 each, r=2, random scalar/vector/traceless block factors, nonlinear coefficient functions, arbitrary feasible axial indices and transverse lengths. Explicit encoded Euclidean norms and differences compared against the formulas, including constructing attaining transverse vectors for the angular maximum. No global optimization of z,q and no claim of globally sharp numerical radius from these tests.

- Maximum absolute atom norm identity error 2.4868995751603507e-14.
- Maximum sampled addition endpoint excess 0.
- Maximum absolute angular contact discrepancy 2.930988785010413e-14.
- Maximum sampled replacement excess 1.4210854715202004e-14 (floating roundoff; tolerance 1e-9).
- 124 constructed maximizing angles strictly interior in their feasible interval.
- Explicit orthogonal vs antipodal traceless witness squared distance 2.0000000000000004 vs 0.

All assertions passed. This is an ideal algebra diagnostic, not a Gaussian mechanism simulation, competitive fit experiment, certified root calculation, or finite-precision privacy proof. No numerical assertions about actual OpenDP domains or noise.

## 6. Coordination

Reviewed all sixteen research branch comparisons, active assignment ledger and latest reviewer suggestions through XREV-035. Also inspected existing ALG-055/056 RAY_SCORE_MOMENTS and eleventh review; those are the baseline for this theorem, not new work this cycle. No new TASK-012 lead checkpoint (second consecutive review since clarified task); validation preflight remains ready and correctly gated on lead. TASK-013_IV first substantive checkpoint unchanged since eleventh review (first missed review since that progress); retain lead and previous bounded next plan. No transfer. Parent closure, targeted marginal variance, reviewer rank-one codec and other completed tasks remain unchanged; their work was reviewed in prior cycle, not rerun here. New proof stays scoped to moment algebra (ALG-054); no independent optimizer or new sampler. No other branch edits, production code, PRs or issues.
