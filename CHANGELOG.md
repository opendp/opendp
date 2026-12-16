# OpenDP Changelog

This file documents the version history of OpenDP. The links on each version number will take you to a comparison showing the source changes from the previous version.

## [0.17.0](https://github.com/opendp/opendp/compare/v0.16.0...v0.17.0) - 2026-12-16

### Fix

- Harden truncation matching [#3270](https://github.com/opendp/opendp/pull/3270)
- Enforce permutation invariance in truncation [#3158](https://github.com/opendp/opendp/pull/3158)
- Permutation-invariant expr checker [#3155](https://github.com/opendp/opendp/pull/3155)
- Harden group-by construction [#3327](https://github.com/opendp/opendp/pull/3327)
- Reject non-utc datetime for iso_year and ordinal_day [#3361](https://github.com/opendp/opendp/pull/3361)
- Enforce r ffi ownership and callback lifetimes [#3176](https://github.com/opendp/opendp/pull/3176)
- Nullable in domains in mbi [#3288](https://github.com/opendp/opendp/pull/3288)
- Harden polars replace expr [#3214](https://github.com/opendp/opendp/pull/3214)
- Reject negative privacy filter budgets [#3287](https://github.com/opendp/opendp/pull/3287)
- Bind omitted context api arguments by parameter name [#3274](https://github.com/opendp/opendp/pull/3274)
- Address localized r memory bugs [#3175](https://github.com/opendp/opendp/pull/3175)
- Enforce python ffi ownership and callback lifetimes [#3177](https://github.com/opendp/opendp/pull/3177)
- Preflight polars plan deserialization [#3186](https://github.com/opendp/opendp/pull/3186)
- Compile polars tests with polars-ffi enabled [#3265](https://github.com/opendp/opendp/pull/3265)
- Onceframe csprng uniform permutation [#3240](https://github.com/opendp/opendp/pull/3240)
- Preserve logical dtypes through dataframe ffi [#3239](https://github.com/opendp/opendp/pull/3239)
- Canonicalize dsl options [#3216](https://github.com/opendp/opendp/pull/3216)
- Reject nested categorical private grouping keys [#3256](https://github.com/opendp/opendp/pull/3256)
- Shuffle noise-threshold outputs before building hashmap [#3232](https://github.com/opendp/opendp/pull/3232)
- Check cut input dtype [#3223](https://github.com/opendp/opendp/pull/3223)
- Account for changed group keys in max_groups privacy bound [#3189](https://github.com/opendp/opendp/pull/3189)
- Polars cast hardening [#3220](https://github.com/opendp/opendp/pull/3220)
- Disable polars cse for private releases [#3233](https://github.com/opendp/opendp/pull/3233)
- Lower visibility of `ibis` [#3169](https://github.com/opendp/opendp/pull/3169)
- Polars time hardening [#3225](https://github.com/opendp/opendp/pull/3225)
- Negative adaptive budget [#3245](https://github.com/opendp/opendp/pull/3245)
- Check num_columns descriptor in make_np_sum [#3188](https://github.com/opendp/opendp/pull/3188)
- Remove ordered metrics from polars [#3208](https://github.com/opendp/opendp/pull/3208)
- Require idealized numerics for sos and variance [#3190](https://github.com/opendp/opendp/pull/3190)
- Bounded nan membership [#3212](https://github.com/opendp/opendp/pull/3212)
- Prevent panic in make_resize on large sizes and small datasets [#3147](https://github.com/opendp/opendp/pull/3147)
- Require hbc for synthetic data extensions and table reuse [#3142](https://github.com/opendp/opendp/pull/3142)
- Synthetic data edge cases [#2839](https://github.com/opendp/opendp/pull/2839)
- Polars categorical and cut hardening [#3081](https://github.com/opendp/opendp/pull/3081)
- Replace population amplification combinator with helper [#3071](https://github.com/opendp/opendp/pull/3071)
- Opendp_derive documentation on docs.rs [#3131](https://github.com/opendp/opendp/pull/3131)
- Improve float edge case usability [#3132](https://github.com/opendp/opendp/pull/3132)
- Reject odd contribution bounds for fixed-size contexts [#3118](https://github.com/opendp/opendp/pull/3118)
- Avoid retaining private invocation arguments in python releases [#3107](https://github.com/opendp/opendp/pull/3107)
- Privacy accounting after failed adaptive invocations [#3116](https://github.com/opendp/opendp/pull/3116)
- Defensive copy on user access to descriptors [#3110](https://github.com/opendp/opendp/pull/3110)
- Remove deprecated dataframe and csv-string transformations [#3077](https://github.com/opendp/opendp/pull/3077)
- Preserve valid grouping metadata across select projections [#3102](https://github.com/opendp/opendp/pull/3102)
- Harden public key joins [#3097](https://github.com/opendp/opendp/pull/3097)
- Polars expression coerced dtype inference and fill nan domains [#3103](https://github.com/opendp/opendp/pull/3103)
- Bitvector randomized response leaks input length [#3079](https://github.com/opendp/opendp/pull/3079)
- Snapshot privacy-relevant mbi inputs [#3111](https://github.com/opendp/opendp/pull/3111)
- Reject unsafe polars datetime component extraction [#3099](https://github.com/opendp/opendp/pull/3099)
- Reject floating-point grouping keys in dp releases [#3115](https://github.com/opendp/opendp/pull/3115)
- Reject fallible polars exprs pow and qcut in stable group-by [#3096](https://github.com/opendp/opendp/pull/3096)
- Delete make_sized_bounded_covariance and associated domains [#3100](https://github.com/opendp/opendp/pull/3100)
- Respect pca replacement privacy budget [#3098](https://github.com/opendp/opendp/pull/3098)
- Rewrite make_np_clamp [#3074](https://github.com/opendp/opendp/pull/3074)
- Contribution bounds for computed grouping keys [#3087](https://github.com/opendp/opendp/pull/3087)
- Sscp validation for nonzero origins [#3028](https://github.com/opendp/opendp/pull/3028)
- Shuffle in resize [#3080](https://github.com/opendp/opendp/pull/3080)
- Reject infinite-width bounds in make_impute_uniform_float [#2988](https://github.com/opendp/opendp/pull/2988)
- Preserve l1 sensitivity for mbi selection [#3059](https://github.com/opendp/opendp/pull/3059)
- Constant-time geometric boundary case [#3089](https://github.com/opendp/opendp/pull/3089)
- Align thresholded noise releases with privacy accounting [#3058](https://github.com/opendp/opendp/pull/3058)
- B-ary tree stability and finite dtype handling [#3068](https://github.com/opendp/opendp/pull/3068)
- Correct theil-sen pairwise stability [#3046](https://github.com/opendp/opendp/pull/3046)
- Mark non-strict cast outputs nullable [#3049](https://github.com/opendp/opendp/pull/3049)
- Invalidate computed grouping margins and bounds on column changes [#3056](https://github.com/opendp/opendp/pull/3056)
- Polars binary operation cmp error/null descriptor [#3051](https://github.com/opendp/opendp/pull/3051)
- Uniform imputation with narrow floating bounds [#3088](https://github.com/opendp/opendp/pull/3088)
- Preserve filtered context through fill operations [#3054](https://github.com/opendp/opendp/pull/3054)
- Handle empty grouping keys in polars domain membership [#3053](https://github.com/opendp/opendp/pull/3053)
- Reject negative noise distance in additive noise mechanisms [#3007](https://github.com/opendp/opendp/pull/3007)
- Enforce full privacy budget when resolving queries in context api [#3075](https://github.com/opendp/opendp/pull/3075)
- Correct bingham rejection sampling acceptance ratio [#3067](https://github.com/opendp/opendp/pull/3067)
- Inverted covariance bounds [#3025](https://github.com/opendp/opendp/pull/3025)
- Reject ordered metric bounded conversion [#3078](https://github.com/opendp/opendp/pull/3078)
- Separate numpy csprng buffer reuse after fork [#3029](https://github.com/opendp/opendp/pull/3029)
- Account for symmetric changes in group length bounds [#3057](https://github.com/opendp/opendp/pull/3057)
- Preserve signed date physical dtype [#3052](https://github.com/opendp/opendp/pull/3052)
- Use f32 domain for polars float32 casts [#3048](https://github.com/opendp/opendp/pull/3048)
- Mbi update to >= 2 [#2993](https://github.com/opendp/opendp/pull/2993)

### Feat

- Add random permutation expression [#3154](https://github.com/opendp/opendp/pull/3154)
- Allow adaptive composition with zero queries [#3130](https://github.com/opendp/opendp/pull/3130)
- Distinguish finite overflow from other numerical errors [#3117](https://github.com/opendp/opendp/pull/3117)
- Sklearn api base class [#2843](https://github.com/opendp/opendp/pull/2843)
- Optional d_in at the constructor [#3095](https://github.com/opendp/opendp/pull/3095)
- Require `contrib` in `ibis.run_on_database` [#3033](https://github.com/opendp/opendp/pull/3033)

### Preserve

- The midpoint in bounded polars sums and means [#3357](https://github.com/opendp/opendp/pull/3357)

### Docs

- Add missing \contrib banner to cdp_delta proof [#3359](https://github.com/opendp/opendp/pull/3359)
- Update banner with links to summer program applications and the education wg survey [#3339](https://github.com/opendp/opendp/pull/3339)
- Cleanup and lower prominence for security@opendp.org [#3263](https://github.com/opendp/opendp/pull/3263)
- Remove dead links to oblivious and antigranular [#3172](https://github.com/opendp/opendp/pull/3172)
- Remove "theory" link from docs readme. tweak others. [#3042](https://github.com/opendp/opendp/pull/3042)
- Link to cookbook [#3011](https://github.com/opendp/opendp/pull/3011)
- Elevate docs warnings to errors [#3014](https://github.com/opendp/opendp/pull/3014)
- Update orphan cla page [#3062](https://github.com/opendp/opendp/pull/3062)
- V0.16 migration notes [#2998](https://github.com/opendp/opendp/pull/2998)

### Review

- Conservative_continuous_gaussian_tail_to_alpha [#2125](https://github.com/opendp/opendp/pull/2125)
- Conservative_discrete_laplacian_tail_to_alpha [#2124](https://github.com/opendp/opendp/pull/2124)
- Sample_uniform_ubig_below [#2119](https://github.com/opendp/opendp/pull/2119)
- Sample_uniform_uint_below [#2120](https://github.com/opendp/opendp/pull/2120)
- Sample_bernoulli_rational [#2112](https://github.com/opendp/opendp/pull/2112)

### Use

- Default regularization in the sklearn reference test [#3358](https://github.com/opendp/opendp/pull/3358)

### Ci

- Cache rust build outputs and python/r bindings [#3273](https://github.com/opendp/opendp/pull/3273)
- More tactical pre-commit placement [#3187](https://github.com/opendp/opendp/pull/3187)
- Remove gctorture and redundant cache [#3145](https://github.com/opendp/opendp/pull/3145)
- Ignore deprecation warning from vec removal [#3126](https://github.com/opendp/opendp/pull/3126)
- Add fuzzy df  [#3069](https://github.com/opendp/opendp/pull/3069)

### Chore

- Bump polars_to_ibis to v0.4.0 [#3323](https://github.com/opendp/opendp/pull/3323)
- Reduce python binary size by eliminating polars engine [#3139](https://github.com/opendp/opendp/pull/3139)
- Channel_tool.py works from anywhere in repo [#3171](https://github.com/opendp/opendp/pull/3171)
- Add an `[all]` extra [#3150](https://github.com/opendp/opendp/pull/3150)
- Remove opendp apis deprecated in 0.14.x and earlier [#3194](https://github.com/opendp/opendp/pull/3194)
- Defer core r vector deprecations [#3198](https://github.com/opendp/opendp/pull/3198)
- Fix deprecation warnings in rust build [#3193](https://github.com/opendp/opendp/pull/3193)
- Deprecate legacy vector transformations and aggregators [#3109](https://github.com/opendp/opendp/pull/3109)
- Remove deprecated methods and props on margin [#3065](https://github.com/opendp/opendp/pull/3065)
- Simplify, now that `add_note` is standard [#3009](https://github.com/opendp/opendp/pull/3009)
- Signed=true is now the default; warning message retained if none [#3066](https://github.com/opendp/opendp/pull/3066)
- Drop python 3.10 support [#2999](https://github.com/opendp/opendp/pull/2999)
- Remove a lot of trailing whitespace [#2986](https://github.com/opendp/opendp/pull/2986)
- Check precommits in ci [#2985](https://github.com/opendp/opendp/pull/2985)

### Maintenance

- Add macos-15 to build [#3250](https://github.com/opendp/opendp/pull/3250)
- Drop macos 14 build [#3230](https://github.com/opendp/opendp/pull/3230)
- Update changelog script [#3151](https://github.com/opendp/opendp/pull/3151)

### Update

- Links in .tex [#3122](https://github.com/opendp/opendp/pull/3122)

### Refactor

- Simplify vector sums and float error [#3090](https://github.com/opendp/opendp/pull/3090)
- Sklearn semantics and logisticregression updates [#2918](https://github.com/opendp/opendp/pull/2918)

### Add

- Dp logistic regression estimator extending dpestimator [#3113](https://github.com/opendp/opendp/pull/3113)

### Maintainance

- Remove line-end comments to fix build [#3045](https://github.com/opendp/opendp/pull/3045)

### Tests

- Add xfail test for impute with large bounds [#3034](https://github.com/opendp/opendp/pull/3034)

### Build

- Use midpoint and fixed rng seed for flaky test [#3002](https://github.com/opendp/opendp/pull/3002)

### Bug

- Resolve zero or empty input related errors for max and binary_search calls [#2978](https://github.com/opendp/opendp/pull/2978)


## [0.16.0](https://github.com/opendp/opendp/compare/v0.15.1...v0.16.0) - 2026-10-05

### Migration

This release adds signed counts. All counting operations (`dp.len`, expression `len`, `count`, `null_count`, and `n_unique`) now have an optional `signed` kwarg.
- Omitting `signed` (or passing `signed=None`) will maintain the previous behavior of clipping at zero, except there will also be a warning message that the default behavior will change in a future release.
- Using `signed=False` explicitly will clip results now and in the future, without a warning.
- Using `signed=True` will opt-in to the new behavior, and in a future release this will become the default.

With this release, users of AIM may experience a slowdown. This is the result of a bug fix, and doing the calculation correctly is unavoidably slower.

### Features

- Signed counts:
    - Deprecate unsigned defaults for counting queries [#2842](https://github.com/opendp/opendp/pull/2842)
    - Add signed in all count apis [#2840](https://github.com/opendp/opendp/pull/2840)
    - Support signed polars frame len via cast transformation [#2761](https://github.com/opendp/opendp/pull/2761)
- Add `ibis` extra to bring in `polars-to-ibis` [#2892](https://github.com/opendp/opendp/pull/2892)
- Model stable oneway marginals as linear constraints (synthetic data) [#2838](https://github.com/opendp/opendp/pull/2838)
- Support one-sided binary-search bounds [#2846](https://github.com/opendp/opendp/pull/2846)


### Docs


- Remove several theory notebooks that are now in the cookbook [#2914](https://github.com/opendp/opendp/pull/2914)
- Add troubleshooting page [#2917](https://github.com/opendp/opendp/pull/2917)
- Improve readability of getting-started [#2879](https://github.com/opendp/opendp/pull/2879)
- Consistent usage of "framework api" [#2895](https://github.com/opendp/opendp/pull/2895)
- Revise limitations page [#2897](https://github.com/opendp/opendp/pull/2897)
- Add example for lazyframequery [#2809](https://github.com/opendp/opendp/pull/2809)
- Move data loading discussion to previous page [#2808](https://github.com/opendp/opendp/pull/2808)
- Use feature listing rather than github discussion [#2810](https://github.com/opendp/opendp/pull/2810)
- Tweak scan_csv note [#2815](https://github.com/opendp/opendp/pull/2815)
- Remove references to `ignore_errors` [#2824](https://github.com/opendp/opendp/pull/2824)
- Explain trade-offs in data loading [#2581](https://github.com/opendp/opendp/pull/2581)
- Convert polars expression docs to rst [#2748](https://github.com/opendp/opendp/pull/2748)
- Add fix for python linking errors on mac [#2757](https://github.com/opendp/opendp/pull/2757)
- Add style guide [#2744](https://github.com/opendp/opendp/pull/2744)
- Add tab wrapping where missing [#2745](https://github.com/opendp/opendp/pull/2745)
- A simple contributing.md, and change the doc order [#2982](https://github.com/opendp/opendp/pull/2982)
- Typos and grammatical errors in essential-statistics [#2875](https://github.com/opendp/opendp/pull/2875)
- Typos in opendp commons block [#2784](https://github.com/opendp/opendp/pull/2784)
- URLs and links
    - Add known 403 urls [#2806](https://github.com/opendp/opendp/pull/2806)
    - Add link to new audits paper [#2795](https://github.com/opendp/opendp/pull/2795)
    - Change from slack invite link to contact email [#2877](https://github.com/opendp/opendp/pull/2877)
    - Prune lists-of-links [#2751](https://github.com/opendp/opendp/pull/2751)
    - Add slack url to the linkchecker ignore list [#2754](https://github.com/opendp/opendp/pull/2754)
    - Friendlier 404 page if it's a JS redirect [#2785](https://github.com/opendp/opendp/pull/2785)
    - Update learning urls [#2769](https://github.com/opendp/opendp/pull/2769)
    - Add linkchecker ignore for slack.com [#2729](https://github.com/opendp/opendp/pull/2729)
    - Update Christchurch call links [#2970](https://github.com/opendp/opendp/pull/2970)
- Banner updates
    - Update banner / fix dates in changelog [#2743](https://github.com/opendp/opendp/pull/2743)
    - Add community meeting banner [#2766](https://github.com/opendp/opendp/pull/2766)
    - Update banner to announce that CM is postponed [#2830](https://github.com/opendp/opendp/pull/2830)
    - Add Community Meeting announcement banner [#2956](https://github.com/opendp/opendp/pull/2956)

### Fix

- Update to latest dashu for improved rounding [#2801](https://github.com/opendp/opendp/pull/2801)
- Respect noisy max optimize argument [#2916](https://github.com/opendp/opendp/pull/2916)
- Clip counts before casting u32 to i32 in make_stable_marginals [#2837](https://github.com/opendp/opendp/pull/2837)
- Unbiased one way marginals in synthetic data generation [#2825](https://github.com/opendp/opendp/pull/2825)
- Allow test_subprocess to run from any dir [#2794](https://github.com/opendp/opendp/pull/2794)
- One_sided_pvalue arange for scipy.stats.binom.pmf off by one bug [#2758](https://github.com/opendp/opendp/pull/2758)
- Fix aim penalty penalize candidates by the expected error of the upcoming measure step [#2906](https://github.com/opendp/opendp/pull/2906)
- Use r_alloc on the remaining vectors to avoid gc cleanup of epsilons [#2901](https://github.com/opendp/opendp/pull/2901)
- Add alp fix and test for regression to scale.exp [#2805](https://github.com/opendp/opendp/pull/2805)
- Fix cdp delta and introduce rounding util for testing [#2820](https://github.com/opendp/opendp/pull/2820)
- Patch tail bounds exponent rounding [#2802](https://github.com/opendp/opendp/pull/2802)
- Add warning for large keys in opendp.extras.polars.with_keys [#2775](https://github.com/opendp/opendp/pull/2775)


### Chore and Maintenance

- Add cla exceptions notes [#2903](https://github.com/opendp/opendp/pull/2903)
- Prefix all smoke-test jobs with "ci-" [#2894](https://github.com/opendp/opendp/pull/2894)
- Remove codeowners [#2865](https://github.com/opendp/opendp/pull/2865)
- Disable r `unreachable_code_linter` [#2797](https://github.com/opendp/opendp/pull/2797)
- Prefix helper workflows with ".", to distinguish them from the main ones [#2755](https://github.com/opendp/opendp/pull/2755)
- Upgrade github actions [#2753](https://github.com/opendp/opendp/pull/2753)
- Fix importorskip clutter [#2967](https://github.com/opendp/opendp/pull/2967)
- Expand unit test coverage in test_convert and test_convert_extras [#2767](https://github.com/opendp/opendp/pull/2767)
- Precommit and formatting
    - Configure and document precommit  [#2828](https://github.com/opendp/opendp/pull/2828)
    - Replace flake8 with ruff [#2826](https://github.com/opendp/opendp/pull/2826)
    - Ruff: Format tests [#2984](https://github.com/opendp/opendp/pull/2984)
    - Ruff: Format docs directory [#2822](https://github.com/opendp/opendp/pull/2822)
    - Ruff format src (excluding extras) [#2878](https://github.com/opendp/opendp/pull/2878)
    - Ruff format extras [#2976](https://github.com/opendp/opendp/pull/2976)
    - Ruff format python psuedocode in rust directory [#2819](https://github.com/opendp/opendp/pull/2819)
    - Ruff format two top-level files [#2823](https://github.com/opendp/opendp/pull/2823)
    - Ruff format the test directory [#2816](https://github.com/opendp/opendp/pull/2816)
    - Ruff format tools [#2821](https://github.com/opendp/opendp/pull/2821)


### Build and CI

- Fix build errors due to numpy and dashu 06/21 releases [#2772](https://github.com/opendp/opendp/pull/2772)
- Enable compiler caching with sccache [#2770](https://github.com/opendp/opendp/pull/2770)
- Cache rust dependencies in ci [#2768](https://github.com/opendp/opendp/pull/2768)
- Add retries and internal consistency check for flaky mbi test [#2990](https://github.com/opendp/opendp/pull/2990)
- Minor doc related fix to avoid build failure from  09/28 rust release [#2979](https://github.com/opendp/opendp/pull/2979)
- Patch latex build fails for utf-8 and file name mismatch [#2908](https://github.com/opendp/opendp/pull/2908)

### Refactor

- Move polars accuracy implementation under polars/ + stub [#2779](https://github.com/opendp/opendp/pull/2779)

### Proof Review

- Sample_geometric_exp_fast [#2117](https://github.com/opendp/opendp/pull/2117)



## [0.15.1](https://github.com/opendp/opendp/compare/v0.15.0...v0.15.1) - 2026-05-28



### Fix

- Fix docs build: Multiversion conf.py was referencing invalid git state [#2731](https://github.com/opendp/opendp/pull/2731)
- Fix docs.rs build: Skip polars, for now [#2739](https://github.com/opendp/opendp/pull/2739)

### Docs

- Proof-initiation fixes [#2735](https://github.com/opendp/opendp/pull/2735)
- Remove WIP warning from readme [#2732](https://github.com/opendp/opendp/pull/2732)

### Maintenance

- Just run nightly once a week [#2726](https://github.com/opendp/opendp/pull/2726)



## [0.15.0](https://github.com/opendp/opendp/compare/v0.14.2...v0.15.0) - 2026-05-19


### Migration

The Polars and MBI dependencies have been upgraded.

There are a few changes in feature names to be aware of:
- To be more accurate, `floating-point` renamed to `idealized-numerics`.
- The separate `polars` and `ffi` features have been combined as `polars-ffi`.
- The `extension-module` feature has been removed.

### New features

- Rust binary search utilities [#472](https://github.com/opendp/opendp/pull/472)
- R plugin APIs [#2681](https://github.com/opendp/opendp/pull/2681)

### Improved functionality

- Optimize numpy vector FFI [#2697](https://github.com/opendp/opendp/pull/2697)
- Use `rand_priv_bytes` from SSL [#2717](https://github.com/opendp/opendp/pull/2717)


### Fixes and upgrades

#### Fixes

- Randomized response bitvec randomization was off-by-one [#2708](https://github.com/opendp/opendp/pull/2708)

#### Features and feature naming

- Rename `floating-point` to `idealized-numerics` to be more accurate [#2701](https://github.com/opendp/opendp/pull/2701)
- Create a single `polars-ffi` feature and remove `extension-module` [#2666](https://github.com/opendp/opendp/pull/2666)

#### Algorithms

- Re-normalize distance bounds before thresholding [#2696](https://github.com/opendp/opendp/pull/2696)
- Add missing `proven` annotations [#2698](https://github.com/opendp/opendp/pull/2698)
- Skip invalid Wald tests [#2670](https://github.com/opendp/opendp/pull/2670)

#### Build

- Fix R-universe build [#2678](https://github.com/opendp/opendp/pull/2678)
- Patch-free publish-able polars build [#2676](https://github.com/opendp/opendp/pull/2676)
- Set `pyo3_build_extension_module` in builds [#2672](https://github.com/opendp/opendp/pull/2672)

### Dependency upgrades

- Upgrade polars to 0.52 [#2642](https://github.com/opendp/opendp/pull/2642)
- Upgrade mbi to github hash for l2 loss and warning fixes [#2645](https://github.com/opendp/opendp/pull/2645)
- Use mbi 1.1.0 instead of git pin [#2674](https://github.com/opendp/opendp/pull/2674)


### Docs

#### Search and replace

- Rephrase "private" in docs [#2429](https://github.com/opendp/opendp/pull/2429)
- Replace "info@opendp.org" with "contact@opendp.org" [#2668](https://github.com/opendp/opendp/pull/2668)
- Replace "registry.oblivious" with "registry.opendp" [#2652](https://github.com/opendp/opendp/pull/2652)

#### Fill gaps

- Fill in migration notes back to v0.12 [#2541](https://github.com/opendp/opendp/pull/2541)
- Clarify commitments for OpenDP Commons [#2661](https://github.com/opendp/opendp/pull/2661)
- Add citations and utility/runtime information in Rust code [#2702](https://github.com/opendp/opendp/pull/2702)

#### Clean up

- Clean up measure/metric docs [#2659](https://github.com/opendp/opendp/pull/2659)
- Clean up release process notes [#2651](https://github.com/opendp/opendp/pull/2651)
- Update banner for email outage [#2650](https://github.com/opendp/opendp/pull/2650)
- Normalize `.tex` proof template [#2699](https://github.com/opendp/opendp/pull/2699)


### Git and Github

- Rewrite version tags to keep repo size small [#2680](https://github.com/opendp/opendp/pull/2680)
- Make "sync from upstream" the release workflow default [#2653](https://github.com/opendp/opendp/pull/2653)
- Remove unused `workflow_dispatch` [#2655](https://github.com/opendp/opendp/pull/2655)
- Add `.gitignore` for Lean  [#2712](https://github.com/opendp/opendp/pull/2712)
- At the start of the CLA process, ask to be added to team [#2667](https://github.com/opendp/opendp/pull/2667)
- Add missing cla-bot [#2695](https://github.com/opendp/opendp/pull/2695)


### Proofs

- Prove `make_np_sum` [#1316](https://github.com/opendp/opendp/pull/1316)



## [0.14.2](https://github.com/opendp/opendp/compare/v0.14.1...v0.14.2) - 2026-03-11


### Features

- Faster and simpler exponential mechanism [#2549](https://github.com/opendp/opendp/pull/2549)

### Fixes

- Additive noise sampler bias, statistical testing [#2639](https://github.com/opendp/opendp/pull/2639)
- Swap in numpy cumsum for deprecated sklearn function [#2589](https://github.com/opendp/opendp/pull/2589)
- Ffi for stable truncation transformations [#2557](https://github.com/opendp/opendp/pull/2557)

### Proof Reviews

- Make_count [#2122](https://github.com/opendp/opendp/pull/2122)
- Sample_bernoulli_exp [#2113](https://github.com/opendp/opendp/pull/2113)
- Sample_discrete_gaussian [#2115](https://github.com/opendp/opendp/pull/2115)
- Sample_geometric_exp_slow [#2118](https://github.com/opendp/opendp/pull/2118)

### Docs

- Group by -> group-by [#2636](https://github.com/opendp/opendp/pull/2636)
- Remove intern announcement from banner [#2624](https://github.com/opendp/opendp/pull/2624)
- Check formating of code samples in docs in smoke-tests, not just weekly [#2578](https://github.com/opendp/opendp/pull/2578)
- Mention "hierarchical queries" [#2584](https://github.com/opendp/opendp/pull/2584)
- Fix ordering of docs sections by adding indent [#2586](https://github.com/opendp/opendp/pull/2586)
- Add bounds estimation section [#2583](https://github.com/opendp/opendp/pull/2583)
- Add a redirect from old cla to current [#2591](https://github.com/opendp/opendp/pull/2591)
- Include job and internship announcement [#2593](https://github.com/opendp/opendp/pull/2593)
- Better formatting of api reference docs [#2546](https://github.com/opendp/opendp/pull/2546)
- Https for registry [#2582](https://github.com/opendp/opendp/pull/2582)
- Use tilde in rst [#2544](https://github.com/opendp/opendp/pull/2544)
- Clean up measurements index page [#2543](https://github.com/opendp/opendp/pull/2543)
- Update issue templates [#2538](https://github.com/opendp/opendp/pull/2538)
- Search and replace framework PDF URL [#2570](https://github.com/opendp/opendp/pull/2570)
- Update slack link; remove office hours [#2606](https://github.com/opendp/opendp/pull/2606)

### Maintenance

- To fix rdocs build, use action provided by pandoc to upgrade pandoc version [#2628](https://github.com/opendp/opendp/pull/2628) (Reverts: Disable llm-docs rdocs generation [#2608](https://github.com/opendp/opendp/pull/2608) and Downgrade pkgdown to work around "definition_lists is not supported for gfm" error [#2616](https://github.com/opendp/opendp/pull/2616))
- Swap macos 15 for 13 [#2597](https://github.com/opendp/opendp/pull/2597)
- Stub codeowners [#2566](https://github.com/opendp/opendp/pull/2566)
- Convert from namedtuples to dataclasses [#2623](https://github.com/opendp/opendp/pull/2623)
- Minor docs and test quality-of-life improvements [#2622](https://github.com/opendp/opendp/pull/2622)
- R Linting: turn off return_linter [#2576](https://github.com/opendp/opendp/pull/2576)

### Testing

- Ignore deprecation warning from transitive dependency [#2620](https://github.com/opendp/opendp/pull/2620)



## [0.14.1](https://github.com/opendp/opendp/compare/v0.14.0...v0.14.1) - 2025-09-16

### Migration

- If null or nan values are encountered, the default behavior is now to impute the mean of the upper and lower clipping bounds. Use `fill_null` and `fill_nan` if a different value would be appropriate.

### Fix

- Python/r -> rust api docs links [#2534](https://github.com/opendp/opendp/pull/2534)
- Binomialcnd link [#2518](https://github.com/opendp/opendp/pull/2518)
- Github ci syntax: only run the tests we need [#2506](https://github.com/opendp/opendp/pull/2506)

### Docs

- Make_alp_queryable [#2531](https://github.com/opendp/opendp/pull/2531)
- Noisy max mechanisms [#2525](https://github.com/opendp/opendp/pull/2525)
- Randomized response bitvec [#2533](https://github.com/opendp/opendp/pull/2533)
- Line wrapping in sythetic data code samples [#2500](https://github.com/opendp/opendp/pull/2500)

### Feature

- Add plugins for dp aggregators [#2473](https://github.com/opendp/opendp/pull/2473)

### Chore

- Last steps on v0.14.0 release [#2513](https://github.com/opendp/opendp/pull/2513)

## [0.14.0](https://github.com/opendp/opendp/compare/v0.13.0...v0.14.0) - 2025-09-08

### Migration

- Renamed compositor APIs:
    - `make_basic_composition` → `make_composition`
    - `make_sequential_composition` → `make_adaptive_composition`
- RNM Gumbel renaming and privacy measure parametrization:
    - `make_report_noisy_max_gumbel` → `make_noisy_max`
- `dp.polars.Margin` kwargs renamed:
    - `public_info` → `invariant`
    - `max_partition_length` → `max_length`
    - `max_num_partitions` → `max_groups`
- Other API Changes:
    - `make_private_quantile` is parametrized with `output_measure`
    - `make_laplace_threshold`: `input_metric` is now `L0PInfDistance`
    - `make_gaussian_threshold`: `input_metric` is now `L0PInfDistance`

### Feature

- New:
    - Synthesizer preprocessing and mst [#2406](https://github.com/opendp/opendp/pull/2406)
    - Add aim synthesizer for ordinal data [#2290](https://github.com/opendp/opendp/pull/2290)
    - Add make_noise constructors [#2459](https://github.com/opendp/opendp/pull/2459)
    - Extrinsic metric descriptor; lifeline simplification [#2458](https://github.com/opendp/opendp/pull/2458)
    - Make_noisy_top_k [#2220](https://github.com/opendp/opendp/pull/2220)
    - Add `dp.sklearn.linear_model.linearregression` [#2403](https://github.com/opendp/opendp/pull/2403)
    - Context api odometer/filter integration [#2384](https://github.com/opendp/opendp/pull/2384)
    - Odometer ffi [#678](https://github.com/opendp/opendp/pull/678)
    - Add `make_privacy_filter` [#2048](https://github.com/opendp/opendp/pull/2048)
    - Add `make_fully_adaptive_composition` [#676](https://github.com/opendp/opendp/pull/676)
    - Add `make_canonical_noise` [#1126](https://github.com/opendp/opendp/pull/1126)
    - Polars contribution bounding and sample/aggregate [#2318](https://github.com/opendp/opendp/pull/2318)
- Improvements:
    - Improve usability of randomized response mechanisms [#2383](https://github.com/opendp/opendp/pull/2383)
    - Add more info for the user in `max_partition_length` error message  [#2316](https://github.com/opendp/opendp/pull/2316)
    - Rename compositor apis [#2377](https://github.com/opendp/opendp/pull/2377)
    - If envvar is set, show more info in error [#2452](https://github.com/opendp/opendp/pull/2452)
    - Rewrite discrete noise mechanisms [#2134](https://github.com/opendp/opendp/pull/2134)

### Fix

- Always default to include inf in float domains [#2466](https://github.com/opendp/opendp/pull/2466)
- Interactive postprocessing under sequentiality constraint [#2450](https://github.com/opendp/opendp/pull/2450)
- Constanttimegeometric release build [#2380](https://github.com/opendp/opendp/pull/2380)
- Fix the release build [#2475](https://github.com/opendp/opendp/pull/2475)
- Comparison in `_make_eigenvector` [#2422](https://github.com/opendp/opendp/pull/2422)
- In rust, `compile_fail` -> `no_run` in two locations [#2394](https://github.com/opendp/opendp/pull/2394)

### Docs

- New content:
    - Update developer instructions to include mbi [#2489](https://github.com/opendp/opendp/pull/2489)
    - Contingency tables and synthetic data [#2460](https://github.com/opendp/opendp/pull/2460)
    - Bounds page in api user guide [#2436](https://github.com/opendp/opendp/pull/2436)
    - Add a next-steps page [#2462](https://github.com/opendp/opendp/pull/2462)
    - Simplify "assessing utility" [#2463](https://github.com/opendp/opendp/pull/2463)
    - Combinators and compositors docs reorganization [#2464](https://github.com/opendp/opendp/pull/2464)
    - Explain constructor lingo [#2405](https://github.com/opendp/opendp/pull/2405)
    - Update thiel-sen notebook [#2360](https://github.com/opendp/opendp/pull/2360)
    - Update differencing attack notebook [#2355](https://github.com/opendp/opendp/pull/2355)
    - Document exponential quantiles in the user guide [#2358](https://github.com/opendp/opendp/pull/2358)
    - Stats ToC in getting-started [#2494](https://github.com/opendp/opendp/pull/2494)
    - Fill in docstrings for namedtuple params [#2492](https://github.com/opendp/opendp/pull/2492)
    - Quantiles theory section [#1734](https://github.com/opendp/opendp/pull/1734)
- Links to outside resources:
    - Add dp-wizard link [#2413](https://github.com/opendp/opendp/pull/2413)
    - Link to deployments registry [#2415](https://github.com/opendp/opendp/pull/2415)
- Housekeeping:
    - Add link to pca source [#2389](https://github.com/opendp/opendp/pull/2389)
    - Fill in v0.13 deprecations [#2493](https://github.com/opendp/opendp/pull/2493)
    - Add missing docstring boilerplate in extras [#2487](https://github.com/opendp/opendp/pull/2487)
    - Fix linear regression link [#2488](https://github.com/opendp/opendp/pull/2488)
    - Format code samples [#2448](https://github.com/opendp/opendp/pull/2448)
    - Convert tabular data notebooks to rst [#2434](https://github.com/opendp/opendp/pull/2434)
    - Convert truncation docs to rst [#2433](https://github.com/opendp/opendp/pull/2433)
    - Js redirection for regression [#2404](https://github.com/opendp/opendp/pull/2404)
    - Remove orphan `noise` notebook [#2414](https://github.com/opendp/opendp/pull/2414)
    - Check that all notebook cells are executed in order [#2388](https://github.com/opendp/opendp/pull/2388)
    - Reformat MBI code blocks [#2479](https://github.com/opendp/opendp/pull/2479)
    - Make Markdown explicit in docs [#2399](https://github.com/opendp/opendp/pull/2399)
    - Fix link check [#2402](https://github.com/opendp/opendp/pull/2402)
    - Fix missing backticks [#2490](https://github.com/opendp/opendp/pull/2490)
    - Prefer empty lines in doctests [#2491](https://github.com/opendp/opendp/pull/2491)
    - Remove old, unneeded type comment [#2502](https://github.com/opendp/opendp/pull/2502)

### Prove

- Prove `make_expr_datetime_component` and `match_datetime_component` [#2159](https://github.com/opendp/opendp/pull/2159)
- Prove `make_expr_strptime` [#2156](https://github.com/opendp/opendp/pull/2156)
- Prove `make_private_group_by` [#2166](https://github.com/opendp/opendp/pull/2166)
- Prove `counting_query_stability_map` and `make_expr_count` [#2155](https://github.com/opendp/opendp/pull/2155)
- Prove `get_margin` and `find_min_covering` [#2153](https://github.com/opendp/opendp/pull/2153)
- Consolidate and prove discrete quantile scorer [#2357](https://github.com/opendp/opendp/pull/2357)

### Chore

- Version bumps:
    - Bump top supported python from 3.12 to 3.13 [#2412](https://github.com/opendp/opendp/pull/2412)
    - Upgrade last ci actions to python 3.13 [#2427](https://github.com/opendp/opendp/pull/2427)
    - Upgrade minimum python version to 3.10 [#2441](https://github.com/opendp/opendp/pull/2441)
    - Update polars to 0.50.0 [#2419](https://github.com/opendp/opendp/pull/2419)
- Other:
    - Reorder constructor args [#2449](https://github.com/opendp/opendp/pull/2449)
    - (re)move more examples documentation [#2353](https://github.com/opendp/opendp/pull/2353)
    - Flake8 should ignore tools venv [#2387](https://github.com/opendp/opendp/pull/2387)
    - Rename "member" to "_member" [#2392](https://github.com/opendp/opendp/pull/2392)


## [0.13.0](https://github.com/opendp/opendp/compare/v0.12.1...v0.13.0) - 2025-04-22

### Migration

- We now default to the assumption that NaN values exist in float data in all settings. You’ll notice that you now need to specify `nan=False` in atom domains, [even when building the Laplace or Gaussian measurements](https://docs.opendp.org/en/v0.13.0/api/user-guide/measurements/additive-noise-mechanisms.html#Distribution:-Laplace-vs.-Gaussian).
- The recommended format for margins in the Context API is now a list of margins containing group-by keys, instead of a dictionary of group-by keys and margins. An example of the new syntax [can be found here](https://docs.opendp.org/en/v0.13.0/api/user-guide/polars/gaussian-noise.html#Max-Partition-Contributions). This allows group-by keys to be arbitrary expressions.

### Feat

- Polars
    - array dtype [#2225](https://github.com/opendp/opendp/pull/2225)
    - replace [#2222](https://github.com/opendp/opendp/pull/2222)
    - select/with_columns postprocessors [#2210](https://github.com/opendp/opendp/pull/2210)
    - expressions in group_by context [#2209](https://github.com/opendp/opendp/pull/2209)
    - expression filtering [#2223](https://github.com/opendp/opendp/pull/2223)
    - enum dtype [#2224](https://github.com/opendp/opendp/pull/2224)
    - binary function expressions [#2307](https://github.com/opendp/opendp/pull/2307)
- Constructor registration in context api [#2343](https://github.com/opendp/opendp/pull/2343)
- Serialize query [#2253](https://github.com/opendp/opendp/pull/2253)
- Domain descriptor ffi [#2240](https://github.com/opendp/opendp/pull/2240)
- Add `make_private_quantile` [#2293](https://github.com/opendp/opendp/pull/2293)
- Add `make_fixed_approxdp_to_approxdp` [#1860](https://github.com/opendp/opendp/pull/1860)
- Show errors when binary search type inference fails [#2366](https://github.com/opendp/opendp/pull/2366)
- `member` is true or false, with a warning; expand serialization tests [#2265](https://github.com/opendp/opendp/pull/2265)

### Fix

- Privacy Impacting
    - Polars group by with explicit keys fill value [#2345](https://github.com/opendp/opendp/pull/2345)

- Always default to include nan in domains [#2288](https://github.com/opendp/opendp/pull/2288)
- Exception in pca constructor [#2368](https://github.com/opendp/opendp/pull/2368)
- Tighten imputer domain descriptors [#2362](https://github.com/opendp/opendp/pull/2362)
- Rust quantile schema mismatch [#2349](https://github.com/opendp/opendp/pull/2349)
- Openssl compilation in smoke-test [#2319](https://github.com/opendp/opendp/pull/2319)
- Nightly pypi invalid metadata [#2348](https://github.com/opendp/opendp/pull/2348)

### Docs

- Improve proof definition coverage [#2109](https://github.com/opendp/opendp/pull/2109)
- Add missing backticks [#2302](https://github.com/opendp/opendp/pull/2302)
- Add a note about tools to consider for param consistency checks [#2303](https://github.com/opendp/opendp/pull/2303)
- Add documentation on queryable [#2259](https://github.com/opendp/opendp/pull/2259)
- Update use case list [#2335](https://github.com/opendp/opendp/pull/2335)
- Fuzzy doctests [#2249](https://github.com/opendp/opendp/pull/2249)
- Better error message if bad margin [#2317](https://github.com/opendp/opendp/pull/2317)

### Chore

- Pep 639 compatibility [#2326](https://github.com/opendp/opendp/pull/2326)
- Rust 2024 edition [#2322](https://github.com/opendp/opendp/pull/2322)
- Update ubuntu in ci [#2304](https://github.com/opendp/opendp/pull/2304)
- Add pip upgrade to link checker [#2336](https://github.com/opendp/opendp/pull/2336)

### Deprecate

- Margins dict [#2299](https://github.com/opendp/opendp/pull/2299)


## [0.12.1](https://github.com/opendp/opendp/compare/v0.12.0...v0.12.1) - 2025-02-20



### Fix

- Replace _dependencies with lifelines [#2278](https://github.com/opendp/opendp/pull/2278)
- Compatibility with r lintr 3.2 [#2279](https://github.com/opendp/opendp/issues/2279)
- Make sure default `cargo test` also passes [#2275](https://github.com/opendp/opendp/pull/2275)
- Reported broken links [#2241](https://github.com/opendp/opendp/pull/2241)
- Docs.rs build [#2212](https://github.com/opendp/opendp/pull/2212)
- Two links [#2191](https://github.com/opendp/opendp/pull/2191)

### Testing

- Clean up ast tests [#2257](https://github.com/opendp/opendp/pull/2257)

### Docs

- Check for docstrings on classes [#2260](https://github.com/opendp/opendp/pull/2260)
- Add AST checks on the formatting of the docstring [#2267](https://github.com/opendp/opendp/pull/2267)
- Better 404 page + better docs links [#2252](https://github.com/opendp/opendp/pull/2252)
- Check that every parameter has a brief description [#2242](https://github.com/opendp/opendp/pull/2242)
- Checking docstrings, continued [#2182](https://github.com/opendp/opendp/pull/2182)
- Consistent lists of communication channels [#2227](https://github.com/opendp/opendp/pull/2227)
- Fix pca api docs [#2218](https://github.com/opendp/opendp/pull/2218)
- Update venv instructions with more descriptive names [#2197](https://github.com/opendp/opendp/pull/2197)
- Feedback links [#2154](https://github.com/opendp/opendp/pull/2154)
- Check for docstrings that are out of sync [#2181](https://github.com/opendp/opendp/pull/2181)
- Add Backticks around name [#2190](https://github.com/opendp/opendp/pull/2190)

### Feat

- Opendp object serialization [#2228](https://github.com/opendp/opendp/pull/2228)
- Simplify polars oo code [#2251](https://github.com/opendp/opendp/pull/2251)
- Polars select transformation [#2207](https://github.com/opendp/opendp/pull/2207)
- Example data in api [#2229](https://github.com/opendp/opendp/pull/2229)
- If randomgen is missing, prompt for scikit-learn [#2189](https://github.com/opendp/opendp/pull/2189)

### Dev

- update ubuntu to 22.04 [#2277](https://github.com/opendp/opendp/pull/2277)
- Warn about bare `print` [#2172](https://github.com/opendp/opendp/pull/2172)
- List -> sequence [#2177](https://github.com/opendp/opendp/pull/2177)


## [0.12.0](https://github.com/opendp/opendp/compare/v0.11.1...v0.12.0) - 2024-12-19

### Migration

Previously, OpenDP allowed arbitrary functions to be used as postprocessors. Unfortunately, postprocessors from an adversary could introduce vulnerabilities, for instance, reading from local files and releasing information in the clear. OpenDP now requires `honest-but-curious` to be enabled in order to build postprocessors from Python, and states necessary conditions for valid postprocessors.

Also:
- Replace `SMDCurve`, which represented the function ε(δ), with `PrivacyProfile`, which represents the function δ(ε).
- Remove argument for distance type on privacy measures: `max_divergence(T=float)` is now just `max_divergence()`


### Added

- Polars
    - 0.12 polish [#2199](https://github.com/opendp/opendp/pull/2199)
    - private grouping with explicit key sets [#2104](https://github.com/opendp/opendp/pull/2104)
    - add date and time components [#2097](https://github.com/opendp/opendp/pull/2097)
    - simplify SeriesDomain [#2158](https://github.com/opendp/opendp/pull/2158)
    - add strptime [#2096](https://github.com/opendp/opendp/pull/2096)
    - simplify ExprDomain [#2157](https://github.com/opendp/opendp/pull/2157)
    - add len, count, null_count, n_unique [#2095](https://github.com/opendp/opendp/pull/2095)
    - update honest-but-curious note on OnceFrame.lazy [#2093](https://github.com/opendp/opendp/pull/2093)
    - reuse margin descriptors [#2091](https://github.com/opendp/opendp/pull/2091)
    - error if string given as margin identifier [#2089](https://github.com/opendp/opendp/pull/2089)
    - proof definitions [#2087](https://github.com/opendp/opendp/pull/2087)
    - add to_physical transformation [#2004](https://github.com/opendp/opendp/pull/2004)
    - stable key release under approx-zCDP [#2009](https://github.com/opendp/opendp/pull/2009)
    - add cut transformation and categorical dtype [#2003](https://github.com/opendp/opendp/pull/2003)
    - add cast transformation [#1715](https://github.com/opendp/opendp/pull/1715)
    - Update to Polars Rust 0.44.2/Python 1.12.0 [#2144](https://github.com/opendp/opendp/pull/2144)
- `make_private_candidate_selection` (Rust) [#2126](https://github.com/opendp/opendp/pull/2126)
- measurement for private selection with known threshold [#1782](https://github.com/opendp/opendp/pull/1782)
- plugin FFI for privacy profiles [#2001](https://github.com/opendp/opendp/pull/2001)
- approximate zCDP [#2008](https://github.com/opendp/opendp/pull/2008)
- Renyi DP [#2027](https://github.com/opendp/opendp/pull/2027)
- Approximate privacy measure [#1768](https://github.com/opendp/opendp/pull/1768)
- Replace ε(δ) curve with δ(ε) curve [#1831](https://github.com/opendp/opendp/pull/1831)
- non-honest-but-curious plugin APIs [#2129](https://github.com/opendp/opendp/pull/2129)
- Testing
    - Cover `raise` statements [#2178](https://github.com/opendp/opendp/pull/2178)
    - tests of code generation [#1987](https://github.com/opendp/opendp/pull/1987)
    - checks on "except" lines for test coverage [#1867](https://github.com/opendp/opendp/pull/1867)
    - check for absolute links to docs.opendp.org [#1938](https://github.com/opendp/opendp/pull/1938)
    - Add xfail for mis-encoded CSV loading [#1983](https://github.com/opendp/opendp/pull/1983)
- Documentation
    - required features note [#2014](https://github.com/opendp/opendp/pull/2014)
    - warning on docs for older versions [#1986](https://github.com/opendp/opendp/pull/1986)
    - randomized bitvec example [#1966](https://github.com/opendp/opendp/pull/1966)
    - links for Title IX and Maintainer Notes [#2013](https://github.com/opendp/opendp/pull/2013)
    - Block older versions of docs [#2148](https://github.com/opendp/opendp/pull/2148)
    - quotes on pip install 'opendp[polars]' and others [#2138](https://github.com/opendp/opendp/pull/2138)
    - expand commentary on accuracy estimation in polars intro [#2088](https://github.com/opendp/opendp/pull/2088)
    - include Polars in docs.rs build [#1949](https://github.com/opendp/opendp/pull/1949)
    - disable ffi and partial features on docs.rs [#2086](https://github.com/opendp/opendp/pull/2086)
    - Check for honest-but-curious explanations [#2052](https://github.com/opendp/opendp/pull/2052)
    - Document supported polars methods [#2040](https://github.com/opendp/opendp/pull/2040)
- Proofs
    - prepare for proofwriting [#2041](https://github.com/opendp/opendp/pull/2041)


### Changed

- refactor PSRNs [#1568](https://github.com/opendp/opendp/pull/1568)
- rename SMDCurve to PrivacyProfile [#1999](https://github.com/opendp/opendp/pull/1999)
- remove generics from measures [#2007](https://github.com/opendp/opendp/pull/2007)
- update users list on docs homepage [#2175](https://github.com/opendp/opendp/pull/2175)
- update pysyft info [#2017](https://github.com/opendp/opendp/pull/2017)
- Christchurch Call to list of examples [#2147](https://github.com/opendp/opendp/pull/2147)
- dict -> MutableMapping [#2170](https://github.com/opendp/opendp/pull/2170)
- Add a couple more generated files to gitignore list [#2053](https://github.com/opendp/opendp/pull/2053)
- simplify sum traits [#2084](https://github.com/opendp/opendp/pull/2084)
- move from 2 checkboxes to one pulldown [#1381](https://github.com/opendp/opendp/pull/1381)
- unpin numpy dependency [#2056](https://github.com/opendp/opendp/pull/2056)
- make rust error messages more explicit [#1993](https://github.com/opendp/opendp/pull/1993)
- upgrade python dev dependencies [#1887](https://github.com/opendp/opendp/pull/1887)


### Deprecated
- deprecation notes on old dataframe functions [#1961](https://github.com/opendp/opendp/pull/1961)


### Removed
- sort postprocessor [#2092](https://github.com/opendp/opendp/pull/2092)


### Fixed

- set MACOSX_DEPLOYMENT_TARGET to fix nightly [#2202](https://github.com/opendp/opendp/pull/2202)
- Reposition version warning after page load [#2187](https://github.com/opendp/opendp/pull/2187)
- update discrete gaussian tail test [#2058](https://github.com/opendp/opendp/pull/2058)
- split_by_weights with floats [#2171](https://github.com/opendp/opendp/pull/2171)
- Link in paper is still 404, but the redirect after 5 seconds will now work [#2176](https://github.com/opendp/opendp/pull/2176)
- minimum version on randomgen [#2174](https://github.com/opendp/opendp/pull/2174)
- add check for null measurement [#1563](https://github.com/opendp/opendp/pull/1563)
- add "mailto" and "https" in code of conduct [#1963](https://github.com/opendp/opendp/pull/1963)
- add test for data loader error [#1906](https://github.com/opendp/opendp/pull/1906)
- add `opendp-derive` to `default_members` [#2015](https://github.com/opendp/opendp/pull/2015)
- add "--package" to "cargo publish" [#2010](https://github.com/opendp/opendp/pull/2010)
- CallbackFn segfault [#2168](https://github.com/opendp/opendp/pull/2168)
- coverage check in CI, RDP function FFI [#2150](https://github.com/opendp/opendp/pull/2150)
- nightly build [#2079](https://github.com/opendp/opendp/pull/2079)
- typos [#2161](https://github.com/opendp/opendp/pull/2161)
- R package maintenance [#2082](https://github.com/opendp/opendp/pull/2082)
- check max_changed_partitions at construction-time [#2059](https://github.com/opendp/opendp/pull/2059)
- don't try to latex-build deletion diffs [#2043](https://github.com/opendp/opendp/pull/2043)
- pick just one binary [#2026](https://github.com/opendp/opendp/pull/2026)
- exclude code snips from indexing [#2018](https://github.com/opendp/opendp/pull/2018)
- Resolve pandoc version warning [#1911](https://github.com/opendp/opendp/pull/1911)

### Security
- honest-but-curious function [#2130](https://github.com/opendp/opendp/pull/2130)
- controlled rounding for sub-sub-normals [#1998](https://github.com/opendp/opendp/pull/1998)

### Migration

- user-defined postprocessors are now "honest-but-curious" [#2130](https://github.com/opendp/opendp/pull/2130)
- Privacy profiles now take ε and return δ.
- All privacy measures are no longer generic over the distance type
    - Remove the `T=float` arguments
- `FixedSmoothedMaxDivergence<f64>` is now `Approximate<MaxDivergence>`
- rename SMDCurve to PrivacyProfile [#1999](https://github.com/opendp/opendp/pull/1999)


## [0.11.1](https://github.com/opendp/opendp/compare/v0.11.0...v0.11.1) - 2024-08-19

### Added

- Randomized response bitvec [#1279](https://github.com/opendp/opendp/pull/1279)
- Randomized response bitvec ffi [#1680](https://github.com/opendp/opendp/pull/1680)
- Proof for `make_randomized_response` [#1315](https://github.com/opendp/opendp/pull/1315)
- Polars:
    - Auto-calibrate noise scale in bounded-dp [#1943](https://github.com/opendp/opendp/pull/1943)
    - Rename accuracy to summarize [#1942](https://github.com/opendp/opendp/pull/1942)
    - Support means in accuracy utility [#1922](https://github.com/opendp/opendp/pull/1922)
- Docs:
    - Computing fundamental statistics notebook [#1834](https://github.com/opendp/opendp/pull/1834)
    - Polars groupby [#1836](https://github.com/opendp/opendp/pull/1836)
    - Pointer to list of features from api docs [#1931](https://github.com/opendp/opendp/pull/1931)
    - Documentation for python vs r cargo build [#1927](https://github.com/opendp/opendp/pull/1927)
    - Js redirect for getting-started [#1935](https://github.com/opendp/opendp/pull/1935)
    - Logo on readme [#1936](https://github.com/opendp/opendp/pull/1936)
    - Link to the new learning resources list, and to hands-on differential privacy [#1896](https://github.com/opendp/opendp/pull/1896)
    - Switch typical-workflow from old dataframe methods to just a vector of numbers [#1909](https://github.com/opendp/opendp/pull/1909)
    - Copy existing code-of-conduct [#1905](https://github.com/opendp/opendp/pull/1905)
    - Clean up old maintainer notes [#1879](https://github.com/opendp/opendp/pull/1879)
    - Remove unused todo files in docs [#1907](https://github.com/opendp/opendp/pull/1907)
- A script to help create changelog [#1672](https://github.com/opendp/opendp/pull/1672)

### Change

- Don't mask predicate error in binary search [#1956](https://github.com/opendp/opendp/pull/1956)

### Fix

- Nightly docs.rs build fails on shadowed generics [#1947](https://github.com/opendp/opendp/pull/1947)
- Infinite loop in data download [#1945](https://github.com/opendp/opendp/pull/1945)
- Fill in rust error message templates [#1917](https://github.com/opendp/opendp/pull/1917)
- `assert_feature` check [#1933](https://github.com/opendp/opendp/pull/1933)
- `master` to `main` in two notebooks [#1915](https://github.com/opendp/opendp/pull/1915)

### Migration

- rename `.accuracy` to `.summarize` in Polars Context queries




## [0.11.0](https://github.com/opendp/opendp/compare/v0.10.0...v0.11.0) - 2024-08-13

### Fixed

- Fix Windows install problem [#1779](https://github.com/opendp/opendp/pull/1779)
- R: Fix null pointer error [#1820](https://github.com/opendp/opendp/pull/1820)
- Fix Python freeze: Don't allow iteration over base classes [#1823](https://github.com/opendp/opendp/pull/1823)
- R: Fix docs build by using `stable` [#1894](https://github.com/opendp/opendp/pull/1894)

- URLs:
    - Update urls in docs to reflect new structure [#1692](https://github.com/opendp/opendp/pull/1692)
    - Links in pums-data-analysis [#1729](https://github.com/opendp/opendp/pull/1729)

### Added

- Polars:
    - Opendp_lib_path -> opendp_polars_lib_path [#1839](https://github.com/opendp/opendp/pull/1839)
    - Test pickle bombs [#1841](https://github.com/opendp/opendp/pull/1841)
    - Shuffle onceframe output [#1827](https://github.com/opendp/opendp/pull/1827)
    - Evenly allocate budget amongst queries, by default [#1825](https://github.com/opendp/opendp/pull/1825)
    - Nit error messages [#1824](https://github.com/opendp/opendp/pull/1824)
    - Emulate polars apis for type annotations [#1786](https://github.com/opendp/opendp/pull/1786)
    - Rewrite binary paths in polars plugins [#1785](https://github.com/opendp/opendp/pull/1785)
    - No kwargs in public apis [#1767](https://github.com/opendp/opendp/pull/1767)
    - Laplace thresholding for private key-sets [#1716](https://github.com/opendp/opendp/pull/1716)
    - Utility estimation [#1760](https://github.com/opendp/opendp/pull/1760)
    - Update Polars dependency to 1.1.0 [#1703](https://github.com/opendp/opendp/pull/1703)
    - Enable cutqcut [#1883](https://github.com/opendp/opendp/pull/1883)

- Testing:
    - Improved test coverage in generated code [#1656](https://github.com/opendp/opendp/pull/1656)
    - Improved test coverage in `typing.py` [#1652](https://github.com/opendp/opendp/pull/1652)
    - Treat test warnings as errors [#1727](https://github.com/opendp/opendp/pull/1727)

- Docs:
    - Noise mechanism comparison [#1735](https://github.com/opendp/opendp/pull/1735)
    - Features and env vars [#1815](https://github.com/opendp/opendp/pull/1815)
    - Revise tabular data index.rst [#1864](https://github.com/opendp/opendp/pull/1864)
    - Stub out getting-started/utility [#1797](https://github.com/opendp/opendp/pull/1797)
    - getting-started/stats [#1799](https://github.com/opendp/opendp/pull/1799)
    - Added dependencies for polars notebooks [#1855](https://github.com/opendp/opendp/pull/1855)
    - Partitioning with known and unknown lengths [#1845](https://github.com/opendp/opendp/pull/1845)
    - Add examples in Polars API docs [#1688](https://github.com/opendp/opendp/pull/1688)
    - Tabular data index.rst [#1812](https://github.com/opendp/opendp/pull/1812)
    - Plugin example with regression [#1770](https://github.com/opendp/opendp/pull/1770)

- misc:
    - `with_privacy` now passes `args` and `kwargs` [#1784](https://github.com/opendp/opendp/pull/1784)
    - More informative error message if python and rust polars versions don't match [#1695](https://github.com/opendp/opendp/pull/1695)
    - Include directory in error message if binary not found [#1886](https://github.com/opendp/opendp/pull/1886)

### Changed

- Typing:
    - Add release dtypes to ffi for atomdomain and optiondomain [#1705](https://github.com/opendp/opendp/pull/1705)
    - Remove `unknowntype` and instead immediately raise exception [#1694](https://github.com/opendp/opendp/pull/1694)
    - Cast int to float if needed in `py_to_c` [#1509](https://github.com/opendp/opendp/pull/1509)

- Introduce `extras` namespace
    - Rename `_extrinsics` to `extras` [#1452](https://github.com/opendp/opendp/pull/1452)
    - `dp.np_array2_domain` -> `dp.numpy.array2_domain` [#1861](https://github.com/opendp/opendp/pull/1861)
    - `polars` to `extras` [#1844](https://github.com/opendp/opendp/pull/1844)
    - Follow sklearn namespace precedents: `extras.sklearn.decomposition.PCA` [#1866](https://github.com/opendp/opendp/pull/1866)

- Docs:
    - On docs homepage, replace youtube link with Swiss FSO blog post [#1696](https://github.com/opendp/opendp/pull/1696)
    - Standardize notation for neighboring data sets [#1319](https://github.com/opendp/opendp/pull/1319)
    - Document API layers [#1800](https://github.com/opendp/opendp/pull/1800)
    - Update release process notes [#1817](https://github.com/opendp/opendp/pull/1817)
    - Notebooks without images or wget to RST [#1700](https://github.com/opendp/opendp/pull/1700)
    - Improved explanation of `honest-but-curious` [#1810](https://github.com/opendp/opendp/pull/1810),  [#1730](https://github.com/opendp/opendp/pull/1730)
    - Remove epsilon/delta units in docs [#1822](https://github.com/opendp/opendp/pull/1822)

Testing:
    - Enable all features at start of test run [#1858](https://github.com/opendp/opendp/pull/1858)

### Removed

- Remove references to Binder [#1877](https://github.com/opendp/opendp/pull/1877)
- Remove old dataframe docs from API User Guide [#1875](https://github.com/opendp/opendp/pull/1875)
- gitignore the generated bindings [#1430](https://github.com/opendp/opendp/pull/1430)
    - Update bindings in release channels [#1856](https://github.com/opendp/opendp/pull/1856)
    - Build python bindings before weeks-doc-check [#1847](https://github.com/opendp/opendp/pull/1847)


### Migration

- Changed to product ordering for tuples, which breaks `binary_search_param` for `make_laplace_threshold`
    - Updated parameter calibration code [can be found here](https://docs.opendp.org/en/v0.11.0/getting-started/examples/histograms.html#Private-histogram-via-make_count_by-and-make_laplace_threshold)
- renamed `dp.np_array2_domain` to `dp.numpy.array2_domain`
- moved Numpy `dp.np_*` methods to `dp.numpy.np_*`
- moved SciKit-Learn `dp.sklearn.PCA` to `dp.sklearn.decomposition.PCA`
- moved `dp.Margin` to `dp.polars.Margin`


## [0.10.0](https://github.com/opendp/opendp/compare/v0.9.2...v0.10.0) - 2024-06-20

### Added

- Polars:
    - add `make_private_quantile_expr` [#908](https://github.com/opendp/opendp/pull/908)
    - bounded-DP mean via postprocessing [#890](https://github.com/opendp/opendp/pull/890)
    - add `make_expr_laplace` [#829](https://github.com/opendp/opendp/pull/829)
    - add `make_expr_sum` [#819](https://github.com/opendp/opendp/pull/819)
    - add `make_expr_clip` [#868](https://github.com/opendp/opendp/pull/868)
    - add `make_private_aggregate` [#847](https://github.com/opendp/opendp/pull/847)
    - initial LazyFrame and Expr parsers [#1454](https://github.com/opendp/opendp/pull/1454)
    - add `ExprDomain` [#795](https://github.com/opendp/opendp/pull/795)
    - `lazyframe_domain` ffi [#769](https://github.com/opendp/opendp/pull/769)
    - `series_domain` ffi [#767](https://github.com/opendp/opendp/pull/767)
    - add `FrameDomain` [#765](https://github.com/opendp/opendp/pull/765)
    - add `SeriesDomain` [#763](https://github.com/opendp/opendp/pull/763)
    - add `make_expr_col` [#797](https://github.com/opendp/opendp/pull/797)
    - add `OnceFrame` [#1602](https://github.com/opendp/opendp/pull/1602)
    - And context api integration [#1604](https://github.com/opendp/opendp/pull/1604)
    - Separate public module [#1597](https://github.com/opendp/opendp/pull/1597)
    - Add gaussian, generalize laplace [#1596](https://github.com/opendp/opendp/pull/1596)
    - Alias [#1591](https://github.com/opendp/opendp/pull/1591)
    - Add horizontal stack [#1676](https://github.com/opendp/opendp/pull/1676)
    - Filter [#1534](https://github.com/opendp/opendp/pull/1534)
    - Boolean binary operations [#1600](https://github.com/opendp/opendp/pull/1600)
    - Select measurement [#1539](https://github.com/opendp/opendp/pull/1539)
    - Length transformation [#1540](https://github.com/opendp/opendp/pull/1540)
    - Boolean functions [#1586](https://github.com/opendp/opendp/pull/1586)
    - Fill_nan [#1590](https://github.com/opendp/opendp/pull/1590)
    - Fill_null [#1584](https://github.com/opendp/opendp/pull/1584)
    - Literal transformation [#1542](https://github.com/opendp/opendp/pull/1542)
    - Quantile postprocessing [#1498](https://github.com/opendp/opendp/pull/1498)
    - Add `make_expr_report_noisy_max_gumbel` [#1479](https://github.com/opendp/opendp/pull/1479)
    - Onceframe [#1602](https://github.com/opendp/opendp/pull/1602)
- Usability:
    - Steer users in the right direction if they try to call a domain descriptor [#1512](https://github.com/opendp/opendp/pull/1512)
    - Warn if large priv loss [#1457](https://github.com/opendp/opendp/pull/1457)
    - xfail usability tests [#1465](https://github.com/opendp/opendp/pull/1465)
    - Measure `__str__` -> `__repr__` [#1401](https://github.com/opendp/opendp/pull/1401)
    - Runtime error if non-function is passed to `new_function` [#1355](https://github.com/opendp/opendp/pull/1355)
    - Error if missing `arg` param on measurement in R [#1559](https://github.com/opendp/opendp/pull/1559)
    - Specialized message for mismatched domain [#1511](https://github.com/opendp/opendp/pull/1511)
- Python testing, linting, and typing:
    - Call mypy and flake8 as subprocesses from pytest [#1359](https://github.com/opendp/opendp/pull/1359)
    - More Python typing on context module [#1472](https://github.com/opendp/opendp/pull/1472)
    - Require explicit imports [#1220](https://github.com/opendp/opendp/pull/1220)
    - Use isinstance where appropriate [#1221](https://github.com/opendp/opendp/pull/1221)
    - Fix unneeded f-strings [#1217](https://github.com/opendp/opendp/pull/1217)
    - Leave only the ignores that we actually need [#1219](https://github.com/opendp/opendp/pull/1219)
    - No more bare `except` [#1303](https://github.com/opendp/opendp/pull/1303)
    - Fix masked mypy errors [#1265](https://github.com/opendp/opendp/pull/1265)
    - Fix the flake8 warnings that really need it [#1261](https://github.com/opendp/opendp/pull/1261)
    - Remove `Any` from generated python [#1507](https://github.com/opendp/opendp/pull/1507)
    - Python typing: float implies int [#1486](https://github.com/opendp/opendp/pull/1486)
    - Fix return signature on `loss_of` [#1524](https://github.com/opendp/opendp/pull/1524)
    - Improved test coverage and typing:
        - `_convert.py` [#1645](https://github.com/opendp/opendp/pull/1645)
        - `_lib.py` [#1646](https://github.com/opendp/opendp/pull/1646)
        - `context.py` [#1648](https://github.com/opendp/opendp/pull/1648)
        - `mod.py` [#1649](https://github.com/opendp/opendp/pull/1649)
    - Confirm python coverage ran [#1633](https://github.com/opendp/opendp/pull/1633)
- Sphinx docs and examples:
    - Grouping columns example [#1508](https://github.com/opendp/opendp/pull/1508)
    - Python measurement examples [#1550](https://github.com/opendp/opendp/pull/1550)
    - Use `import opendp.prelude as dp` in docs [#1442](https://github.com/opendp/opendp/pull/1442)
    - Add link to Reference page [#1297](https://github.com/opendp/opendp/pull/1297)
    - Python and R examples in tabs on quickstart (just CI) [#1262](https://github.com/opendp/opendp/pull/1262)
    - link to language specific docs [#1516](https://github.com/opendp/opendp/pull/1516)
    - Python example in API docs proposal [#1439](https://github.com/opendp/opendp/pull/1439)
    - links between user guide and api reference [#1458](https://github.com/opendp/opendp/pull/1458)
    - Update introductory paragraph, remove last outdated section [#1446](https://github.com/opendp/opendp/pull/1446)
    - API ToC just down to modules [#1447](https://github.com/opendp/opendp/pull/1447)
    - Enhance context docs [#1386](https://github.com/opendp/opendp/pull/1386)
    - parallel directory for ancillary doc files [#1371](https://github.com/opendp/opendp/pull/1371)
    - use sphinx-design; avoid raw html [#1351](https://github.com/opendp/opendp/pull/1351)
    - List production applications [#1352](https://github.com/opendp/opendp/pull/1352)
    - Update 404 template [#1354](https://github.com/opendp/opendp/pull/1354)
    - Documentation reorg [#1177](https://github.com/opendp/opendp/pull/1177)
    - Use appropriate shell syntax in notebook examples [#1406](https://github.com/opendp/opendp/pull/1406)
    - In Python API docs, use the same examples for `make` and `then` [#1576](https://github.com/opendp/opendp/pull/1576) [#1575](https://github.com/opendp/opendp/pull/1575)
    - Update "who's using OpenDP" section [#1661](https://github.com/opendp/opendp/pull/1661)
    - Update links to match new docs structure [#1638](https://github.com/opendp/opendp/pull/1638)
    - Misc. copy-edits on the API User Guide [#1659](https://github.com/opendp/opendp/pull/1659)
    - Upgrade pydata theme for search snippets [#1640](https://github.com/opendp/opendp/pull/1640)
    - Update for "who's using opendp" section  #1593 [#1661](https://github.com/opendp/opendp/pull/1661)
    - Update links to match new docs structure [#1638](https://github.com/opendp/opendp/pull/1638)
- R docs and linting:
    - R examples in docs via stand-alone files [#1494](https://github.com/opendp/opendp/pull/1494)
    - Fix r-doc comment with missing closing tag [#1493](https://github.com/opendp/opendp/pull/1493)
    - Add R example to "typical workflow" [#1466](https://github.com/opendp/opendp/pull/1466)
    - One measurement example for R [#1557](https://github.com/opendp/opendp/pull/1557)
    - R favicons [#1298](https://github.com/opendp/opendp/pull/1298)
    - A concept on every R function, so the page is better organized [#1299](https://github.com/opendp/opendp/pull/1299)
    - R doc README [#1247](https://github.com/opendp/opendp/pull/1247)
    - Tidy up R docs header [#1246](https://github.com/opendp/opendp/pull/1246)
    - Make the dependency on r-docs explicit... at the cost of slowing down the docs build [#1248](https://github.com/opendp/opendp/pull/1248)
    - Subheadings in R docs [#1245](https://github.com/opendp/opendp/pull/1245)
    - Do not generate NEWS.md [#1302](https://github.com/opendp/opendp/pull/1302)
    - R linting [#1344](https://github.com/opendp/opendp/pull/1344) [#1408](https://github.com/opendp/opendp/pull/1408)

### Changed

- Renaming:
    - In a handful of locations, change "udf" to "plugin" [#1528](https://github.com/opendp/opendp/pull/1528)
    - rename `TotalOrd` trait to `ProductOrd` [#1362](https://github.com/opendp/opendp/pull/1362)
- Mechanisms:
    - Implement partition distance [#1167](https://github.com/opendp/opendp/pull/1167)
    - Refactor output perturbation mechanisms [#1318](https://github.com/opendp/opendp/pull/1318)
    - Break apart bernoulli sampler traits, add constant-time impl [#1325](https://github.com/opendp/opendp/pull/1325)
- Developer docs and comments:
    - For Rust example in getting-started docs, use normal `cargo run` rather than trying to run as script with nightly [#1612](https://github.com/opendp/opendp/pull/1612)
    - Devs should install all optional dependencies [#1522](https://github.com/opendp/opendp/pull/1522)
    - Explain docs build in each target language [#1499](https://github.com/opendp/opendp/pull/1499)
    - Update LICENSE [#1455](https://github.com/opendp/opendp/pull/1455)
    - Update and fix typos on dev instructions [#1231](https://github.com/opendp/opendp/pull/1231)
    - Explain relationship between `bindings` and `derive` [#1229](https://github.com/opendp/opendp/pull/1229)
    - Consolidate tools requirements [#1444](https://github.com/opendp/opendp/pull/1444)
    - Add a badge for docs.rs [#1435](https://github.com/opendp/opendp/pull/1435)
    - Explain extra installs for R / Add "is" on homepage [#1448](https://github.com/opendp/opendp/pull/1448)
    - Explain that R install does not require pre-compiled code [#1423](https://github.com/opendp/opendp/pull/1423)
    - Just add a note to explain duplication [#1484](https://github.com/opendp/opendp/pull/1484)
- CI and utilities:
    - util script for RST to NB [#1483](https://github.com/opendp/opendp/pull/1483)
    - replace list of "rm" with "git clean" [#1301](https://github.com/opendp/opendp/pull/1301)
    - manylinux2014 -> manylinux_2_24 [#1268](https://github.com/opendp/opendp/pull/1268)
    - Now if "stable" and "dry-run" are selected, will append "-dev" [#1267](https://github.com/opendp/opendp/pull/1267)
    - Upgrade github actions [#1378](https://github.com/opendp/opendp/pull/1378)
    - Minimal cargo test [#1356](https://github.com/opendp/opendp/pull/1356)
    - Add `number_of_spaces` param to `indent` [#1368](https://github.com/opendp/opendp/pull/1368)
    - LaTeX cache, temp, and output files [#1361](https://github.com/opendp/opendp/pull/1361)
    - Speed up smoke-test, mostly by no longer freeing disk space [#1579](https://github.com/opendp/opendp/pull/1579)
    - Package Python with cibuildwheel and setuptools-rust [#1519](https://github.com/opendp/opendp/pull/1519)
    - Move Rust tests to standalone files [#1533](https://github.com/opendp/opendp/pull/1533) [#1548](https://github.com/opendp/opendp/pull/1548)
    - For consistency and simplicity, use `--all-features` [#1526](https://github.com/opendp/opendp/pull/1526)
        - Follow-up with separate builds in smoke-test to fix R/Polars CI [#1515](https://github.com/opendp/opendp/pull/1515)
    - Test coverage and typing in  _convert.py [#1645](https://github.com/opendp/opendp/pull/1645)
    - Test coverage in _lib.py [#1646](https://github.com/opendp/opendp/pull/1646)
    - Test coverage in `context.py` [#1648](https://github.com/opendp/opendp/pull/1648)
    - Test coverage in `mod.py` [#1649](https://github.com/opendp/opendp/pull/1649)
    - Confirm Python coverage ran [#1633](https://github.com/opendp/opendp/pull/1633)
- Minimum Python version:
    - Use features of Python 3.9 [#1558](https://github.com/opendp/opendp/pull/1558)
    - 3.8 -> 3.12 in CI (except for smoke-test) [#1398](https://github.com/opendp/opendp/pull/1398)

### Removed

- Remove build_tool.py [#1300](https://github.com/opendp/opendp/pull/1300)
- Remove sphinx doctest tags [#1450](https://github.com/opendp/opendp/pull/1450)
- Remove `dead_code` markers that do not cause warnings in IDE [#1380](https://github.com/opendp/opendp/pull/1380)
- Remove putting-it-together.rst, and move its diagram [#1353](https://github.com/opendp/opendp/pull/1353)
- Remove `@versioned` from generated code [#1263](https://github.com/opendp/opendp/pull/1263)
- Fix Rust build warning by removing reference to `poly` [#1226](https://github.com/opendp/opendp/pull/1226)

### Fixed

- CI
    - Cancel old smoke-test CI runs [#1566](https://github.com/opendp/opendp/pull/1566)
    - In CI, reverse ternary, so it is not confused by false-y empty string [#1249](https://github.com/opendp/opendp/pull/1249)
    - Fix nightly docs build [#1464](https://github.com/opendp/opendp/pull/1464)
    - Remove check from nightly, so it only calls release [#1417](https://github.com/opendp/opendp/pull/1417)
    - Fix nightly by checking `inputs.fake` on each [#1350](https://github.com/opendp/opendp/pull/1350)
    - Fix weekly-doc-check [#1429](https://github.com/opendp/opendp/pull/1429)
    - When publishing, pip cache's post-setup fails [#1686](https://github.com/opendp/opendp/pull/1686)
- Python
    - Regenerate python code to include example [#1615](https://github.com/opendp/opendp/pull/1615)
    - Add `get_np_csprng` wrapper function, so we can remove the last `skipif` [#1562](https://github.com/opendp/opendp/pull/1562)
    - Replace datetime.now() with constant: Previously, tests would only pass within a certain date range [#1561](https://github.com/opendp/opendp/pull/1561)
    - Fix split_by_weights [#1456](https://github.com/opendp/opendp/pull/1456)
    - Address numpy test failures [#1348](https://github.com/opendp/opendp/pull/1348)
    - Add setuptools to requirements [#1415](https://github.com/opendp/opendp/pull/1415)
    - Add setuptools, fix nightly? [#1427](https://github.com/opendp/opendp/pull/1427)
    - Fix subcontext metric space [#1443](https://github.com/opendp/opendp/pull/1443)
    - Bound Numpy version to 1.x [#1682](https://github.com/opendp/opendp/pull/1682)
    - Misc copy-edits on the api user guide [#1659](https://github.com/opendp/opendp/pull/1659)
    - Upgrade Pydata theme for search snippets [#1640](https://github.com/opendp/opendp/pull/1640)
- Rust
    - For generate_header `def` and `use`, change feature from `ffi` to `bindings` [#1434](https://github.com/opendp/opendp/pull/1434)
    - Avoid panic in ALP histogram [#1240](https://github.com/opendp/opendp/pull/1240)
- R
    - Resolve R warning when calling Rf_error in C [#1536](https://github.com/opendp/opendp/pull/1536)
    - R-docs artifact: We were uploading r-docs with v2, downloading with v4 [#1480](https://github.com/opendp/opendp/pull/1480)
    - delete duplicate def of `parse_or_infer` [#1475](https://github.com/opendp/opendp/pull/1475)
    - Fix erratic R linting errors [#1402](https://github.com/opendp/opendp/pull/1402)
    - Generated changes to R conf [#1252](https://github.com/opendp/opendp/pull/1252)
    - Error on warning from devtools::check [#1253](https://github.com/opendp/opendp/pull/1253)
    - Patch R docs build failure on ci [#1669](https://github.com/opendp/opendp/pull/1669)


## [0.9.2](https://github.com/opendp/opendp/compare/v0.9.1...v0.9.2) - 2024-02-08

### Fixed
- Ignore nitpicky Sphinx warnings on old library versions [#1218](https://github.com/opendp/opendp/pull/1218)

## [0.9.1](https://github.com/opendp/opendp/compare/v0.9.0...v0.9.1) - 2024-02-07

### Fixed
- Fix CI for GitHub release [#1215](https://github.com/opendp/opendp/pull/1215)

## [0.9.0](https://github.com/opendp/opendp/compare/v0.8.0...v0.9.0) - 2024-02-07

### Added
- R language bindings [#679](https://github.com/opendp/opendp/pull/679)
    - All library functionality is available, except for defining your own library primitives in R code
- New transformations/measurements
    - DP PCA [#1045](https://github.com/opendp/opendp/pull/1045)
    - Exponential mechanism via `make_report_noisy_max_gumbel` [#704](https://github.com/opendp/opendp/pull/704)
    - Quantile scoring transformation `make_quantile_score_candidates` [#702](https://github.com/opendp/opendp/pull/702)
    - `make_alp_queryable` may now be used from Python [#747](https://github.com/opendp/opendp/pull/747)
    - All compositors now allow concurrent composition of interactive measurements [#958](https://github.com/opendp/opendp/pull/958)
- Expanded functionality of user-defined library primitives
    - Define your own domains, metrics and measures from Python [#871](https://github.com/opendp/opendp/pull/871) [#873](https://github.com/opendp/opendp/pull/873)
    - Domains may carry arbitrary descriptors [#1044](https://github.com/opendp/opendp/pull/1044)
    - Construct your own queryables from Python [#870](https://github.com/opendp/opendp/pull/870)
- Proofs from Vicki Xu, Hanwen Zhang, Zachary Ratliff and Michael Shoemate
    - `make_randomized_response_bool` [#490](https://github.com/opendp/opendp/pull/490)
    - `SampleBernoulli` [#496](https://github.com/opendp/opendp/pull/496)
    - `make_is_equal` [#514](https://github.com/opendp/opendp/pull/514)
    - `SampleUniformIntBelow` [#1183](https://github.com/opendp/opendp/pull/1183)
- The OpenDP Python package now supports PEP 561 type information [#738](https://github.com/opendp/opendp/pull/738)
- The OpenDP Rust crate is now thread-safe [#874](https://github.com/opendp/opendp/pull/874)
- Documentation, Typing and CI improvements from Chuck McCallum
    - CI: MyPy type-checking, link-checking in docs, code coverage, Rust formatting
    - Rust stack traces are now hidden by default [#1138](https://github.com/opendp/opendp/pull/1138)
- FFI module in Rust is now public, allowing you to write your own lightweight FFI [#1150](https://github.com/opendp/opendp/pull/1150)
- C dependencies on GMP/MPFR have been replaced with dashu [#1141](https://github.com/opendp/opendp/pull/1141)
    - The OpenDP Rust library can now be built easily on Windows and is a much more lightweight Rust dependency

### Changed
- `TO` argument on user-defined measurements is now optional [#1147](https://github.com/opendp/opendp/pull/1147)
- raw functions can now be chained as postprocessors onto measurements

### Fixed
- Imports in the Python `context` module no longer pollute the prelude [#1187](https://github.com/opendp/opendp/pull/1187)


## [0.8.0](https://github.com/opendp/opendp/compare/v0.7.0...v0.8.0) - 2023-08-11

### Added
- Partial constructors: each `make_*` constructor now has a `then_*` variant [#689](https://github.com/opendp/opendp/pull/689) [#761](https://github.com/opendp/opendp/pull/761)
    - all `make_*` have gained two leading arguments: `input_domain` and `input_metric`
    - all `then_*` have same arguments as `make_*`, sans `input_domain` and `input_metric`
        - when chaining, `then_*` tunes to the previous transformation/metric space
    - to migrate, replace `make_*` with `then_*`, and then remove redundant arguments
    - [#687](https://github.com/opendp/opendp/pull/687) [#690](https://github.com/opendp/opendp/pull/690) [#692](https://github.com/opendp/opendp/pull/692) [#712](https://github.com/opendp/opendp/pull/712) [#713](https://github.com/opendp/opendp/pull/713) [#798](https://github.com/opendp/opendp/pull/798) [#799](https://github.com/opendp/opendp/pull/799) [#802](https://github.com/opendp/opendp/pull/802) [#803](https://github.com/opendp/opendp/pull/803) [#804](https://github.com/opendp/opendp/pull/804) [#808](https://github.com/opendp/opendp/pull/808) [#810](https://github.com/opendp/opendp/pull/810) [#813](https://github.com/opendp/opendp/pull/813) [#815](https://github.com/opendp/opendp/pull/815) [#816](https://github.com/opendp/opendp/pull/816)
- (preview) Context API for Python, giving a more succinct alternative to `>>` [#750](https://github.com/opendp/opendp/pull/750)
    - `context.query().clamp(bounds).sum().laplace().release()`
    - automatically tunes a free parameter (like the scale) to satisfy privacy-loss bound
    - mediates queries to the interactive compositor/dataset inside `context`
    - [#749](https://github.com/opendp/opendp/pull/749)
- Support for `aarch64` architecture on Linux [#843](https://github.com/opendp/opendp/pull/843)
- Nightly builds can now be downloaded from PyPi: `pip install opendp --pre` [#879](https://github.com/opendp/opendp/pull/879) [#880](https://github.com/opendp/opendp/pull/880)
- Proofs for `make_row_by_row` [#688](https://github.com/opendp/opendp/pull/688), `make_clamp` [#512](https://github.com/opendp/opendp/pull/512)
- Transformations throughout library support any valid combination of domain descriptors
    - for example, all data preprocessors now also work under bounded DP

### Changed
- Changed constructor names:
    - `make_base_laplace`, `make_base_discrete_laplace` -> `make_laplace` [#736](https://github.com/opendp/opendp/pull/736)
    - `make_base_gaussian`, `make_base_discrete_gaussian` -> `make_gaussian` [#800](https://github.com/opendp/opendp/pull/800)
    - `make_sized_bounded_sum`, `make_bounded_sum` -> `make_sum` [#801](https://github.com/opendp/opendp/pull/801)
    - `make_sized_bounded_mean` -> `make_mean` [#806](https://github.com/opendp/opendp/pull/806)
    - `make_sized_bounded_variance` -> `make_variance` [#807](https://github.com/opendp/opendp/pull/807)
    - `dp.c.make_user_measurement` -> `dp.m.make_user_measurement` [#884](https://github.com/opendp/opendp/pull/884)
    - `dp.c.make_user_transformation` -> `dp.m.make_user_transformation` [#884](https://github.com/opendp/opendp/pull/884)
    - `dp.c.make_user_postprocessor` -> `dp.new_function` [#884](https://github.com/opendp/opendp/pull/884)
    - `make_base_ptr` -> `make_base_laplace_threshold` [#849](https://github.com/opendp/opendp/pull/849)
        - changed the privacy map to emit fixed (ε, δ) pairs
- Reordered arguments to `make_user_transformation` and `make_user_measurement`
    - `input_domain` and `input_metric` now leading to enable `then_*` variants
- `make_identity` is now `honest-but-curious` in Python, but is general over all choices of domains/metrics [#814](https://github.com/opendp/opendp/pull/814)
- (Rust-only) sparse histogram APIs have been updated to prepare for Python [#756](https://github.com/opendp/opendp/pull/756)
    - `make_base_alp_with_hashers` -> `make_alp_state_with_hashers`
    - `make_base_alp` -> `make_alp_state`
    - `make_alp_histogram_post_process` -> `make_alp_queryable`
    - thank you Christian Lebeda! (https://github.com/ChristianLebeda)
- (Rust-only) Transformations and Measurements made read-only [#706](https://github.com/opendp/opendp/pull/706)

### Fixed
- Infinite loop converting from ρ to ε when δ=0 [#845](https://github.com/opendp/opendp/pull/845)

### Deprecated
- All dataframe transformations, in anticipation of a new Polars backend in an upcoming release


## [0.7.0] - 2023-05-18
[0.7.0]: https://github.com/opendp/opendp/compare/v0.6.2...v0.7.0

### Added
- FFI and Python interfaces for creating and accessing Domains, Metrics, and Measures ([#637](https://github.com/opendp/opendp/pull/637))
- Queryables and supporting infrastructure for interactive Measurements ([#618](https://github.com/opendp/opendp/pull/618)), ([#675](https://github.com/opendp/opendp/pull/675))
- Constructor for sequential composition of Measurements ([#674](https://github.com/opendp/opendp/pull/674))
- Checks for compatibility between pairings of Domains and Metrics/Measures ([#604](https://github.com/opendp/opendp/pull/604))
- Python `opendp.extrinsics` module for code contributions and proofs outside of Rust ([#693](https://github.com/opendp/opendp/pull/693))
- Docs: [First Look at DP](https://docs.opendp.org/en/v0.7.0/user/first-look-at-DP.html) notebook ([#666](https://github.com/opendp/opendp/pull/666))
- Docs: [Compositors](https://docs.opendp.org/en/v0.7.0/user/combinators/compositors.html) notebook, with usage of interactive Measurements ([#735](https://github.com/opendp/opendp/pull/735))

### Changed
- Incorporated Domain instances into some constructor signatures ([#650](https://github.com/opendp/opendp/pull/650))
- Simplified postprocessors to Function (from previous full Transformation) ([#648](https://github.com/opendp/opendp/pull/648))
- Moved some Domain logic from type-inherent constraints to runtime checks of more general types ([#645](https://github.com/opendp/opendp/pull/645)), ([#696](https://github.com/opendp/opendp/pull/696))
  - Remove SizedDomain in favor of a runtime size descriptor on VectorDomain
  - Remove BoundedDomain in favor of a runtime bounds descriptor on AtomDomain
  - Remove InherentNullDomain in favor of a runtime nullity descriptor on AtomDomain
- Removed the default Domain limitation on [user-defined callbacks](https://docs.opendp.org/en/v0.7.0/user/combinators.html#user-defined-callbacks),
  and renamed constructors from `make_default_user_XXX()` to `make_user_XXX` ([#650](https://github.com/opendp/opendp/pull/650))
- Docs: Improved the clarity of the [User Guide](https://docs.opendp.org/en/v0.7.0/user/index.html) based on feedback ([#639](https://github.com/opendp/opendp/pull/639))
- Docs: Renamed the Developer Guide to [Contributor Guide](https://docs.opendp.org/en/v0.7.0/contributor/index.html) ([#639](https://github.com/opendp/opendp/pull/639))

### Deprecated
- AllDomain in the Python bindings, with a warning to switch to AtomDomain ([#645](https://github.com/opendp/opendp/pull/645))

### Removed
- The `output_domain` field of Measurement struct ([#647](https://github.com/opendp/opendp/pull/647))

### Fixed
- Switched to from `backtrace` crate to `std::backtrace`, and fixed some corner cases, for much faster backtrace resolution ([#691](https://github.com/opendp/opendp/pull/691))
- Whole-codebase reformat using `rustfmt` to minimize spurious churn in the future ([#669](https://github.com/opendp/opendp/pull/669))


## [0.6.2] - 2023-02-06
[0.6.2]: https://github.com/opendp/opendp/compare/v0.6.1...v0.6.2

### Added
- [support for user-defined callbacks under explicit opt-in](https://docs.opendp.org/en/v0.6.2/user/combinators.html#user-defined-callbacks)
    - researchers may construct their own transformations, measurements and postprocessors in Python
    - these "custom" components may be interleaved with other components in the library
- expanded docs.opendp.org User Guide with more explanatory notebooks
- "contrib" proofs for CKS20 sampler algorithms
- "contrib" proof for ρ-zCDP to ε(δ)-DP conversion
- CITATION.cff [#552](https://github.com/opendp/opendp/pull/552)

### Fixed
- cleanup of accuracy utilities [#626](https://github.com/opendp/opendp/issues/626)
    * `discrete_gaussian_scale_to_accuracy` returns an accuracy one too large when the scale is on the lower edge
    * improve float precision of `laplacian_scale_to_accuracy` and `accuracy_to_laplacian_scale`
    * Reported by Alex Whitworth (@alexWhitworth). Thank you!
- clamp negative epsilon in `make_zCDP_to_approxDP` when delta is large [#621](https://github.com/opendp/opendp/issues/621)
    * Reported by Marika Swanberg and Shlomi Hod. Thank you!
- resolve build warnings from metadata in version tags


## [0.6.1] - 2022-10-27
[0.6.1]: https://github.com/opendp/opendp/compare/v0.6.0...v0.6.1

### Fixed
- docs.rs failed to render due to Katex dependency


## [0.6.0] - 2022-10-26
[0.6.0]: https://github.com/opendp/opendp/compare/v0.5.0...v0.6.0

### Added
- Restructured and expanded documentation on docs.opendp.org
    - Moved notebooks into the documentation site
    - Updated developer documentation and added introductions to Rust and proof-writing
- Much more thorough API documentation and links to corresponding Rust documentation
- Documentation throughout the Rust library, as well as proof definition stubs
- Additional combinators for converting the privacy measure
    - `make_pureDP_to_fixed_approxDP` to convert ε to (ε, 0)-approx DP
    - `make_pureDP_to_zCDP` to convert ε to ρ
- Additional accuracy functions for discrete noise mechanisms
    - `discrete_laplacian_scale_to_accuracy`
    - `discrete_gaussian_scale_to_accuracy`
    - `accuracy_to_discrete_laplacian_scale`
    - `accuracy_to_discrete_gaussian_scale`
- `make_b_ary_tree` Lipschitz transformation. Use in conjunction with:
    - `make_consistent_b_ary_tree` to retrieve consistent leaf node counts
    - `make_quantiles_from_counts` to retrieve quantile estimates
    - `make_cdf` to estimate a discretized cumulative distribution function
- `make_subset_by`, `make_df_is_equal` and `make_df_cast_default` transformations
    - used for simple dataframe subsetting
- `make_chain_tm` combinator for postprocessing
- Updates for proof-writing:
    - `rust/src/lib.sty` contains a collection of latex macros to aid in cross-linking and maintenance
    - See the proof-writing section of the developer documentation
    - PRs with .tex proof documents are rendered by a bot
    - Documentation will now embed links to proof documents that are adjacent to source files
    - Proof documents are automatically hosted and versioned on docs.opendp.org
- An initial proof for `make_count` (by @silviacasac, @cwagaman @gracetian6).

### Changed
- Renamed `meas` to `measurements`, `trans` to `transformations` and `comb` to `combinators`
- Added an `honest-but-curious` feature flag to `make_population_amplification`

### Fixed
- Python bindings check that C integers do not overflow
- Fixed clamping behaviour on `make_lipschitz_float_mul`
- Let the type of the sensitivity supplied to `make_base_discrete_gaussian` vary according to type `QI`
- Fix FFI dispatch in fixed approximate DP composition


## [0.5.0] - 2022-08-23
[0.5.0]: https://github.com/opendp/opendp/compare/v0.4.0...v0.5.0

### Added
- Account for finite data types in aggregators based on our paper [CSVW22](https://arxiv.org/abs/2207.10635)
    - For the [sum #467](https://github.com/opendp/opendp/pull/467), [variance #475](https://github.com/opendp/opendp/pull/475) and [mean #476](https://github.com/opendp/opendp/pull/476)
    - Formalize privacy analysis of data ordering [#465](https://github.com/opendp/opendp/pull/465) [#466](https://github.com/opendp/opendp/pull/466)
- Stability/privacy relations replaced with maps [#463](https://github.com/opendp/opendp/pull/463)
    - You can now call `.map` on transformations and measurements to directly get the tightest `d_out`
- Composition of measurements [#482](https://github.com/opendp/opendp/pull/482)
    - Permits arbitrary nestings of compositions of an arbitrary number of measurements
- Discrete noise mechanisms from [CKS20](https://arxiv.org/pdf/2004.00010.pdf)
    - `make_base_discrete_laplace` is equivalent to `make_base_geometric`, but executes in a constant-time number of operations
    - `make_base_discrete_gaussian` for the discrete gaussian mechanism
- Add zero-concentrated differential privacy to the gaussian and discrete gaussian mechanisms
    - Output measure is now always `ZeroConcentratedDivergence<Q>`, and output distance is in terms of rho
- Add combinator to cast a measurement's output measure from `ZeroConcentratedDivergence<Q>` to `SmoothedMaxDivergence<Q>`
    - `meas_smd = opendp.comb.make_zCDP_to_approxDP(meas_zcd)`
- The `SmoothedMaxDivergence<Q>` measure represents distances as an `ε(δ)` privacy curve:
    - Can construct a curve by invoking the map: `curve = meas_smd.map(d_in)`
    - Can evaluate a curve at a given delta `epsilon = curve.epsilon(delta)`
- Add `make_fix_delta` combinator to fix the delta parameter in a `SmoothedMaxDivergence<Q>` measure
    - The resulting measure is `FixedSmoothedMaxDivergence<Q>`, where the output distance is an `(ε, δ)` pair
    - `eps, delta = make_fix_delta(meas_smd, delta=1e-8).map(d_in)`
    - The fixed measure supports composition (unlike the curve measure)
- Utility functions `set_default_float_type` and `set_default_int_type` to set the default bit depth of ints and floats
- Exponential search when bounds are not specified in binary search utilities [#453](https://github.com/opendp/opendp/pull/453)
- Support for Apple silicon (`aarch64-apple-darwin` target)

### Changed
- Switched to a single Rust crate (merged `opendp-ffi` into `opendp`)
- Updated documentation to reflect feedback from users and added more example notebooks
- Packaging for Contributor License Agreements
- Improved formatting of rust stack traces in Python
- Expanded error-indexes

### Deprecated
- `make_base_geometric` in favor of the more efficient `make_base_discrete_laplace`
    - Constant-time execution can still be accessed via `make_base_discrete_laplace_linear`

### Removed
- `make_base_analytic_gaussian` in favor of the (now generally tighter) `make_base_gaussian`
    - This would have been a deprecation, but updating to be consistent with forward maps is nontrivial

### Fixed
- Rust documentation on docs.rs is built with "untrusted" flag enabled
- Python documentation for historical versions is rebuilt on correct tag
- Avoid potential infinite loop in binary search utility

### Security
- Replace the underlying implementation of `make_base_laplace` and `make_base_gaussian` to [address precision-based attacks](https://tpdp.journalprivacyconfidentiality.org/2022/papers/HaneyDHSH22.pdf)
    - Both measurements map input floats exactly to an integer discretization, apply discrete laplace or discrete gaussian noise, and then postprocess back to floats
    - The discretization is on ℤ*2^k, where k can be configured, similar to the Google Differential Privacy Library
    - In contrast to the Google library, the approximation to real sampling continues to improve as k is chosen to be smaller than -45. We choose a k of -1074, which matches the subnormal ULP, giving a tight privacy map
- Fixed function in `make_randomized_response_bool`
    - from proofwriting by Vicki Xu and Hanwen Zhang [#481](https://github.com/opendp/opendp/pull/481)
- Multiplicative difference in probabilities in linear-time discrete laplace sampler are now exact around zero
    - eliminates an un-accounted δ < ulp(e^-(1/scale)) from differing conservative roundings
- Biased bernoulli sampler on float probabilities is now exact
    - eliminates an un-accounted δ < 2^-500 in RR and linear-time discrete laplace sampler
    - from proofwriting by Vicki Xu and Hanwen Zhang [#496](https://github.com/opendp/opendp/pull/496)
- Added conservative rounding when converting between MFPR floats and native floats
    - MFPR has a different exponent range, which could lead to unintended rounding of floats that are out of exponent range

### Migration
- `make_base_gaussian`'s output measure is now ZeroConcentratedDivergence.
    - This means the output distance is now a single scalar, rho (it used to be an (ε, δ) tuple)
    - Use `adp_meas = opendp.comb.make_zCDP_to_approxDP(zcdp_meas)` to convert to an ε(δ) curve.
    - Use `fadp_meas = opendp.comb.make_fix_delta(adp_meas)` to change output distance from an ε(δ) curve to an (ε, δ) tuple
        - `fadp_meas.check(d_in, (ε, δ))` is equivalent to the check on `make_base_gaussian` in 0.4
- replace `make_base_analytic_gaussian` with `make_base_gaussian`
- replace `make_base_geometric` with `make_base_discrete_laplace`
- `make_basic_composition` accepts a list of measurements as its first argument (it used to have two arguments)
- slight increase in sensitivities/privacy utilization across the library as a byproduct of floating-point attack mitigations


## [0.4.0] - 2021-12-10
[0.4.0]: https://github.com/opendp/opendp/compare/v0.3.0...v0.4.0

### Added
- `make_randomized_response_bool` and `make_randomized_response` for local differential privacy.
- `make_base_analytic_gaussian` for a tighter, analytic calibration of the gaussian mechanism.
- `make_population_amplification` combinator for privacy amplification by subsampling.
- `make_drop_null` transformation for dropping null values in nullish data.
- `make_find`, `make_find_bin` and `make_index` transformations for categorical relabeling and binning.
- `make_base_alp` for histograms via approximate laplace projections from Christian Lebeda (https://github.com/ChristianLebeda)
- `make_base_ptr` for stability histograms via propose-test-release.
- Added floating-point numbers to the admissible output types on integer queries like `make_count`, `make_count_by`, `make_count_by_categories` and `make_count_distinct`.
- Simple attack notebook from Oren Renard (https://github.com/orespo)
- Support for Numpy data types.
- Release helper script

### Fixed
- Resolved memory leaks in FFI

### Changed
- moved windows patch directory into `/rust`
- added minimum rust version of 1.56 and updated to the 2021 edition.
- dropped sized-ness domain requirements from `make_count_by`

### Security
- `make_base_stability` underestimated the sensitivity of queries. Removed in favor of `make_base_ptr`.
- Floating-point arithmetic throughout the library now has explicit rounding modes such that the budget is always slightly overestimated. There is still some potential for small floating-point leaks via rounding in floating-point aggregations.
- Fixed integer truncation issue in the sized bounded sum privacy relation.
- The resize relation is now looser to account for a worst-case situation where d_in records removed, and d_in new records are imputed.


## [0.3.0] - 2021-09-21
[0.3.0]: https://github.com/opendp/opendp/compare/v0.2.4...v0.3.0

### Changed
- All unvetted modules (which is currently all modules) are tagged with the "contrib" feature
- Programs must explicitly opt-in to access the "contrib" feature


## [0.2.4] - 2021-09-20
[0.2.4]: https://github.com/opendp/opendp/compare/v0.2.3...v0.2.4

### Fixed
- Version tag


## [0.2.3] - 2021-09-20
[0.2.3]: https://github.com/opendp/opendp/compare/v0.2.2...v0.2.3

### Fixed
- Version tag


## [0.2.2] - 2021-09-20
[0.2.2]: https://github.com/opendp/opendp/compare/v0.2.1...v0.2.2

### Added
- User guide, developer guide, and general focus on documentation
- Examples folder has complete notebooks for getting started with the library

### Fixed
- Usability issues in the FFI layer for `make_count_by_categories` and `make_count_by`
- The FFI for make_identity ensures proper domain metric pairing


## [0.2.1] - 2021-09-09
[0.2.1]: https://github.com/opendp/opendp/compare/v0.2.0...v0.2.1

### Added
- Functions to convert between accuracy and noise scale for laplace, gaussian and geometric noise
- Error messages when chaining include a plaintext description of the mismatched domains or metrics


## [0.2.0] - 2021-08-31
[0.2.0]: https://github.com/opendp/opendp/compare/v0.1.0...v0.2.0

### Added
- User guide outline
- Initial exemplar python notebooks
- Binary search utilities in Python
- `Vec<String>` and `HashMap<K, V>` data loaders
- Resize transformation for making `VectorDomain<D>` sized
- TotalOrd trait for consistency with proofs

### Changed
- General renaming of library interfaces. [See issue #181](https://github.com/opendp/opendp/issues/181).

### Removed
- Scalar clamping

### Fixed
- Adjust output domain on `make_count_by_categories` to make it chainable with measurements


## [0.1.0] - 2021-08-05
[0.1.0]: https://github.com/opendp/opendp/releases/tag/v0.1.0

### Added
* Initial release.


## Instructions
The format of this file is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/). It is processed by
scripts when generating a release, so please maintain the existing format.

Whenever you're preparing a significant commit, add a bullet list entry summarizing the change under the
X.Y.Z-dev heading at the top. Entries should be grouped in sections based on the kind of change.
Please use the following sections, maintaining the same ordering. If the appropriate section isn't present yet,
just add it by copying from those below.

### Added
### Changed
### Deprecated
### Removed
### Fixed
### Security
### Migration

When a new version is released, a script will turn the Unreleased heading into a new heading with appropriate values for the version, date, and link.
Then the script will generate a new Unreleased section for future work.
Please keep the existing dummy heading and link as they are, so that things operate correctly. Thanks!
