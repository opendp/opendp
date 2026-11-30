# Exact complete-calendar AR moments: overlap-aware replacement geometry

2026-11-30. Direct natural moment algebra. Source-faithful selected quadratic objective and Gaussian encoder on an explicitly narrower public calendar domain. No nonlinear surrogate, new estimator engine, agent coordination, native mechanism or finite-precision claim.

## 1. The source composition and its tight general-domain bound

Pinned opendp-models source blobs: time_series/__init__.py e03faa61d509ccc88af7c0dcf7af46c750bba527; _moments/_temporal.py 0a15900a3e81b511066e09dd2ec4b9d1657506e7; linear_model/_make_private_linear_regression.py 63ed874ba85c42d1b7f8d76ec0d8106ebc4415b4; _moments/__init__.py 40fa0170ce1f88676362aa6be5ec811b9ffcdb37; _moments/gaussian.py 78e6164a7325b7053a8edd3078603d2c4b01c0b8. AR and VAR use unique calendar slots and drop ambiguous duplicates and incomplete lag windows. A row insertion/removal toggles at most p+1 windows at lag order p, never replacing a surviving eligible window with different values in one edit. The resulting regression domain has unknown number of windows even if the input domain has fixed row count. The source then invokes ordinary selected Gram/cross regression with separate window feature/target clipping, and optional intercept moments; its bound is (p+1) times the ordinary encoded row addition radius.

Do not try to improve that general add/remove bound by merely exploiting overlap. With an interior slot of a sufficiently long complete constant series, deleting it removes p+1 identical saturated window atoms. The source normalized selected regression has squared row radius 2, with and without intercept, and the trace-deficit refinement vanishes at saturation. Choosing constant observations large enough to saturate both the window and response clips attains the bound (p+1)sqrt(2). This is a negative result for the existing arbitrary missing/duplicate calendar contract, not a production bug. The previous time-series-moment-benchmarks Toeplitz/zero-padding work uses a different Yule-Walker objective and must not be treated as exact source complete-window OLS.

## 2. A meaningful narrower contract

Take a fixed public complete calendar of length N with exactly one scalar observation z_t in [-B,B] at every slot, B>0, p>=1, N>p. One replacement is two symmetric row edits in this domain: all slots remain present, only the value at one slot changes. A fixed public collection of disjoint such calendars has the same one-replacement bound. A replacement cannot move a row to another calendar slot while leaving both datasets in this domain at distance two. General larger symmetric distance is handled by paths of fixed-calendar replacements (at most d/2 for distance d, for even attainable d). A missing or duplicate slot is inadmissible; no inference of public shape from actual private records or data-dependent validation/rejection claim. An upstream stable pointwise clip of each event can establish the bounded value domain, but changes the source working data when clipping is active. The comparisons here grant both methods actual bounded input.

Use actual complete-window OLS for targets t=p,...,N-1 and lags newest first. Choose source feature clip norm sqrt(p) B and target radius B. Clipping is then inactive on the admitted scalar domain, including equality. This feature-radius choice matters; default clip_norm=1 need not satisfy it. Let normalized x_t=(z_(t-1),...,z_(t-p))/(sqrt(p) B) and y_t=z_t/B. Define normalized G=sum xx', K=sum xy, S=sum x, T=sum y, c=window count. Both arms retain the exact same source statistics, actual source normalization, and physical reconstruction. c is public in this narrower domain, but we deliberately retain its source noise and do not exploit public count to give an unfair advantage to the direct calibration. It could be fixed in a separate specialization with a proved encoder and decoder.

For no intercept, the source weights are g=b=1 on isometric G and rectangular K, other blocks absent. With intercept set a=p B², and source block precisions
    g=(a/(a+1))², sx=2a/(a+1)², b=a/(a+1),
    sy=1/(a+1), w_c=1/(a+1)².
These sum to two. The source scalar refinement adds precision (g+sx+b) (tr G-c)² to the ordinary weighted norm on (G,K,S,T,c). This is exactly the source _energy_precision addition on the normalized Gram energy direction minus mass, not a new Gaussian covariance optimization. The weighted coordinates with a fixed Cholesky factor realize this norm. For no intercept take sx=sy=w_c=0 and omit the trace/count refinement. The source general-domain calibration at one replacement (two edits) is 2(p+1)sqrt(2).

## 3. Exact scalar replacement radius for the same encoded workload

