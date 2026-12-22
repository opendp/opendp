/-
IEEE 754 binary64. In the extraction an `f64` is its bit pattern (`F64 := U64`, see
`Assumptions/TypesExternal.lean`); this file gives a pattern its numerical value, and proves
the facts about values in `[0, 1]` that the verified code relies on. Definitions and proofs only.
-/
module
public import Aeneas
public import Mathlib.Data.EReal.Basic
@[expose] public section

open Aeneas Aeneas.Std

namespace OpenDP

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

/-- The value of a non-negative, finite binary64 bit pattern `n`. -/
noncomputable def f64Real (n : ℕ) : ℝ :=
  if n / 2 ^ 52 = 0 then ((n % 2 ^ 52 : ℕ) : ℝ) * (2 : ℝ) ^ (-1074 : ℤ)
  else ((2 ^ 52 + n % 2 ^ 52 : ℕ) : ℝ) * (2 : ℝ) ^ (((n / 2 ^ 52 : ℕ) : ℤ) - 1075)

/-- On `[+0, 1]`, `f64Val` is the finite value `f64Real`. -/
theorem f64Val_of_le_one (bits : Std.U64) (h : bits.val ≤ 0x3FF0000000000000) :
    f64Val bits = some ((f64Real bits.val : ℝ) : EReal) := by
  have he : bits.val / 2 ^ 52 % 2 ^ 11 = bits.val / 2 ^ 52 := Nat.mod_eq_of_lt (by omega)
  have hne : bits.val / 2 ^ 52 ≠ 2047 := by omega
  have hpos : ¬ 2 ^ 63 ≤ bits.val := by omega
  unfold f64Val f64Real
  simp only [he, hne, ↓reduceIte, hpos]

/-- `+0.0`. -/
theorem f64Val_zero : f64Val (0#u64) = some 0 := by
  rw [f64Val_of_le_one _ (by simp)]
  simp [f64Real]

/-- `1.0`. -/
theorem f64Real_one : f64Real 0x3FF0000000000000 = 1 := by
  unfold f64Real; norm_num

/-- The patterns from `0.5` up to (excluding) `1.0` have values in `[1/2, 1)`. -/
theorem f64Real_bounds (n : ℕ) (hlo : 0x3FE0000000000000 ≤ n) (hhi : n < 0x3FF0000000000000) :
    1 / 2 ≤ f64Real n ∧ f64Real n < 1 := by
  have he : n / 2 ^ 52 = 1022 := by omega
  have hf : n % 2 ^ 52 < 2 ^ 52 := Nat.mod_lt _ (by norm_num)
  unfold f64Real
  simp only [he, show (1022 : ℕ) ≠ 0 by norm_num, ↓reduceIte]
  have h2 : (2 : ℝ) ^ (((1022 : ℕ) : ℤ) - 1075) = 1 / 2 ^ 53 := by
    rw [show (((1022 : ℕ) : ℤ) - 1075) = -53 by norm_num, zpow_neg]; norm_num
  rw [h2]
  generalize n % 2 ^ 52 = f at hf ⊢
  have hfR : (f : ℝ) < 2 ^ 52 := by exact_mod_cast hf
  have hf0 : (0 : ℝ) ≤ f := Nat.cast_nonneg _
  push_cast
  constructor <;> rw [mul_one_div]
  · rw [le_div_iff₀ (by positivity)]; nlinarith
  · rw [div_lt_one (by positivity)]; nlinarith

/-- The patterns from `0.5` to `1.0` have values in `[1/2, 1]`. -/
theorem f64Real_half_one (n : ℕ) (hlo : 0x3FE0000000000000 ≤ n) (hhi : n ≤ 0x3FF0000000000000) :
    1 / 2 ≤ f64Real n ∧ f64Real n ≤ 1 := by
  rcases Nat.lt_or_ge n 0x3FF0000000000000 with h' | h'
  · exact (f64Real_bounds _ hlo h').imp id le_of_lt
  · rw [show n = 0x3FF0000000000000 by omega, f64Real_one]; norm_num

end OpenDP
