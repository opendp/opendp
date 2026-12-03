/-
Mathematical semantics for the OpenDP measurement slice.

This module is imported by the Hax-extracted code (see `scripts/extract.sh`).
It cannot name extracted types, so everything here is stated over plain Lean
data: a membership test, a closeness relation, a divergence bound and a
privacy map, exactly as the Rust contract of `Measurement::new` passes them.

Everything in this file is a *definition*; nothing is assumed.
-/
import Mathlib
import Hax

namespace OpenDPHax

open scoped Classical

/-! ## Explicit finite randomness

A measurement's function takes one random tape `r : u8` (`UInt8`). The
output distribution on input `x` is the push-forward of the uniform
distribution on all 256 tapes. Outcomes range over all of `RustM O`, so a
panic, overflow or divergence is an observable outcome, not lost mass. -/

/-- `u8` (`UInt8`) is in bijection with `Fin 256`. Mathlib provides no
`Fintype UInt8`, so we build it from this equivalence (a definition). -/
def u8EquivFin : u8 ≃ Fin 256 where
  toFun r := r.toFin
  invFun i := UInt8.ofFin i
  left_inv r := by simp
  right_inv i := by simp

instance : Fintype u8 := Fintype.ofEquiv _ u8EquivFin.symm

@[simp] theorem card_u8 : Fintype.card u8 = 256 := by
  simp [Fintype.card_congr u8EquivFin]

/-- Number of tapes on which `p` produces outcome `o`. -/
noncomputable def tapeCount {O : Type} (p : u8 → RustM O) (o : RustM O) : ℕ :=
  (Finset.univ.filter (fun r : u8 => p r = o)).card

/-- `Pr_{r ~ Uniform(u8)}[p r = o]`. -/
noncomputable def tapeProb {O : Type} (p : u8 → RustM O) (o : RustM O) : ℝ :=
  (tapeCount p o : ℝ) / (Fintype.card u8 : ℝ)

/-! ## Max-divergence (pure differential privacy) -/

/-- `D_∞(p ‖ q) ≤ ε`: every outcome is at most `e^ε` times as likely under `p`
as under `q`. -/
def MaxDivLe {O : Type} (p q : u8 → RustM O) (ε : ℕ) : Prop :=
  ∀ o : RustM O, tapeProb p o ≤ Real.exp ε * tapeProb q o

/-! ## Ghost propositions returned by Rust -/

/-- A Rust ghost method returning `hax_lib::Prop` holds if it evaluates
without error to a true proposition. -/
def Holds (m : RustM Prop) : Prop := ∃ P, m = RustM.ok P ∧ P

@[simp] theorem holds_ok (P : Prop) : Holds (RustM.ok P) ↔ P :=
  ⟨fun ⟨_, h, hQ⟩ => by cases h; exact hQ, fun h => ⟨P, rfl, h⟩⟩

@[simp] theorem holds_pure (P : Prop) : Holds (pure P) ↔ P := holds_ok P

/-! ## Generic measurement validity

OpenDP's privacy guarantee for a measurement `(D, f, M_in, M_out, map)`:
for every `d_in` and every pair of inputs `x, y ∈ D` with `d_{M_in}(x, y) ≤ d_in`,
if `map(d_in)` returns `d_out` then `D_{M_out}(f(x), f(y)) ≤ d_out`.

`bounded x y d` is the output measure's divergence bound applied to the
installed function at inputs `x` and `y`. -/
def MeasurementValid {C Din Dout : Type}
    (member : C → RustM Bool)
    (close : C → C → Din → RustM Prop)
    (bounded : C → C → Dout → RustM Prop)
    (map : Din → RustM Dout) : Prop :=
  ∀ (x y : C) (d_in : Din) (d_out : Dout),
    member x = RustM.ok true → member y = RustM.ok true →
    Holds (close x y d_in) → map d_in = RustM.ok d_out →
    Holds (bounded x y d_out)

end OpenDPHax
