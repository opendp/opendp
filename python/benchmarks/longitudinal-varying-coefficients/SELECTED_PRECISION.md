# Selected Fourier moments: projection, leverage and known GLS

2026-11-29. Follow-up to README.md. Same common public grid, whole-person addition/removal, combined trajectory Frobenius radius R, ideal Gaussian arithmetic. The initial study was independently rerun with seed 93219: all three reported median ratios and 17/18 integrated-error wins reproduced (mean clipping fraction .00385539). This checkpoint uses a stronger projected baseline, separate selected cross moments, held-out prediction and common truth across K.

## 1. Exact Fourier singular spectrum

Use real orthonormal Fourier columns B (B^T B=T I) through frequency h, K=2h+1, and U=B_(2h)/sqrt(T), m=2K-1, on an equally spaced cyclic grid T>4h. Define L_j=B^T diag(U_j) B. Then

    <L_j,L_l>_F = T * (K-|frequency_j|) * indicator(j=l).

To prove, change orthonormal coordinates to complex exponentials indexed -h..h. Matrix entries of the linear multiplication operator in that basis are nonzero precisely at frequency differences. At integer frequency f the number of pairs is K-|f|. Distinct shifts have disjoint support. Returning to real sine/cosine coordinates preserves the singular values, with the two directions at each nonzero frequency equally weighted. Direct finite-grid orthogonality holds under the stated sampling condition. Cross lift B^T U selects first K coordinates and multiplies by sqrt(T). The response-response block needs only the constant, and is not needed for coefficient-only fits.

For feature Gram M_j and feature-response vector c_j use isometric svec and sqrt(2) times the cross vector, as in the full augmented Gram. Precision H_g on the m Gram copies and H_c on the K cross copies is in units 2 rho/R^4. On a single row with feature energy a and response energy b, squared strategy norm is a² u^T H_g u + 2ab v^T H_c v, where u=U[t,:], v=B[t,:]/sqrt(T). If both leverage maxima are <=1, triangle over rows bounds sensitivity by R² in strategy units: a²+2ab<=(a+b)². This permits independently optimized Gram/cross precision with no composition penalty. The sufficient constraints can be sharpened via the exact max over t and a/(a+b) in [0,1]; pure feature witness saturates when its leverage equals one. The proof holds on the unrestricted combined ball, not a product ball with separately unit-bounded features and responses. For actual structured centered features and clipped constants it is conservative.

The dense expanded Gram baseline has sensitivity R² K and independent svec noise. Projecting its feature Gram onto the exact product-span image and discarding yy gives pullback copy precisions

    H_g[j,j] = T*(K-|f_j|)/K²,
    H_c[j,j] = T/K².

These are exact covariance expressions for that projected experiment, not an approximation and not the same as independent equal-noise product coordinates. Gram leverage is one since the multiplicities sum to K² and matched sine/cosine squares sum to a constant. Cross leverage is 1/K. Consequently replace H_c with (T/K) I to reduce every cross variance by factor K at unchanged Gram covariance and unchanged sensitivity. This is a covariance-dominating improvement over the projected baseline, with no extra released coordinates. It uses no trace correction, no dense covariance optimization and no private coefficient reference. It does not establish dominance over trace-aware or other workload-tuned strategies, nor over a tighter dense calibration on the smaller structured domain.

## 2. Raw-Gram loss optimum within copy factors

For Gram Frobenius loss, minimize sum_j (K-|f_j|)/w_j for diagonal copy weights w_j, subject to sum_j w_j<=T and equal weights within each sine/cosine pair. Exact solution w_j=T sqrt(K-|f_j|)/sum_l sqrt(K-|f_l|), by Cauchy-Schwarz. The same optimum holds over arbitrary positive-definite Gram copy precision with leverage constraints: averaging over grid points gives tr(H_g)<=T; minimizing tr(diag(K-|f|) H_g^-1) under that relaxation gives the same square-root solution, which has constant leverage one and is feasible. Raw Gram risk ratio versus projected dense equals (sum_j sqrt(K-|f_j|))²/(m K²), tending to 8/9. Cross precision remains T/K. This is an exact optimality certificate within the copy-only Gram family, not a global optimum over all Gaussian mechanisms or coefficient risk. Raw risk and fitted risk may disagree.

With independent symmetric isometric Gaussian matrices N_j of SD s_j in svec, decoded Gram noise E=sum L_j tensor N_j has matrix variance proxy

    ||E[E²]||op = (q+1)/2 * ||sum_j s_j² L_j²||op.

This follows from E[N_j²]=(q+1)/2*s_j² I. The Gaussian matrix-series bound gives ||E||op or one-sided deviations with log(2p/eta) or log(p/eta), respectively, p=Kq. Use the latter scale as a public one-sided noise floor, not a coverage claim for the estimator. The actual floor in selected.py is applied to G+penalty after adding noise. It can introduce substantial bias; comparison reports the nonlinear reconstruction, not just moment variance.

## 3. Direct known-covariance GLS with block normalization

