# Constructor design: make_np_moments as the shared structured-moment boundary

2026-11-30. Concrete research design in response to the user's request for an updated make_np_moments that supports generalized regression, minimal complexity and maximum utility. This is a proposed internal constructor contract, not a new public API or implemented production refactor. Agents paused. Supersedes the underspecified constructor sketch in MINIMAL_MODEL_DESIGN; its exact temporal compression requirement remains controlling.

## 1. Audit of the actual source

Pinned opendp-models main:
- _moments/__init__.py 40fa0170ce1f88676362aa6be5ec811b9ffcdb37: make_np_moments accepts names in _BLOCKS, assumes ordinary rowwise fields with separate L2 domains, fixed/variable row metric, weights, optional public classes and one hard-coded pooled Gram. Builds a fixed encoded vector and decoder; _calibrate_encoded already correctly separates native Gaussian calibration.
- _moments/gaussian.py 78e6164a7325b7053a8edd3078603d2c4b01c0b8: make_encoding derives row geometry from named fields and makes precision factors; make_codec is substantially more general (named shapes, physical scales, symmetric vs rectangular blocks, batch/pooling, scalar factors). GaussianDecoder already implements ideal contrast covariance through the adjoint.
- _moments/_grouped.py f31260c72a3bc2dd452e9a2356ceefe369e659e1: separate constructor bypasses row geometry, uses same codec and encoded transformation, but hard-codes X/y and within/between combinations, including an augmented intermediate even for selected regression.
- _moments/_temporal.py 0a15900a3e81b511066e09dd2ec4b9d1657506e7: complete unique calendar windows expanded to rows; no compressed lag workload path.

The current code already has the right lower-level boundary. The problem is not calibration or the shape of the returned pair; it is that _BLOCKS, make_encoding and the row accumulator conflate the logical request, its physical representation, and its specific geometry. Extending _BLOCKS with a name for every model combination would preserve this problem. Extending the row geometry formula to every grouped/temporal request by fiat would be incorrect.

## 2. Recommended minimal internal design

Preserve make_np_moments(input_domain,input_metric,*,moments,encoding=None,...) and (transformation,decoder) for ordinary callers, including all legacy named fields and current precision defaults. Add an internal structured workload option, mutually exclusive with the legacy row arguments unless explicit translation is defined. Illustrative contract (names provisional):

    def make_np_moments(input_domain, input_metric, *,
                        moments=None, encoding=None,
                        classes=None, field="y", soft=False, pooled=(),
                        workload=None):
        # legacy calls lower to the existing row workload
        # a trusted workload builder validates public domain and metric
        plan = prepare_moments(input_domain, input_metric, ...)
        encode, decoder = make_codec(...plan.physical_layout...)
        # build encoder and bound together; not arbitrary user callbacks
        return make_encoded_transformation(
            plan.accumulate_then_encode(encode),
            plan.certified_map_for(encode), decoder.size
        ), decoder

This pseudocode is a contract sketch, not working Python. A prepared plan is merely an internal record of actual accumulation, physical blocks, normalization/precision and stability. It need not be a hierarchy of classes. Initially preserve existing functions and use one shared assembly helper; don't build a symbolic planner, search over model families or a new user-defined arbitrary callback API. In particular users cannot supply a purported sensitivity or choose an unproved factor by passing a function. The privacy-critical proof is attached to the actual encoded statistic, validated metric, field bounds, public layout, protected unit and public preprocessing. Every retained factor must be certified after any change to weights, pooling or physical quotient. No observed shape, sample Gram eigenvalue or private rank selects a strategy before accounting.

There are three conceptual parts; keep them separate without requiring three new interfaces:
1. A selected logical request: field pairs (left,right), mass/count and linear fields, with explicit observation geometry and normalizations. Repeated logical blocks, public constants, cross orientation and physical scales are known at construction. Do not expose an arbitrary dense K or tensor DSL; finite public supported geometry builders suffice. The legacy _BLOCKS names are adapters, not the general algebra.
2. Physical layout and accumulation: selected independent blocks (name, shape, symmetric flag, units, partition/pooled axes), fixed public logical decoder and adjoint for aliases and exact quotients. A direct compressed accumulator must compute these blocks without materializing an expanded logical Gram. Public known zero or constant coordinates are omitted. No full augmented Gram if only selected cross blocks are needed.
3. Certified joint encoding: keep small block/trace precision factors and actual change geometry paired with the layout. Use existing ordinary row geometry for row requests, grouped innovation or energy-simplex bounds for group requests, direct overlap/lag geometry for temporal requests. A mixed workload needs one joint bound on its concatenated encoded change, not parallel composition just because the blocks have different names. Separate accounting is available for truly separate releases when useful. Maintain actual input metric and valid map for all distances; don't assume fixed row count means fixed occupied group or slot count.

