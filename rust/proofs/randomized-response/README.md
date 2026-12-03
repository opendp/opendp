# Verified production Boolean randomized response

`make_randomized_response_bool` in production OpenDP is built from closures whose privacy
guarantee is a Lean theorem. The theorem is about the closures as hax extracts them from this
crate, and it covers every runtime `prob: f64`. It uses stock hax 0.5.0 (Charon and Aeneas) and
Lean v4.35.0, with no compiler changes.

```
make_randomized_response_bool(prob)
  = make_randomized_response_bool_certified(prob)?   ── extracted; privacy proved in Lean
      .into_measurement()                            ── trusted erasure into Measurement
```

## What is proved

The proofs live in `lean/RandomizedResponse/Verification/`. The end-to-end theorems assume one hypothesis,
`C : DirectedContract SFT val`: the directed-rounding contract of the `SoftFloat` scalar (see
"Trusted" below). Write `p` for the binary64 value of `prob`.

| Theorem | Statement |
|---|---|
| `rr_certified` | For every `prob : F64`, if the extracted constructor returns `Ok m`, then: `prob` is in `[0.5, 1]`; `m.valid()` holds (that is, `CertifiedMeasurement::new`'s generic obligation for the installed closures); the installed threshold equals `p · 2^64` exactly; every `bool` is a member of the domain; and `m.map` returns on every `d_in`. |
| `rr_private` | For every `prob`, the returned `m`, neighbouring `x, y` (`x = y` or `d_in ≥ 1`), and every `d_out` that `m.map(d_in)` returns: `d_out` is a binary64 `ε`, and the outcome counts of `m.invoke_with_tape(x, ·)` and `m.invoke_with_tape(y, ·)` over the 2^64 tapes satisfy `count_x(o) ≤ e^ε · count_y(o)` for every outcome `o` (`ε = +∞` at `prob = 1`). It is derived from `rr_certified` alone. |
| `rr_distribution` | `m.invoke_with_tape(x, ·)` returns `x` on exactly `p · 2^64` tapes and `!x` on `(1 - p) · 2^64` tapes. No tape produces anything else: no error, panic or divergence. |
| `rr_new_pre` | The obligation itself: `measurement_valid` for the RR closures, for any threshold and privacy constant the code computes. |
| `rr_epsilon_bound` | The interval computation of the privacy constant returns an `ε` with `ln(p / (1 - p)) ≤ ε`, or `+∞` at `prob = 1`. |
| `threshold_from_bits_spec`, `thresholdNat_exact` | `bernoulli_u64_threshold_from_bits` (integer-only) computes `⌈p · 2^64⌉` for every `p` in `[0, 1]`. The ceiling is exact on `[0.5, 1]`. |
| `sub_encloses`, `div_upper`, `ln_upper` | `Interval<S>` enclosure against Mathlib reals, generic in the scalar `S`, under the contract. |
| `tapeCount_rr` | Counting over `Finset.range (2^64)` through `UniformTape::from_index`. Nothing is enumerated. |
| `new.spec.proof` | `CertifiedMeasurement::new`'s `requires ⇒ ensures`. It is proved once, generically. |
| `finite_eps_at_one_invalid`, `threshold_off_by_one_invalid`, `zero_map_invalid`, `leak_invalid`, `refusing_map_violates_rr_post` | Semantic controls showing the obligation and the contract are not vacuous. With a threshold of `2^64` (a leak), no finite privacy constant is valid. A threshold of `2^63 + 1` with `ε = 0` is not private. A `+0.0` map is invalid for every threshold above `2^63`. A map that refuses fails `RRPost`. |

`scripts/check.sh` audits every theorem in the table with `#print axioms`. It fails unless each
appears, and only with `[propext, Classical.choice, Quot.sound]`.

The results are partial correctness: they are statements about what the constructor *returns*.
The constructor calls opaque `SoftFloat` operations and formatting code, and those could in
principle panic or diverge. That would not release data. The proofs also do not show that the
constructor returns `Ok` for every supported `prob`. When a `SoftFloat` operation errs, the
constructor refuses, and in OpenDP a refusal is sound. So if the opaque `SoftFloat` always
erred, the end-to-end theorems would hold vacuously. Only the runtime tests (for example
`ln 3` at `prob = 0.75`) show that the constructor does return measurements.

## Layout

| File | Contents |
|---|---|
| `src/core/certified.rs` | `UniformTape` (fixed-width tape, `BITS`, `from_index`, trusted `sample`), `CertifiedMetric::close`, ghost `CertifiedMeasure::bounded`, ghost `measurement_valid`, and `CertifiedMeasurement`. `CertifiedMeasurement` has private fields; its only constructor is `new`, with `requires(measurement_valid(..))` and `ensures(valid())`. `into_measurement` erases into OpenDP's `Measurement` (`Function::new_fallible`, `PrivacyMap::new_fallible`, `Measurement::new`). |
| `src/measurements/randomized_response/mod.rs` | The production constructor. It does a range check on the bits, then computes the threshold from the bits and the privacy constant with `SInterval`, `+∞` at `prob = 1`. |
| `src/traits/samplers/bernoulli/mod.rs` | `bernoulli_u64_threshold_from_bits` (integer-only, exact) and `bernoulli_u64_from_tape`. `sample_bernoulli_u64` uses both. |
| `hax.toml` | The `randomized-response` scenario. |
| `lean/RandomizedResponse/Semantics.lean` | Definitions only: `f64Val` (IEEE 754 binary64 decoding into `EReal`), `tapeCount`, `MaxDivLe`, `MaxDivF64`, `MeasurementValid`. |
| `lean/RandomizedResponse/Assumptions/` | Lean meanings for the ghost items, and `opaque` declarations for the external items. There are no axioms. |
| `lean/RandomizedResponse/Verification/` | The proofs (about 1250 lines), the controls and the audit. |
| `scripts/` | `extract.sh`, `check.sh` (the full pipeline) and `mutation_test.sh`. |

Run `proofs/randomized-response/scripts/check.sh` from `rust/`. It runs the RR and Bernoulli
tests, extracts, applies the gates, builds, and audits the axioms.

## Selective extraction

Without selection, hax passes `--start-from crate`, and Charon translates 5365 functions. Some of
these, such as the interactive `WRAPPER` thread-locals, fail in Aeneas. With the scenario, the
Lean extraction has 76 definitions and 26 opaque externals, all reached from three roots:

```
--start-from-if-exists=<constructor>, <invoke_with_tape>, <map>   roots
--start-from-attribute=_hax::json                                  hax spec items (see below)
--opaque=crate  --include=crate::_                                 transparent iff reached
```

The obvious hax configurations do not narrow the translation:

* `include` compiles to a strict `--start-from`. Charon also drives the `opendp_tooling`
  workspace member, where the strict root does not exist, so extraction fails.
* hax does not forward `-p opendp` to Charon's cargo invocation.
* Passing `-- -p opendp` in `charon-args` breaks, because hax appends its own `--`.
* `--start-from-if-exists` alone adds a root but keeps `crate`.

The opaque-crate/include idiom works because Charon applies its most precise pattern.

Selection makes an unrooted constructor invisible to Lean, so `check.sh` gates the Rust source.
Every fn outside `core/certified.rs` that mentions `CertifiedMeasurement` at all (calls with
turbofish, helper fns returning one, return types) must:

* be listed in `COVERED` with an audited theorem;
* be a `--start-from-if-exists` root of the scenario.

Renaming the type with `use … as` is rejected. Construction outside `core::certified` is
impossible anyway, because the fields are private.

Two silent failures had to be gated:

* Under selection, the `requires` decoration items are not reached, so Aeneas emitted *no*
  precondition ("produced 0 FunctionSpec entries"). Rooting `_hax::json` fixes this.
  `extract.sh` now fails if `new.pre` is missing.
* hax's default opacity pattern `{impl core::fmt::Debug for _}` only matches impls at the crate
  root. The scenario adds module-prefixed patterns.

## Trusted

Each item below is a hypothesis of the theorems, an opaque Lean constant, or code that is not
extracted.

1. **`SoftFloat` directed rounding** (`DirectedContract`, a hypothesis). **Its consistency is
   not checked.** The contract constrains opaque constants, so no Lean model instance is built.
   A contradictory contract would make every theorem vacuous and still pass the audit. Each
   clause states the rounding direction that `traits::directed::soft_float` requests from
   Dashu's 256-bit directed contexts (`Up`/`Down`). The directed-scalar test suite exercises
   those directions at runtime. The contract
   covers `neg` (exact), comparisons (`gt`/`ge`/`le` decide on values), `exact` (exact from a
   finite `f64`), `to_f64` (rounds up), `sub` (down/up), `div` (up, for finite operands and a
   non-zero divisor) and `ln` (up, with `+∞ ↦ +∞`). The values are given by
   `val : SoftFloat → EReal`. The scalar's implementation (`traits::directed::soft_float`) is
   opaque, and Dashu is not verified. The interval code above the scalar is extracted and
   verified.
2. **Entropy.** `<u64 as UniformTape>::sample` (that is, `sample_from_uniform_bytes::<u64, 8>`)
   returns `Ok(from_index(i))` with `i` uniform on `[0, 2^64)`, or an input-independent `Err`.
   The function is opaque. `from_index` (`i as u64`) is extracted, and `tapeAt_u64` proves it is
   the identity on `[0, 2^64)`.
3. **Erasure.** `into_measurement` stores `move |x| f(x, T::sample()?)` and the privacy map
   unchanged. It is not extracted, because `Arc<dyn Fn>` has no Aeneas model. The
   `erasure_fixed_tape` mutation shows that Lean cannot see a broken erasure. The runtime test
   `test_bool_erased_frequency` rejects it, and `test_bool_erased_map_matches_certified_map`
   compares the erased map with the certified one. Neither the erasure nor entropy depends on
   the mechanism, so one argument covers every certified constructor.
4. **The public wrapper.** `make_randomized_response_bool(prob)` is one unextracted line:
   `make_randomized_response_bool_certified(prob)?.into_measurement()`. `check.sh` checks that
   this line is present verbatim.
5. **Ghost semantics** (`Semantics.lean`, `Assumptions/FunsExternal.lean`). These definitions are
   *what privacy means*, and they need review: `MeasurementValid`, `MaxDivF64`/`MaxDivLe` (pure
   DP over all outcomes of `RustM`, including panics), and `f64Val`.
6. **Models.**
   * `f64` is modelled as `U64` bits, with `to_bits` and `from_bits` as the identity. Rust's
     `to_bits` and `from_bits` are bit transmutes, and the verified code does no float
     arithmetic.
   * Formatting (`format`, `Arguments::from_str`), `Backtrace::capture`, and the `Debug`, `Clone`
     and `PartialEq` impls of the domains are opaque. They appear only on refusal paths, or not
     at all in the guarantee. Membership uses `Option::clone` on `None`, which CoreModels defines.
   * The CoreModels and Aeneas library models are trusted (for example, `From<u64> for u128`).
7. **Toolchain.** hax 0.5.0, Charon nightly-2026.10.31, Aeneas build-2b9e3ea, Lean v4.35.0 and
   Mathlib.

There are no mechanism-specific correspondence axioms, and no generated function body was patched.

## Mutation suite

`scripts/mutation_test.sh` applies each mutation to the production sources, reruns the pipeline,
and requires the expected rejection.

Each row gives where the pipeline rejected the mutation. Results come from the full run, plus
targeted reruns after the coverage gate and `MapSpec` were introduced.

| Mutation | Result |
|---|---|
| `leak_input`: the function returns `x` on every tape | rejected: `rrF_call` (`Verification/RandomizedResponse.lean`) |
| `zero_privacy_map`: the map returns `0` for `d_in ≥ 1` | rejected: the installed map no longer meets `MapSpec` (`Theorems.lean`) |
| `map_refuses`: the map returns `Err` for `d_in ≥ 1` | rejected: `MapSpec` (`Theorems.lean`) |
| `threshold_plus_one`: threshold `+ 1` on the supported branch | rejected: `threshold_from_bits_spec` (`Threshold.lean`) |
| `lower_endpoint`: `lower_f64` instead of `upper_f64` | rejected: `upper_f64_ok` no longer applies (`Interval.lean`) |
| `finite_eps_at_one`: `f64::MAX` instead of `+∞` at `prob = 1` | rejected: `rr_epsilon_bound` (`RandomizedResponse.lean`) |
| `range_relaxed`: accept `prob ≥ 0.4` | rejected: the range facts in `rr_certified` (`Theorems.lean`) |
| `drop_generic_requires`: remove `requires` from `new` | rejected: `extract.sh` finds no `new.pre` |
| `drop_rr_theorem`: rename `rr_certified` | rejected: the audit and its dependents (`Theorems.lean`) |
| `uncovered_caller`: a new fn calls `CertifiedMeasurement::<…>::new` with a leaking closure | rejected: source coverage gate |
| `uncovered_caller_plain`: a helper fn returning a leaking `CertifiedMeasurement` | rejected: source coverage gate |
| `control_equivalent_function`: `if !b { !x } else { x }` | **accepted**, as required |
| `control_equivalent_map`: `if d != 0 { eps } else { 0 }`, which also reorders the closure's captures | **accepted**, as required |
| `erasure_fixed_tape`: `into_measurement` passes `from_index(0)` instead of a sample | Lean **accepts**, because erasure is trusted. The runtime test `test_bool_erased_frequency` rejects it. |

Several rejections happen at an intermediate lemma that pins down the closure's behaviour
(`rrF_call`, `MapSpec`, `upper_f64_ok`), not at the privacy inequality itself. These include
dead-code effects, such as `INFINITY_BITS` or `upper_f64` no longer being extracted. The Lean
controls in `Negative.lean` show that the same behaviours are *semantically* invalid:
`leak_invalid`, `zero_map_invalid`, `finite_eps_at_one_invalid`, `threshold_off_by_one_invalid`
and `refusing_map_violates_rr_post`. The two accepted controls show that the lemmas are not
syntactic: one rewrites the branch, and the other also changes the closure's capture layout.

## Workarounds and upstream requests

* **Aeneas: `ensures` on a function returning `impl Fn` crashes Aeneas.** The reproducer is
  `verification/hax_measurement_poc/probes/ensures_impl_trait`. The constructor's contract is
  therefore the Lean theorem `rr_certified` rather than a Rust `ensures`. The generic `requires`
  on `new` is still in Rust, and it is still discharged.
* **Aeneas/CoreModels: no `f64`, `Backtrace`, `alloc::fmt::format` or `Arguments::from_str`, and
  no `bool` xor.** These are supplied in `Assumptions/`. The RR closure uses an `if` instead of `^`.
* **Aeneas template: opaque `fmt` functions get a spurious backward function.** This does not
  match CoreModels' `Debug` class. The signature is fixed in `Assumptions/FunsExternal.lean`.
* **hax:**
  * forward `-p` to Charon;
  * allow `include` with workspace members that lack the root;
  * keep spec decorations under selection;
  * match `Debug` impls outside the crate root.
* **`dyn Fn`:** there is no Aeneas model, so erasure stays trusted.
* **Cost:** `hax-lib` (`=0.5.0`) is now a normal dependency of `opendp`. The ghost functions
  return `hax_lib::Prop`, and the attributes are compiled away. Making it optional behind a
  feature would need `cfg_attr` on every spec attribute.
* **Not done:** a proof that `sample_from_uniform_bytes` (`from_be_bytes` over 8 uniform bytes)
  is uniform on `u64`. This would shrink the entropy assumption to "the bytes are uniform".