Write the changed normalized values as old/new scalars u0,u1 in [-1,1]; let u=|u1-u0| and v=|u1+u0|. Then 0<=u<=2 and v<=2-u. In the complete-window source moment:
- Each diagonal lag Gram entry changes in at most one product, with magnitude <=uv/p. There are p diagonal entries.
- Each off-diagonal lag Gram entry changes in at most two products, with magnitude <=2u/p. There are p(p-1) off-diagonal entries when using Frobenius norm (or equivalently sqrt(2) svec).
- Each lag/target cross product changes in at most two products, magnitude <=2u/sqrt(p). There are p entries.
- Each lag sum changes at most once, magnitude <=u/sqrt(p); target sum magnitude <=u; count unchanged. The total feature trace change magnitude <=uv.

The source encoded squared difference is therefore at most
    u² [A+C v²] <= u² [A+C(2-u)²],
where
    A=4g(p-1)/p + sx + 4b + sy,
    C=g/p + 1{intercept}(g+sx+b).
For no intercept C<=2A immediately. For intercept g<=b and 1/p<=1 imply C<=3b+sx<=2A. The derivative of the right-hand side is 2u[A+C(2-u)(2-2u)], and the minimum of the product (2-u)(2-2u) on [0,2] is -1/2, so the function is nondecreasing. Its maximum is 4A. This proof counts actual overlapping occurrences, not independent window edits. Boundary slots can only reduce these counts. Thus the direct safe replacement radius is
    Delta=2 sqrt(A).
It is exact for N>=2p+1 with an interior event at distance >=p from each end: change B to -B and set every other event to B. All off-diagonal changes, lag/target cross changes, and applicable sums attain the respective bounds, all diagonal and trace changes vanish, and u=2. No diagonal relaxation gap. For shorter calendars the same radius is safe but may not be sharp.

For no intercept Delta²=32-16/p. With intercept and B=1, p=1,4,8 give direct radii 3.46410,4.74974,5.14961 versus source 5.65685,14.14214,25.45584. Normalized sensitivity stays bounded as p grows while the generic window edit map grows linearly. This is *normalized* geometry: restoring physical Gram units and the feature-radius-dependent spectral floor can still grow with p. No claim of order-independent physical risk. Under an ideal Gaussian release with the identical source encoder, decoded covariance is uniformly multiplied by (Delta/[2(p+1)sqrt(2)])², so a larger-noise source experiment is reproduced by adding independent Gaussian in encoded coordinates. That is an experiment comparison for these same restricted data and same statistic; an arbitrary decoder's fitted risk is not automatically monotone.

## 4. Vector extension and composition principle