The existing make_codec can already pack distinct rectangular/symmetric blocks with separate units. Start by reusing it, and extend its scalar-coordinate selection and inverse/adjoint only for concrete consumers. A logical decoder can wrap the physical GaussianDecoder with a public linear/affine map L and transpose L*; no full covariance or full dense Gram required for variance of a contrast. For physical decoder D, Cov(c'z,d'z)=scale² <D*L*c,D*L*d>. For affine constants exclude their derivative. This includes repeated Toeplitz blocks, orientation, physical units, pooling, and literal intercept quotients. Preserve legacy NamedTuple outputs through adapters; a private moment result can contain compact named lag blocks, rather than eagerly reconstructing a full dense array. No privacy metric on decoded Python tuples.

## 3. Accumulation primitives and temporal requirement

Retain two mathematical accumulation families:
- Local selected sums, self-Grams, rectangular cross products with weights, including local lag-pair products indexed by public lag. Lag alignment is a bounded-input operation with explicit calendar/eligibility semantics, not a second noise backend.
- Group mass/sums/selected self and cross scatter, with within/between, pair and hierarchical finalizers. Weighted cross scatter uses S_ab=sum w x_a x_b', s_a=sum w x_a, s_b similarly, W_ab=S_ab-s_a s_b'/mass. Weighted distinct pairs need the diagonal of the actual weighted product (w_i² for two weight factors), not necessarily S_ab. No new generic pair-tuple abstraction. Recursive scalar elimination and exact covariance modes are selected group-finalization routes.

A lag schedule is a genuine necessary accumulation implementation, not just a postprocessing alias on a dense window Gram. For compatible complete zero-extended/periodic stationary workloads, retain C_h=sum_t u_t u_(t-h)' with full positive-lag orientation and svec(C_0). Exactly p d²+d(d+1)/2 coordinates; O(p d²) accumulator state and encoded dimension. For several fields use only the needed lag/field pairs; C_ab(-h)=C_ba(h)' under compatible common support, no general equality between C_ab(h) and C_ab(h)'. If p,d denote lag order and effective selected feature width, basis expansion increases that width or independent kernel span; do not promise the original d bound for arbitrary time-varying fields.

A concrete composition: first center each fixed-length trajectory by its own mean, then accumulate its zero-extended oriented lag blocks and pool over trajectories. This retains exact Toeplitz structure and O(p d²) coordinates for the *center-first zero-extended* objective, even with person fixed effects. It is not the same as centering a complete-window lag design or a dynamic-panel exogeneity guarantee. Whole-trajectory addition with ||Z||_F²<=T B² implies ||PZ||_F²<=T B²; Cauchy-Schwarz bounds every oriented lag Frobenius norm by T B², so the jointly weighted lag vector has radius <=T B² sqrt(sum w_h), or divide by T for publicly averaged moments. This is safe, not sharp; tighter centered-trajectory bounds may be worthwhile. Raw per-slot occupancy bounds do not automatically survive centering. For an endogenous temporal model, construct valid lagged instrument fields and selected oriented cross products; only retain symmetries justified by the actual domains/weights/support. The goal is expressivity with correct estimands, not automatic validity for all combinations.

For the current source's complete-window objective, independent boundary/missingness/clipping corrections may destroy exact Toeplitz identities. Preserve source behavior as the general fallback, plus the sharper direct overlap calibration on the narrower public complete-calendar domain already established in ALG-083/084. A boundary correction only counts as compression if it is itself accumulated/released with the claimed complexity. Do not release raw private endpoints to achieve a cheap nonlinear reconstruction without a privacy analysis. Structured O(p d²) accumulation and release are required where exact identities hold; decoder and solver complexity are separate and should also be optimized where feasible. See MINIMAL_MODEL_DESIGN §1a and TRAJECTORY_LAGS.

## 4. Workload examples and utility choices

All examples are conceptual builder outputs; not yet callable interfaces.

