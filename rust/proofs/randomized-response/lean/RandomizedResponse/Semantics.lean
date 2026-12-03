/-
Mathematical semantics of certified OpenDP measurements. Definitions only.

Imported by `Assumptions/FunsExternal.lean`, which gives the opaque Rust ghost items
(`measurement_valid`, `MaxDivergence::bounded`) their meaning. Nothing is assumed here.

* `f64Val`: the IEEE 754 binary64 value of a bit pattern, as an extended real.
* `tapeCount`: outcome counts of a randomized function over the `2^k` tapes of a
  fixed-width uniform tape (`UniformTape`), indexed by `from_index`.
* `MaxDivLe`: pure differential privacy (max-divergence) between two outcome counts.
* `MeasurementValid`: OpenDP's privacy guarantee of a measurement's closures.
-/
module
public import Aeneas
public import Mathlib.Analysis.SpecialFunctions.Exp
public import Mathlib.Analysis.SpecialFunctions.Log.Basic
public import Mathlib.Data.EReal.Basic
public import Hax
public import CoreModels
public import RandomizedResponse.Extraction.Types
@[expose] public section

open Aeneas Aeneas.Std Std.Do

namespace OpenDP

open scoped Classical

/-! ## Binary64 values -/

/-- The value of the IEEE 754 binary64 number with bit pattern `b`:
`none` for NaN, `⊤`/`⊥` for the infinities, and otherwise
`(-1)^sign · significand · 2^(exponent - 1075)` (subnormals have exponent field 1
and no implicit bit). -/
noncomputable def f64Val (b : Std.U64) : Option EReal :=
  let n : ℕ := b.val
  let e : ℕ := (n / 2 ^ 52) % 2 ^ 11
  let f : ℕ := n % 2 ^ 52
  if e = 2047 then
    if f = 0 then some (if 2 ^ 63 ≤ n then ⊥ else ⊤) else none
  else
    let m : ℝ :=
      if e = 0 then (f : ℝ) * (2 : ℝ) ^ (-1074 : ℤ)
      else (((2 ^ 52 + f : ℕ)) : ℝ) * (2 : ℝ) ^ ((e : ℤ) - 1075)
    some (((if 2 ^ 63 ≤ n then -m else m : ℝ)) : EReal)

/-! ## Fixed-width uniform tapes

A certified measurement's function takes one tape `t : T`. `T` is uniform over its
`2^BITS` values `from_index i`, `i < 2^BITS` (the entropy assumption of
`UniformTape::sample`). The outcome ranges over all of `RustM O`: a panic or divergence
is an observable outcome, not lost probability mass. Nothing enumerates the tapes:
proofs count them. -/

/-- The tape with index `i`. -/
def tapeAt {T : Type} (U : opendp.core.certified.UniformTape T) (i : ℕ) : RustM T :=
  U.from_index ⟨BitVec.ofNat 128 i⟩

/-- Number of the `2^k` tapes on which `g` produces outcome `o`. -/
noncomputable def tapeCount {T O : Type} (U : opendp.core.certified.UniformTape T) (k : ℕ)
    (g : T → RustM O) (o : RustM O) : ℕ :=
  ((Finset.range (2 ^ k)).filter (fun i => (tapeAt U i >>= g) = o)).card

/-! ## Max-divergence (pure differential privacy) -/

/-- `D_∞(p ‖ q) ≤ ε` for outcome counts over the same number of tapes:
every outcome is at most `e^ε` times as frequent under `p` as under `q`.
`ε = ⊤` bounds nothing; `ε = ⊥` (and a NaN bound, see `MaxDivF64`) is never satisfied. -/
def MaxDivLe {O : Type} (p q : RustM O → ℕ) (ε : EReal) : Prop :=
  ε = ⊤ ∨ ∃ r : ℝ, ε = r ∧ ∀ o, (p o : ℝ) ≤ Real.exp r * q o

/-- `MaxDivergence`'s `bounded`, for a `f64` bound: the bound is read as an extended real,
and the outputs of `g x` and `g y` over a uniform tape are within it. -/
def MaxDivF64 {TI TO T : Type} (U : opendp.core.certified.UniformTape T)
    (g : TI → T → RustM (CoreModels.core.result.Result TO opendp.error.Error))
    (x y : TI) (d : Std.U64) : Prop :=
  ∃ k : Std.U32, U.BITS = .ok k ∧ k.val ≤ 128 ∧
    ∃ ε, f64Val d = some ε ∧ MaxDivLe (tapeCount U k.val (g x)) (tapeCount U k.val (g y)) ε

/-! ## Generic measurement validity

OpenDP's privacy guarantee for a measurement `(D, f, M_in, M_out, map)`, with OpenDP's
fallibility semantics:

1. *Totality of the map.* The map never panics or diverges. It may return `Err`: in
   OpenDP that is a refusal to certify, which is sound.
2. *Privacy.* For all members `x, y` of `D` with `d_{M_in}(x, y) ≤ d_in`, if the map
   returns `Ok d_out` then `D_{M_out}(f(x), f(y)) ≤ d_out`.

Errors and panics of the *function* need no clause: they are outcomes of `f(x)`, and
`bounded` ranges over all outcomes. Membership and closeness that fail or panic count as
"not a member" / "not close". -/
def MeasurementValid {C Din Dout E : Type}
    (member : C → RustM (CoreModels.core.result.Result Bool E))
    (close : C → C → Din → RustM Bool)
    (bounded : C → C → Dout → RustM Prop)
    (map : Din → RustM (CoreModels.core.result.Result Dout E)) : Prop :=
  (∀ d_in, ∃ r, map d_in = .ok r) ∧
  ∀ (x y : C) (d_in : Din) (d_out : Dout),
    member x = .ok (.Ok true) → member y = .ok (.Ok true) → close x y d_in = .ok true →
    map d_in = .ok (.Ok d_out) → (bounded x y d_out).holds

/-- A Rust ghost `Prop` that evaluates to `ok P` holds iff `P`. -/
theorem holds_ok (P : Prop) : (RustM.ok P).holds ↔ P := by
  simp [RustM.holds, Triple, WP.wp, PredTrans.apply, PostCond.noThrow]

end OpenDP
