/-
Proofs about `make_randomized_response_bool_certified` (`mod.rs`), the production Boolean
randomized response before erasure, over its extracted closures and for every runtime
`prob : f64`:

* `rr_epsilon_bound`: the privacy constant computed with `SInterval` is an upper bound;
* `tapeCount_rr`: the installed function's outcome counts over the `2^64` tapes of a `u64`;
* `rr_new_pre`: `CertifiedMeasurement::new`'s precondition holds for the installed closures;
* `rr_certified`, `rr_private`, `rr_distribution`: end-to-end theorems about what the
  constructor returns.

The only premise is the directed-rounding contract of `SoftFloat` (`DirectedContract`). The
constructor calls opaque formatting and `SoftFloat` operations, which might panic or diverge, so
every statement is about the results it *returns* (partial correctness).
-/
module
public import Opendp
public import core.certified
public import traits.binary64
public import traits.directed.interval
public import traits.samplers.bernoulli.bernoulli
@[expose] public section

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do
open opendp opendp.traits.directed opendp.traits.binary64 opendp.measurements.randomized_response

namespace OpenDP

open scoped Classical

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
    obtain ⟨P, hr, h⟩ := bind_try_eq_ok h (fun _ => from_residual_ne_Ok _ _); dsimp only at h
    obtain ⟨x, hx, hPlo, hPhi⟩ := point_ok C hr
    rw [f64Val_of_le_one prob hhi, Option.some.injEq] at hx
    subst hx
    -- O = point(1.0) = [1, 1]
    simp only [core.f64.F64.from_bits, bind_ok] at h
    obtain ⟨O, hr1, h⟩ := bind_try_eq_ok h (fun _ => from_residual_ne_Ok _ _); dsimp only at h
    obtain ⟨o, ho, hOlo, hOhi⟩ := point_ok C hr1
    rw [f64Val_of_le_one ONE_BITS (by simp [ONE_BITS]), Option.some.injEq] at ho
    have hone_val : ONE_BITS.val = 0x3FF0000000000000 := by simp [ONE_BITS]
    rw [hone_val, f64Real_one] at ho
    subst ho
    -- clone, then R = O - P ∋ 1 - p
    rw [interval_clone _ (C.clone) _ P, bind_ok] at h
    obtain ⟨R, hr2, h⟩ := bind_try_eq_ok h (fun _ => from_residual_ne_Ok _ _); dsimp only at h
    have hR : Encloses val R (1 - p) :=
      sub_encloses C ⟨hOlo.le, hOhi.ge⟩ ⟨hPlo.le, hPhi.ge⟩ hr2
    -- Q = P / R
    obtain ⟨Q, hr3, h⟩ := bind_try_eq_ok h (fun _ => from_residual_ne_Ok _ _); dsimp only at h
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
    obtain ⟨L, hr4, h⟩ := bind_try_eq_ok h (fun _ => from_residual_ne_Ok _ _); dsimp only at h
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

/-- The installed function: the input if the tape is below the threshold, else its negation. -/
theorem rrF_call (th : Std.U128) (x : Bool) (t : Std.U64) :
    rrF.call th (x, t) = .ok (.Ok (if t.val < th.val then x else !x)) := by
  simp only [make_randomized_response_bool_certified.closure.Insts.CoreOpsFunctionFnPairShared0BoolU64ResultBoolError.call,
    bernoulli_u64_from_tape_eq, bind_ok]
  by_cases hlt : t.val < th.val <;> simp [hlt]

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

