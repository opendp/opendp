# Verified OpenDP measurement construction: concrete closures, verified before erasure

This proof of concept uses **stock cargo-hax 0.5.0**, whose Lean backend is Charon + Aeneas (Aeneas `build-2b9e3ea`, Lean `v4.35.0`, hax Lean library `v0.3.41`, and Mathlib through Aeneas).

A generic certified constructor carries a Rust `requires` that names the concrete `Fn` closures it receives. A parameterized randomized response discharges that obligation in Lean for **every** runtime probability. A single generic step then erases the closures into OpenDP's `Arc<dyn Fn>` representation.

## Research question: answer

**Yes, with one small trusted boundary and one upstream bug to work around.** Hax 0.5 with Lean can verify a measurement constructor's guarantee over the concrete Rust closures it builds, before their types are erased:

- It needs no bespoke compiler and no compiler patches. It also needs no patch to generated files; the previous legacy-backend version of this PoC needed a one-line header patch.
- The mathematics is small: about 530 handwritten Lean lines, on top of Mathlib.

What remains:

1. **The erasure step itself is trusted.** Aeneas rejects `dyn Fn`, so all of `src/erasure.rs` (115 lines) is unseen by Lean. About 20 of those lines are `erase` and `sample_tape`; the rest are OpenDP's `Function`, `PrivacyMap` and `Measurement` types and their `invoke` and `map` methods. Their contract is generic and holds no mechanism-specific knowledge (see *Trusted boundaries*).
2. **The randomized-response constructor's contract is a Lean theorem, not a Rust `ensures`.** Any `ensures` on a function returning `impl Fn` crashes Aeneas (reproducer in `probes/ensures_impl_trait`). The generic constructor's `requires` is still in Rust, and it is still discharged.

## Commands

```
scripts/check.sh          # cargo test → extract → gates → lake build → axiom audit
scripts/mutation_test.sh  # 9 mutations Lean must reject, 2 equivalent controls it must accept, 1 inside the trusted boundary
scripts/probe.sh          # higher-order extraction probes (Task 1)
```

Prerequisites:
- `cargo install --locked cargo-hax --version 0.5.0`. The scripts look in `$HAX_BIN`, which defaults to `~/.local/hax-0.5/bin`. hax downloads Aeneas and Charon itself.
- `elan`.
- On the first build, run `lake exe cache get` in `proofs/lean`.

## Task 1: which callables extract (`probes/`, `scripts/probe.sh`)