For any known public PSD inverse covariance Q, write F=[D_1 X,...,D_K X], A=Q^(1/2)F, b=Q^(1/2)y. Then

    ||A||_F² <= Lx ||X||_F²,  Lx=||sum_k D_k Q D_k||op
    ||b||² <= Ly ||y||²,       Ly=||Q||op.

For Fourier, the first matrix is Q elementwise multiplied by B B^T. Normalize A and b by sqrt(Lx), sqrt(Ly). Their combined energy is <=R²; a joint isometric selected Gram/cross Gaussian has radius <=R². Decode with Gram SD R² Lx/sqrt(2 rho), ordinary cross-vector coordinate SD R² sqrt(Lx Ly)/(2 sqrt(rho)). This improves over naively using K||Q||op for both scales; not asserted sharp for the full whitened Gram. For Q=I, Lx=K,Ly=1; the selected cross-boosted projected strategy of section 1 is exactly the projection of this normalized direct baseline. For Q nonlocal, the Gram image may be richer, especially due to random-intercept correction; no Fourier diagonal-product projection used in the GLS comparator. Person-level shared institutional covariance requires separate stability analysis, not this independent-person bound.

## 4. Executed stronger comparison

Run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python selected.py. Seed 28017, T=32, q=5 (intercept, two within and two between columns), K=3,5,9, phi=.5,.85, n=128,512,2048, rho=.5,4, 16 datasets per configuration: 576 datasets, 36 configurations, 2880 private fits. True functions have harmonics 0,1,3, fixed across K; omitted integrated squared error .0625 for K=3,5 and zero for K=9. AR stationary marginal SD .5 and individual intercept SD .35. Whole-person combined R=3 sqrt(T), same scalar clipping applied to features including intercept and response. Thus exact target is clipped penalized fit; not a Gaussian likelihood after clipping. Public first-derivative penalty scaled by .005*n*T (frequency units, public reference n). Known Q is inverse of true shape R_phi+.49*11^T; the factor .25 is omitted since only shape matters, but the same numerical penalty is used for both criteria (not identical effective smoothing). All rho is spent on coefficient moments; no variance-component fitting, inference, or count release.

Four pooled strategies use shared standard noise draws on Gram/cross modes: projected dense, uniform product (same noise as first checkpoint after omitting unneeded coordinates), cross boosted with projected Gram, raw-optimal Gram with boosted cross. GLS uses independent noise and section 3 bound, true public covariance shape. All use the public matrix variance proxy floor with eta=.05. Independent test design of 256 persons per dataset; prediction targets conditional mean without outcome noise, no test clipping. Integrated errors use orthonormal full Fourier coefficient vector, perturbation compares to the corresponding nonprivate clipped penalized fit (OLS or GLS). Exact Fourier singular spectrum checked in every basis geometry.

Median of configuration-level mean ratios versus projected dense:

| Method | Integrated function error | Held-out mean prediction | Privacy perturbation |
|---|---:|---:|---:|
| Uniform product | .804006 | .832797 | .627800 |
| Cross boosted | .716887 | .776533 | .516757 |
| Raw-optimal Gram | .726790 | .761024 | .508088 |
| Direct known GLS | 2.385310 | 2.012465 | 2.608101 |

All three compressed pooled strategies win all 36 configurations on all three metrics. Known GLS wins 2/36 on each metric against projected dense. Its median integrated/prediction ratios against cross boosted pooled are 3.29875/2.59156. By K, integrated ratios 3.29875, 3.34404, 4.62034. GLS perturbation uses its own nonprivate reference so cross-model perturbation ratios are descriptive, not same-estimand error guarantees. No claim of uniform statistical dominance; a more efficient structured GLS release, different floor, smaller correlation, larger n, or other penalty may reverse results. In particular, this is not a negative result about GLS generally. Raw-optimal Gram is not uniformly preferable for integrated coefficient loss.

## 5. Further exact structural identities and next steps

The clipped design still has time-constant between/intercept columns A_i and zero-mean within columns W_i. For Q=I and Fourier B, the entire between/between Gram is I_K tensor T sum_i a_i a_i^T. For within/between cross blocks the constant mode vanishes; only nonconstant product modes survive. Between/response blocks require only K response projections. These identities further reduce the release and should be quotiented before optimizing precision. On the within domain, diagonal kernel leverage needs the actual centered constraint: for a symmetric kernel L, maximize on range(C), so C L C is the relevant operator. A sharper joint certificate with separate constant, within and response bounds is open; do not count savings in dimensions as automatic noise savings.

Review SUGGESTIONS and REVIEW_FRONTIER reread; XREV-021/026 are directly relevant to public workload weights and physical scaling. Share the projection/amplification argument with panel and time-series researchers (selected cross precision and exact lag/product quotient, not event-level geometry). No sibling edits. Next: derive a structured within/between quotient and occupancy-aware sensitivity, compare hybrid known GLS with compact projected residual autocovariances and private pilot GLS; evaluate smoothing selection, objective perturbation/local regression and public datasets. No production API, sampler, certified finite-precision DP, PR or issue. Results use synthetic data and NumPy noncryptographic RNG.
