/-
Semantic negative controls: the obligation `measurement_valid` is not vacuous. For the installed
closures it is *false* when the numerics are wrong:

* `finite_eps_at_one_invalid`: at `prob = 1` (threshold `2^64`) no finite privacy constant is valid,
  so the `+∞` branch is necessary;
* `threshold_off_by_one_invalid`: at `prob = 1/2` with `ε = 0`, a threshold one above
  `prob · 2^64` is not private, so exactness of the threshold is necessary.
-/
module
public import RandomizedResponse.Verification.Theorems
@[expose] public section

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do
open opendp opendp.measurements.randomized_response

namespace OpenDP

/-- `AtomDomain::<bool>::default()`. -/
abbrev boolDomain : domains.AtomDomain Bool :=
  { bounds := .None, nan := Bool.Insts.OpendpTraitsOperationsCheckNull.NULLABLE }

/-- `measurement_valid` for the installed closures with threshold `th` and privacy constant `eps`. -/
abbrev RRValid (th : Std.U128) (eps : F64) : Prop :=
  (core.certified.measurement_valid DomI EqI MetI MeaI TapeU64 rrF rrP boolDomain () () th
    ((0#u64, eps) : make_randomized_response_bool_certified.closure_1)).holds

/-- If a finite `ε` does not bound the truthful-answer ratio `th / (2^64 - th)`, the obligation fails. -/
theorem rr_invalid_of (th : Std.U128) (hth : th.val ≤ 2 ^ 64) (eps : F64) (r : ℝ)
    (heps : f64Val eps = some ((r : ℝ) : EReal)) (hbad : ¬ (th.val : ℝ) ≤ Real.exp r * ((2 ^ 64 - th.val : ℕ) : ℝ)) :
    ¬ RRValid th eps := by
  intro hv
  simp only [RRValid, core.certified.measurement_valid, holds_ok] at hv
  have hclose : MetI.close EqI () true false 1#u32 = .ok true := by
    simp only [MetI, EqI]; rw [rr_close]; simp
  have hmap : rrP.call ((0#u64, eps) : make_randomized_response_bool_certified.closure_1) 1#u32 =
      .ok (.Ok eps) := by
    exact (rrP_call 0#u64 eps 1#u32).trans (by simp)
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
theorem finite_eps_at_one_invalid (eps : F64) (r : ℝ) (heps : f64Val eps = some ((r : ℝ) : EReal)) :
    ¬ RRValid ⟨BitVec.ofNat 128 (2 ^ 64)⟩ eps := by
  have hv : (⟨BitVec.ofNat 128 (2 ^ 64)⟩ : Std.U128).val = 2 ^ 64 := by
    show (BitVec.ofNat 128 (2 ^ 64)).toNat = _; rw [BitVec.toNat_ofNat]; norm_num
  refine rr_invalid_of _ (le_of_eq hv) eps r heps ?_
  rw [hv]; simp

/-- **An off-by-one threshold is invalid**: at `prob = 1/2` the exact threshold is `2^63` and the
privacy constant `+0.0`; the threshold `2^63 + 1` with `+0.0` is not private. -/
theorem threshold_off_by_one_invalid :
    ¬ RRValid ⟨BitVec.ofNat 128 (2 ^ 63 + 1)⟩ 0#u64 := by
  have hv : (⟨BitVec.ofNat 128 (2 ^ 63 + 1)⟩ : Std.U128).val = 2 ^ 63 + 1 := by
    show (BitVec.ofNat 128 (2 ^ 63 + 1)).toNat = _; rw [BitVec.toNat_ofNat]; norm_num
  refine rr_invalid_of _ (by rw [hv]; norm_num) 0#u64 0 (by rw [f64Val_zero]; rfl) ?_
  rw [hv, Real.exp_zero, one_mul]; norm_num

end OpenDP
