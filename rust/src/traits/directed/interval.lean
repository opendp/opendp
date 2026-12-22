/-
Proofs about `Interval<S>` (`mod.rs`): each operation that the verified code uses encloses its
exact result, for every scalar `S` satisfying the directed-rounding contract (`scalar.lean`).
-/
module
public import Opendp
public import traits.directed.scalar
@[expose] public section

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do

namespace OpenDP

open opendp opendp.traits.directed

variable {S : Type} {T : traits.directed.scalar.DirectedTranscendental S} {val : S → EReal}

local notation "D" => T.DirectedScalarInst

/-! ## Enclosure lemmas for the extracted `Interval<S>` -/

/-- `Interval::new` succeeds only on ordered endpoints, and stores them. -/
theorem new_ok (C : DirectedContract T val) {lo hi : S} {I : Interval S}
    (h : Interval.new D lo hi = .ok (.Ok I)) : I = ⟨lo, hi⟩ ∧ val lo ≤ val hi := by
  unfold Interval.new at h
  rw [C.gt] at h
  simp only [bind_ok] at h
  by_cases hlt : val hi < val lo
  · simp only [hlt, decide_true, ↓reduceIte] at h
    obtain ⟨_, _, h⟩ := bind_eq_ok h
    obtain ⟨_, _, h⟩ := bind_eq_ok h
    obtain ⟨_, _, h⟩ := bind_eq_ok h
    obtain ⟨_, _, h⟩ := bind_eq_ok h
    simp at h
  · simp only [hlt, decide_false, Bool.false_eq_true, ↓reduceIte, RustM.ok.injEq,
      CoreModels.core.result.Result.Ok.injEq] at h
    exact ⟨h.symm, not_lt.1 hlt⟩

/-- `Interval::point(v)` is the degenerate interval at the value of `v`. -/
theorem point_ok (C : DirectedContract T val) {v : F64} {I : Interval S}
    (h : Interval.point D v = .ok (.Ok I)) :
    ∃ x, f64Val v = some x ∧ val I.lo = x ∧ val I.hi = x := by
  unfold Interval.point at h
  obtain ⟨s, hr, h⟩ := bind_try_eq_ok h (fun _ => from_residual_ne_Ok _ _)
  simp only [C.clone, bind_ok] at h
  obtain ⟨rfl, -⟩ := new_ok C h
  exact ⟨val s, C.exact v s hr, rfl, rfl⟩

/-! ### Sign tests -/

theorem EReal.neg_le_self_iff' (x : EReal) : -x ≤ x ↔ 0 ≤ x := by
  induction x using EReal.rec with
  | bot => simp
  | top => simp
  | coe r => rw [← EReal.coe_neg, EReal.coe_le_coe_iff, ← EReal.coe_zero, EReal.coe_le_coe_iff]; constructor <;> intro h <;> linarith

theorem EReal.le_neg_self_iff' (x : EReal) : x ≤ -x ↔ x ≤ 0 := by
  induction x using EReal.rec with
  | bot => simp
  | top => simp
  | coe r => rw [← EReal.coe_neg, EReal.coe_le_coe_iff, ← EReal.coe_zero, EReal.coe_le_coe_iff]; constructor <;> intro h <;> linarith

