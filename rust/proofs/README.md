# Verified OpenDP constructors (hax + Lean)

A *certified* constructor installs concrete closures whose privacy guarantee is a Lean theorem
about the code that [hax](https://github.com/cryspen/hax) (Charon and Aeneas) extracts from this
crate. Today that is `make_randomized_response_bool`:

```
make_randomized_response_bool(prob)                  public API, unchanged
  = make_randomized_response_bool_certified(prob)?   extracted; privacy proved in Lean
      .into_measurement()                            trusted erasure into Measurement
```

`cargo build`/`cargo test` never need Lean or hax, and the Lean files are not packaged.

## Running

```sh
cargo install --locked cargo-hax --version 0.5.0 --root ~/.local/hax-0.5   # or set HAX_BIN
cd rust
cargo hax tools install     # Charon and Aeneas, pinned in hax.toml
lake exe cache get          # prebuilt Mathlib (Lean itself comes from lean-toolchain, via elan)
proofs/verify.sh            # exit status 0 = verified; logs in .lake/verify/
```

`verify.sh` checks the tool pins (`hax.toml` against `lakefile.toml` and `lean-toolchain`), runs
the Rust tests of the verified code (`SKIP_CARGO_TEST=1` skips them), regenerates the extraction
(`cargo hax extract opendp`, which must report no errors or warnings) and runs `lake build`.
The build checks every proof against the fresh extraction, and `proofs/Audit.lean` fails it unless
each advertised theorem depends on exactly `propext`, `Classical.choice` and `Quot.sound` (so no
`sorry`, `axiom` or native evaluation). The extraction (`proofs/Opendp/Extraction/`,
`proofs/llbc/`) is generated and untracked.

`proofs/mutation_test.sh` (about 5 minutes) introduces representative bugs into the Rust code (a
leak, an under-reporting map, an off-by-one threshold, an inverted ratio, a dropped `requires`, a
wrapper that ignores `prob`) and requires `verify.sh` to fail; a control (an equivalent map) must
pass. Some rejections happen at a lemma that pins down the code (the installed map, the threshold
computation) rather than at the privacy inequality; `finite_eps_at_one_invalid` and
`threshold_off_by_one_invalid` show in Lean that such bugs do break privacy.

## Layout

Proofs live beside the Rust they verify (`src/<path>/<file>.lean` is Lean module `<path>.<file>`);
shared foundations live in `proofs/Opendp/`. One Lake package, `rust/lakefile.toml`.

| Path | Contents |
|---|---|
| `src/core/certified.rs` / `.lean` | `CertifiedMeasurement`, its generic obligation and erasure; `new`'s specification |
| `src/traits/binary64.rs` / `.lean` | `f64` constants and range checks by bit pattern |
| `src/traits/directed/scalar.lean` | `DirectedContract`, the directed rounding of `SoftFloat` (**hypothesis**) |
| `src/traits/directed/interval.lean` | `Interval<S>` encloses the real result, for every contract-satisfying `S` |
| `src/traits/samplers/bernoulli/bernoulli.lean` | the threshold is exactly `⌈p · 2^64⌉` |
| `src/measurements/randomized_response/make_randomized_response_bool.lean` | the end-to-end theorems |
| `proofs/Opendp/Privacy.lean`, `UniformTape.lean`, `Binary64.lean` | **the specification**: what privacy, a tape and an `f64` mean |
| `src/traits/samplers/bernoulli/rational.lean` | `sample_bernoulli_rational` has the exact Bernoulli law |
| `src/traits/samplers/uniform/uniform.lean` | `sample_uniform_ubig_below` is uniform and terminates almost surely |
| `proofs/Opendp/Sampling.lean` | **the probability semantics** of extracted samplers: `law`, `failMass`, bind and loop laws |
| `proofs/Opendp/SamplingBytes.lean` | big-endian byte strings, `vec!` buffers, the bridge to tape counts |
| `src/traits/samplers/cks20/cks20.lean` | `sample_bernoulli_exp1` is `Bernoulli(exp(-x))` up to a capacity-failure mass `x^K/K!` |
| `proofs/Opendp/SamplingSim.lean` | comparing a loop with a SampCert `probWhile`, from above and (below a rank) from below |
| `proofs/Opendp/SamplingControls.lean` | one and two draws, a reused draw, biased entropy, a loop that never accepts |
| `proofs/Opendp/RustM.lean` | error propagation (`?`, binds) in extracted code |
| `proofs/Opendp/Assumptions/` | Lean meanings of the ghost items; uninterpreted (`opaque`) external items |
| `proofs/Audit.lean` | the axiom audit |
| `proofs/upstream/` | reproducers of upstream limitations (`reproduce.sh`) |

## What is proved

All theorems take one hypothesis, `C : DirectedContract SFT val`, and are partial correctness:
they describe what the constructor returns, not that it returns.

* `rr_certified`: if `make_randomized_response_bool_certified(prob)` returns `m`, then `prob` is
  a binary64 in `[0.5, 1]`, `m.valid()` holds (the obligation of `CertifiedMeasurement::new`),
  the threshold is exactly `prob · 2^64`, and every `bool` is in the input domain.
* `rr_private`: for neighbouring `x, y` and every `d_out` that `m.map(d_in)` returns, `d_out` is a
  binary64 `ε` and `count_x(o) ≤ e^ε · count_y(o)` for every outcome `o` of
  `m.invoke_with_tape(·, t)` over the `2^64` tapes `t`, errors, panics and divergence included.
  `tapeEventCount_le` lifts this to every event.
* `rr_distribution`: the function returns `x` on exactly `prob · 2^64` tapes and `!x` on the rest.
* `rr_public`: the public constructor returns only `into_measurement` of such an `m`.
* `finite_eps_at_one_invalid`, `threshold_off_by_one_invalid`: the obligation is not vacuous.

The obligation (`MeasurementValid`, `Privacy.lean`) is the privacy clause of OpenDP's
`\validMeasurement` as partial correctness: for members `x, y` that are close at `d_in`, *if* the
map returns `d_out`, the function's output distributions on `x` and `y` (errors, panics and
divergence included) are within `d_out`. A map that refuses certifies nothing. The other clause,
that errors do not depend on the data, is not part of the generic obligation; for randomized
response it follows from `rr_distribution` (no tape gives an error) and the entropy assumption.

