# Verified OpenDP constructors (hax + Lean)

Some OpenDP constructors are *certified*: the closures they install are extracted from this crate
by [hax](https://github.com/cryspen/hax) (Charon and Aeneas), and their privacy guarantee is a
Lean theorem about the measurements they return, conditional on the trusted assumptions listed
under "Trusted" (notably the directed rounding of `SoftFloat`, entropy and erasure). Today that
is `make_randomized_response_bool`:

```
make_randomized_response_bool(prob)                  public API, unchanged
  = make_randomized_response_bool_certified(prob)?   extracted; privacy proved in Lean
      .into_measurement()                            trusted erasure into Measurement
```

Ordinary `cargo build`/`cargo test` never reads any of this: no Lean, hax or Charon is needed to
build OpenDP. The Lean files are excluded from the published crate.

## Quick start

```sh
rust/proofs/verify.sh      # about a minute after the first build; exit status 0 = verified
```

### Installing the toolchain

All versions are pinned. `rust/hax.toml` pins the hax tools, and `rust/lakefile.toml` /
`rust/lean-toolchain` pin the Lean side; `verify.sh` fails if they disagree.

| Tool | Version | Install |
|---|---|---|
| cargo-hax | 0.5.0 | `cargo install --locked cargo-hax --version 0.5.0 --root ~/.local/hax-0.5` (or put it on `PATH`, or set `HAX_BIN`) |
| Charon, Aeneas | nightly-2026.10.31, build-2b9e3ea | `cd rust && cargo hax tools install` (downloaded to `~/.cache/hax/tools`, checksum-verified) |
| Lean, Mathlib | v4.35.0 (via `lean-toolchain`) | install [elan](https://github.com/leanprover/elan); `cd rust && lake exe cache get` fetches the Mathlib build |
| hax-lean, Aeneas Lean library | v0.3.41, build-2b9e3ea | fetched by Lake from `lakefile.toml` / `lake-manifest.json` |

### From a clean checkout

```sh
git clone https://github.com/opendp/opendp && cd opendp/rust
cargo hax tools install
lake exe cache get          # prebuilt Mathlib; the first `lake build` otherwise takes hours
proofs/verify.sh            # the first run also compiles the Aeneas and hax-lean Lean libraries
```

`verify.sh` regenerates everything that is not committed (`proofs/Opendp/Extraction/`,
`proofs/llbc/`, `.lake/`). It is suitable for CI as is: one command, no arguments, non-zero exit on
any failure, logs in `rust/.lake/verify/`. `SKIP_CARGO_TEST=1` skips its Rust tests.

## What `verify.sh` checks

1. **Pins.** cargo-hax is 0.5.0; `hax.toml` pins Aeneas, Charon, Lean and hax-lean, and
   `lakefile.toml` and `lean-toolchain` name the same versions.
2. **Rust tests** of the verified code (randomized response, Bernoulli).
3. **Extraction.** `cargo hax extract opendp` succeeds without Aeneas errors or warnings;
   `CertifiedMeasurement::new` has an extracted precondition; no extracted `sorry` is imported.
4. **No postulates.** Handwritten Lean contains no `sorry`, `admit`, `axiom`, `native_decide`,
   `bv_decide`, `implemented_by` or `extern`.
5. **Coverage** (see below).
6. **Build and axiom audit.** `lake build` succeeds; every theorem in `proofs/Audit.lean` (22 of
   them, including each certified constructor's theorem) depends on exactly
   `propext`, `Classical.choice` and `Quot.sound`.

### Coverage

hax checks a callee's `requires` only inside a proof that uses its specification, and the
scenario extracts only what its roots reach. A function that builds a `CertifiedMeasurement` but is
not a root is invisible to Lean. So `verify.sh` requires that every function that builds or
returns a `CertifiedMeasurement` is either a *registered certified constructor* (rooted in
`hax.toml`, with an audited theorem) or the *registered public wrapper* of one (whose body is
exactly `<certified>(...)?.into_measurement()`). It finds those functions two ways:

* **from the compiler:** Charon translates the whole crate (with the verified feature set,
  `contrib`) and prints LLBC, where types are resolved, so aliases, `use … as` and inferred
  types cannot hide a use;
* **from the source:** a textual scan of every `.rs` file, which also sees code behind other
  features.

It also checks that every extracted caller of `CertifiedMeasurement::new` is registered.

This is a check in a script, not something the compiler or type system enforces. Construction
outside `core::certified` is impossible (private fields, `new` is the only constructor); what the
check guarantees is that every construction site is one that Lean has verified.

## Layout

Handwritten proofs live next to the Rust they verify; shared foundations, external models and
scripts live in `rust/proofs/`. One Lean package (`rust/lakefile.toml`) has three libraries:
`Opendp` (`proofs/`), `OpendpSrc` (`src/`: `src/<path>/<file>.lean` is module `<path>.<file>`) and
`Audit`. Modules resolve natively: nothing is copied, linked or preprocessed.

| Path | Contents | |
|---|---|---|
| `src/core/certified.rs` | `CertifiedMeasurement`, `UniformTape`, `CertifiedMetric`, `CertifiedMeasure`, ghost `measurement_valid`, erasure | Rust |
| `src/core/certified.lean` | `new`'s specification (proved once, generically); `u64` tapes; `DiscreteDistance::close` | proof |
| `src/traits/binary64.rs` / `.lean` | `f64` constants and range checks by bit pattern | Rust / proof |
| `src/traits/directed/scalar.lean` | `DirectedContract`: directed rounding of a scalar | **trusted premise** |
| `src/traits/directed/interval.lean` | `Interval<S>` encloses, for every scalar satisfying the contract | proof |
| `src/traits/samplers/bernoulli/bernoulli.lean` | the threshold is exactly `⌈p · 2^64⌉`; the tape comparison | proof |
| `src/measurements/randomized_response/make_randomized_response_bool.lean` | privacy constant, closures, tape counting, end-to-end theorems | proof |
| `src/measurements/randomized_response/test.lean` | semantic negative controls | proof |
| `proofs/Opendp/RustM.lean` | error propagation (`?`, binds) in extracted code | foundation |
| `proofs/Opendp/Binary64.lean` | `f64Val`: the value of a bit pattern; facts on `[0, 1]` | foundation |
| `proofs/Opendp/UniformTape.lean` | tapes and counting | foundation |
| `proofs/Opendp/Privacy.lean` | `MaxDivLe`, `MaxDivF64`, `MeasurementValid` | **semantics (review!)** |
| `proofs/Opendp/Assumptions/` | Lean meanings of ghost items; `opaque` external items | **models** |
| `proofs/Opendp/Extraction/`, `proofs/Opendp/Extraction.lean`, `proofs/llbc/` | generated by hax (gitignored) | generated |
| `proofs/Audit.lean` | `#print axioms` for every audited theorem | |
| `proofs/verify.sh`, `proofs/mutation_test.sh` | the pipeline; the mutation suite | |
| `proofs/upstream/` | minimal reproducers of upstream limitations | |
| `hax.toml`, `lakefile.toml`, `lean-toolchain`, `lake-manifest.json` | configuration and pins | |

### How extraction is configured

`hax.toml` has one scenario, `opendp`. It roots each certified constructor and the
`CertifiedMeasurement` API that the theorems are stated over (`invoke_with_tape`, `map`), and
translates only what they reach:

```
--start-from-if-exists=<certified constructor> …   roots
--start-from-attribute=_hax::json                  hax specification items (else `requires` vanish)
--opaque=crate  --include=crate::_                 crate items are transparent iff reached
--opaque=opendp::traits::directed::soft_float      trusted scalar (DirectedContract)
--opaque={impl …UniformTape for u64}::sample       trusted entropy
```

The obvious configurations do not narrow the translation: `include` is a strict `--start-from`
that fails in the `opendp_tooling` workspace member; hax does not forward `-p opendp`; and
`--start-from-if-exists` alone keeps the implicit `crate` root. `output-dir = "proofs"` and
`project-files = false` let hax write only the extraction (and seed missing `Assumptions/` files
from its templates); the Lean package itself is maintained by hand. After re-extraction, compare
`Extraction/*_Template.lean` with `Assumptions/` to see whether new external items need a model.

## Adding a certified constructor

1. In Rust, write `make_x_certified(..) -> Fallible<CertifiedMeasurement<DI, MI, MO, T, impl Fn, impl Fn>>`
   that validates its arguments and calls `CertifiedMeasurement::new` with the concrete closures.
   The verified code must extract: handle `f64` through `traits::binary64` (no float arithmetic,
   comparisons or literals), compute numerics with `Interval`, sample only through a
   `UniformTape` argument.
2. Make the public constructor `make_x(..) = make_x_certified(..)?.into_measurement()`.
3. Root it in `hax.toml`: `"--start-from-if-exists=opendp::<path>::make_x_certified"`.
4. Register it in `proofs/verify.sh`: `COVERED="… make_x_certified=OpenDP.x_certified"` and
   `WRAPPERS="… make_x=make_x_certified"`.
5. Run `proofs/verify.sh`. If extraction reports new external items, model them in
   `proofs/Opendp/Assumptions/` (a definition, or an uninterpreted `opaque`; never an `axiom`).
6. Prove the constructor's theorem in `src/<path>/make_x.lean` (beside `make_x.tex`): discharge
   `CertifiedMeasurement::new.pre` for the installed closures, as `rr_new_pre`/`rr_certified` do,
   and add it to `proofs/Audit.lean`. Reuse `RustM`, `Binary64`, `UniformTape`, `interval.lean`
   and `bernoulli.lean`. A new metric or measure needs a `CertifiedMetric`/`CertifiedMeasure` impl
   in `certified.rs` and its ghost meaning in `Assumptions/FunsExternal.lean` and `Privacy.lean`.
7. Add semantic controls (`src/<path>/test.lean`) and mutations (`proofs/mutation_test.sh`).

## What is mechanized

Write `p` for the binary64 value of `prob`. The end-to-end theorems have one hypothesis,
`C : DirectedContract SFT val`: the directed rounding of `SoftFloat` (see "Trusted"). All of them
are **conditional on that hypothesis** and are **partial correctness**: statements about what the
constructor *returns*.

| Theorem | Statement |
|---|---|
| `rr_certified` | For every `prob : f64`, if the extracted constructor returns `Ok m`: `prob ∈ [0.5, 1]`; `m.valid()` holds (`CertifiedMeasurement::new`'s generic obligation, for the installed closures); the installed threshold is exactly `p · 2^64`; every `bool` is in the domain; `m.map` returns on every `d_in`. |
| `rr_private` | For the returned `m`, neighbouring `x, y` (`x = y` or `d_in ≥ 1`) and every `d_out` that `m.map(d_in)` returns: `d_out` is a binary64 `ε`, and the outcome counts of `m.invoke_with_tape(x, ·)` and `m.invoke_with_tape(y, ·)` over the `2^64` tapes satisfy `count_x(o) ≤ e^ε · count_y(o)` for every outcome `o` (including errors, panics and divergence). Derived from `rr_certified` alone. |
| `rr_distribution` | `m.invoke_with_tape(x, ·)` returns `x` on exactly `p · 2^64` tapes and `!x` on the rest; no tape gives anything else. |
| `rr_new_pre` | `measurement_valid` for the RR closures, for the threshold and privacy constant the code computes. |
| `rr_epsilon_bound` | The `SInterval` computation returns `ε ≥ ln(p / (1 - p))`, or `+∞` at `prob = 1`. |
| `threshold_from_bits_spec`, `thresholdNat_exact` | `bernoulli_u64_threshold_from_bits` computes `⌈p · 2^64⌉` for every `p ∈ [0, 1]`, exactly `p · 2^64` on `[0.5, 1]`. |
| `sub_encloses`, `div_upper`, `ln_upper`, `upper_f64_ok` | `Interval<S>` encloses the real result, for every `S` satisfying the contract. |
| `new.spec.proof` | `CertifiedMeasurement::new`: `requires ⇒ ensures`, generically. |
| `finite_eps_at_one_invalid`, `threshold_off_by_one_invalid`, `zero_map_invalid`, `leak_invalid`, `refusing_map_violates_rr_post` | The obligation is not vacuous: a leak admits no finite `ε`; a threshold of `2^63 + 1` with `ε = 0` is not private; a `+0.0` map is invalid for every threshold above `2^63`; a refusing map fails `RRPost`. |

Not proved: that the constructor returns `Ok` for supported `prob` (totality). If the opaque
`SoftFloat` always failed, the theorems would hold vacuously; the runtime tests show it does not.

## Trusted

Each item is a hypothesis of the theorems, an `opaque` constant, a definition that states what
privacy means, or code that is not extracted.

1. **Directed scalar contract** (`DirectedContract`, a hypothesis). `SoftFloat` and Dashu are
   opaque and not verified. Each field is checked by reading `soft_float.rs` (see `scalar.lean`)
   and exercised by the directed-scalar tests. **Consistency is not checked**: no Lean model of
   the contract is built, so a contradictory contract would make the theorems vacuous.
2. **Entropy.** `<u64 as UniformTape>::sample` returns `Ok(from_index(i))` with `i` uniform on
   `[0, 2^64)`, or an input-independent `Err`. It is opaque; `from_index` is extracted.
3. **Erasure.** `into_measurement` stores `move |x| f(x, T::sample()?)` and the privacy map
   unchanged. It is not extracted (Aeneas has no model of `Arc<dyn Fn>`;
   `upstream/dyn_fn_erasure`). The runtime tests `test_bool_erased_frequency` and
   `test_bool_erased_map_matches_certified_map` check it. Entropy and erasure do not depend on
   the mechanism, so one argument covers every certified constructor.
4. **Public wrapper.** `make_randomized_response_bool` is the one line
   `make_randomized_response_bool_certified(prob)?.into_measurement()`; `verify.sh` checks it.
5. **Semantics** (`Privacy.lean`, `Binary64.lean`, `UniformTape.lean`,
   `Assumptions/FunsExternal.lean`). These definitions *are* the specification:
   `MeasurementValid`, `MaxDivF64`/`MaxDivLe` (pure DP over all outcomes, including panics),
   `tapeCount`, `f64Val`. Review them as you would review a LaTeX proof's definitions.
6. **External models** (`Assumptions/`). `f64` is its bit pattern (`to_bits`/`from_bits` are the
   identity, which they are in Rust); the verified code does no float arithmetic. Formatting,
   `Backtrace::capture` and the domains' `Debug`/`Clone`/`PartialEq` impls are uninterpreted
   `opaque`s (they appear only on refusal paths or not at all). The hax-lean (CoreModels) and
   Aeneas library models of `core` are trusted.
7. **Toolchain.** cargo-hax 0.5.0, Charon nightly-2026.10.31, Aeneas build-2b9e3ea, Lean v4.35.0,
   Mathlib, hax-lean v0.3.41: that the extraction means what the Rust means.

There are no axioms, no mechanism-specific correspondence assumptions and no edits to generated
code.

## Mutation suite

`proofs/mutation_test.sh` (about 8 minutes once built) mutates the production sources, reruns `verify.sh`
(without the Rust tests) and requires the named rejection; controls must be accepted.

| Mutation | Result |
|---|---|
| `leak_input`: the function returns `x` on every tape | rejected: `rrF_call` (`make_randomized_response_bool.lean`) |
| `zero_privacy_map`: the map returns `+0.0` for `d_in ≥ 1` | rejected: the installed map no longer meets `MapSpec` (`rr_certified`) |
| `map_refuses`: the map returns `Err` for `d_in ≥ 1` | rejected: `MapSpec` (`rr_certified`) |
| `substitute_function`: another callable is installed (threshold `\| 1`) | rejected: `rrF_call` |
| `threshold_plus_one`: threshold `+ 1` on the exact branch | rejected: `threshold_from_bits_spec` (`bernoulli.lean`) |
| `lower_endpoint`: `lower_f64` instead of `upper_f64` | rejected: `upper_f64` is no longer extracted, so `upper_f64_ok` fails (`interval.lean`) |
| `finite_eps_at_one`: `f64::MAX` instead of `+∞` at `prob = 1` | rejected: `INFINITY_BITS` is no longer extracted, so `rr_epsilon_bound` fails |
| `range_relaxed`: accept `prob ≥ 0.4` | rejected: `HALF_BITS` is no longer extracted, so the range facts in `rr_certified` fail |
| `drop_generic_requires`: remove `requires` from `new` | rejected: `verify.sh` finds no `new.pre` |
| `drop_rr_theorem`: rename `rr_certified` | rejected: its dependents (`rr_private`) and the audit |
| `uncovered_caller`: a new fn calls `CertifiedMeasurement::<…>::new` with a leaking closure | rejected: coverage (Charon and source) |
| `uncovered_caller_plain`: a helper fn returning a leaking `CertifiedMeasurement` | rejected: coverage |
| `wrapper_substitutes_callable`: the public wrapper returns a leaking `Measurement` on one branch, keeping the certified line | rejected: wrapper gate (the body must be the certified line alone) |
| `control_equivalent_function`: `if !b { !x } else { x }` | **accepted**, as required |
| `control_equivalent_map`: `if d != 0 { eps } else { 0 }` (also reorders the closure's captures) | **accepted**, as required |
| `erasure_fixed_tape`: `into_measurement` passes `from_index(0)` instead of a sample | Lean **accepts** (erasure is trusted); the runtime test `test_bool_erased_frequency` rejects it |

Several rejections occur at a lemma that pins down a closure's behaviour (`rrF_call`, `MapSpec`,
`upper_f64_ok`) rather than at the privacy inequality. The semantic controls in `test.lean` show
that the same behaviours are genuinely invalid (three rejections, marked above, are dead-code effects: the mutated code no longer reaches a constant or function the proof names), and the accepted controls show that the lemmas
are not syntactic (one rewrites a branch, one also reorders a closure's captures).

## Upstream limitations

Reproducers are in `upstream/`; run `upstream/reproduce.sh`.

* **Aeneas: an `ensures` on a function returning `impl Trait` crashes Aeneas**
  (`upstream/ensures_impl_trait`). So the constructor's contract is the Lean theorem
  `rr_certified`, not a Rust `ensures`; the generic `requires` on `new` is in Rust.
* **Aeneas: no model of `dyn Fn`** (`upstream/dyn_fn_erasure`). So erasure is trusted.
* **hax selection:** `include` fails in workspaces whose members lack the root; `-p` is not
  forwarded to Charon; `requires` items are dropped under selection unless `_hax::json` is rooted;
  the default `{impl core::fmt::Debug for _}` opacity only matches impls at the crate root.
  Each is worked around in `hax.toml`.
* **Aeneas/CoreModels:** no `f64`, `Backtrace`, `alloc::fmt::format`, `Arguments::from_str`, or
  `bool` xor; the template gives opaque `fmt` functions a spurious backward function. Each is
  handled in `Assumptions/` or by writing the Rust differently (`binary64`, `if` instead of `^`).

## The `hax-lib` dependency

`hax-lib = "=0.5.0"` is an optional dependency, enabled by `contrib` (the only feature with
certified constructors). Outside hax (`--cfg hax`), its attributes are the identity: `requires`
and `ensures` disappear, and `#[hax_lib::opaque]`/`#[hax_lib::attributes]` leave the item as
written. The ghost functions (`measurement_valid`, `bounded`, `valid`) remain, return
`hax_lib::Prop` (a `bool` newtype) and are never called: no runtime cost.

* Transitive dependencies: `hax-lib-macros` (a proc macro) on `syn`/`quote`/`proc-macro2`,
  which OpenDP already builds; it additionally enables `syn`'s `visit` and `visit-mut` features.
  `num-bigint`/`num-traits` are `cfg(hax)` only.
* MSRV: no `rust-version` declared; it builds with Rust 1.88 (OpenDP's MSRV).
* Compile time: a clean single-threaded build of `hax-lib` with all its dependencies (including
  `syn`, `quote` and `proc-macro2`, which OpenDP builds anyway) takes about 3 s; the increment
  over OpenDP's own build is smaller.
* Vendoring: `cargo vendor` (used by `tools/r_stage.sh` for the R package) copies every lockfile
  package regardless of features, so the R source bundle gains `hax-lib`, `hax-lib-macros` and
  `hax-lib-macros-types` (small; their other dependencies are already vendored).
  `tools/r_stage.sh` excludes `rust/proofs`, `rust/.lake` and `*.lean` from the bundled sources.
* The exact pin (`=0.5.0`) must match cargo-hax; bump both together.
* Disabling it: build without `contrib`. Making it independent of `contrib` would need a
  dedicated feature and a `cfg_attr` on every specification attribute.

## Relation to `#[proven]` and the LaTeX proofs

`#[proven]` links a function to its pen-and-paper proof (`<fn>.tex` beside the Rust), and the
docs render it. The Lean proof of a certified constructor sits beside it too
(`<fn>.lean`). Recommendation:

* Keep the LaTeX proof as the human-readable argument, and keep `#[proven]` meaning "has a
  vetted proof document". For a certified constructor, the LaTeX proof should state the theorem,
  name the Lean theorem that mechanizes it (`rr_certified`), and argue only the trusted steps
  (erasure, entropy, the scalar contract), instead of repeating arithmetic that Lean checks.
* Do not let `#[proven]` imply machine checking. If the docs should show it, add a separate
  marker (for example, a "verified in Lean" link generated for registered certified
  constructors), driven by the same registry that `verify.sh` uses.
* Run `verify.sh` in CI on changes under `src/core/certified.rs`, a certified constructor, or
  `proofs/`, so the link from the docs to the theorem stays true.
