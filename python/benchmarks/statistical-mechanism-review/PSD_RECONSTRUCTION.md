# PSD Gram reconstruction: boundary gains and worst-case limits

2026-11-28. Follow-up to [RECONSTRUCTION](RECONSTRUCTION.md). Ideal Gaussian arithmetic, unit-ball feature rows, one add/remove adjacency, raw unnormalized Gram A=sum xx^T. This is a deliberately simple single-ball model, not the separately bounded product-ball count/Gram mechanisms in the Wishart branch. No claim about regression utility from Frobenius risk alone.

## 1. A Pareto family and exact spectral reconstruction

Use Frobenius-isometric symmetric coordinates, dimension m=d(d+1)/2, d>=2. Normalize precision H by covariance H^-1/(2 rho); in these noise units sigma=1 below (rescale the true matrix by sigma for other budgets). For 0<=r<1 define

    H_r(X)=(1-r)X+r tr(X)I.

Every rank-one atom xx^T has squared information norm ||x||^4. All unit atoms saturate and span the symmetric space, so every design in this family is feasible and Pareto maximal. The raw risk is

    (m-1)/(1-r)+1/(1+(d-1)r).

For r>0 increasing trace precision trades away traceless precision, unlike covariance-dominating energy refinements that exploit additional slack in product-bound or count-augmented releases. The present family makes that tradeoff deliberately.

Set a=1-r. Write the observation in canonical information coordinates as

    g=H_r(A)+sqrt(a)G+sqrt(r) z I,

where G is standard Gaussian in isometric symmetric coordinates and z is independent standard normal. This has mean H_r A and covariance H_r. Nonnegative metric GLS solves

    minimize_{X PSD} a||X||_F²/2+r tr(X)²/2-tr(g X).

Diagonalize g. For fixed eigenvalues of X the trace inequality aligns its eigenvectors with g; KKT gives reconstructed eigenvalues h_i=(lambda_i(g)-r t)_+/a where t=sum h_i. If the top k are positive,

    t=sum_{i<=k} lambda_i(g)/(a+r k).

The active set follows by sorting and testing the threshold. This needs no generic SDP. Ordinary spectral clipping is the r=0 special case. This is mathematical postprocessing, not an implementation prescription.

## 2. Boundary theorem