## Samplers that draw unbounded randomness

Randomized response draws one fixed-width tape. Rejection samplers draw an unbounded amount, so
they are verified differently, against the production code itself:

* **Entropy provider.** A sampler is written once, generic over `R: Entropy`
  (`src/traits/samplers/mod.rs`), and the public function passes `&mut SystemEntropy`. Aeneas
  extracts `&mut R` as state passing. Nothing about the algorithm changes and no randomness budget is
  imposed: `sample_uniform_ubig_below` just calls `sample_uniform_ubig_below_from`.
* **Semantics** (`Sampling.lean`). Lean instantiates the state with a `Trace`, the finite list of
  bytes still to be drawn, and `fill_bytes` with `entropy`, which takes bytes from the front; a
  trace that runs out is `div` (not finished), never a Rust `Err`. The law of a sampler gives each
  outcome the total weight of the traces it consumes exactly, whatever follows; weights are
  products of a byte law `μ` (`uniformByte` is ideal entropy). Laws are SampCert `SLang`
  sub-probability masses:
  * Rust `Err` values are outcomes;
  * panics are counted by `failMass`;
  * divergence, including exhausted entropy, is the remaining mass.

  Nothing is renormalized. The five kinds of run are kept apart:

  | Run | Measured by |
  |---|---|
  | success | `law` at `Ok _` (or any non-error value) |
  | Rust `Err` | `law` at `Err _` |
  | panic | `failMass f .panic` |
  | divergence | the rest, `1 - Σ law - Σ failMass` |
  | exhausted replay | not an outcome: a finite trace that runs out has not finished |

  On an infinite stream of independent bytes nothing is ever exhausted, so the rest is exactly
  the mass of runs that never finish. In `never_law`/`never_failMass` all of the mass is this rest;
  for `upper = 0` all of it is `failMass`.
* **Compositional laws.**
  * `law_bindS`: sequencing is SampCert's `probBind`. The independence this expresses is proved
    from the code (`Sequential`), not assumed: Lean cannot prove parametricity, so each extracted
    sampler shows that it reads only from the front.
  * `law_loopS`: an extracted `loop` has the law SampCert's `probWhile` gives. It is defined as the
    supremum of finite unrollings, not as a fixpoint equation, which ∞ also solves.
  * `law_loopS_rejection`: a rejection loop's law is the acceptance mass of one attempt divided
    by one minus its rejection mass.
