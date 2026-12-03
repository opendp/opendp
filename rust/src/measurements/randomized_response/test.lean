/-
Semantic negative controls for `make_randomized_response_bool_certified` (beside the Rust tests in
`test.rs`). They show that the obligation `measurement_valid` is not vacuous. For the installed
closures it is *false* when the numerics are wrong:

* `finite_eps_at_one_invalid`: at `prob = 1` (threshold `2^64`) no finite privacy constant is valid,
  so the `+∞` branch is necessary;
* `threshold_off_by_one_invalid`: at `prob = 1/2` with `ε = 0`, a threshold one above
  `prob · 2^64` is not private, so exactness of the threshold is necessary;
* `zero_map_invalid`: a privacy map that reports `+0.0` is invalid for every supported `prob < 1`
  (threshold above `2^63`);
* `leak_invalid`: a function that releases its input on every tape admits no finite privacy constant;
* `refusing_map_violates_rr_post`: a map that refuses on some `d_in` fails the constructor's contract
  (`MeasurementValid` itself permits refusal: in OpenDP it is sound).
-/
module
public import measurements.randomized_response.make_randomized_response_bool
@[expose] public section

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do
open opendp opendp.measurements.randomized_response

namespace OpenDP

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
  have := hv.2 true false 1#u32 eps (rr_member _) (rr_member _) hclose hmap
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

/-- **A zero privacy map is invalid**: for every threshold above `2^63` (every supported `prob > 1/2`),
the privacy constant `+0.0` is not valid. -/
theorem zero_map_invalid (th : Std.U128) (hlo : 2 ^ 63 < th.val) (hhi : th.val ≤ 2 ^ 64)
    (c : make_randomized_response_bool_certified.closure_1) (hc : MapSpec c 0#u64) :
    ¬ RRValid th c := by
  refine rr_invalid_of th hhi 0#u64 0 (by rw [f64Val_zero]; rfl) ?_ c hc
  rw [Real.exp_zero, one_mul, Nat.cast_sub hhi]; push_cast
  have : (2 : ℝ) ^ 63 < th.val := by exact_mod_cast hlo
  intro h; nlinarith

/-- **Leaking the input is invalid**: with threshold `2^64` the installed function returns its input
on every tape, and no finite privacy constant is valid for it. -/
theorem leak_invalid (eps : F64) (r : ℝ) (heps : f64Val eps = some ((r : ℝ) : EReal))
    (c : make_randomized_response_bool_certified.closure_1) (hc : MapSpec c eps) :
    (∀ (x : Bool) (t : Std.U64), rrF.call ⟨BitVec.ofNat 128 (2 ^ 64)⟩ (x, t) = .ok (.Ok x)) ∧
    ¬ RRValid ⟨BitVec.ofNat 128 (2 ^ 64)⟩ c := by
  refine ⟨fun x t => ?_, finite_eps_at_one_invalid eps r heps c hc⟩
  rw [rrF_call]
  have hv : (⟨BitVec.ofNat 128 (2 ^ 64)⟩ : Std.U128).val = 2 ^ 64 := by
    show (BitVec.ofNat 128 (2 ^ 64)).toNat = _; rw [BitVec.toNat_ofNat]; norm_num
  have ht : t.val < 2 ^ 64 := t.hBounds
  rw [hv]; have : t.val < 18446744073709551616 := ht; simp [this]

/-- **A refusing map fails the constructor contract.** -/
theorem refusing_map_violates_rr_post (prob : F64) (m : RRCertified) (d : Std.U32) (e : opendp.error.Error)
    (h : rrMap m d = .ok (.Err e)) : ¬ RRPost prob (.Ok m) := by
  rintro ⟨-, -, -, -, hmap⟩
  obtain ⟨d', hd'⟩ := hmap d
  rw [h] at hd'; simp at hd'

end OpenDP
