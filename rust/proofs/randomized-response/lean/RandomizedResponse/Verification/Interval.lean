module
public import RandomizedResponse.Extraction
public import RandomizedResponse.Semantics
@[expose] public section

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do

namespace OpenDP

/-- A bind returns a value only if its first action does. -/
theorem bind_eq_ok {α β : Type} {m : RustM α} {k : α → RustM β} {v : β}
    (h : (m >>= k) = .ok v) : ∃ a, m = .ok a ∧ k a = .ok v := by
  cases m with
  | ret a => exact ⟨a, rfl, by simpa using h⟩
  | vis i c => exfalso; simp at h
  | div => exfalso; simp at h


/-! ## The `?` operator -/

@[simp] theorem try_branch_Ok {T E : Type} (v : T) :
    CoreModels.core.result.Result.Insts.CoreOpsTry_traitTry.branch
      (CoreModels.core.result.Result.Ok v : CoreModels.core.result.Result T E) =
      .ok (.Continue v) := rfl

@[simp] theorem try_branch_Err {T E : Type} (e : E) :
    CoreModels.core.result.Result.Insts.CoreOpsTry_traitTry.branch
      (CoreModels.core.result.Result.Err e : CoreModels.core.result.Result T E) =
      .ok (.Break (.Err e)) := rfl

/-- The error path of `?` never produces `Ok`. -/
@[simp] theorem from_residual_ne_Ok {X E : Type}
    (r : CoreModels.core.result.Result CoreModels.core.convert.Infallible E) (x : X) :
    CoreModels.core.result.Result.Insts.CoreOpsTry_traitFromResidualResultNeverE.from_residual X
      (CoreModels.core.convert.From.Blanket E) r ≠ .ok (.Ok x) := by
  cases r with
  | Ok v =>
    simp [CoreModels.core.result.Result.Insts.CoreOpsTry_traitFromResidualResultInfallibleE.from_residual,
      CoreModels.core.panicking.internal.panic]
  | Err e =>
    simp [CoreModels.core.result.Result.Insts.CoreOpsTry_traitFromResidualResultInfallibleE.from_residual,
      CoreModels.core.convert.From.Blanket, CoreModels.core.convert.From.Blanket.from]

open opendp opendp.traits.directed

/-! ## The directed-rounding contract of a scalar

`Interval<S>` is verified generically, for every `S` whose operations satisfy this contract
with respect to a valuation `val : S → EReal`. It covers exactly the scalar operations the
randomized-response epsilon reaches. For `SoftFloat` the operations are uninterpreted
`opaque` constants (see `Assumptions/FunsExternal.lean`), and the final theorem takes
`DirectedContract` for them as a hypothesis: it is the trusted numerical boundary. -/

