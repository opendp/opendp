# Harmonic and radial-deficit algebra for polynomial regression moments

2026-11-30. Research only; ALG-054 remains controlling scope. Follows POLYNOMIAL_MOMENT_INFORMATION and the IV worker's correction that removing dimensions does not by itself improve a Gaussian experiment. Classical harmonic projections and polynomial identities; no novelty claim for harmonic analysis. New scoped application: distinguish exact linear moment compression from re-encoding the same polynomial objective with different noise geometry. Ideal Gaussian row-add/remove arithmetic, no production or optimizer development.

## 1. Trace-free decomposition of degree two and four

Let u be an actual bounded row in the Euclidean unit ball in dimension d>=2, q=u'u. Let Sym^j be the symmetric tensor space with Frobenius/isometric coordinates, and H_j its traceless (harmonic) subspace. Denote by h_j(u) the orthogonal projection of u^tensor j onto H_j. Write S for full tensor symmetrization. In particular

    h2(u)=uu'-q I/d,
    h4(u)=u^tensor4 - 6q/(d+4) S(I tensor uu')
                         + 3q²/((d+2)(d+4)) S(I tensor I).

For degree four, contraction against v^tensor4 gives the homogeneous harmonic polynomial
    (u'v)^4 - 6 q (v'v)(u'v)^2/(d+4)
             + 3 q²(v'v)^2/((d+2)(d+4)).
Its Laplacian in v is zero by differentiation; equivalently h4 is traceless. The two subtracted trace terms are in the orthogonal complement of H4, since contraction with S(I tensor M) vanishes for any traceless tensor. Thus this is the orthogonal projection, not merely some traceless tensor. For s=v'v, c=u'v,

    <h2(u),h2(v)>=c²-qs/d,
    <h4(u),h4(v)>=c^4-6qs c²/(d+4)+3q²s²/((d+2)(d+4)).

Write k2=1-1/d and k4=(d²-1)/((d+2)(d+4)). Then ||h2(u)||²=k2 q², ||h4(u)||²=k4 q^4. Rearranging yields the useful exact moment identities

    (u'theta)^2 = <h2(u),theta^tensor2> + q r²/d,
    (u'theta)^4 = <h4(u),theta^tensor4>
                    + 6 q r² <h2(u),theta^tensor2>/(d+4)
                    + 3 q² r^4/(d(d+2)),       r=||theta||.

No change to the objective, clipping, normalizer, penalty or statistical target. These identities hold for all theta and every row, even on the ball interior. They also apply to sums of actual bounded transformed local vectors; a whole-person average of row atoms remains in the convex hull and has the same safe addition bound if that is the declared moment map. Do not substitute this for proof of more general grouped changes.

## 2. When exact dimension reduction is possible

Consider polynomial objective a1 sum u'theta + a2 sum (u'theta)^2 + a4 sum (u'theta)^4, with all coefficients nonzero and theta ranging over an open ball. Constants that do not depend on theta can be ignored. On a full unit ball, the degree 1,2,4 homogeneous monomials are linearly independent functions (a polynomial vanishing on an open set is zero). By comparing coefficients in theta, the linear span of the objective family contains every such monomial. Consequently any exact reusable finite *linear* dictionary/decoder of this family needs at least
    d + binom(d+1,2) + binom(d+3,4)
coordinates. This counts the span of functions of the local row, not a lower bound against arbitrary nonlinear encoding, approximate moment systems, or estimation of only a specific target. It assumes the same representation can evaluate the whole objective family; minimizers might need less information.

On the exact unit sphere, q=1 and tracing T4 yields T2, double trace yields the private count n. The degree 2 block is redundant, but one must retain the trace information in T4. A smaller dictionary is (sum u,n,sum h2(u),sum h4(u)), dimension d+binom(d+3,4). This is exact even when n is not public; n is released as a scalar, not inferred for free. If actual n is public the constant coordinate can be omitted under a separately justified fixed-size metric. Do not normalize arbitrary bounded rows to the sphere just to use this representation; that changes the scientific loss and potentially the estimand. The sphere span dimension follows also from harmonic decomposition of homogeneous quartics into H4, r² H2, r^4 H0 and their independent restrictions; odd linear functions are independent of even functions. The leading quartic dimension remains combinatorial at large d. A rank-deficient public parameter span can give a different reduction but changes the objective domain; no general full-ball exact linear compression follows.

## 3. Full-ball re-encoding without changing the objective

Retain the radial degrees of freedom instead of discarding them. Define the actual sum dictionary
    U=sum u,
    Q=sum q, D=sum q(1-q),
    L=sum h2(u), B=sum (1-q) h2(u),
    H=sum h4(u).

The change of basis from (T1,T2,T4) to these six blocks is invertible linear: Q=trace T2, Q-D=double trace T4, L and L-B give the traceless parts of T2 and trace T4 respectively, H is the traceless T4 part. The identities in section 1 show that the polynomial reconstruction is exactly
    a1 U'theta
    + (a2 r²/d + 3a4 r^4/(d(d+2))) Q
    - (3a4 r^4/(d(d+2))) D
    + (a2 + 6a4 r²/(d+4)) <L,theta^tensor2>
    - (6a4 r²/(d+4)) <B,theta^tensor2>
    + a4 <H,theta^tensor4>.

The two deficit blocks vanish on the sphere but not in the interior. This representation has the same dimension as the full degree dictionary, not a computational compression on the ball. A useful feature of the basis is that Q and L are bounded by 1 and sqrt(k2), but D and B are bounded by 1/4 and sqrt(k2)/4. Use normalized atoms
    u, q, 4q(1-q), h2(u)/sqrt(k2),
    4(1-q) h2(u)/sqrt(k2), h4(u)/sqrt(k4).
All have norm<=1; their maximal energies occur at different radial locations. For public nonnegative precision weights p1,pQ,pD,pL,pB,pH (strictly positive if every block must be decoded), scale each atom by sqrt(p_j). The exact squared addition radius on the ball is
    Delta² = max_{0<=q<=1} [
      p1 q + (pQ+pL) q² + 16(pD+pB) q²(1-q)² + pH q^4 ].
Every q is realized by a row; no angular optimization. Compute this real polynomial maximum at endpoints and real cubic derivative roots in the interval. If sum p_j=1 then Delta²<=1; the actual joint radius can be strictly smaller. Outward root/interval certification and actual local conversion remain necessary for native calibration.

More generally choose a PSD 2x2 precision A on the two scalar radial copies (q,q²), PSD B2 on the two harmonic-2 radial copies (h2(u),q h2(u)), and scalar p1,p4 for first and harmonic-4 moments, using isometric coordinates. Exact radius is the maximum over q of
    p1 q + [q,q²] A [q,q²]' + k2 [q,q²] B2 [q,q²]' + p4 k4 q^4.
The deficit encoding is a named diagonal-in-transformed-coordinates example, not an optimality claim over these factors. The same radial reduction extends to finite even-degree dictionaries by harmonic degree and radial power. For each fixed harmonic degree l, the norm of the projected atom is a constant times q^l; copy-axis scalar coefficients become powers of q, so invariant precision produces a univariate polynomial. No need to materialize full tensors to *certify the ideal norm*; efficient actual accumulation and encoding are distinct.

## 4. Decoded score covariance and cancellation

On the sphere, omit D and B, use normalized atoms u,1,h2(u)/sqrt(k2),h4(u)/sqrt(k4), weights p_j>0 summing to one, exact addition radius one. At a fixed theta=r e with unit e, set
    c0(r)=a2 r²/d + 3a4 r^4/(d(d+2)),
    c2(r)=a2 r² + 6a4 r^4/(d+4),
    c4(r)=a4 r^4.
The noisy polynomial contractions have axial score coefficients (in the sense of norms of linear noise contrasts, signs retained for the coefficient formulas)
    a1, c0'(r), k2 c2'(r), k4 c4'(r).
Hence under independent ideal Gaussian blocks the axial variance is sum_j these squared coefficients / (2rho p_j). At any fixed public r=R>0 the best degree-isotropic weights for this particular variance allocate p_j proportional to the absolute coefficients (zero coefficients may be approached by a limit; dropping a degree would not in general retain the whole objective). Optimal SD equals the sum of those absolute coefficients divided by sqrt(2rho). By triangle inequality it is no larger than (|a1|+|2a2 R|+|4a4 R³|)/sqrt(2rho), the optimum of the independent homogeneous-degree encoding from ALG-059. Indeed the positive decomposition weights for quadratic terms are 1/d and k2, summing to one; the quartic weights are 3/(d(d+2)), 6 k2/(d+4), k4, summing to one. When quadratic and quartic coefficients oppose, the trace and harmonic-2 decoder can cancel. This is an encoding benefit, not the automatic consequence of releasing fewer coordinates. The endpoint-only allocation need not be sensible across a whole parameter ball.

For the full-ball deficit dictionary, define signed axial coefficients
    v(r)=(a1, c0'(r), -3a4 r³/(d(d+2)),
                  k2 c2'(r), -6a4 k2 r³/(d+4), k4 c4'(r)).
The deficit coefficients contain the factor 1/4 because of their normalization. With exact common normalized noise scale Delta/sqrt(2rho) and p_j>0, axial variance is Delta²/(2rho) sum_j v_j(r)²/p_j. The scalar blocks contribute only axially. For an l-harmonic block with radial objective factor c(r) (before normalization), let k_l=h_l(1) and P_l(t) be the unit-sphere harmonic kernel: P2(t)=t²-1/d, P4(t)=t^4-6t²/(d+4)+3/((d+2)(d+4)). Differentiating the kernel at two equal unit directions along a transverse tangent shows the derivative feature norm squared is P_l'(1), and derivative is orthogonal to the feature itself. With normalized atom and radius cap multiplier (1 for L,H, 1/4 for B), the transverse contribution is
    Delta²/(2rho p_j) * k_l P_l'(1) * (cap_multiplier*c(r)/r)².
At zero use the continuous limit. For u the contribution is isotropic. This derives both axial and transverse covariance eigenvalues exactly at fixed theta (not conditional on a data-dependent fit). The formula follows directly by differentiating <h_l(e),h_l(e')>=P_l(e'e); avoid treating harmonic trace directions as independent raw tensor entries. For any actual private reconstruction, uniform score bounds or independent valid analysis is still needed; the local covariance is a diagnostic, not confidence or fitted-risk theorem.

## 5. Executed diagnostics

Actual local container execution:
    OPENBLAS_NUM_THREADS=1 python check_harmonic_moments.py
Seed 291148, 500 cases across d=2,3,4,8,12. Explicit full tensor projection, trace, kernel, fourth-degree reconstruction and random PSD radial-copy norm identities on interior ball rows. Maximum trace discrepancy 2.16e-16; kernel and reconstruction 2.23e-16; radial energy 7.11e-15. All assertions passed. Full arrays in this diagnostic are not a proposed accumulation kernel.

Deterministic second portion uses the prior degree-four Chebyshev-interpolated log-cosh polynomial, no new private fit. For each public R, set p_j proportional to the maximum absolute axial coefficient on [0,R] (analytic endpoints and stationary points of a cubic), then calibrate the exact radial formula in section 3 by numerical cubic root evaluation. For independent degree moments the maxima occur at R. Evaluate maximum axial/transverse SD on 10001 radius grid points at rho=1. The grid and root solver are floating diagnostics, not certified suprema. The objective is unchanged on the full ball for all encodings. No row normalization, parameter target alteration or approximation improvement is used to achieve the variance differences.

| d | R | independent degree coords | sphere quotient coords | independent max axial SD | sphere max axial SD | full-ball deficit max axial SD |
|---:|---:|---:|---:|---:|---:|---:|
|4|1|49|39|.543780|.525094|.526260|
|4|2|49|39|.791323|.670705|.678202|
|4|4|49|39|1.383523|.864016|.896226|
|4|8|49|39|2.233797|1.038986|1.118004|
|8|4|374|338|1.383523|1.024524|1.046721|
|32|4|52920|52392|1.383523|1.259411|1.267144|
|32|8|52920|52392|2.233797|1.946104|1.964002|

Sphere columns correspond to a different domain; compare independent vs deficit columns on the same full ball. At d=4,R=4 transverse max SD also falls from 1.034861 to .816423; at R=8 from 1.549396 to 1.057985. The variance gain decreases with ambient dimension because trace components are a smaller fraction of the quartic space. Sphere dimension reduction is modest at large d (e.g. 52920 to 52392 at d=32). A fixed low-degree approximation may still be badly biased at large R regardless of the noise improvement. No new fitted-risk experiment, high-dimensional implementation, exact numerical privacy guarantee, or optimal general mechanism claim. No independent rerun of historical polynomial fit results. The new work is an optional mathematical direction, not a reason to delay TASK-012 validation or tune a new codec.

## 6. Coordination

Reviewed all sixteen branch comparisons. [IV_REFERENCE_ROBUSTNESS](https://github.com/opendp/opendp/blob/longitudinal-likelihood-compression/python/benchmarks/longitudinal-likelihood-compression/IV_REFERENCE_ROBUSTNESS.md) meets scoped TASK-013 stop: full Gram-free dominates public projection in the stated ideal experiment; 2880 matched ordinary/within-IV data instances, harmonized Gram-free floor, reference mismatch, structural prediction and paired target loss, timing/pass notes. Full cross wins source in 23/24 strong and 10/24 weak rows; projected beats full in 4/48, all aligned. 90-degree stale reference destroys projected target identification. These are originating reported results, not independently rerun. Accept scoped completion, preserve weak-IV and weighting caveats, no private LIML or native claim. Review XREV-037 independently agrees Gram omission is the noise-scale gain. Its XREV-036 gives a named coupled logistic atom check, not a fitted comparator. Irregular BOUNDED_MOMENT_IDENTIFICATION shows exact finite mixture moment identification iff affine representability (uniform ambiguity is twice best approximation error) and clipped-square proxy beats tested fixed-order characteristic alternatives. No reopen. Validation TASK_012_CODEC_PREFLIGHT has relevant preparation but predates transfer: no actual fitted comparison yet. Existing ownership remains; do not mandate harmonic/deficit alternative or duplicate source codec work. All TASK-001–011 completed, TASK-013 accepted scoped, TASK-012 only active. No new tasks, worker, branch, production changes or independent optimizer.
