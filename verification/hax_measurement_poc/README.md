# Verified OpenDP measurement construction with Hax + Lean (proof of concept)

This crate is a minimal slice of OpenDP's core abstractions (`Domain`, `Metric`,
`Measure`, `Function`, `PrivacyMap`, `Measurement`). It is extracted to Lean with
**stock** `cargo-hax` (Lean backend) and verified against Mathlib.

- `Measurement::new` carries a **generic** differential-privacy obligation
  about the function and privacy map actually passed to it.
- `make_randomized_response_bool` is the first consumer. It discharges that
  obligation in Lean.

```
scripts/check.sh            # extract → Lean build → sorry / axiom gates
scripts/mutation_test.sh    # required mutations must fail verification
scripts/probe_higher_order.sh  # Hax/Aeneas support for closures (see probes/)
cargo test                  # executable behaviour matches the theorems
```

Toolchain: cargo-hax `1f0259212f` (checked by `extract.sh`), Lean
`v4.29.0-rc1`, Mathlib `33a7291a` (the commit that moved to Hax's toolchain),
and Hax's Lean library from the same Hax commit, with Qq pinned to Mathlib's
revision. The first build needs Mathlib's cache (`lake exe cache get`).

## How the pieces fit

```
Rust (src/)                         Lean
───────────                         ────
trait Domain { member }        ──►  class Domain   (executable member)
trait Metric { close  : Prop } ──►  class Metric   (ghost: d(x,y) ≤ d)
trait Measure{ bounded: Prop } ──►  class Measure  (ghost: D(f x, f y) ≤ d)
Function { fn(&TI, u8) -> TO } ──►  TI → u8 → RustM TO
PrivacyMap { fn(&DI) -> DO }   ──►  DI → RustM DO
measurement_valid(..) -> Prop  ──►  OpenDPHax.MeasurementValid  (Semantics.lean)

Measurement::new
  requires measurement_valid(dom, function, metric, measure, map)
  ensures  m.function = function ∧ m.privacy_map = map ∧ m.valid()

make_randomized_response_bool
  ensures  m.valid()
  proof    hax_mvcgen uses new's contract; the precondition is closed by
           OpenDPHax.rr_measurement_valid after showing the installed
           function = rrSpec and map = rrMapSpec
```

**Semantics** (`proofs/lean/OpenDPHax/Semantics.lean`, definitions only):

- **Explicit finite randomness.** A function gets one tape `r : u8`. The output
  distribution on `x` is the push-forward of the uniform distribution on all 256
  tapes: `tapeProb p o = |{r | p r = o}| / 256`. Outcomes range over *all* of
  `RustM O`, so panics and overflows are observable outcomes, not lost mass.
- **`MaxDivLe p q ε`** holds iff for every outcome `o`, `tapeProb p o ≤ e^ε · tapeProb q o`.
- **`MeasurementValid member close bounded map`** holds iff for all `x y d_in d_out`:
  if `x` and `y` are members, `close x y d_in` holds, and `map d_in = ok d_out`,
  then `bounded x y d_out` holds. This is OpenDP's privacy-map guarantee.

**Instances.** These are embedded in Rust as `lean_prop_expr!` ghost method bodies:

- `DiscreteDistance.close x y d` is `x = y ∨ 1 ≤ d`.
- `MaxDivergence.bounded f x y d` is `MaxDivLe (f x) (f y) d`.

## Final theorems (`proofs/lean/OpenDPHax/Theorems.lean`)

```lean
theorem make_randomized_response_bool_valid :
    ∃ m, make_randomized_response_bool ⟨⟩ = RustM.ok m ∧
      MeasurementValid (Domain.member _ m.input_domain) (Metric.close _ _ m.input_metric)
        (fun x y d => Measure.bounded _ _ _ m.output_measure m.function.function x y d)
        m.privacy_map.map

theorem make_randomized_response_bool_private :      -- through the public API
    ∃ m, make_randomized_response_bool ⟨⟩ = RustM.ok m ∧
      ∀ x y d_in d_out, (x = y ∨ 1 ≤ d_in.toNat) → Impl_3.map … m d_in = ok d_out →
        MaxDivLe (Impl_3.invoke … m x) (Impl_3.invoke … m y) d_out.toNat

theorem make_randomized_response_bool_distribution :  -- exact semantics of invoke
    ∃ m, make_randomized_response_bool ⟨⟩ = RustM.ok m ∧ ∀ x,
      tapeProb (invoke m x) (ok x) = 3/4 ∧ tapeProb (invoke m x) (ok !x) = 1/4

theorem leak_invalid     : ¬ MeasurementValid … (fun x _ => pure x) map   -- any map with map 1 = ok d
theorem zero_map_invalid : ¬ MeasurementValid … rrSpec (fun _ => pure 0)
```

The first two are derived from the Hax-generated `Spec` of
`make_randomized_response_bool`, not by unfolding its body.

**Axiom audit.** Building `OpenDPHax/Axioms.lean` reports the same result for
`Impl_3.new.spec`, `make_randomized_response_bool.spec`, and all five theorems above:

```
depends on axioms: [propext, Classical.choice, Quot.sound]
```

There is no `sorryAx` and no `Lean.ofReduceBool`: no `native_decide` is used,
and Hax's default `bv_decide` steps never execute. `check.sh` fails on any
other axiom. It also fails if the extraction or the hand-written Lean contains
`sorry`, `admit`, `axiom` or `native_decide`. Tape counts (192 and 64) are
proved with `decide +kernel`.

## Acceptance criteria

| # | Criterion | Evidence |
|---|---|---|
| 1 | Rust constructor returns a `Measurement` | `make_randomized_response_bool() -> Measurement<…>`; `cargo test` invokes it |
| 2 | `Measurement::new` has a generic validity obligation | `requires measurement_valid(..)`, generic in `DI, TO, MI, MO`; `Impl_3.new.spec` is verified generically |
| 3 | The obligation refers to the actual function and map | The `requires` passes the `function` and `privacy_map` arguments themselves. The verification condition contains the extracted closure bodies (see the `vc1.pre` goal) |
| 4 | Randomized response discharges it in Lean | `make_randomized_response_bool.spec` via `rr_measurement_valid` |
| 5 | Invoking preserves verified semantics | `make_randomized_response_bool_private` (stated via `invoke`/`map`) and `…_distribution` (exact 3/4) |
| 6 | Leaking mutation fails | `mutation_test.sh` `[leak_input]` fails; `leak_invalid` shows the obligation is false |
| 7 | Zero-map mutation fails | `mutation_test.sh` `[zero_privacy_map]` fails; `zero_map_invalid` shows the obligation is false |
| 8 | No compiler changes, `sorry`, or distributional axioms | Stock cargo-hax and Hax Lean library; axiom audit above; randomness is an explicit tape, so no sampler axiom exists |
| 9 | Axioms and trusted boundaries reported | Axiom audit above; trusted boundaries below |

Mutation run output:

```
[leak_input] verification failed as required.        extraction/…lean: unsolved goals
[zero_privacy_map] verification failed as required.  extraction/…lean: unsolved goals
[drop_constructor_contract] verification failed as required.  Theorems.lean: Unknown constant …make_randomized_response_bool.spec
[baseline] verification succeeds
```

## Trusted boundaries

1. **Hax translation (Rust → Lean).** We trust the frontend and Lean backend to
   faithfully translate the Rust semantics, and we trust that rustc compiles the
   same program Hax saw.
2. **Hax Lean library models.** `RustM` and the primitive operations (`<?`,
   `==?`, `!?`, `UInt8`/`UInt32` arithmetic) are trusted models of Rust. The
   `Spec` structure and `hax_mvcgen` are *not* trusted: they produce
   kernel-checked proof terms.
3. **The one-line header patch.** `scripts/extract.sh` inserts
   `import OpenDPHax.Prelude` after `import Hax`. It checks that this is the
   only difference from the raw output and that there is no `sorry`. This is
   needed because the Lean backend hard-codes its imports (`HEADER` in
   `hax/rust-engine/src/backends/lean.rs`) and has no CLI option for them.
4. **Semantic definitions.** These are the specification itself, so they must
   be reviewed for meaning:
   - `tapeProb`, `MaxDivLe` and `MeasurementValid` in `Semantics.lean`.
   - The `lean_prop_expr!` bodies of `DiscreteDistance::close` and
     `MaxDivergence::bounded` in `src/core.rs`.
   - The `lean_prop_expr!` text of `measurement_valid`, which names the
     extracted classes by their Lean names. Lean type-checks all of it.
5. **Randomness source.** The theorems are about a uniformly random tape
   `u8`. The crate has no RNG: whoever calls `invoke` must supply a uniform
   byte. A real deployment needs a trusted uniform-byte source (OpenDP's
   `fill_bytes`). That is outside this proof.
6. **Call-site enforcement.** Hax's Lean backend only checks a callee's
   `requires` inside callers that have their own contract. An un-annotated
   Rust function could call `Measurement::new` unchecked. In this PoC:
   - The fields are private, so `new` is the only constructor.
   - The guarantee is stated per constructor, as a theorem that depends on that
     constructor's `Spec`. The `drop_constructor_contract` mutation shows that
     removing the contract breaks the end-to-end theorem.
   - A hand-written `lean::proof` cannot bypass the guarantee either. The
     postcondition is validity of the *installed* fields, and for the mutated
     programs that statement is false (`leak_invalid`, `zero_map_invalid`).
7. **Lean kernel, Mathlib, and the three standard axioms.**

The proof script strings in `#[hax_lib::lean::proof(...)]` are not trusted.

## Deviations from OpenDP

| OpenDP | Here | Why |
|---|---|---|
| `Function(Arc<dyn Fn(&TI) -> Fallible<TO>>)` | `fn(&TI, u8) -> TO` | Hax turns `dyn Fn` into a silent `sorry`, and generic `F: Fn` hits HAX0001 (hax#1923). See `probes/higher_order/README.md` |
| Sampling inside the function | Explicit random tape argument (one byte) to `invoke` | Explicit finite randomness, so no distributional axiom is needed |
| `Fallible<…>` results | Plain results; panics are `RustM` outcomes counted by `tapeProb` | Keep the slice small |
| `MaxDivergence` distance `f64` | `u32` (integer ε) | Floats are opaque in Lean |
| `AtomDomain<bool>` | `AtomDomainBool` | Avoid `PhantomData` |
| `Metric`/`Measure` are marker traits | Ghost `Prop`-returning methods `close` / `bounded` | Gives the generic obligation access to their semantics |
| Public `Measurement` fields; `new` returns `Fallible<Self>` | Private fields; `new` returns `Self` | Make `new` the only constructor |
| Randomized-response privacy map returns `ln(p/(1-p))` | Returns `2` (≥ ln 3) for `d_in > 0` | Integer ε, as the brief specifies |

## Role of Aeneas

Aeneas was evaluated (`probes/higher_order`) but is **not** in the verified
pipeline.

- It rejects function-pointer fields ("Arrow types are not supported yet").
  Those are the only higher-order form Hax extracts cleanly.
- It rejects `dyn Fn`.
- It does extract generic `F: Fn` closures cleanly, which Hax cannot
  (hax#1923). That makes Aeneas the viable route if constructors move to
  statically dispatched closures.

Hax's `RustM` is Aeneas's `Result` monad (`ok`/`fail`/`div`), so the semantics
in `Semantics.lean` carry over to Aeneas output with renaming. What does not
carry over is the contract mechanism (`requires`/`ensures` → `Spec`): Aeneas
has no source-level contracts, so the constructor obligation would have to be
stated as a Lean theorem about the extracted constructor.

## Next steps

- Teach Hax's Lean backend `dyn Fn` (or the `Fn::Output` constraint, #1923) and
  configurable imports. Those are the two missing features.
- Replace the one-byte tape with byte arrays, and connect `fill_bytes` as the
  single randomness boundary.
- Add `Fallible`, `f64` ε via rational bounds, and more constructors. Each one
  only needs its own `rr_measurement_valid`-style lemma.