/-! ## Counting tapes -/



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
    · simp only [hi', ite_true]
    · simp only [hi', ite_false]; exact iff_false_intro hne.symm
  · rw [← card_filter_not_lt (2 ^ 64) th.val]
    refine congrArg Finset.card (Finset.filter_congr fun i hi => ?_)
    rw [hpt i hi]
    by_cases hi' : i < th.val
    · simp only [hi', ite_true, not_true_eq_false]; exact iff_false_intro hne
    · simp only [hi', ite_false, not_false_eq_true]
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
  intro x y d_in d_out _ _ hclose hmap
  beta_reduce at hclose hmap
  rw [discrete_close_bool, RustM.ok.injEq, decide_eq_true_eq] at hclose
  rw [hc, RustM.ok.injEq, CoreModels.core.result.Result.Ok.injEq] at hmap
  simp only [measures.MaxDivergence.Insts.OpendpCoreCertifiedCertifiedMeasureF64.bounded, holds_ok]
  refine ⟨64#u32, tapeBits_u64, by simp, ?_⟩
  -- exact threshold
  have hthR : (th.val : ℝ) = f64Real prob.val * 2 ^ 64 := by
    rw [hth]; exact_mod_cast thresholdNat_exact prob.val hlo hhi
  obtain ⟨hp_lo, hp_hi⟩ := f64Real_half_one prob.val hlo hhi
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

abbrev DomI := domains.AtomDomain.Insts.OpendpCoreDomain Bool.Insts.OpendpTraitsOperationsCheckAtom
abbrev EqI := core.Bool.Insts.CoreCmpPartialEqBool
abbrev MetI := metrics.DiscreteDistance.Insts.OpendpCoreCertifiedCertifiedMetricU32
abbrev MeaI := measures.MaxDivergence.Insts.OpendpCoreCertifiedCertifiedMeasureF64

abbrev RRCertified :=
  core.certified.CertifiedMeasurement (domains.AtomDomain Bool) metrics.DiscreteDistance
    measures.MaxDivergence Std.U64 make_randomized_response_bool_certified.closure
    make_randomized_response_bool_certified.closure_1

/-- `measurement.valid()`. -/
abbrev rrValid (m : RRCertified) : Prop :=
  (core.certified.CertifiedMeasurement.valid DomI EqI MetI MeaI TapeU64 rrF rrP m).holds

/-- `measurement.invoke_with_tape(x, ·)`. -/
abbrev rrInvoke (m : RRCertified) (x : Bool) (t : Std.U64) :=
  core.certified.CertifiedMeasurement.invoke_with_tape DomI EqI MetI MeaI TapeU64 rrF rrP m x t

/-- `measurement.map(d_in)`. -/
abbrev rrMap (m : RRCertified) (d : Std.U32) :=
  core.certified.CertifiedMeasurement.map DomI EqI MetI MeaI TapeU64 rrF rrP m d

/-! ## End-to-end theorems about the constructor -/

/-- `prob` is a binary64 in `[0.5, 1]` (non-negative, so the bit order is the value order). -/
def Supported (prob : F64) : Prop := 0x3FE0000000000000 ≤ prob.val ∧ prob.val ≤ 0x3FF0000000000000

/-- What a returned measurement satisfies: `prob` is supported, `valid()` holds (the generic
obligation of `CertifiedMeasurement::new`, for the installed closures), the installed threshold is
exactly `prob · 2^64`, and the input domain is all of `bool`. -/
def RRPost (prob : F64) : CoreModels.core.result.Result RRCertified opendp.error.Error → Prop
  | .Ok m =>
      Supported prob ∧ rrValid m ∧
      (m.function.val : ℝ) = f64Real prob.val * 2 ^ 64 ∧
      (∀ x, DomI.member m.input_domain x = .ok (.Ok true))
  | .Err _ => True

/-- Every boolean is a member of `AtomDomain::<bool>::default()`. -/
theorem rr_member (x : Bool) :
    DomI.member { bounds := .None, nan := Bool.Insts.OpendpTraitsOperationsCheckNull.NULLABLE } x =
      .ok (.Ok true) := by
  simp [domains.AtomDomain.Insts.OpendpCoreDomain.member,
    CoreModels.core.option.Option.Insts.CoreCloneClone.clone,
    Bool.Insts.OpendpTraitsOperationsCheckNull.NULLABLE]

/-- **Constructor contract.** Every measurement that the production constructor returns, for
any runtime `prob : f64`, satisfies `RRPost`: in particular it is only returned for supported
`prob`, and `CertifiedMeasurement::new`'s guarantee holds for it. Given the `SoftFloat`
contract. -/
theorem rr_certified {val : traits.directed.soft_float.SoftFloat → EReal}
    (C : DirectedContract SFT val) (prob : F64) {r}
    (h : make_randomized_response_bool_certified prob = .ok r) : RRPost prob r := by
  cases r with
  | Err _ => trivial
  | Ok m =>
  unfold make_randomized_response_bool_certified at h
  rw [bits_in_range_eq, bind_ok] at h
  by_cases hr : HALF_BITS.val ≤ prob.val ∧ prob.val ≤ ONE_BITS.val
  case neg =>
    -- refusal: format a message, capture a backtrace, return `Err`
    simp only [hr, decide_false, Bool.false_eq_true, ↓reduceIte] at h
    obtain ⟨_, -, h⟩ := bind_eq_ok h
    obtain ⟨_, -, h⟩ := bind_eq_ok h
    obtain ⟨_, -, h⟩ := bind_eq_ok h
    obtain ⟨_, -, h⟩ := bind_eq_ok h
    simp at h
  simp only [hr, core.f64.F64.to_bits, bind_ok] at h
  have hlo : 0x3FE0000000000000 ≤ prob.val := by simpa [HALF_BITS] using hr.1
  have hhi : prob.val ≤ 0x3FF0000000000000 := by simpa [ONE_BITS] using hr.2
  -- threshold
  obtain ⟨th, hth_eq, h⟩ := bind_eq_ok h
  have hth : th.val = thresholdNat prob.val := by
    obtain ⟨th', h', hp⟩ := spec_exists_ok (threshold_from_bits_spec prob hhi)
    rw [hth_eq, RustM.ok.injEq] at h'; subst h'; exact hp
  -- privacy constant
  obtain ⟨eps, hr, h⟩ := bind_try_eq_ok h (fun _ => from_residual_ne_Ok _ _); dsimp only at h
  simp only [core.f64.F64.from_bits, bind_ok, domains.AtomDomain.Insts.CoreDefaultDefault.default,
    Bool.Insts.OpendpTraitsOperationsCheckAtom, Bool.Insts.OpendpTraitsOperationsCheckNull] at h
  obtain ⟨cm, hcm, h⟩ := bind_eq_ok h
  rw [RustM.ok.injEq, CoreModels.core.result.Result.Ok.injEq] at h
  subst h
  -- `new`'s contract, with its precondition discharged for these closures; the map's closure
  -- state `S` is whatever the constructor captured
  have key : ∀ S : make_randomized_response_bool_certified.closure_1, MapSpec S eps →
      core.certified.CertifiedMeasurement.new DomI EqI MetI MeaI TapeU64 rrF rrP
        { bounds := .None, nan := Bool.Insts.OpendpTraitsOperationsCheckNull.NULLABLE } () () th S =
        .ok cm → RRPost prob (.Ok cm) := by
    intro S hS hcm
    have hnew := core.certified.CertifiedMeasurement.new.spec.proof DomI EqI MetI MeaI TapeU64
      rrF rrP { bounds := .None, nan := Bool.Insts.OpendpTraitsOperationsCheckNull.NULLABLE } () () th S
      (rr_new_pre C prob hlo hhi th hth eps hr _ S hS)
    obtain ⟨m', hm', hpost⟩ := triple_iff_exists_ok.1 hnew
    simp only [core.certified.CertifiedMeasurement.new, RustM.ok.injEq] at hcm hm'
    subst hcm; subst hm'
    refine ⟨⟨hlo, hhi⟩, hpost, ?_, fun x => ?_⟩
    · rw [hth]; exact_mod_cast thresholdNat_exact prob.val hlo hhi
    · exact rr_member x
  exact key _ (by map_spec) hcm

/-- **Privacy, through the measurement's API.** For every runtime `prob`, if the constructor returns
a measurement `m`, then for neighbouring booleans (`x = y`, or `d_in ≥ 1`) and every `d_out` that
`m.map(d_in)` returns, `d_out` is a binary64 `ε` and the outcome distributions of
`m.invoke_with_tape(x, ·)` and `m.invoke_with_tape(y, ·)` over the `2^64` tapes are within
max-divergence `ε`. Derived from `RRPost` alone. -/
theorem rr_private {val : traits.directed.soft_float.SoftFloat → EReal}
    (C : DirectedContract SFT val) (prob : F64) (m : RRCertified)
    (h : make_randomized_response_bool_certified prob = .ok (.Ok m))
    (x y : Bool) (d_in : Std.U32) (d_out : F64) (hxy : x = y ∨ 1 ≤ d_in.val)
    (hmap : rrMap m d_in = .ok (.Ok d_out)) :
    ∃ ε, f64Val d_out = some ε ∧
      MaxDivLe (tapeCount TapeU64 64 (rrInvoke m x)) (tapeCount TapeU64 64 (rrInvoke m y)) ε := by
  obtain ⟨-, hvalid, -, hmem⟩ := rr_certified C prob h
  simp only [rrValid, core.certified.CertifiedMeasurement.valid, core.certified.measurement_valid,
    holds_ok] at hvalid
  have hclose : MetI.close EqI m.input_metric x y d_in = .ok true := by
    simp only [EqI]; rw [show m.input_metric = () from rfl, discrete_close_bool]; simpa using hxy
  have := hvalid x y d_in d_out (hmem x) (hmem y) hclose hmap
  simp only [measures.MaxDivergence.Insts.OpendpCoreCertifiedCertifiedMeasureF64.bounded, holds_ok] at this
  obtain ⟨k, hk, -, ε, hε, hdiv⟩ := this
  rw [tapeBits_u64, RustM.ok.injEq] at hk
  subst hk
  exact ⟨ε, hε, hdiv⟩

/-- **Exact output distribution**, for every supported `prob`: if the constructor returns `m`,
then `m.invoke_with_tape(x, ·)` returns `x` on `prob · 2^64` of the `2^64` tapes, `!x` on the
rest, and nothing else (no error, panic or divergence). -/
theorem rr_distribution {val : traits.directed.soft_float.SoftFloat → EReal}
    (C : DirectedContract SFT val) (prob : F64) (m : RRCertified)
    (h : make_randomized_response_bool_certified prob = .ok (.Ok m)) (x : Bool) :
    (tapeCount TapeU64 64 (rrInvoke m x) (.ok (.Ok x)) : ℝ) = f64Real prob.val * 2 ^ 64 ∧
    (tapeCount TapeU64 64 (rrInvoke m x) (.ok (.Ok (!x))) : ℝ) = (1 - f64Real prob.val) * 2 ^ 64 ∧
    ∀ o, o ≠ .ok (.Ok x) → o ≠ .ok (.Ok (!x)) → tapeCount TapeU64 64 (rrInvoke m x) o = 0 := by
  obtain ⟨⟨hlo, hhi⟩, -, hth, -⟩ := rr_certified C prob h
  have hle : m.function.val ≤ 2 ^ 64 := by
    have hp := (f64Real_half_one prob.val hlo hhi).2
    have : (m.function.val : ℝ) ≤ 2 ^ 64 := by rw [hth]; nlinarith
    exact_mod_cast this
  obtain ⟨h1, h2, h3⟩ := tapeCount_rr m.function hle x
  refine ⟨?_, ?_, h3⟩
  · rw [show rrInvoke m x = fun t => rrF.call m.function (x, t) from rfl, h1, hth]
  · rw [show rrInvoke m x = fun t => rrF.call m.function (x, t) from rfl, h2, Nat.cast_sub hle, hth]
    push_cast; ring

/-- **The public constructor.** `make_randomized_response_bool(prob)` returns a `Measurement` only
by erasing (`into_measurement`, trusted) a measurement that the certified constructor returned, so
`rr_certified`, `rr_private` and `rr_distribution` apply to what it erases. -/
theorem rr_public (prob : F64) {m'}
    (h : make_randomized_response_bool prob = .ok (.Ok m')) :
    ∃ m, make_randomized_response_bool_certified prob = .ok (.Ok m) ∧
      core.certified.CertifiedMeasurement.into_measurement DomI EqI MetI MeaI TapeU64 rrF rrP
        (PairAtomDomainDiscreteDistance.Insts.OpendpCoreMetricSpace
          Bool.Insts.OpendpTraitsOperationsCheckAtom) m = .ok (.Ok m') := by
  unfold make_randomized_response_bool at h
  exact bind_try_eq_ok h (fun _ => from_residual_ne_Ok _ _)

/-! ## Non-vacuity

The obligation `measurement_valid` is *false* for the installed closures when the numerics are
wrong, so proving it means something:

* `finite_eps_at_one_invalid`: at `prob = 1` (threshold `2^64`, the function releases its input)
  no finite privacy constant is valid, so the `+∞` branch of the map is necessary;
* `threshold_off_by_one_invalid`: at `prob = 1/2` with `ε = 0`, a threshold one above
  `prob · 2^64` is not private, so exactness of the threshold is necessary. -/

/-- `AtomDomain::<bool>::default()`. -/
abbrev boolDomain : domains.AtomDomain Bool :=
  { bounds := .None, nan := Bool.Insts.OpendpTraitsOperationsCheckNull.NULLABLE }

/-- `measurement_valid` for the installed closures: function state `th`, map state `c`. -/
abbrev RRValid (th : Std.U128) (c : make_randomized_response_bool_certified.closure_1) : Prop :=
  (core.certified.measurement_valid DomI EqI MetI MeaI TapeU64 rrF rrP boolDomain () () th c).holds

/-- If a finite `ε` does not bound the truthful-answer ratio `th / (2^64 - th)`, the obligation fails. -/
theorem rr_invalid_of (th : Std.U128) (hth : th.val ≤ 2 ^ 64) (eps : F64) (r : ℝ)
    (heps : f64Val eps = some ((r : ℝ) : EReal)) (hbad : ¬ (th.val : ℝ) ≤ Real.exp r * ((2 ^ 64 - th.val : ℕ) : ℝ))
    (c : make_randomized_response_bool_certified.closure_1) (hc : MapSpec c eps) :
    ¬ RRValid th c := by
  intro hv
  simp only [RRValid, core.certified.measurement_valid, holds_ok] at hv
  have hclose : MetI.close EqI () true false 1#u32 = .ok true := by
    simp only [EqI]; rw [discrete_close_bool]; simp
  have hmap : rrP.call c 1#u32 = .ok (.Ok eps) := (hc 1#u32).trans (by simp)
  have := hv true false 1#u32 eps (rr_member _) (rr_member _) hclose hmap
  simp only [measures.MaxDivergence.Insts.OpendpCoreCertifiedCertifiedMeasureF64.bounded, holds_ok] at this
  obtain ⟨k, hk, -, ε, hε, hdiv⟩ := this
  rw [tapeBits_u64, RustM.ok.injEq] at hk
  subst hk
  rw [heps, Option.some.injEq] at hε
  subst hε
  rcases hdiv with htop | ⟨r', hr', hall⟩
  · exact EReal.coe_ne_top _ htop
  · have hr : r = r' := EReal.coe_injective hr'
    subst hr
    have h1 := (tapeCount_rr th hth true).1
    have h2 := (tapeCount_rr th hth false).2.1
    simp only [Bool.not_false] at h2
    have := hall (.ok (.Ok true))
    have h64 : ((64#u32 : Std.U32).val) = 64 := by simp
    rw [h64, h1, h2] at this
    exact hbad this

/-- **At `prob = 1`, every finite privacy constant is invalid**: the threshold is `2^64`, so
`x` is always released and its negation never is. -/
theorem finite_eps_at_one_invalid (eps : F64) (r : ℝ) (heps : f64Val eps = some ((r : ℝ) : EReal))
    (c : make_randomized_response_bool_certified.closure_1) (hc : MapSpec c eps) :
    ¬ RRValid ⟨BitVec.ofNat 128 (2 ^ 64)⟩ c := by
  have hv : (⟨BitVec.ofNat 128 (2 ^ 64)⟩ : Std.U128).val = 2 ^ 64 := by
    show (BitVec.ofNat 128 (2 ^ 64)).toNat = _; rw [BitVec.toNat_ofNat]; norm_num
  refine rr_invalid_of _ (le_of_eq hv) eps r heps ?_ c hc
  rw [hv]; simp

/-- **An off-by-one threshold is invalid**: at `prob = 1/2` the exact threshold is `2^63` and the
privacy constant `+0.0`; the threshold `2^63 + 1` with `+0.0` is not private. -/
theorem threshold_off_by_one_invalid (c : make_randomized_response_bool_certified.closure_1)
    (hc : MapSpec c 0#u64) : ¬ RRValid ⟨BitVec.ofNat 128 (2 ^ 63 + 1)⟩ c := by
  have hv : (⟨BitVec.ofNat 128 (2 ^ 63 + 1)⟩ : Std.U128).val = 2 ^ 63 + 1 := by
    show (BitVec.ofNat 128 (2 ^ 63 + 1)).toNat = _; rw [BitVec.toNat_ofNat]; norm_num
  refine rr_invalid_of _ (by rw [hv]; norm_num) 0#u64 0 (by rw [f64Val_zero]; rfl) ?_ c hc
  rw [hv, Real.exp_zero, one_mul]; norm_num

end OpenDP