If each event is a q-vector in the radius-B Euclidean ball, use the same lag feature radius sqrt(p) B and target radius B. Same block weights and trace refinement apply to a pq-wide feature vector and q-wide response. Let delta be the difference of old/new unit-normalized events, s their sum, t=||delta||² in [0,4]. The diagonal lag-block change is the symmetric outer-product difference sym(delta s'), with squared Frobenius norm <=t ||s||²<=t(4-t). Its trace is delta's, whose squared value satisfies the same bound. Every off-diagonal lag block and cross block changes by at most two outer products with total Frobenius norm bounded by 2 sqrt(t) before their lag normalization. The vector sums use the same single-occurrence bounds. Summing weighted block Frobenius energies proves
    Delta_VAR² <= max_(0<=t<=4) t[A+C(4-t)].
If C>0 the maximum occurs at t=min(4,(A+4C)/(2C)); for C=0 use t=4. This is a safe, dimension- and order-bounded normalized radius, not a sharp VAR theorem. Actual vector radial geometry may sharpen the bound; do not use the scalar antipodal contact as proof of optimality here. Complete public calendars and actual per-event bounds are essential. No general missing/duplicate, nonuniform calendar, active joint window clipping or whole-person trajectory privacy result follows.

The transferable operation is to derive a change bound on the *composed moment query* using shared input occurrences, rather than exclusively multiplying the intermediate row edit map. The accumulator, encoder, and solver remain the same. This complements the earlier grouped Schur-complement update and pair-state stability: all are exact identities/inequalities on the actual protected input change, not new estimator-specific engines. A common library should preserve ordinary row composition as the fallback; use a stronger direct stability map only under a certified domain contract. No requirement for Toeplitz matrices, synthetic data, higher-order moments, or arbitrary likelihood approximation.

## 5. Actual numerical checks and matched statistical comparison

Actual local execution: OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -u check_calendar_ar.py. NumPy 2.3.5. Final local git hash and committed blob identical: a353d3284009bea7bd23801070f70f32475c6f8a. The first diagnostic assertion failed because its test mistakenly summed weights across all coordinates instead of once per block when checking the source row radius. Corrected that diagnostic to use g+sx+b+sy+w_c, and completed the entire run twice; no output from failed run used. Seed 291158: 600 random scalar replacements for p=1,2,4,8,16, B=.2,1,3, with/without intercept. Max observed norm/bound .771712; all 30 explicit contact checks attain bound within 1.34e-15; source saturated single-window atom checks pass. Seed 291160: 360 vector replacements, p=1,4,8,16, q=2,5,12, B=.2,1,3, intercept weights and trace refinement, max observed norm/bound .9517753. All final assertions passed. Analytical arguments, not random sampling, establish safe calibration.

Fit diagnostic: seed 291159, p=1,4,8, N=256/2048, rho=.25/2, 40 paired realizations per setting (480 datasets, 960 ideal private fits plus common nonprivate references). Generate scalar stable autoregression with coefficient .55 at lag 1 and .18 at last lag for p>1, intercept .08, innovation SD .2, recursively clip values to [-1,1]. Burn in 200; 1024 consecutive held-out events. True conditional mean is altered near clipping; report one-step held-out error against clipped observed responses, not multi-step forecast or exact raw Gaussian model. Use public calendar, B=1, source clip norm sqrt(p), target bound 1, intercept; unknown-window-count source encoding even though count is publicly determined here. Both alternatives have exactly the same encoded statistic, common standardized Gaussian noise, and actual source decoded units, spectral floor formula with their own noise scale and same failure .05; ordinary nonprivate complete-window OLS reference. Not actual package execution or a comparison with an optimally redesigned fixed-calendar source. All alternatives individually calibrated for one event replacement at rho-zCDP; do not simultaneously release both. No actual native timing or public dataset.

| p | source radius | direct radius | direct/source noise variance |
|---:|---:|---:|---:|
|1|5.65685|3.46410|.375000|
|4|14.14214|4.74974|.112800|
|8|25.45584|5.14961|.040924|

Mean squared coefficient displacement from common nonprivate fit and one-step held-out prediction MSE (against observations):

| p | N | rho | coefficient source/direct | prediction source/direct | paired coefficient difference (SE) |
|---:|---:|---:|---|---|---|
|1|256|.25|.196305/.127485|.052462/.047967|-.068820 (.007056)|
|1|256|2|.082653/.039963|.045184/.042263|-.042690 (.011739)|
|1|2048|.25|.016608/.006344|.041207/.040601|-.010264 (.001932)|
|1|2048|2|.002579/.000957|.040521/.040424|-.001622 (.000347)|
|4|256|.25|.284144/.251225|.080902/.058042|-.032919 (.004878)|
|4|256|2|.262866/.210709|.056610/.049966|-.052157 (.003245)|
|4|2048|.25|.194031/.099802|.049022/.043737|-.094229 (.004995)|
|4|2048|2|.127590/.028650|.044358/.040715|-.098940 (.008636)|
|8|256|.25|.380705/.333906|.116799/.059363|-.046799 (.002695)|
|8|256|2|.340562/.295373|.083057/.056067|-.045189 (.003764)|
|8|2048|.25|.274493/.189204|.054701/.048392|-.085288 (.002620)|
|8|2048|2|.240630/.086423|.051892/.043436|-.154206 (.005168)|

All 12 settings improve mean coefficient, prediction, prediction disagreement with common sample fit, and raw generating coefficient error. High-order small-sample coefficient error remains substantial; this is not a universal claim of adequate accuracy. For p=8,N=2048,rho=2, held-out prediction MSE .051892/.043436 vs nonprivate .040545, paired prediction difference -.00845659 (SE .00036974). All scientific targets, paired differences/SEs emitted by script. No claim of exact source sampler law, solver equivalence outside this domain, fixed-size source energy optimization, active window clipping comparison or vector fitted evidence.

## 6. Scope and handoff

The current general calendar source is already tight under add/remove. A more expressive moment algebra can expose a stronger complete-calendar replacement specialization without changing its regression objective or introducing a new accumulation primitive. This is a narrow but analytically established example of competitive specializations under actual protected-unit contracts. Further useful directions: derive exact overlap geometry for temporal exogenous features and panel transformations, retaining the correct lag and eligibility semantics; or assess reduced-rank/multitask source specializations on their exact quadratic workloads. Do not confuse public calendar with public observations, or fixed event replacement with arbitrary irregular-calendar edits. Agents paused, no new assignments, production or sibling branch changes.
