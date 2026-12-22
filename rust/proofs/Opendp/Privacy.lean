/-
Privacy semantics of certified OpenDP measurements. Definitions, and what the pointwise bound implies.

Imported by `Assumptions/FunsExternal.lean`, which gives the opaque Rust ghost items
(`measurement_valid`, `MaxDivergence::bounded`) their meaning. Nothing is assumed here.

* `MaxDivLe`: pure differential privacy (max-divergence) between two outcome counts.
* `MaxDivF64`: `MaxDivergence::bounded`, for a binary64 bound over a uniform tape.
* `MeasurementValid`: OpenDP's privacy guarantee of a measurement's closures.
* `tapeEventCount_le`, `MaxDivLe.nonneg`: what a `MaxDivLe` bound gives about events.
-/
module
public import Aeneas
public import Mathlib.Analysis.SpecialFunctions.Exp
public import Mathlib.Analysis.SpecialFunctions.Log.Basic
public import Hax
public import CoreModels
public import Opendp.Binary64
public import Opendp.UniformTape
@[expose] public section

open Aeneas Aeneas.Std Std.Do

namespace OpenDP

open scoped Classical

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

OpenDP's privacy guarantee for a measurement `(D, f, M_in, M_out, map)`: the second clause of
`\validMeasurement` (`lib.sty`), as partial correctness. For all members `x, y` of `D` with
`d_{M_in}(x, y) ≤ d_in`, *if* the map returns `Ok d_out` then `D_{M_out}(f(x), f(y)) ≤ d_out`.

* A map that returns `Err`, panics or diverges certifies nothing, which is sound.
* Errors, panics and divergence of the *function* are outcomes of `f(x)` like any other, and
  `bounded` ranges over all outcomes. This does not encode `\validMeasurement`'s first clause
  (errors are data-independent): that is proved per mechanism (for randomized response,
  `rr_distribution` shows the function never errs on a tape).
* Membership and closeness that fail, panic or diverge count as "not a member" / "not close". -/
def MeasurementValid {C Din Dout E : Type}
    (member : C → RustM (CoreModels.core.result.Result Bool E))
    (close : C → C → Din → RustM Bool)
    (bounded : C → C → Dout → RustM Prop)
    (map : Din → RustM (CoreModels.core.result.Result Dout E)) : Prop :=
  ∀ (x y : C) (d_in : Din) (d_out : Dout),
    member x = .ok (.Ok true) → member y = .ok (.Ok true) → close x y d_in = .ok true →
    map d_in = .ok (.Ok d_out) → (bounded x y d_out).holds

/-! ## From outcomes to events

`MaxDivLe` bounds single outcomes; the definition of differential privacy bounds events. -/

/-- Number of the `2^k` tapes on which `g` produces an outcome in `S`. -/
noncomputable def tapeEventCount {T O : Type} (U : opendp.core.certified.UniformTape T) (k : ℕ)
    (g : T → RustM O) (S : Set (RustM O)) : ℕ :=
  ((Finset.range (2 ^ k)).filter (fun i => (tapeAt U i >>= g) ∈ S)).card

/-- A pointwise bound gives the bound for every event `S`:
`Pr[g ∈ S] ≤ e^r · Pr[g' ∈ S]` over the uniform tape. -/
theorem tapeEventCount_le {T O : Type} {U : opendp.core.certified.UniformTape T} {k : ℕ}
    {g g' : T → RustM O} {r : ℝ}
    (h : ∀ o, (tapeCount U k g o : ℝ) ≤ Real.exp r * tapeCount U k g' o) (S : Set (RustM O)) :
    (tapeEventCount U k g S : ℝ) ≤ Real.exp r * tapeEventCount U k g' S := by
  set t := ((Finset.range (2 ^ k)).image (fun i => tapeAt U i >>= g) ∪
    (Finset.range (2 ^ k)).image (fun i => tapeAt U i >>= g')).filter (· ∈ S)
  have fiber : ∀ (f : ℕ → RustM O), (∀ i < 2 ^ k, f i ∈ S → f i ∈ t) →
      ((Finset.range (2 ^ k)).filter (fun i => f i ∈ S)).card =
        ∑ o ∈ t, ((Finset.range (2 ^ k)).filter (fun i => f i = o)).card := by
    intro f hf
    rw [Finset.card_eq_sum_card_fiberwise (f := f) (t := t)
      (fun i hi => by simp only [Finset.coe_filter, Finset.mem_range] at hi; exact hf i hi.1 hi.2)]
    refine Finset.sum_congr rfl fun o ho => congrArg Finset.card ?_
    ext i; simp only [Finset.mem_filter, t] at ho ⊢
    constructor
    · exact fun h => ⟨h.1.1, h.2⟩
    · rintro ⟨hi, rfl⟩; exact ⟨⟨hi, ho.2⟩, rfl⟩
  have h1 := fiber (fun i => tapeAt U i >>= g)
    (fun i hi hS => by simp only [t, Finset.mem_filter]; exact ⟨by simp; exact Or.inl ⟨i, hi, rfl⟩, hS⟩)
  have h2 := fiber (fun i => tapeAt U i >>= g')
    (fun i hi hS => by simp only [t, Finset.mem_filter]; exact ⟨by simp; exact Or.inr ⟨i, hi, rfl⟩, hS⟩)
  calc (tapeEventCount U k g S : ℝ)
      = ∑ o ∈ t, (tapeCount U k g o : ℝ) := by exact_mod_cast h1
    _ ≤ ∑ o ∈ t, Real.exp r * tapeCount U k g' o := Finset.sum_le_sum fun o _ => h o
    _ = Real.exp r * tapeEventCount U k g' S := by
      rw [← Finset.mul_sum]; congr 1; exact_mod_cast h2.symm

/-- A finite max-divergence bound between two outcome distributions over the same tapes is
non-negative (take the event of all outcomes). -/
theorem MaxDivLe.nonneg {T O : Type} {U : opendp.core.certified.UniformTape T} {k : ℕ}
    {g g' : T → RustM O} {r : ℝ}
    (h : MaxDivLe (tapeCount U k g) (tapeCount U k g') (r : EReal)) : 0 ≤ r := by
  obtain h | ⟨r', hr, h⟩ := h
  · exact absurd h (EReal.coe_ne_top r)
  rw [← EReal.coe_injective hr] at h
  have hall := tapeEventCount_le h Set.univ
  simp only [tapeEventCount, Set.mem_univ, Finset.filter_true_of_mem, implies_true,
    Finset.card_range] at hall
  have hpos : (0 : ℝ) < 2 ^ k := by positivity
  push_cast at hall
  have : (1 : ℝ) ≤ Real.exp r := by nlinarith
  exact Real.one_le_exp_iff.1 this

/-- A Rust ghost `Prop` that evaluates to `ok P` holds iff `P`. -/
theorem holds_ok (P : Prop) : (RustM.ok P).holds ↔ P := by
  simp [RustM.holds, Triple, WP.wp, PredTrans.apply, PostCond.noThrow]

end OpenDP