At A=0, ordinary isotropic projection has exact squared Frobenius risk m/2: the PSD and negative PSD cones are polar, and the Gaussian is symmetric, so the positive and negative spectral parts each contribute half its expected squared norm. This is the statistical dimension of the PSD cone (Amelunxen et al., Living on the edge, https://doi.org/10.1093/imaiai/iau005).

For r->1, the inequalities

    (lambda_max(g))_+ <= t <= (lambda_max(g))_+/r

follow from the largest active eigenvalue and a+r=1. Hence t->z_+ almost surely. The gap between the largest two eigenvalues is sqrt(a) times the top eigengap of G, strictly positive almost surely. If both are active it is <=a t. Therefore eventually only the top eigenvalue is active whenever t>0. Squared Frobenius risk converges to E[z_+²]=1/2 by dominated convergence (bound t by 2*(|z|+||G||_op) for r>=1/2). The factor improvement over ordinary isotropic clipping approaches m=d(d+1)/2 at the zero boundary.

For fixed A PSD of trace T, the same argument gives t->(T+z)_+ and asymptotically one active eigenvector. The eigendirections of G+sqrt(a)A converge to those of G; its top eigenvector u is uniform up to sign, independent of z. The limiting estimate is (T+z)_+ uu^T. The exact limiting risk is

    E[(T+z)_+²] - 2*T/d E[(T+z)_+] + ||A||_F².

At T large the risk grows quadratically even for A=(T/d)I. Thus trace-only-like designs lose orientation information; they are not universally useful or a substitute for an estimator with accurate identification. The limit is an infimum along valid positive definite precisions, not permission to use a singular Gaussian for the full raw query.

## 3. Local risk at nonzero rank and order of limits

At A of rank k, in the range/null decomposition the PSD tangent cone consists of symmetric block matrices with unrestricted range-range and cross blocks and PSD null-null block. Necessity follows by testing null vectors; sufficiency follows by adding an arbitrarily small positive null-block perturbation and using the Schur complement at a sufficiently small step. By the tangent-cone formula in RECONSTRUCTION.md, isotropic normalized local squared Frobenius risk is

    m - (d-k)(d-k+1)/4.

For H_r the cross block and traceless range-range block are unconstrained and uncoupled from other blocks. Their Gaussian noise survives metric projection unchanged. For k>=1 their total dimension is

    f=k(d-k)+k(k+1)/2-1.

Thus the local risk is at least f/(1-r); for d>=2 it diverges as r->1 at every nonzero rank. In particular the all-zero case is special, not representative of all rank-deficient Grams. Taking the small-noise limit at fixed A first and taking r->1 at fixed noise first need not agree.

## 4. A different exact optimum for worst-case Frobenius loss

For unbounded sample size the feasible Gram set includes all PSD matrices (any spectral decomposition can be split into unit-ball atoms). For any fixed feasible Gaussian precision followed by metric or Euclidean PSD projection, worst-case risk is at least raw risk: take A=t I as t->infinity, then with each fixed noise realization eventually the noisy matrix is PSD and projection is identity; Fatou gives the bound. Euclidean projection is nonexpansive relative to every true PSD A, so its worst-case risk is exactly raw risk. Thus minimizing raw Frobenius risk and using ordinary Euclidean PSD projection is minimax within this class of fixed Gaussian releases and these reconstruction choices. No claim of minimax optimality over arbitrary DP mechanisms, or over a trace-bounded domain.

Rotational averaging of precision preserves feasibility and improves the convex raw-risk objective. Orthogonal invariance makes H equal to alpha on traceless matrices and beta on the scalar subspace (the symmetric traceless representation is irreducible; equivalently an invariant quadratic form is a combination of ||X||_F² and tr(X)²). The constraint is

    (d-1)alpha+beta <= d.

The objective (m-1)/alpha+1/beta is minimized by Cauchy-Schwarz at

    alpha/beta = sqrt((d+2)/2),
    beta = d/[1+(d-1)*sqrt((d+2)/2)].

In particular beta<alpha: worst-case Frobenius loss favors *less* trace precision than the isotropic baseline, opposite to the zero-boundary objective. The exact optimal normalized raw risk is

    [sqrt((m-1)(d-1))+1]^2/d.

This optimizes one workload and one contribution geometry; it is not a reason to discard trace amplification for count, regression, PCA or other objectives. For covariance estimation with sample-size or trace bounds, different DP mechanisms can do better than standard Gaussian release; see Dong, Liang and Yi, Differentially Private Covariance Revisited (NeurIPS 2022), https://arxiv.org/abs/2205.14324. No novelty claim for standard cone or invariant-design arguments.

## 5. Independent numerical check

20,000 paired Gaussian draws per dimension, seed 8126, d=2,4,8. Each dimension uses fresh draws, shared across r and three public reference matrices. Isometric G=(Z+Z^T)/2 for iid standard normal entries; independent scalar z. Compute g, diagonalize, use active-set formula above. Report mean squared Frobenius error; no statistical sampling variability or downstream regression involved.

| d | reference | r=0 | r=.5 | r=.9 | r=.99 |
|---|---|---:|---:|---:|---:|
| 2 | zero | 1.5238 | 1.1196 | .7469 | .5742 |
| 2 | rank 1, trace 2 | 2.1219 | 2.5849 | 3.9556 | 4.7551 |
| 2 | I | 2.1507 | 2.5394 | 3.1373 | 3.1236 |
| 4 | zero | 4.9766 | 2.4386 | 1.1536 | .6827 |
| 4 | rank 1, trace 4 | 6.2548 | 7.3817 | 15.9967 | 23.2680 |
| 4 | I | 6.4200 | 7.4390 | 11.6701 | 13.6348 |
| 8 | zero | 17.9572 | 5.0486 | 1.8246 | .8040 |
| 8 | rank 1, trace 8 | 20.7131 | 19.2814 | 51.5428 | 98.7312 |
| 8 | I | 21.1412 | 20.3942 | 33.4469 | 53.4604 |

Largest SE across cells .2077 (d=8 rank 1, r=.99). At the zero reference with d=8 SE ranges .0487 to .0103. Reproduction code below (NumPy, no native bindings):

```python
import numpy as np

rng = np.random.default_rng(8126)
n = 20_000
for d in (2, 4, 8):
    Z = rng.standard_normal((n, d, d))
    G = (Z + Z.transpose(0, 2, 1)) / 2
    z = rng.standard_normal(n)
    I = np.eye(d)
    for A in (0 * I, np.diag([d] + [0] * (d - 1)), I):
        for r in (0, .5, .9, .99):
            a = 1 - r
            g = a*A + r*np.trace(A)*I + np.sqrt(a)*G + np.sqrt(r)*z[:, None, None]*I
            lam, U = np.linalg.eigh(g)
            lam, U = lam[:, ::-1], U[:, :, ::-1]
            totals = np.cumsum(lam, axis=1) / (a + r*np.arange(1, d+1))
            k = (lam > r*totals).sum(axis=1)
            t = np.where(k > 0, totals[np.arange(n), np.maximum(k-1, 0)], 0)
            h = np.maximum(lam - r*t[:, None], 0) / a
            loss = (h*h).sum(1) + (A*A).sum() - 2*np.einsum(
                'ni,nji,j->n', h, U**2, np.diag(A))
            print(d, np.diag(A), r, loss.mean(), loss.std(ddof=1)/np.sqrt(n))
```

The previous two-bin check in RECONSTRUCTION.md was rerun independently in this pass; reported values reproduced to shown precision.

## 6. Implications and limits

There are at least three distinct objectives: raw linear moment fidelity, boundary-aware reconstruction risk and downstream statistical loss. They may favor different covariance matrices even with exactly the same privacy and sufficient statistic. In particular, the nonlinear reconstruction effect should not be described as free information or covariance dominance. Explore it if a public domain or reference family makes the sparse/low-energy regime relevant, and include nonzero references, identification-sensitive loss and simpler postprocessing baselines. Selecting covariance using the private realized Gram needs separate privacy accounting. No recommendation to deploy aggressive trace coupling, no production changes.