/-- Directed rounding of a scalar implementation, relative to `val`. -/
structure DirectedContract {S : Type} (T : traits.directed.scalar.DirectedTranscendental S)
    (val : S → EReal) : Prop where
  /-- `clone` returns its argument. -/
  clone : ∀ a, T.DirectedScalarInst.corecloneCloneInst.clone a = .ok a
  /-- `neg` negates. -/
  neg : ∀ a, ∃ b, T.DirectedScalarInst.coreopsarithNegInst.neg a = .ok b ∧ val b = - val a
  /-- Comparisons are the numerical order (NaN is not representable). -/
  gt : ∀ a b, T.DirectedScalarInst.corecmpOrdInst.PartialOrdInst.gt a b = .ok (decide (val b < val a))
  ge : ∀ a b, T.DirectedScalarInst.corecmpOrdInst.PartialOrdInst.ge a b = .ok (decide (val b ≤ val a))
  le : ∀ a b, T.DirectedScalarInst.corecmpOrdInst.PartialOrdInst.le a b = .ok (decide (val a ≤ val b))
  /-- `exact` is exact. -/
  exact : ∀ v s, T.DirectedScalarInst.exact v = .ok (.Ok s) → f64Val v = some (val s)
  /-- `to_f64(Up)` rounds up (possibly to `+∞`). -/
  to_f64_up : ∀ a f, T.DirectedScalarInst.to_f64 a .Up = .ok (.Ok f) →
    ∃ e, f64Val f = some e ∧ val a ≤ e
  /-- `sub_round` rounds in the requested direction (extended-real subtraction). -/
  sub_down : ∀ a b r, T.DirectedScalarInst.sub_round a b .Down = .ok (.Ok r) →
    val r ≤ val a - val b
  sub_up : ∀ a b r, T.DirectedScalarInst.sub_round a b .Up = .ok (.Ok r) →
    val a - val b ≤ val r
  /-- `div_round(Up)` rounds up, for finite operands and a nonzero divisor. -/
  div_up : ∀ a b r (x y : ℝ), val a = x → val b = y → y ≠ 0 →
    T.DirectedScalarInst.div_round a b .Up = .ok (.Ok r) → ((x / y : ℝ) : EReal) ≤ val r
  /-- `ln_round(Up)` rounds up: `ln(+∞) = +∞`, and `ln x` for finite `x > 0`. -/
  ln_up : ∀ a r, T.ln_round a .Up = .ok (.Ok r) →
    (val a = ⊤ → val r = ⊤) ∧ ∀ x : ℝ, val a = x → 0 < x → ((Real.log x : ℝ) : EReal) ≤ val r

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
  obtain ⟨r, hr, h⟩ := bind_eq_ok h
  obtain ⟨cf, hcf, h⟩ := bind_eq_ok h
  cases r with
  | Err e =>
    rw [try_branch_Err, RustM.ok.injEq] at hcf; subst hcf
    exact absurd h (from_residual_ne_Ok _ _)
  | Ok s =>
    rw [try_branch_Ok, RustM.ok.injEq] at hcf; subst hcf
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
  obtain ⟨r, hr, h⟩ := bind_eq_ok h
  obtain ⟨cf, hcf, h⟩ := bind_eq_ok h
  cases r with
  | Err e => rw [try_branch_Err, RustM.ok.injEq] at hcf; subst hcf; exact absurd h (from_residual_ne_Ok _ _)
  | Ok lo =>
    rw [try_branch_Ok, RustM.ok.injEq] at hcf; subst hcf
    obtain ⟨r1, hr1, h⟩ := bind_eq_ok h
    obtain ⟨cf1, hcf1, h⟩ := bind_eq_ok h
    cases r1 with
    | Err e => rw [try_branch_Err, RustM.ok.injEq] at hcf1; subst hcf1; exact absurd h (from_residual_ne_Ok _ _)
    | Ok hi =>
      rw [try_branch_Ok, RustM.ok.injEq] at hcf1; subst hcf1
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
  · simp only [hz, decide_true, ↓reduceIte] at h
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
    obtain ⟨r, hr, h⟩ := bind_eq_ok h
    obtain ⟨cf, hcf, h⟩ := bind_eq_ok h
    cases r with
    | Err e => rw [try_branch_Err, RustM.ok.injEq] at hcf; subst hcf; exact absurd h (from_residual_ne_Ok _ _)
    | Ok lo =>
      rw [try_branch_Ok, RustM.ok.injEq] at hcf; subst hcf
      obtain ⟨r1, hr1, h⟩ := bind_eq_ok h
      obtain ⟨cf1, hcf1, h⟩ := bind_eq_ok h
      cases r1 with
      | Err e => rw [try_branch_Err, RustM.ok.injEq] at hcf1; subst hcf1; exact absurd h (from_residual_ne_Ok _ _)
      | Ok hi =>
        rw [try_branch_Ok, RustM.ok.injEq] at hcf1; subst hcf1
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
    obtain ⟨r, hr, h⟩ := bind_eq_ok h
    obtain ⟨cf, hcf, h⟩ := bind_eq_ok h
    cases r with
    | Err e => rw [try_branch_Err, RustM.ok.injEq] at hcf; subst hcf; exact absurd h (from_residual_ne_Ok _ _)
    | Ok lo =>
      rw [try_branch_Ok, RustM.ok.injEq] at hcf; subst hcf
      obtain ⟨r1, hr1, h⟩ := bind_eq_ok h
      obtain ⟨cf1, hcf1, h⟩ := bind_eq_ok h
      cases r1 with
      | Err e => rw [try_branch_Err, RustM.ok.injEq] at hcf1; subst hcf1; exact absurd h (from_residual_ne_Ok _ _)
      | Ok hi =>
        rw [try_branch_Ok, RustM.ok.injEq] at hcf1; subst hcf1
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
