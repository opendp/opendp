# Balanced random-intercept models: group-level Gaussian moments

Checkpoint 2026-11-28. Research prototype only. This study concerns group
addition/removal adjacency, with public common group size m>=2. It does
not establish row-level or fixed-number-of-groups replacement sensitivity.
The group contribution bounds are ||X_g||_F²/m<=1 and ||y_g||²/m<=1,
separately. Group membership is part of the protected record; the group
count N is private. Group-level clipping can change the statistical
estimand. No claim of calibrated confidence intervals or production
floating-point privacy is made.

## Sufficient statistics and exact sensitivity

Let Z_g=[X_g,y_g], bar Z_g be its row mean, and define

    W_g = (Z_g - 1 bar Z_g)^T (Z_g - 1 bar Z_g)/m
    B_g = [bar Z_g,1]^T [bar Z_g,1].

The release is the sum of W_g and B_g in Frobenius-isometric svec
coordinates. In group g write u_W,u_B for feature energy in W_g,B_g and
v_W,v_B for response energy. Each pair belongs to the simplex
{(w,b): w,b>=0, w+b<=1} by orthogonality. W_g is PSD and B_g is rank one,
so the squared single-group query norm is bounded by

    (u_W+v_W)^2+(1+u_B+v_B)^2.

The maximum is 9, attained when both feature and response energy are
entirely between-group and equal to one. This is exact for the group
Frobenius bounds; within-group rank-one configurations can be attained
using any unit zero-sum row contrast because m>=2.

To the original independent svec query, add the following independent
observations (expressed as precision weights, i.e. squared multipliers):

    4: 1-u_W-u_B, 1-v_W-v_B
    2: u_W, v_W
    1: u_W-v_W, u_B-v_B.

The bound becomes the sum of the original two squares and the weighted
squares of these six quantities. It is convex on the product of the two
energy simplices. Its maximum occurs at a vertex; all nine vertices
have value 9. Each is attainable by making a block zero, a constant
unit direction, or a rank-one within-group contrast, sharing the same
contrast for the two within-group blocks when both are present.

Use orthonormal scalar coordinates

    s=(E_Wx/sqrt(d), E_Wy, E_Bx/sqrt(d), E_By, N).

The five-dimensional information matrix starts at I; add
2*d and 2 to its first two diagonal entries, add four times the outer
products of (-sqrt(d),0,-sqrt(d),0,1) and (0,-1,0,-1,1), and add the
outer products of (sqrt(d),-1,0,0,0) and (0,0,sqrt(d),-1,0).
Encode with a Cholesky factor; the covariance of the scalar noise is
9 H^-1/(2 rho). Other orthonormal moment coordinates retain covariance
9 I/(2 rho). The redundant observations are not actually sampled.
This is a PSD covariance contraction, not a claim about all nonlinear
reconstructions.

Moreover the information matrix is maximal in PSD order under the same
sensitivity constraint. Any PSD increment must annihilate every saturated
contribution. These contributions span the moment space: the all-absent
corner supplies N; the feature-only and response-only corners span the
respective Gram blocks and between-group first moments (using opposite
signs); the corners with both blocks present supply cross-products by
sign differences. Rank-one feature Grams span the symmetric feature
matrix space. Thus the PSD increment is zero. This proves Pareto
maximality among Gaussian releases of these same moments, in ideal
arithmetic, not uniqueness or optimality for a specified scalar loss.

## Statistical reconstruction

For residual vector y-X beta-alpha, let R_W,R_B be its two quadratic
forms from W=sum W_g and B=sum B_g in the corresponding coordinates.
In a balanced Gaussian random-intercept model with within variance
sigma² and random-intercept variance tau², put r=1+m*tau²/sigma²>=1.
The negative twice log likelihood up to constants is

    N*m log(sigma²)+N log(r)+m*(R_W+R_B/r)/sigma².

For each public candidate r, fit weighted normal equations, estimate
sigma²=(R_W+R_B/r)/N and profile over r. The experiment uses a grid of
65 geometrically spaced ratios from 1 to 256, PSD eigenvalue clipping of
both released augmented moments and spectral flooring of the combined
normal equations. The latter uses a common conservative scale for all
strategies based on the *pre-projection* isotropic noise; the post-PSD
projection solver is a heuristic, not a certified statistical tail bound.
Count is floored at one. The ratio grid and clipping may bias estimates;
the oracle fits the same ratio grid without privacy noise and without
the noise-dependent floor. This study is not a general ML/REML solver.
Individual random-effect predictions would need separate group-level
information and are not released here.

## Reproduce

Run `python study.py` in this directory with NumPy and threadpoolctl.
Seed 728418; 144 configurations (N=64,256,1024; m=4,16; d=2,8,16;
rho=.25,2; within feature share .2,.8; tau=.05,.2), eight paired trials.
There are 1,152 synthetic datasets and 4,608 private fits in the final
experiment, plus one nonprivate fit per dataset. The group feature and
response arrays are independently projected onto their group norm balls.
All strategies share data, standard Gaussian draws, and reconstruction.
Results are recorded in `results.json` including per-configuration MSE.
The reported ratios are medians of configuration mean squared error
ratios against the generic joint Gram release. Prediction is measured
on the empirical feature design, not held-out observations. This is an
ideal numerical simulation, not an OpenDP native test.

| Metric | Deficits only | + Within energies | + Energy differences |
|---|---:|---:|---:|
| Prediction | .9961 | .9876 | .9889 |
| Slopes | .9981 | .9972 | .9975 |
| Intercept | 1.0000 | .9642 | .9598 |
| Within variance | .7674 | .5721 | .5414 |
| Random-intercept variance | .9412 | .8375 | .8031 |
| Total variance | .7356 | .6733 | .6484 |

The final design improves within variance in 134/144 configurations and
random-intercept variance in 106/144. The 90th-percentile error ratios
are .924 and 1.402 for those quantities, respectively; not all nonlinear
losses improve. The generic mechanism already jointly calibrates both
Gram blocks, so the comparison does not depend on a weak composition
baseline. The final contrast terms provide a modest incremental utility
gain but complete the covariance Pareto argument. Prefer this analytical
five-dimensional scalar encoding over another numerical weight search.

## Next steps

Check fixed-count replacement and row-level adjacency separately. Compare
exact or more robust profile likelihood/REML reconstruction, including
boundary variance components and unequal group sizes. For unequal sizes,
the between variance weight depends on m, and aggregation across sizes
is not generally sufficient for the likelihood. Consider public size
classes and group contribution bounds. Explore random slopes only after
this model is validated. Evaluate real public grouped datasets and
sampling-plus-privacy uncertainty before exposing an inference API.
No production changes accompany this experiment.
