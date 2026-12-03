/-
Mathematical semantics of the measurement slice. Definitions only.

Imported by `Assumptions/FunsExternal.lean`, which gives the two opaque Rust
ghost items (`measurement_valid`, `MaxDivergence::bounded`) their meaning.
Everything is stated over plain Lean functions; nothing is assumed.
-/
module
public import Aeneas
public import Mathlib.Analysis.SpecialFunctions.Exp
public import Hax
public import CoreModels
@[expose] public section

open Aeneas Aeneas.Std Std.Do

namespace OpenDPHax

open scoped Classical

/-! ## Explicit finite randomness

A measurement function takes one tape `t : U8`. Its output distribution on an
input is the push-forward of the uniform distribution on all 256 tapes. The
outcome ranges over all of `RustM O`: a panic or divergence is an observable
outcome, not lost probability mass. -/

/-- `U8` is in bijection with `Fin 256`. -/
def u8EquivFin : U8 ≃ Fin 256 where
  toFun r := r.bv.toFin
  invFun i := ⟨BitVec.ofFin i⟩
  left_inv r := by cases r; simp
  right_inv i := by simp

theorem u8EquivFin_val (t : U8) : (u8EquivFin t).val = t.val := rfl

theorem u8EquivFin_symm_val (i : Fin 256) : (u8EquivFin.symm i).val = i.val := rfl

instance : Fintype U8 := Fintype.ofEquiv _ u8EquivFin.symm

theorem card_u8 : Fintype.card U8 = 256 := by
  simp [Fintype.card_congr u8EquivFin]

/-- Number of tapes on which `p` produces outcome `o`. -/
noncomputable def tapeCount {O : Type _} (p : U8 → RustM O) (o : RustM O) : ℕ :=
  (Finset.univ.filter (fun t : U8 => p t = o)).card

/-- `Pr_{t ~ Uniform(U8)}[p t = o]`. -/
noncomputable def tapeProb {O : Type _} (p : U8 → RustM O) (o : RustM O) : ℝ :=
  (tapeCount p o : ℝ) / (Fintype.card U8 : ℝ)

/-! ## Max-divergence (pure differential privacy) -/

/-- `D_∞(p ‖ q) ≤ ε`: every outcome is at most `e^ε` times as likely under `p`
as under `q`. -/
def MaxDivLe {O : Type _} (p q : U8 → RustM O) (ε : ℕ) : Prop :=
  ∀ o : RustM O, tapeProb p o ≤ Real.exp ε * tapeProb q o

/-! ## Generic measurement validity

OpenDP's privacy guarantee for a measurement `(D, f, M_in, M_out, map)`, with
OpenDP's fallibility semantics for the map:

1. *Totality.* The map never panics or diverges. It may return `Err`: in
   OpenDP that is a refusal to certify, which is sound.
2. *Privacy.* For all members `x, y` of `D` with `d_{M_in}(x, y) ≤ d_in`, if
   the map returns `Ok d_out` then `D_{M_out}(f(x), f(y)) ≤ d_out`.

Errors and panics of the *function* need no clause: they are outcomes of
`f(x)`, and `bounded` (e.g. `MaxDivLe`) ranges over all outcomes.
Membership and closeness that panic count as "not a member" / "not close". -/
def MeasurementValid {C Din Dout E : Type _}
    (member : C → RustM Bool)
    (close : C → C → Din → RustM Bool)
    (bounded : C → C → Dout → RustM Prop)
    (map : Din → RustM (CoreModels.core.result.Result Dout E)) : Prop :=
  (∀ d_in, ∃ r, map d_in = .ok r) ∧
  ∀ (x y : C) (d_in : Din) (d_out : Dout),
    member x = .ok true → member y = .ok true → close x y d_in = .ok true →
    map d_in = .ok (.Ok d_out) → (bounded x y d_out).holds

/-- A Rust ghost `Prop` that evaluates to `ok P` holds iff `P`. -/
theorem holds_ok (P : Prop) : (RustM.ok P).holds ↔ P := by
  simp [RustM.holds, Triple, WP.wp, PredTrans.apply, PostCond.noThrow]

end OpenDPHax