* **`sample_uniform_ubig_below`** (`uniform.lean`). For every `upper > 0`, under ideal entropy:
  * `ubig_uniform`: the sampler returns `Ok k` with probability exactly `1/upper` for `k < upper`;
  * `ubig_no_err`: the algorithm returns no `Err` of its own (in production, `Err` can only come
    from the entropy source, which the model treats as infallible);
  * `ubig_total`: its outcomes have total mass 1, so it terminates almost surely;
  * `ubig_zero_failMass`: for `upper = 0` it panics on `0 % 0`, contradicting the old documentation
    ("any non-negative `upper`"), which now says positive. Callers pass RBig denominators, which
    are positive.
  * `ubig_public`: the public function is the generic one applied to `SystemEntropy`.
  * The theorems also assume `bit_len(upper)` fits a `usize`. This is an artefact of the `bit_len`
    model: every real `UBig` satisfies it.
* **`sample_bernoulli_rational`** (`src/traits/samplers/bernoulli/rational.lean`), composed from
  ubig by `law_bindS`. For `0 ≤ prob ≤ 1` (rational, reduced):
  * `bernRat_true`: `Ok true` has probability exactly `prob`;
  * `bernRat_law`: `Ok false` has probability `1 - prob`;
  * `bernRat_total`: the two outcomes have total mass 1;
  * `bernRat_out_of_range`: outside `[0, 1]` it never returns `Ok`.
