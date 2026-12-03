/-
The production Boolean randomized response, as extracted: its privacy constant, its closures,
and its output distribution over the 2^64 tapes of a uniform `u64`.
-/
module
public import RandomizedResponse.Extraction
public import RandomizedResponse.Semantics
public import RandomizedResponse.Verification.Threshold
public import RandomizedResponse.Verification.Interval
@[expose] public section

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do
open opendp opendp.traits.directed opendp.measurements.randomized_response

namespace OpenDP

open scoped Classical

/-- The `SoftFloat` scalar, as `DirectedTranscendental`. -/
abbrev SFT := traits.directed.soft_float.SoftFloat.Insts.OpendpTraitsDirectedScalarDirectedTranscendental

/-! ## Binary64 facts on `[0.5, 1]` -/

theorem f64Real_one : f64Real 0x3FF0000000000000 = 1 := by
  unfold f64Real; norm_num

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

/-- `+0.0`. -/
theorem f64Val_zero : f64Val (0#u64) = some 0 := by
  rw [f64Val_of_le_one _ (by simp)]
  simp [f64Real]

/-! ## The privacy constant -/

/-- **The privacy constant is an upper bound.** For `prob` in `[0.5, 1)`, if the extracted
interval computation returns `Ok ε`, then `ε` is a number at least `ln(p / (1 - p))`, where
`p` is the binary64 value of `prob`; for `prob = 1` it returns `+∞`. Given the scalar contract. -/
theorem rr_epsilon_bound {val : traits.directed.soft_float.SoftFloat → EReal}
    (C : DirectedContract SFT val) (prob : F64)
    (hlo : 0x3FE0000000000000 ≤ prob.val) (hhi : prob.val ≤ 0x3FF0000000000000)
    {eps : F64} (h : randomized_response_bool_epsilon prob = .ok (.Ok eps)) :
    ∃ e, f64Val eps = some e ∧
      (prob.val = 0x3FF0000000000000 → e = ⊤) ∧
      (prob.val < 0x3FF0000000000000 →
        ((Real.log (f64Real prob.val / (1 - f64Real prob.val)) : ℝ) : EReal) ≤ e) := by
  unfold randomized_response_bool_epsilon at h
  simp only [core.f64.F64.to_bits, bind_ok] at h
  by_cases hone : prob = ONE_BITS
  · simp only [hone, ↓reduceIte, core.f64.F64.from_bits, bind_ok, RustM.ok.injEq,
      CoreModels.core.result.Result.Ok.injEq] at h
    subst h
    refine ⟨⊤, ?_, fun _ => rfl, fun hlt => ?_⟩
    · simp [f64Val, INFINITY_BITS]
    · exfalso; rw [hone] at hlt; simp [ONE_BITS] at hlt
  · have hlt : prob.val < 0x3FF0000000000000 := by
      rcases Nat.lt_or_ge prob.val 0x3FF0000000000000 with h' | h'
      · exact h'
      · exfalso; apply hone; apply UScalar.eq_of_val_eq; simp [ONE_BITS]; omega
    obtain ⟨hp_lo, hp_hi⟩ := f64Real_bounds prob.val hlo hlt
    set p := f64Real prob.val with hp
    simp only [hone, ↓reduceIte] at h
    -- P = point(prob) = [p, p]
    obtain ⟨r, hr, h⟩ := bind_eq_ok h
    obtain ⟨cf, hcf, h⟩ := bind_eq_ok h
    cases r with
    | Err e => rw [try_branch_Err, RustM.ok.injEq] at hcf; subst hcf; exact absurd h (from_residual_ne_Ok _ _)
    | Ok P =>
    rw [try_branch_Ok, RustM.ok.injEq] at hcf; subst hcf; dsimp only at h
    obtain ⟨x, hx, hPlo, hPhi⟩ := point_ok C hr
    rw [f64Val_of_le_one prob hhi, Option.some.injEq] at hx
    subst hx
    -- O = point(1.0) = [1, 1]
    simp only [core.f64.F64.from_bits, bind_ok] at h
    obtain ⟨r1, hr1, h⟩ := bind_eq_ok h
    obtain ⟨cf1, hcf1, h⟩ := bind_eq_ok h
    cases r1 with
    | Err e => rw [try_branch_Err, RustM.ok.injEq] at hcf1; subst hcf1; exact absurd h (from_residual_ne_Ok _ _)
    | Ok O =>
    rw [try_branch_Ok, RustM.ok.injEq] at hcf1; subst hcf1; dsimp only at h
    obtain ⟨o, ho, hOlo, hOhi⟩ := point_ok C hr1
    rw [f64Val_of_le_one ONE_BITS (by simp [ONE_BITS]), Option.some.injEq] at ho
    have hone_val : ONE_BITS.val = 0x3FF0000000000000 := by simp [ONE_BITS]
    rw [hone_val, f64Real_one] at ho
    subst ho
    -- clone, then R = O - P ∋ 1 - p
    rw [interval_clone _ (C.clone) _ P, bind_ok] at h
    obtain ⟨r2, hr2, h⟩ := bind_eq_ok h
    obtain ⟨cf2, hcf2, h⟩ := bind_eq_ok h
    cases r2 with
    | Err e => rw [try_branch_Err, RustM.ok.injEq] at hcf2; subst hcf2; exact absurd h (from_residual_ne_Ok _ _)
    | Ok R =>
    rw [try_branch_Ok, RustM.ok.injEq] at hcf2; subst hcf2; dsimp only at h
    have hR : Encloses val R (1 - p) :=
      sub_encloses C ⟨hOlo.le, hOhi.ge⟩ ⟨hPlo.le, hPhi.ge⟩ hr2
    -- Q = P / R
    obtain ⟨r3, hr3, h⟩ := bind_eq_ok h
    obtain ⟨cf3, hcf3, h⟩ := bind_eq_ok h
    cases r3 with
    | Err e => rw [try_branch_Err, RustM.ok.injEq] at hcf3; subst hcf3; exact absurd h (from_residual_ne_Ok _ _)
    | Ok Q =>
    rw [try_branch_Ok, RustM.ok.injEq] at hcf3; subst hcf3; dsimp only at h
    have hpos : 0 < p := by linarith
    have h1p : 0 < 1 - p := by linarith
    have hRhi : 0 < val R.hi := lt_of_lt_of_le (by exact_mod_cast h1p) hR.2
    have hRlo : val R.lo ≠ ⊤ := ne_top_of_le_ne_top (EReal.coe_ne_top _) hR.1
    obtain ⟨y, hy, hypos, hQ⟩ := div_upper C hr3 p hPhi hpos hRhi hRlo
    have hy1 : y ≤ 1 - p := by have := hR.1; rw [hy] at this; exact_mod_cast this
    have hQ' : ((p / (1 - p) : ℝ) : EReal) ≤ val Q.hi := by
      refine le_trans ?_ hQ
      exact_mod_cast div_le_div_of_nonneg_left hpos.le hypos hy1
    -- L = ln Q
    obtain ⟨r4, hr4, h⟩ := bind_eq_ok h
    obtain ⟨cf4, hcf4, h⟩ := bind_eq_ok h
    cases r4 with
    | Err e => rw [try_branch_Err, RustM.ok.injEq] at hcf4; subst hcf4; exact absurd h (from_residual_ne_Ok _ _)
    | Ok L =>
    rw [try_branch_Ok, RustM.ok.injEq] at hcf4; subst hcf4; dsimp only at h
    obtain ⟨hLtop, hLlog⟩ := ln_upper C hr4
    have hL : ((Real.log (p / (1 - p)) : ℝ) : EReal) ≤ val L.hi := by
      induction hq : val Q.hi using EReal.rec with
      | bot => rw [hq] at hQ'; simp at hQ'
      | top => rw [hLtop hq]; exact le_top
      | coe z =>
        have hz : p / (1 - p) ≤ z := by rw [hq] at hQ'; exact_mod_cast hQ'
        have hzpos : 0 < z := lt_of_lt_of_le (div_pos hpos h1p) hz
        exact le_trans (by exact_mod_cast Real.log_le_log (div_pos hpos h1p) hz) (hLlog z hq hzpos)
    -- eps = upper_f64 L
    obtain ⟨e, he, hLe⟩ := upper_f64_ok C h
    exact ⟨e, he, fun heq => absurd heq (by omega), fun _ => le_trans hL hLe⟩

/-! ## The installed closures -/

abbrev rrF := make_randomized_response_bool_certified.closure.Insts.CoreOpsFunctionFnPairShared0BoolU64ResultBoolError
abbrev rrP := make_randomized_response_bool_certified.closure_1.Insts.CoreOpsFunctionFnTupleShared0U32ResultF64Error
abbrev TapeU64 := U64.Insts.OpendpCoreCertifiedUniformTape

/-- The installed function: the input if the tape is below the threshold, else its negation. -/
theorem rrF_call (th : Std.U128) (x : Bool) (t : Std.U64) :
    rrF.call th (x, t) = .ok (.Ok (if t.val < th.val then x else !x)) := by
  simp only [rrF, make_randomized_response_bool_certified.closure.Insts.CoreOpsFunctionFnPairShared0BoolU64ResultBoolError.call,
    traits.samplers.bernoulli.bernoulli_u64_from_tape, core.U128.Insts.CoreConvertFromU64.from, bind_ok]
  have hv : (UScalar.cast .U128 t).val = t.val :=
    UScalar.cast_val_mod_pow_greater_numBits_eq _ t (by decide)
  by_cases hlt : t.val < th.val
  · have : (UScalar.cast .U128 t < th) = True := by simp [UScalar.lt_equiv, hv, hlt]
    simp [this, hlt]
  · have : (UScalar.cast .U128 t < th) = False := by simp [UScalar.lt_equiv, hv, hlt]
    simp [this, hlt]

/-- The privacy map with closure state `c` reports `+0.0` for `d_in = 0` and `eps` otherwise.
Stated over the state rather than a fixed layout: the layout of a closure's captures is not
part of its meaning (it follows the order of first use). -/
def MapSpec (c : make_randomized_response_bool_certified.closure_1) (eps : F64) : Prop :=
  ∀ d, make_randomized_response_bool_certified.closure_1.Insts.CoreOpsFunctionFnTupleShared0U32ResultF64Error.call
    c d = .ok (.Ok (if d = 0#u32 then 0#u64 else eps))

/-- Discharge `MapSpec` for a concrete closure state, whatever the order of its captures. -/
macro "map_spec" : tactic => `(tactic| (
  intro d
  simp only [make_randomized_response_bool_certified.closure_1.Insts.CoreOpsFunctionFnTupleShared0U32ResultF64Error.call]
  by_cases hd : d = 0#u32 <;> simp [hd]))

/-- `DiscreteDistance::close` on booleans. -/
theorem rr_close (x y : Bool) (d : Std.U32) :
    metrics.DiscreteDistance.Insts.OpendpCoreCertifiedCertifiedMetricU32.close
      core.Bool.Insts.CoreCmpPartialEqBool () x y d = .ok (x = y ∨ 1 ≤ d.val) := by
  simp only [metrics.DiscreteDistance.Insts.OpendpCoreCertifiedCertifiedMetricU32.close,
    core.Shared1A.Insts.CoreCmpPartialEqShared0B.eq, core.Bool.Insts.CoreCmpPartialEqBool, bind_ok]
  by_cases h : x = y
  · subst h; simp
  · have : (x == y) = false := by simpa using h
    simp only [this, Bool.false_eq_true, ↓reduceIte, h, false_or, RustM.ok.injEq]
    simp [ge_iff_le, UScalar.le_equiv]

/-! ## Counting tapes -/

/-- The `u64` tape with index `i < 2^64` has value `i`. -/
theorem tapeAt_u64 (i : ℕ) (hi : i < 2 ^ 64) :
    ∃ t : Std.U64, tapeAt TapeU64 i = .ok t ∧ t.val = i := by
  refine ⟨_, rfl, ?_⟩
  simp only [U64.Insts.OpendpCoreCertifiedUniformTape.from_index, UScalar.cast_val_eq,
    UScalarTy.numBits]
  show (BitVec.ofNat 128 i).toNat % 2 ^ 64 = i
  rw [BitVec.toNat_ofNat]; omega

theorem tapeBits_u64 : TapeU64.BITS = .ok 64#u32 := by
  simp [TapeU64, U64.Insts.OpendpCoreCertifiedUniformTape.BITS]

theorem card_filter_lt (N t : ℕ) (ht : t ≤ N) :
    ((Finset.range N).filter (fun i => i < t)).card = t := by
  have : (Finset.range N).filter (fun i => i < t) = Finset.range t := by
    ext i; simp; omega
  rw [this]; simp

theorem card_filter_not_lt (N t : ℕ) (ht : t ≤ N) :
    ((Finset.range N).filter (fun i => ¬ i < t)).card = N - t := by
  have : (Finset.range N).filter (fun i => ¬ i < t) = Finset.Ico t N := by
    ext i; simp; omega
  rw [this]; simp

abbrev RROut := RustM (CoreModels.core.result.Result Bool opendp.error.Error)

theorem rr_out_ne (x : Bool) : (RustM.ok (.Ok x) : RROut) ≠ .ok (.Ok (!x)) := by
  cases x <;> simp

/-- Outcome counts of the installed function over the `2^64` tapes: `th` tapes return the
input, `2^64 - th` return its negation, and no tape gives any other outcome. -/
theorem tapeCount_rr (th : Std.U128) (hth : th.val ≤ 2 ^ 64) (x : Bool) :
    tapeCount TapeU64 64 (fun t => rrF.call th (x, t)) (.ok (.Ok x)) = th.val ∧
    tapeCount TapeU64 64 (fun t => rrF.call th (x, t)) (.ok (.Ok (!x))) = 2 ^ 64 - th.val ∧
    ∀ o : RROut, o ≠ .ok (.Ok x) → o ≠ .ok (.Ok (!x)) →
      tapeCount TapeU64 64 (fun t => rrF.call th (x, t)) o = 0 := by
  unfold tapeCount
  have hpt : ∀ i ∈ Finset.range (2 ^ 64), (tapeAt TapeU64 i >>= fun t => rrF.call th (x, t)) =
      .ok (.Ok (if i < th.val then x else !x)) := by
    intro i hi
    obtain ⟨t, ht, htv⟩ := tapeAt_u64 i (Finset.mem_range.1 hi)
    rw [ht, bind_tc_ok, rrF_call, htv]
  have hne := rr_out_ne x
  refine ⟨?_, ?_, fun o h1 h2 => ?_⟩
  · rw [← card_filter_lt (2 ^ 64) th.val hth]
    refine congrArg Finset.card (Finset.filter_congr fun i hi => ?_)
    rw [hpt i hi]
    by_cases hi' : i < th.val
    · simp only [hi', ite_true, true_iff]
    · simp only [hi', ite_false]; exact iff_false_intro hne.symm
  · rw [← card_filter_not_lt (2 ^ 64) th.val hth]
    refine congrArg Finset.card (Finset.filter_congr fun i hi => ?_)
    rw [hpt i hi]
    by_cases hi' : i < th.val
    · simp only [hi', ite_true, not_true_eq_false]; exact iff_false_intro hne
    · simp only [hi', ite_false, not_false_eq_true, iff_true]
  · rw [Finset.card_eq_zero, Finset.filter_eq_empty_iff]
    intro i hi
    rw [hpt i hi]
    split
    · exact fun h => h1 h.symm
    · exact fun h => h2 h.symm

/-- Randomized response with `th` of `N` tapes truthful, `N ≤ 2 th`, is `r`-DP when
`th ≤ e^r (N - th)`. -/
theorem rr_maxDivLe (N th : ℕ) (hth : th ≤ N) (hhalf : N ≤ 2 * th) (r : ℝ) (hr0 : 0 ≤ r)
    (hr : (th : ℝ) ≤ Real.exp r * ((N - th : ℕ) : ℝ)) (cnt : Bool → RROut → ℕ)
    (hcnt : ∀ z, cnt z (.ok (.Ok z)) = th ∧ cnt z (.ok (.Ok (!z))) = N - th ∧
      ∀ o, o ≠ .ok (.Ok z) → o ≠ .ok (.Ok (!z)) → cnt z o = 0) (x y : Bool) :
    ∀ o, (cnt x o : ℝ) ≤ Real.exp r * cnt y o := by
  intro o
  have he1 : 1 ≤ Real.exp r := Real.one_le_exp hr0
  have hNth : ((N - th : ℕ) : ℝ) ≤ th := by exact_mod_cast (by omega : N - th ≤ th)
  by_cases hxy : x = y
  · subst hxy
    have : (0 : ℝ) ≤ cnt x o := Nat.cast_nonneg _
    nlinarith
  · have hy : y = !x := by cases x <;> cases y <;> simp_all
    subst hy
    obtain ⟨hxA, hxB, hxC⟩ := hcnt x
    obtain ⟨hyA, hyB, hyC⟩ := hcnt (!x)
    rw [Bool.not_not] at hyB hyC
    have h0 : (0 : ℝ) ≤ th := Nat.cast_nonneg _
    by_cases h1 : o = .ok (.Ok x)
    · subst h1; rw [hxA, hyB]; exact hr
    · by_cases h2 : o = .ok (.Ok (!x))
      · subst h2; rw [hxB, hyA]; nlinarith
      · rw [hxC o h1 h2]; push_cast; positivity

/-! ## The obligation for the production constructor -/

/-- **`CertifiedMeasurement::new`'s precondition, for the closures the production constructor
installs.** For `prob` in `[0.5, 1]` (as binary64 bits), with the threshold `th` computed by
`bernoulli_u64_threshold_from_bits` and any privacy constant `eps` that the interval
computation returns, the generic `measurement_valid` holds. -/
theorem rr_new_pre {val : traits.directed.soft_float.SoftFloat → EReal}
    (C : DirectedContract SFT val) (prob : F64)
    (hlo : 0x3FE0000000000000 ≤ prob.val) (hhi : prob.val ≤ 0x3FF0000000000000)
    (th : Std.U128) (hth : th.val = thresholdNat prob.val)
    (eps : F64) (heps : randomized_response_bool_epsilon prob = .ok (.Ok eps))
    (ad : domains.AtomDomain Bool) (c : make_randomized_response_bool_certified.closure_1)
    (hc : MapSpec c eps) :
    (core.certified.measurement_valid
      (domains.AtomDomain.Insts.OpendpCoreDomain Bool.Insts.OpendpTraitsOperationsCheckAtom)
      core.Bool.Insts.CoreCmpPartialEqBool
      metrics.DiscreteDistance.Insts.OpendpCoreCertifiedCertifiedMetricU32
      measures.MaxDivergence.Insts.OpendpCoreCertifiedCertifiedMeasureF64
      TapeU64 rrF rrP ad () () th c).holds := by
  simp only [core.certified.measurement_valid, holds_ok]
  refine ⟨fun d => ⟨_, hc d⟩, fun x y d_in d_out _ _ hclose hmap => ?_⟩
  beta_reduce at hclose hmap
  rw [rr_close, RustM.ok.injEq, decide_eq_true_eq] at hclose
  rw [hc, RustM.ok.injEq, CoreModels.core.result.Result.Ok.injEq] at hmap
  simp only [measures.MaxDivergence.Insts.OpendpCoreCertifiedCertifiedMeasureF64.bounded, holds_ok]
  refine ⟨64#u32, tapeBits_u64, by simp, ?_⟩
  -- exact threshold
  have hthR : (th.val : ℝ) = f64Real prob.val * 2 ^ 64 := by
    rw [hth]; exact_mod_cast thresholdNat_exact prob.val hlo hhi
  obtain ⟨hp_lo, hp_hi⟩ : 1 / 2 ≤ f64Real prob.val ∧ f64Real prob.val ≤ 1 := by
    rcases Nat.lt_or_ge prob.val 0x3FF0000000000000 with h' | h'
    · exact (f64Real_bounds _ hlo h').imp id le_of_lt
    · rw [show prob.val = 0x3FF0000000000000 by omega, f64Real_one]; norm_num
  have hth64 : th.val ≤ 2 ^ 64 := by
    have : (th.val : ℝ) ≤ 2 ^ 64 := by rw [hthR]; nlinarith
    exact_mod_cast this
  have hhalf : 2 ^ 64 ≤ 2 * th.val := by
    have : (2 : ℝ) ^ 64 ≤ 2 * th.val := by rw [hthR]; nlinarith
    exact_mod_cast this
  have hcnt := tapeCount_rr th hth64
  by_cases hd : d_in = 0#u32
  · -- d_in = 0: the inputs are equal and the map returns `+0.0`
    simp only [hd, ↓reduceIte] at hmap
    subst hmap
    have hxy : x = y := by
      rcases hclose with h | h
      · exact h
      · rw [hd] at h; simp at h
    subst hxy
    refine ⟨0, f64Val_zero, Or.inr ⟨0, EReal.coe_zero.symm, fun o => by rw [Real.exp_zero, one_mul]⟩⟩
  · simp only [hd, ↓reduceIte] at hmap
    subst hmap
    obtain ⟨e, he, hone, hlt⟩ := rr_epsilon_bound C prob hlo hhi heps
    refine ⟨e, he, ?_⟩
    rcases Nat.lt_or_ge prob.val 0x3FF0000000000000 with hp1 | hp1
    · have hbound := hlt hp1
      obtain ⟨hp_lo', hp_hi'⟩ := f64Real_bounds _ hlo hp1
      set p := f64Real prob.val
      have h1p : 0 < 1 - p := by linarith
      have hq1 : 1 ≤ p / (1 - p) := by rw [le_div_iff₀ h1p]; linarith
      induction e using EReal.rec with
      | bot => exact absurd hbound (by simp)
      | top => exact Or.inl rfl
      | coe r =>
        right; refine ⟨r, rfl, ?_⟩
        have hlog : Real.log (p / (1 - p)) ≤ r := by exact_mod_cast hbound
        have hr0 : 0 ≤ r := le_trans (Real.log_nonneg hq1) hlog
        have hexp : p / (1 - p) ≤ Real.exp r :=
          (Real.log_le_iff_le_exp (by positivity)).1 hlog
        refine rr_maxDivLe (2 ^ 64) th.val hth64 hhalf r hr0 ?_
          (fun z o => tapeCount TapeU64 64 (fun t => rrF.call th (z, t)) o) hcnt x y
        rw [Nat.cast_sub hth64, hthR]
        push_cast
        rw [div_le_iff₀ h1p] at hexp
        nlinarith [pow_pos (two_pos : (0:ℝ) < 2) 64]
    · exact Or.inl (hone (by omega))

end OpenDP
