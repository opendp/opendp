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

## Trusted

1. **`SoftFloat`** (`DirectedContract`): each field was checked by reading `soft_float.rs` and is
   exercised by its tests. No model is built, so a contradictory contract would go unnoticed.
2. **Entropy**: `<u64 as UniformTape>::sample` returns a uniform tape, or an error independent of
   the input. Opaque.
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