* **`sample_bernoulli_exp1`** (`src/traits/samplers/cks20/cks20.lean`): exact up to a
  capacity-failure mass. The loop is compared with SampCert's `BernoulliExpNegSampleUnit` in both
  directions (`Opendp/SamplingSim.lean`). For `0 ≤ x ≤ 1`:
  * `exp1_le`, `exp1_true_le`, `exp1_false_le`: `Ok true` has probability at most `exp(-x)` and
    `Ok false` at most `1 - exp(-x)`, with no capacity hypothesis (`probWhile_le_map`);
  * `exp1_ge`, `exp1_true_ge`, `exp1_false_ge`: if every draw up to counter `K + 1` fits
    (`Fits`), each is at least its ideal value minus `x^K / K!`, SampCert's probability that the
    loop runs more than `K` rounds (`probWhileCut_ge_map`, SampCert's truncation and tail lemmas);
  * `exp1_total_ge`: under the same hypothesis, `Ok` has total mass at least `1 - x^K / K!`;
  * `exp1_no_err`: it returns no `Err` of its own;
  * `exp1_fits`: `Fits` holds up to `K + 1` when `(K + 1) · den(x)` fits. An `example` checks the
    hypothesis for `x = 1/2`, `K = 999`, so the bound is not vacuous.

  Equality is not provable without a capacity hypothesis. The loop draws `Bernoulli(x/k)` for
  `k = 1, 2, …`, and for `x > 0` the model's `bit_len` panics with positive probability once
  `den(x/k)` exceeds `usize` bit capacity. (Whether production fails there too, by allocation
  failure, is not modelled.) The mass missing from `Ok` (panic or nontermination; `Err` is
  excluded) is reported, not renormalized: at most `x^K / K!` for any `K` that fits, e.g. below
  `1/999!` on 32-bit targets when `den(x) ≤ 2`. Later samplers should compose the pair "pointwise
  at most ideal, total at least `1 - ε`", whose deficits add.
* **Dashu.** `UBig` is `Nat`, `IBig` is `Int`, `RBig` is `Rat` (`into_parts` gives the reduced
  numerator and positive denominator; zero is positive). The operations the samplers use are
  definitions (`Assumptions/FunsExternal.lean`) that panic on remainder by zero and on subtraction underflow.
* **Controls.**
  * `SamplingControls.lean`:
    * one draw is uniform, but not under biased bytes;
    * two draws are independent, but one draw returned twice is not;
    * a loop that never accepts has neither outcomes nor failures.
  * `uniform.lean`: a constant sampler is not uniform. `off_by_one_not_uniform` shows that
    `sample <= threshold` would favour one residue.
  * `mutation_test.sh`: four ubig, two rational-Bernoulli and two exp1 mutations are rejected, and a buffer-initialisation control is
    accepted.

Assumptions and limitations:

* The laws condition on ideal entropy. `SystemEntropy::fill_bytes` is opaque, and that it behaves
  like `entropy` with `uniformByte` is a trusted assumption, like the tape assumption below.
  Independence is a consequence of this model, not a claim about arbitrary `Entropy`
  implementations.
* A total mass of 1 means that the terminating traces form a prefix-free set of full Bernoulli
  measure. No theorem connects this to a measure on infinite byte streams.
* The entropy model is infallible, so an entropy `Err` is not analysed. Such an error is
  data-independent by assumption.
* Randomized response makes one fixed-width draw (a `u64` tape for `sample_bernoulli_u64`), for
  which counting tapes (`UniformTape.lean`) is sound. `law_readS_tape` shows that tape counts are
  exactly the laws of a sampler that reads 8 bytes from the provider and indexes the tape, and
  `rr_law` (`src/measurements/randomized_response/rr_law.lean`) uses it to restate
  `rr_distribution` as a law: `x` with probability `prob`, `!x` with `1 - prob`, nothing else. The
  two foundations agree by that lemma; the `law` semantics is for samplers that draw unbounded
  randomness, such as `sample_uniform_ubig_below` and, through it, `sample_bernoulli_rational`
  and the CKS20 discrete Laplace and Gaussian samplers.
* `SampCert` is a Lake dependency. Its `doc-gen4` requirement pins older Batteries/Aesop, so
  `lake-manifest.json` keeps Mathlib's revisions; do not run a blanket `lake update`.

## Trusted

1. **`SoftFloat`** (`DirectedContract`): each field was checked by reading `soft_float.rs` and is
   exercised by its tests. No model is built, so a contradictory contract would go unnoticed.
2. **Entropy**: `<u64 as UniformTape>::sample` returns a uniform tape, or an error independent of
   the input; `SystemEntropy::fill_bytes` fills with independent uniform bytes, or returns such an
   error. Both opaque.
3. **Erasure**: `into_measurement` passes a fresh tape to the certified function and keeps the map.
   Opaque, since Aeneas does not model `Arc<dyn Fn>`; checked by `test_bool_erased_frequency` and
   `test_bool_erased_map_matches_certified_map`. Entropy and erasure are shared by every certified
   constructor. Since the bound is never negative (`MaxDivLe.nonneg`), mixing in an
   input-independent entropy error preserves it.
4. **The specification** (`Privacy.lean`, `UniformTape.lean`, `Binary64.lean`, the ghost
   definitions in `Assumptions/FunsExternal.lean`): review these like a proof's definitions.
5. **External models** (`Assumptions/`): an `f64` is its bit pattern (the verified code does no
   float arithmetic); formatting, backtraces and domain `Debug`/`Clone`/`PartialEq` are opaque.
6. **The toolchain**: cargo-hax 0.5.0, Charon, Aeneas, Lean, Mathlib and the hax-lean and Aeneas
   libraries (versions in `hax.toml`), i.e. that the extraction means what the Rust means.

## Adding a certified constructor

1. Write `make_x_certified(..) -> Fallible<CertifiedMeasurement<..>>`, which validates its
   arguments and calls `CertifiedMeasurement::new` with concrete closures. Handle `f64` through
   `traits::binary64`, compute numerics with `Interval`, and draw randomness only from the tape.
   Make the public `make_x` call `make_x_certified(..)?.into_measurement()`.
2. Root both in `hax.toml` (`--start-from-if-exists=opendp::<path>::make_x[_certified]`).
3. Run `proofs/verify.sh`. Model any new external item in `proofs/Opendp/Assumptions/` (a
   definition or an `opaque`, never an `axiom`); compare with `Extraction/*_Template.lean`.
4. In `src/<path>/make_x.lean`, prove the constructor's theorems as the randomized response proof
   does, and add them to `proofs/Audit.lean`. Calling `new` is not a proof: a constructor is
   verified only once its theorems are audited.
5. A new metric or measure needs a `CertifiedMetric`/`CertifiedMeasure` impl and its meaning in
   `Assumptions/FunsExternal.lean`.

The certified traits are separate from `Metric` and `Measure` deliberately. A `bounded` method on
`Measure` would need either a default body (which hax would extract, and any default would be
unsound) or an impl for every measure, and it would put `hax_lib::Prop` into the public trait;
`close` has no sound default either. `UniformTape` carries the entropy assumption.

## Upstream limitations

* Aeneas crashes on an `ensures` on a function returning `impl Trait`
  (`upstream/ensures_impl_trait`), so the constructor's contract is a Lean theorem.
* Aeneas has no model of `dyn Fn` (`upstream/dyn_fn_erasure`), so erasure is trusted.
* hax selection: `include` fails in this workspace; `requires` items are dropped unless
  `_hax::json` is rooted; the default `Debug` opacity matches only crate-root impls. Each is
  worked around in `hax.toml`.
* Aeneas and hax-lean have no `f64`, `Backtrace` or `fmt` models, so `f64` is handled by bit
  pattern and the rest is opaque.

## The `hax-lib` dependency

`hax-lib = "=0.5.0"` is optional, enabled by `contrib`; its version must match cargo-hax. Outside
hax its attributes are the identity and the ghost functions are never called. It adds
`hax-lib-macros` (on `syn`, which OpenDP already builds, with its `visit` features), builds with
Rust 1.88, and is vendored into the R source bundle by `cargo vendor`.