theorem is_nonnegative_eq (C : DirectedContract T val) (I : Interval S) :
    Interval.is_nonnegative D I = .ok (decide (0 ≤ val I.lo)) := by
  unfold Interval.is_nonnegative
  obtain ⟨b, hb, hbv⟩ := C.neg I.lo
  simp only [C.clone, bind_ok, hb, C.ge, hbv, EReal.neg_le_self_iff']

theorem is_nonpositive_eq (C : DirectedContract T val) (I : Interval S) :
    Interval.is_nonpositive D I = .ok (decide (val I.hi ≤ 0)) := by
  unfold Interval.is_nonpositive
  obtain ⟨b, hb, hbv⟩ := C.neg I.hi
  simp only [C.clone, bind_ok, hb, C.le, hbv, EReal.le_neg_self_iff']

theorem contains_zero_eq (C : DirectedContract T val) (I : Interval S) :
    Interval.contains_zero D I = .ok (decide (val I.lo ≤ 0 ∧ 0 ≤ val I.hi)) := by
  unfold Interval.contains_zero
  obtain ⟨b, hb, hbv⟩ := C.neg I.lo
  obtain ⟨c, hc, hcv⟩ := C.neg I.hi
  simp only [C.clone, bind_ok, hb, hc, C.le, C.ge, hbv, hcv, EReal.le_neg_self_iff',
    EReal.neg_le_self_iff']
  by_cases h : val I.lo ≤ 0 <;> simp [h]

/-! ### Arithmetic -/

/-- **Subtraction encloses.** `[a, b] - [c, d] ⊆ [a - d, b - c]`, with directed rounding. -/
theorem sub_ok (C : DirectedContract T val) {I J K : Interval S}
    (h : Interval.Insts.CoreOpsArithSubIntervalResultIntervalError.sub D I J = .ok (.Ok K)) :
    val K.lo ≤ val I.lo - val J.hi ∧ val I.hi - val J.lo ≤ val K.hi := by
  unfold Interval.Insts.CoreOpsArithSubIntervalResultIntervalError.sub at h
  obtain ⟨lo, hr, h⟩ := bind_try_eq_ok h (fun _ => from_residual_ne_Ok _ _)
  obtain ⟨hi, hr1, h⟩ := bind_try_eq_ok h (fun _ => from_residual_ne_Ok _ _)
  obtain ⟨rfl, -⟩ := new_ok C h
  exact ⟨C.sub_down _ _ _ hr, C.sub_up _ _ _ hr1⟩

/-- Enclosure of a real number: `lo ≤ x ≤ hi`. -/
def Encloses (val : S → EReal) (I : Interval S) (x : ℝ) : Prop := val I.lo ≤ x ∧ (x : EReal) ≤ val I.hi

/-- If `I ∋ x` and `J ∋ y` then `I - J ∋ x - y`. -/
theorem sub_encloses (C : DirectedContract T val) {I J K : Interval S} {x y : ℝ}
    (hI : Encloses val I x) (hJ : Encloses val J y)
    (h : Interval.Insts.CoreOpsArithSubIntervalResultIntervalError.sub D I J = .ok (.Ok K)) :
    Encloses val K (x - y) := by
  obtain ⟨hlo, hhi⟩ := sub_ok C h
  refine ⟨hlo.trans ?_, le_trans ?_ hhi⟩
  · rw [EReal.coe_sub]; exact EReal.sub_le_sub hI.1 hJ.2
  · rw [EReal.coe_sub]; exact EReal.sub_le_sub hI.2 hJ.1

/-- **Division, upper endpoint.** For a divisor whose upper endpoint is positive and a
dividend whose upper endpoint is a positive real `x`: if division succeeds, the divisor's
lower endpoint is a positive real `y`, and the quotient's upper endpoint is at least `x / y`
(so at least `x / v` for every `v` the divisor encloses). -/
theorem div_upper (C : DirectedContract T val) {I J K : Interval S}
    (h : Interval.Insts.CoreOpsArithDivIntervalResultIntervalError.div D I J = .ok (.Ok K))
    (x : ℝ) (hx : val I.hi = x) (hxpos : 0 < x) (hJ : 0 < val J.hi) (hJlo : val J.lo ≠ ⊤) :
    ∃ y : ℝ, val J.lo = y ∧ 0 < y ∧ ((x / y : ℝ) : EReal) ≤ val K.hi := by
  rw [Interval.Insts.CoreOpsArithDivIntervalResultIntervalError.div] at h
  rw [contains_zero_eq C] at h
  simp only [bind_ok] at h
  by_cases hz : val J.lo ≤ 0 ∧ 0 ≤ val J.hi
  · simp only [hz] at h
    obtain ⟨_, _, h⟩ := bind_eq_ok h
    obtain ⟨_, _, h⟩ := bind_eq_ok h
    obtain ⟨_, _, h⟩ := bind_eq_ok h
    obtain ⟨_, _, h⟩ := bind_eq_ok h
    simp at h
  · have hJlo_pos : 0 < val J.lo := by
      by_contra hc; exact hz ⟨not_lt.1 hc, hJ.le⟩
    simp only [hz, decide_false, Bool.false_eq_true, ↓reduceIte] at h
    rw [is_nonpositive_eq C J] at h
    simp only [bind_ok, show ¬ val J.hi ≤ 0 from not_le.2 hJ, decide_false, Bool.false_eq_true,
      ↓reduceIte, is_nonnegative_eq C I, is_nonpositive_eq C I] at h
    have hInp : ¬ val I.hi ≤ 0 := by rw [hx]; exact_mod_cast not_le.2 hxpos
    simp only [hInp, decide_false, Bool.false_eq_true, ↓reduceIte, bind_ok] at h
    -- the lower endpoint, then the upper endpoint
    obtain ⟨ld, hld, h⟩ := bind_eq_ok h
    obtain ⟨lo, hr, h⟩ := bind_try_eq_ok h (fun _ => from_residual_ne_Ok _ _)
    obtain ⟨hi, hr1, h⟩ := bind_try_eq_ok h (fun _ => from_residual_ne_Ok _ _)
    obtain ⟨rfl, -⟩ := new_ok C h
    -- val J.lo is a positive real
    obtain ⟨y, hy⟩ : ∃ y : ℝ, val J.lo = y := by
      induction hv : val J.lo using EReal.rec with
      | bot => rw [hv] at hJlo_pos; simp at hJlo_pos
      | top => exact absurd hv hJlo
      | coe r => exact ⟨r, rfl⟩
    have hypos : 0 < y := by rw [hy] at hJlo_pos; exact_mod_cast hJlo_pos
    exact ⟨y, hy, hypos, C.div_up _ _ _ x y hx hy hypos.ne' hr1⟩

/-- **Logarithm, upper endpoint.** -/
theorem ln_upper (C : DirectedContract T val) {I K : Interval S}
    (h : Interval.ln T I = .ok (.Ok K)) :
    (val I.hi = ⊤ → val K.hi = ⊤) ∧
      ∀ x : ℝ, val I.hi = x → 0 < x → ((Real.log x : ℝ) : EReal) ≤ val K.hi := by
  unfold Interval.ln at h
  rw [is_nonnegative_eq C] at h
  simp only [bind_ok] at h
  by_cases hn : 0 ≤ val I.lo
  · simp only [hn, decide_true, ↓reduceIte] at h
    obtain ⟨lo, hr, h⟩ := bind_try_eq_ok h (fun _ => from_residual_ne_Ok _ _)
    obtain ⟨hi, hr1, h⟩ := bind_try_eq_ok h (fun _ => from_residual_ne_Ok _ _)
    obtain ⟨rfl, -⟩ := new_ok C h
    exact C.ln_up _ _ hr1
  · simp only [hn, decide_false, Bool.false_eq_true, ↓reduceIte] at h
    obtain ⟨_, _, h⟩ := bind_eq_ok h
    obtain ⟨_, _, h⟩ := bind_eq_ok h
    obtain ⟨_, _, h⟩ := bind_eq_ok h
    obtain ⟨_, _, h⟩ := bind_eq_ok h
    simp at h

/-- **Narrowing, upper endpoint.** `upper_f64` rounds the upper endpoint up. -/
theorem upper_f64_ok (C : DirectedContract T val) {I : Interval S} {f : F64}
    (h : Interval.upper_f64 D I = .ok (.Ok f)) : ∃ e, f64Val f = some e ∧ val I.hi ≤ e := by
  unfold Interval.upper_f64 at h
  exact C.to_f64_up _ _ h

/-- `Interval::clone` is the identity. -/
theorem interval_clone (CI : core.clone.Clone S) (hCI : ∀ a, CI.clone a = .ok a)
    (D' : traits.directed.scalar.DirectedScalar S) (I : Interval S) :
    Interval.Insts.CoreCloneClone.clone CI D' I = .ok I := by
  unfold Interval.Insts.CoreCloneClone.clone
  simp [hCI]

end OpenDP