| Consumer | Selected physical moments | Geometry / reconstruction |
|---|---|---|
| OLS/ridge/sparse/multitask/reduced rank | XX, XY, optional sums/mass | exact existing row precision/floors; constraints after release |
| Fixed/between effects | selected within or between XX, XY | existing row-add or whole-unit group map; no YY |
| Ordinary/within IV | ZZ, ZX, ZY | existing full IV precision and factorized quadratic; omit ZZ only for justified alternate weighting |
| Known-variance hierarchical GLS | selected profiled XX, XY | recursive innovation bound or independent group normalization |
| Unknown nested covariance | three normalized mode Grams plus count, optional design contrasts | shared trace/count factor; compact exact population equations; exact likelihood only when beneficial |
| Balanced mixed effects | source within/between full Grams and count | preserve source physical reconstruction and exact ideal law |
| Structured AR/VAR | selected oriented lag blocks and necessary scalar moments | actual lag-specific geometry and structured solver |
| General calendar AR/VAR | selected complete-window Gram/cross | source fallback or sharper direct restricted map |
| Within-person reduced-rank IV | selected within ZZ, ZX, ZY | no new primitive, rank constraint is postprocessing |

The highest-utility representation is NOT always the one with fewest coordinates. Under isometric Gaussian noise a pure projection with unchanged radius preserves the retained contrast law and can lose statistically useful directions; it does not necessarily improve noise or fit. Prefer exact removal of redundancies, dropping unneeded *workloads* when the actual sensitivity improves, pooling before noise, actual coupled change sets and precision allocation that improves scientifically relevant contrasts. Source-specialization equal-law checks must retain source count treatment, normalization, physical repair order, and spectral/singular floors unless deliberately testing a new estimator. In source-known ordinary specialization select its better precision rather than a common worst-case bound.

For public linear workload q and encoder E, valid ideal scale Delta_E/sqrt(2rho), decoded covariance =Delta_E²/(2rho) (E'E)^-1 on retained coordinates (with fixed public decoder and identifiable subspace). This provides a common way to compare precision designs. A public target-loss Jacobian can justify a different allocation, but never calibrate a public factor using unaccounted private realized Gram or target. Direct pooled complement dominates the projected full-stratified Gaussian experiment under the previous conditions; exact quotient at equal radius preserves retained likelihood contrast law, not necessarily full reconstruction or fitted risk. There is no universal best covariance over all estimands or all data. Use strong source policies by default and new proved/calibrated policies only with matched empirical or analytic evidence. The proposed architecture enables that optimization; it does not establish globally optimal statistical utility.

## 5. Minimal migration and acceptance gates

1. Extract shared assembly of actual encoded transformation + decoder from current row and grouped constructors; no public API change. Keep legacy row _BLOCKS mapping and make_encoding defaults. Unit/equation/ideal-noise-law regression tests first, including count/weight, partition/pooled and intercept cases. Do not force existing estimators through a worse encoding merely to share code.
2. Parameterize grouped selected field-pair finalization and physical layout; adapt make_grouped_moments as a wrapper. Implement the tested within IV composition with existing source quadratic factorization; preserve fixed/between and balanced mixed-effect specializations. No general nested likelihood compiler.
3. Add a direct structured lag layout/accumulation path under an explicit compatible support contract. Test scalar/VAR oriented blocks, aliases, adjoint with repeated block coefficients, physical normalization, sensitivity contacts, and dimension scaling. Make failure to retain O(p d²) state and release for the compatible lag family a design regression. Separately retain source general-window fallback; explicit choice of statistical objective.
4. Only then introduce new composed estimator options once concrete examples expose missing pieces. Reuse shared stabilized quadratic/factorization and statistically specialized covariance/GMM fits; no generic raw-data optimizer.
5. Before native promotion, certify actual finite arithmetic, outward stability and native noise law on the implemented carrier; test actual source estimator and benchmark strong alternatives on matched privacy units, target, clipping, privacy and computational cost. Include failure/weak-ID/misspecified rank/non-Toeplitz cases. Report memory of physical accumulation/encoding separately from solver materialization; no claim that every fit takes O(p d²) time.

This is a proposed constructor-level implementation handoff for the user's design objective. No new code or experiment was executed in this clarification, and no production repository or sibling branch was modified. Existing scripts establish scoped ideal evidence, not maximum utility for all generalized models. Next work should implement the smallest research prototype of the common assembly and compressed lag representation, testing exact source law preservation and actual representation scaling before further abstractions.