The previous version of this PoC used the **legacy** Lean backend, which `cargo hax into lean` no longer runs. The limits found there are obsolete; [hax#1923](https://github.com/cryspen/hax/issues/1923) was closed as legacy-only.

| Representation | hax 0.5 (Charon/Aeneas) |
|---|---|
| Generic `F: Fn(&I, Tape) -> O`, capturing `move` closure | **Works.** Each closure becomes its captured environment plus a generated `Fn` instance whose `call` is the closure body. |
| Custom `trait Callable<I, O>`, named struct impl | **Works.** |
| Blanket `impl<F: Fn(&I, Tape) -> O> Callable<I, O> for FromFn<F>` | **Works.** It does not reintroduce the associated-type problem. |
| `hax_lib::forall` over a call of the closure, in a `requires` | **Works.** It becomes a real obligation, `certified.pre`. |
| Opaque ghost function or trait method, generic over `F: Fn` | **Works.** It becomes a hand-owned `Assumptions/` declaration, which we turn into a `def`. |
| `Arc<dyn Fn>` | **Rejected loudly**: "Dynamic trait types are not supported yet" and "Higher-ranked vtables are not supported". |
| `ensures` on a function whose return type contains `impl Fn` | **Aeneas crash**: `invalid_arg` in `extract_generic_args` from `ExtractHaxSpecs.emit_holds`. This also happens with Aeneas nightly `124ee2f` (2026-12-03). A `requires` alone works. |

The smallest working example is `probes/closures/src/lib.rs`. Approach C (an explicit closure environment) was not needed.

## Architecture

```
Rust, extracted and verified (src/core.rs, src/measurements/)        Lean
────────────────────────────────────────────────────────            ────
trait Domain { member }  trait Metric { close<T> }                  structures with instances
trait Measure { bounded<F: Fn>  -- ghost, opaque }        ──►       def in Assumptions/FunsExternal.lean
fn measurement_valid(dom, met, mea, &F, &P) -> Prop  -- opaque ──►  def := ok (MeasurementValid …)

CertifiedMeasurement<DI, MI, MO, F, P>   (private fields)
  new  requires measurement_valid(&dom, &met, &mea, &function, &privacy_map)
       ensures  m.valid()                            ── new.spec.proof (generic, once)
  invoke_with_tape(x, tape), map(d), into_parts()

make_randomized_response_bool_certified(numerator: u8)
  closures:  move |arg, tape| Ok(if tape < numerator { *arg } else { !*arg })
             move |d_in| Ok(if *d_in == 0 { 0 } else { epsilon })   (epsilon = rr_epsilon(numerator))
  calls CertifiedMeasurement::new(…, closure, closure)   ── rr_certified_spec

Rust, trusted (src/erasure.rs, #[hax_lib::exclude])
  Function / PrivacyMap / Measurement   -- OpenDP's Arc<dyn Fn> representation and invoke/map API
  erase(certified) -> Measurement       -- function(arg, sample_tape()?), map unchanged
  make_randomized_response_bool(numerator) = erase(make_randomized_response_bool_certified(numerator)?)
```

The obligation of `CertifiedMeasurement::new` is stated over the generic `function: F` and `privacy_map: P` actually passed in. In the randomized-response proof, those are the Aeneas-generated `Fn` instances of the two closures. Their bodies are the closure bodies, and their captured state is `numerator` and `epsilon`.

## Task 4: the generic contract (`OpendpHaxPoc/Semantics.lean`)

```lean
def MeasurementValid (member : C → RustM Bool) (close : C → C → Din → RustM Bool)
    (bounded : C → C → Dout → RustM Prop) (map : Din → RustM (Result Dout E)) : Prop :=
  (∀ d_in, ∃ r, map d_in = .ok r) ∧                      -- map never panics or diverges
  ∀ x y d_in d_out, member x = .ok true → member y = .ok true → close x y d_in = .ok true →
    map d_in = .ok (.Ok d_out) → (bounded x y d_out).holds
```

- **Map fallibility.**
  - The previous version was vacuous for a map that panics or diverges. The totality clause now rules that out.
  - An `Err` from the map is allowed. In OpenDP an `Err` is a refusal to certify, which is sound, so requiring success generically would be stronger than OpenDP.
  - Whether a map succeeds where it should is a property of each constructor. For randomized response it is part of `rr_certified_spec`: `∀ d, map d = ok (Ok _)`.
- **Function errors, panics and divergence** need no clause. The output distribution ranges over all of `RustM (Result TO Error)`, so they are observable outcomes counted by `tapeProb`, not lost probability mass. `RustM` is Aeneas's interaction-tree monad, and distinguishing outcomes as finely as Lean equality does can only make `MaxDivLe` harder to satisfy.
- **Membership and closeness** are executable Rust (`member`, `close`). An input that makes them panic is treated as "not a member" or "not close". The guarantee covers only members.
- **Distances** are `u32` (input) and an integer ε (output), so every value is valid.
- **Measure.** `MaxDivLe p q ε := ∀ o, tapeProb p o ≤ exp ε · tapeProb q o`, where `tapeProb p o = |{t : U8 | p t = o}| / 256`.

**Enforcement coverage: verified constructors are not a global type invariant.** Hax adds a callee's `requires` to the proof obligations only in proofs that use the callee's spec. A Rust function without a contract can call `CertifiedMeasurement::new` without any check. Private fields alone don't prevent that, because `new` is `pub`. Mitigation in this PoC:
- `check.sh` lists every extracted function that calls `CertifiedMeasurement.new`.
- It fails unless each one has an audited theorem.
- The `uncovered_caller` mutation shows this check rejecting a new caller.

This gives coverage within the extracted crate. Code that is not extracted is outside it: callers in other crates, or code marked `exclude`.

## Final theorems (`proofs/lean/OpendpHaxPoc/Verification/`)

These are the exact statements, copied from the source and namespaced in `OpenDPHax` unless noted. The abbreviations are defined in `RandomizedResponse.lean` and `Theorems.lean`:
- `rrF` and `rrP` are the Aeneas-generated `Fn` instances of the two closures.
- `DomI`, `MetI` and `MeaI` are the `AtomDomainBool`, `DiscreteDistance` and `MaxDivergence` instances.
- `RRCertified` is the returned `CertifiedMeasurement` type.

`core.CertifiedMeasurement.new.spec` is hax's generated statement. It unfolds to `(new.pre …).holds → ⦃⌜True⌝⦄ new … ⦃⇓ m => ⌜(new.post … m).holds⌝⦄`, where `pre` is `measurement_valid` of the arguments and `post` is `m.valid()`.

```lean
-- Core.lean:14
theorem core.CertifiedMeasurement.new.spec.proof {DI MI MO TO F P : Type _}
    {Clause0_Carrier : Type} {Clause1_Distance Clause2_Distance : Type _}
    (DomainInst : core.Domain DI Clause0_Carrier)
    (MetricInst : core.Metric MI Clause1_Distance)
    (MeasureInst : core.Measure MO Clause2_Distance)
    (FInst : core.ops.function.Fn F (Clause0_Carrier × Std.U8) (core.result.Result TO core.Error))
    (PInst : core.ops.function.Fn P Clause1_Distance (core.result.Result Clause2_Distance core.Error))
    (input_domain : DI) (input_metric : MI) (output_measure : MO) (function : F)
    (privacy_map : P) :
    core.CertifiedMeasurement.new.spec DomainInst MetricInst MeasureInst FInst PInst
      input_domain input_metric output_measure function privacy_map

-- RandomizedResponse.lean:138
theorem rr_measurement_valid (n : Std.U8) (hn : 128 ≤ n.val) (e : Std.U32)
    (he : n.val ≤ 2 ^ e.val * (256 - n.val)) :
    (core.measurement_valid core.AtomDomainBool.Insts.Opendp_hax_pocCoreDomainBool
      core.DiscreteDistance.Insts.Opendp_hax_pocCoreMetricU32
      core.MaxDivergence.Insts.Opendp_hax_pocCoreMeasureU32 rrF rrP () () () n e).holds

-- Theorems.lean:22
def RRPost (n : Std.U8) : core.result.Result RRCertified core.Error → Prop
  | .Ok m =>
      (core.CertifiedMeasurement.valid DomI MetI MeaI rrF rrP m).holds ∧
      ∀ d, ∃ d', core.CertifiedMeasurement.map DomI MetI MeaI rrF rrP m d = .ok (.Ok d')
  | .Err _ => n.val < 128

-- Theorems.lean:36
theorem rr_certified_spec (n : Std.U8) :
    ⦃ ⌜ True ⌝ ⦄ make_randomized_response_bool_certified n ⦃ ⇓ r => ⌜ RRPost n r ⌝ ⦄

-- Theorems.lean:60
theorem rr_private (n : Std.U8) (hn : 128 ≤ n.val) :
    ∃ m, make_randomized_response_bool_certified n = .ok (.Ok m) ∧
      ∀ (x y : Bool) (d_in d_out : Std.U32), (x = y ∨ 1 ≤ d_in.val) →
        core.CertifiedMeasurement.map DomI MetI MeaI rrF rrP m d_in = .ok (.Ok d_out) →
        MaxDivLe (fun t => core.CertifiedMeasurement.invoke_with_tape DomI MetI MeaI rrF rrP m x t)
          (fun t => core.CertifiedMeasurement.invoke_with_tape DomI MetI MeaI rrF rrP m y t)
          d_out.val

-- Theorems.lean:87
theorem rr_distribution (n : Std.U8) (hn : 128 ≤ n.val) :
    ∃ m, make_randomized_response_bool_certified n = .ok (.Ok m) ∧ ∀ x : Bool,
      tapeProb (fun t => core.CertifiedMeasurement.invoke_with_tape DomI MetI MeaI rrF rrP m x t)
          (.ok (.Ok x)) = n.val / 256 ∧
      tapeProb (fun t => core.CertifiedMeasurement.invoke_with_tape DomI MetI MeaI rrF rrP m x t)
          (.ok (.Ok (!x))) = (256 - n.val : ℕ) / 256

-- Negative.lean:14
abbrev RRValidFor (f : Bool → Std.U8 → RustM (core.result.Result Bool core.Error))
    (map : Std.U32 → RustM (core.result.Result Std.U32 core.Error)) : Prop :=
  MeasurementValid (DomI.member ())
    (fun x y d => MetI.close core.Bool.Insts.CoreCmpPartialEqBool () x y d)
    (fun x y d => .ok (MaxDivLe (f x) (f y) d.val)) map

-- Negative.lean:23
theorem measurement_valid_iff_RRValidFor {F P : Type}
    (FInst : core.ops.function.Fn F (Bool × Std.U8) (core.result.Result Bool core.Error))
    (PInst : core.ops.function.Fn P Std.U32 (core.result.Result Std.U32 core.Error))
    (f : F) (p : P) :
    (core.measurement_valid DomI MetI MeaI FInst PInst () () () f p).holds ↔
      RRValidFor (fun x t => FInst.call f (x, t)) (PInst.call p)

-- Negative.lean:34
theorem refusing_map_violates_rr_post (n : Std.U8) (m : RRCertified) (d : Std.U32)
    (err : core.Error)
    (hmap : core.CertifiedMeasurement.map DomI MetI MeaI rrF rrP m d = .ok (.Err err)) :
    ¬ RRPost n (.Ok m)

-- Negative.lean:49
theorem leak_invalid (map : Std.U32 → RustM (core.result.Result Std.U32 core.Error)) (d : Std.U32)
    (hmap : map 1#u32 = .ok (.Ok d)) :
    ¬ RRValidFor (fun x _ => .ok (.Ok x)) map

-- Negative.lean:63
theorem zero_map_invalid (n : Std.U8) (hn : 128 < n.val) :
    ¬ RRValidFor (fun x t => rrF.call n (x, t)) (fun _ => .ok (.Ok 0#u32))

-- Negative.lean:78
theorem fail_map_invalid {C Din Dout E : Type _} (member : C → RustM Bool)
    (close : C → C → Din → RustM Bool) (bounded : C → C → Dout → RustM Prop)
    (map : Din → RustM (core.result.Result Dout E)) (d : Din) (err : Error)
    (hmap : map d = .fail err) : ¬ MeasurementValid member close bounded map

-- Negative.lean:88
theorem div_map_invalid {C Din Dout E : Type _} (member : C → RustM Bool)
    (close : C → C → Din → RustM Bool) (bounded : C → C → Dout → RustM Prop)
    (map : Din → RustM (core.result.Result Dout E)) (d : Din)
    (hmap : map d = .div) : ¬ MeasurementValid member close bounded map
```

ε is the smallest `k` with `n ≤ 2^k (256 − n)`, computed by an if-ladder in Rust. It is sound because `2 ≤ e`. It is conservative, at most about 0.7 nats above `ln(n/(256−n))`. Aeneas's `step*` proves that `rr_epsilon` meets its bound and that none of its checked `u32` operations overflow.

## Axiom audit

`OpendpHaxPoc/Verification/Axioms.lean` runs `#print axioms` on the 11 theorems above. `check.sh` requires each of them to print exactly

```
depends on axioms: [propext, Classical.choice, Quot.sound]
```

The check fails if any expected line is missing, if any other axiom set appears, or if the build reports `declaration uses 'sorry'`. It also checks:
- **No forbidden keywords:** the handwritten Lean (`Semantics.lean`, `Assumptions/*`, `Verification/*`) contains no `sorry`, `admit`, `axiom` or `native_decide`.
- **No `axiom` left for the opaque Rust items:** the seeded `axiom` declarations for `measurement_valid` and `MaxDivergence::bounded` have been replaced by `def`s.
- **`sorry` stubs stay out of the build:** hax's `Extraction/ProofObligations.lean` (the stubs) is never imported, and the imported generated files contain no `sorry`.
- **Aeneas output is clean:** extraction reports no Aeneas error or warning.

## Mutation tests (`scripts/mutation_test.sh`)

The Lean cases run with the Rust tests switched off, so the rejection must come from Lean. Each case asserts *which* file or check fails first.

| # | Mutation | Result | First failure |
|---|---|---|---|
| 1 | `leak_input`: the function returns `*arg` on every tape | rejected | `RandomizedResponse.lean` `rr_call` (installed function's semantics) |
| 2 | `zero_privacy_map`: the map returns `epsilon - epsilon` | rejected | `RandomizedResponse.lean` `rr_map_call` |
| 3 | `substitute_callable`: a different closure at the call site, `tape < (numerator \| 255)` (fixed 255/256) | rejected | `RandomizedResponse.lean` `rr_call` |
| 4a | `drop_generic_requires`: `CertifiedMeasurement::new` loses its `requires` | rejected | `Core.lean` `new.spec.proof` |
| 4b | `erasure_fixed_tape`: erasure calls `function(arg, 0)` | **Lean accepts** (trusted boundary) | only the runtime test `erased_invoke_frequency` rejects it |
| 5a | `map_panics`: the map computes `epsilon + u32::MAX` (overflow) | rejected | `rr_map_call` |
| 5b | `map_diverges`: the map loops forever for `d > 0` | rejected | `rr_map_call` |
| 5c | `map_refuses`: the map returns `Err` for `d > 0` | rejected | `rr_map_call` |
| 6 | `drop_rr_contract`: `rr_certified_spec` removed | rejected | `Theorems.lean`: unknown identifier `rr_certified_spec` (and the audit line would be missing) |
| C1 | `control_equivalent`: function rewritten as `tape >= numerator`, branches swapped | **accepted**, as required | none |
| C2 | `control_equivalent_map`: map rewritten as `*d_in != 0`, branches swapped | **accepted**, as required | none |
| 7 | `uncovered_caller`: a new function calls `CertifiedMeasurement::new` without a theorem | rejected | `check.sh` coverage gate |
| – | baseline (all mutations reverted) | verifies | `OK: verified; 11 theorems audited, axioms limited to propext, Classical.choice, Quot.sound` |

Notes on the cases:
- **Where Lean rejects the closure mutations (1–3, 5a–5c).** The first error is always in `rr_call` or `rr_map_call`, the lemmas that state exactly what each installed closure computes. Lean sees the closure body itself, so a change in behaviour breaks those lemmas before any privacy reasoning runs.
- **The controls show the rejections are semantic, not syntactic.**
  - `control_equivalent` rewrites the function as `if tape >= numerator { !*arg } else { *arg }`.
  - `control_equivalent_map` rewrites the map as `if *d_in != 0 { epsilon } else { 0 }`.
  - Both are accepted, so the proofs depend on what the closures compute, not on how they are written.
- **Each mutation's obligation is false, not merely unproved.**
  - `leak_invalid`, `zero_map_invalid`, `fail_map_invalid` and `div_map_invalid` show this for the leak, zero-map, panic and divergence mutations.
  - `measurement_valid_iff_RRValidFor` ties these to the extracted obligation `core.measurement_valid` itself.
- **Constructor mutation 4.** No other mutation is possible here: inside the generic `CertifiedMeasurement::new`, the only values of type `F` and `P` are the arguments. Parametricity rules out installing a different callable, so the closest real mutation is dropping its `requires` (`drop_generic_requires`).
- **`map_refuses`.** `MeasurementValid` allows a map that returns `Err`, because in OpenDP that is a refusal. In the test, `rr_map_call` rejects the mutation first. `refusing_map_violates_rr_post` shows the randomized-response contract's success clause would reject it too.

## Line counts

| | Lines |
|---|---|
| Rust, extracted and verified (`core.rs`, `randomized_response.rs`) | 245 |
| Rust, trusted erasure (`erasure.rs`: OpenDP's `Function`, `PrivacyMap`, `Measurement` mirrors, `sample_tape`, `erase`) | 115 |
| Lean, handwritten (`Semantics`, `Assumptions/FunsExternal`, `Verification/*`) | 528 |
| Lean, generated and imported (`Extraction/*`, root modules) | 700 |
| Scripts | about 180 |

The handwritten Lean grew from the legacy version's roughly 350 lines. The growth comes from three things: quantifying over every `numerator` instead of a fixed 3/4, the strengthened contract and its two extra negative theorems, and Aeneas's interaction-tree `RustM` (explicit closure-call lemmas).

## Trusted boundaries

1. **Erasure (`src/erasure.rs`)** is not extracted, because Aeneas rejects `dyn Fn`. Its contract is generic and mechanism-independent. For `m = erase(c)`:
   - `m.map(d)` returns `c.map(d)`.
   - `m.invoke(x)` returns `c.invoke_with_tape(x, t)` for one fresh `t` drawn uniformly by `sample_tape`, independently on each call. If the OS randomness source fails, it returns `Err` without calling the closure. That `Err` does not depend on `x`, so it reveals nothing about the input.
   - Domain, metric and measure are moved unchanged.

   It assumes `F` and `P` are immutable `Fn` values without interior mutability, and it covers single, sequential invocations. Concurrency and stateful closures are not covered. The contract makes no claim about privacy and contains nothing specific to randomized response. It is checked only by runtime tests (`erased_*` in `tests/`), and the `erasure_fixed_tape` mutation shows Lean accepts a broken erasure. **So the privacy of the public `Measurement::invoke` is not fully mechanized.** What is mechanized is the privacy of the concrete callable installed in the certified measurement, for every parameter.
2. **Randomness.** `sample_tape` is assumed to return a uniform byte (from `getrandom`, standing in for OpenDP's `fill_bytes`).
3. **The specification itself:** `tapeProb`, `MaxDivLe` and `MeasurementValid` in `Semantics.lean`, and the two `def`s in `Assumptions/FunsExternal.lean` that give the opaque Rust ghost items their meaning. Lean type-checks them against the extracted signatures, but their meaning needs human review.
4. **Translation:** Charon, Aeneas, hax's Lean models (`CoreModels`) and rustc. Proof tactics (`step*`, `simp`, `grind`) are not trusted.
5. **Lean kernel, Mathlib, and the three standard axioms.**

## Deviations from production OpenDP

| OpenDP | Here | Why |
|---|---|---|
| `Measurement::new(…, Function, PrivacyMap)` | `CertifiedMeasurement::new(…, F, P)`, then `erase` builds the `Measurement` | Verify before erasure. `dyn Fn` cannot be extracted. |
| Sampling inside the function | Concrete function takes `(&x, tape: u8)`; erasure supplies the tape | Explicit finite randomness, so no distribution axiom is needed |
| `prob: f64` | `numerator: u8`, `prob = numerator/256`, `128 ≤ numerator ≤ 255` | Representable on one byte. 256 (probability 1, ε = ∞) is excluded. |
| `MaxDivergence` with `f64` ε, `ln(p/(1-p))` | `u32` ε, the smallest `k` with `p/(1−p) ≤ 2^k` | No verified float logarithms in this PoC |
| `Error` with variant, message and backtrace | Unit struct; `Debug` impl excluded from extraction | Aeneas cannot extract `derive(Debug)` |
| `AtomDomain<bool>` | `AtomDomainBool` | Avoid `PhantomData` and nullability |
| `Metric` and `Measure` are marker traits | `Metric::close` (executable) and `Measure::bounded` (opaque ghost) | Give the generic obligation their semantics |
| `MetricSpace` check in `Measurement::new` | Omitted | Out of scope |

## Upstream feature requests

1. **Aeneas:** an `ensures` on a function whose return type contains `impl Trait` crashes Aeneas (`probes/ensures_impl_trait`). With a fix, `rr_certified_spec` could move back to a Rust `ensures` on the constructor.
2. **Aeneas/Charon:** `dyn Fn` support, even only for `Arc<dyn Fn>` built from a known closure, would bring the erasure step inside the verified boundary.
3. **hax:** an option to check every caller of a function that has a `requires`, so certified constructors become an enforced type invariant instead of a script-checked convention.

## Not done: composition (stretch goal)

Composition needs the tape type to be a parameter, so that a composed measurement can run on a product tape `(T₁, T₂)` with each tape `Fintype`. It also needs a product lemma for `MaxDivLe` that uses only the components' `MeasurementValid`. The architecture allows both, but neither is implemented, because the task asked to settle the measurement architecture first.
