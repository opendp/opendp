/- Parameterized randomized response: the extracted constructor discharges
`CertifiedMeasurement::new`'s generic obligation for every supported
`numerator`, by reasoning about the extracted closures themselves. -/
import OpendpHaxPoc.Verification.Core

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do
open opendp_hax_poc opendp_hax_poc.measurements.randomized_response

namespace OpenDPHax

open scoped Classical

/-! ## Generic facts -/

theorem spec_exists_ok {α : Type _} {m : RustM α} {p : α → Prop} (h : m ⦃ v => p v ⦄) :
    ∃ v, m = .ok v ∧ p v := by
  cases m with
  | ret v => exact ⟨v, rfl, (WP.spec_ok v).1 h⟩
  | vis i k => exact ((WP.spec_vis i k).1 h).elim
  | div => exact (WP.spec_div.1 h).elim

theorem card_val_lt (k : ℕ) (hk : k ≤ 256) :
    (Finset.univ.filter (fun t : Std.U8 => t.val < k)).card = k := by
  have : (Finset.univ.filter (fun t : Std.U8 => t.val < k)).map u8EquivFin.toEmbedding =
      (Finset.univ.filter (fun i : Fin 256 => i.val < k)) := by
    ext i
    simp only [Finset.mem_map, Finset.mem_filter, Finset.mem_univ, true_and,
      Equiv.toEmbedding_apply]
    constructor
    · rintro ⟨t, ht, rfl⟩; rw [u8EquivFin_val]; exact ht
    · intro hi; exact ⟨u8EquivFin.symm i, by rw [u8EquivFin_symm_val]; exact hi, by simp⟩
  rw [← Finset.card_map u8EquivFin.toEmbedding, this, Fin.card_filter_val_lt]
  omega

theorem card_val_not_lt (k : ℕ) (hk : k ≤ 256) :
    (Finset.univ.filter (fun t : Std.U8 => ¬ t.val < k)).card = 256 - k := by
  have h := Finset.card_filter_add_card_filter_not
    (s := (Finset.univ : Finset Std.U8)) (fun t : Std.U8 => t.val < k)
  rw [card_val_lt k hk, Finset.card_univ, card_u8] at h
  omega

/-- A pointwise ratio bound on tape counts gives a max-divergence bound. -/
theorem maxDivLe_of_count_le {O : Type _} (p q : Std.U8 → RustM O) (k ε : ℕ)
    (hk : (k : ℝ) ≤ Real.exp ε) (h : ∀ o, tapeCount p o ≤ k * tapeCount q o) :
    MaxDivLe p q ε := by
  intro o
  unfold tapeProb
  rw [mul_div_assoc']
  apply div_le_div_of_nonneg_right _ (by positivity)
  calc (tapeCount p o : ℝ) ≤ (k : ℝ) * tapeCount q o := by exact_mod_cast h o
    _ ≤ Real.exp ε * tapeCount q o := by gcongr

theorem two_pow_le_exp (k : ℕ) : ((2 ^ k : ℕ) : ℝ) ≤ Real.exp k := by
  have h2 : (2 : ℝ) ≤ Real.exp 1 := by
    have := Real.add_one_le_exp (1 : ℝ); linarith
  calc ((2 ^ k : ℕ) : ℝ) = (2 : ℝ) ^ k := by push_cast; ring
    _ ≤ Real.exp 1 ^ k := by gcongr
    _ = Real.exp k := by rw [← Real.exp_nat_mul]; ring_nf

/-! ## The extracted closures -/

/-- The `Fn` instances Aeneas generated for the two closures. -/
abbrev rrF :=
  make_randomized_response_bool_certified.closure.Insts.CoreOpsFunctionFnPairShared0BoolU8ResultBoolError
abbrev rrP :=
  make_randomized_response_bool_certified.closure_1.Insts.CoreOpsFunctionFnTupleShared0U32ResultU32Error

theorem rr_call (n t : Std.U8) (x : Bool) :
    make_randomized_response_bool_certified.closure.Insts.CoreOpsFunctionFnPairShared0BoolU8ResultBoolError.call
      n (x, t) = .ok (.Ok (if t.val < n.val then x else !x)) := by
  simp only [make_randomized_response_bool_certified.closure.Insts.CoreOpsFunctionFnPairShared0BoolU8ResultBoolError.call]
  split <;> rename_i h <;> simp_all [UScalar.lt_equiv]

theorem rrF_call (n t : Std.U8) (x : Bool) :
    rrF.call n (x, t) = .ok (.Ok (if t.val < n.val then x else !x)) := rr_call n t x

theorem rr_map_call (e d : Std.U32) :
    make_randomized_response_bool_certified.closure_1.Insts.CoreOpsFunctionFnTupleShared0U32ResultU32Error.call
      e d = .ok (.Ok (if d.val = 0 then 0#u32 else e)) := by
  simp only [make_randomized_response_bool_certified.closure_1.Insts.CoreOpsFunctionFnTupleShared0U32ResultU32Error.call]
  split <;> rename_i h <;> simp_all [UScalar.eq_equiv]

theorem rrP_call (e d : Std.U32) :
    rrP.call e d = .ok (.Ok (if d.val = 0 then 0#u32 else e)) := rr_map_call e d

theorem rr_epsilon_spec (n : Std.U8) (hn : 128 ≤ n.val) :
    rr_epsilon n ⦃ e => 1 ≤ e.val ∧ e.val ≤ 8 ∧ n.val ≤ 2 ^ e.val * (256 - n.val) ⦄ := by
  unfold rr_epsilon
  step*

/-- Exact output distribution of the installed function, as tape counts:
the truth on `n` tapes, the flipped bit on `256 - n`, nothing else (in
particular, no panic or divergence). -/
theorem tapeCount_rr (n : Std.U8) (x : Bool) (o : RustM (core.result.Result Bool core.Error)) :
    tapeCount (fun t => rrF.call n (x, t)) o =
      if o = .ok (.Ok x) then n.val else if o = .ok (.Ok (!x)) then 256 - n.val else 0 := by
  have hn : n.val ≤ 256 := by have := n.hBounds; simp at this; omega
  unfold tapeCount
  by_cases hx : o = .ok (.Ok x)
  · subst hx
    simp only [ite_true]
    rw [← card_val_lt n.val hn]
    congr 1; ext t
    cases x <;> by_cases h : t.val < n.val <;> simp [rr_call, RustM.ok.injEq]
  · by_cases hy : o = .ok (.Ok (!x))
    · subst hy
      simp only [hx, ite_false, ite_true]
      rw [← card_val_not_lt n.val hn]
      congr 1; ext t
      cases x <;> by_cases h : t.val < n.val <;> simp [rr_call, RustM.ok.injEq]
    · simp only [hx, hy, ite_false]
      rw [Finset.card_eq_zero, Finset.filter_eq_empty_iff]
      intro t _ ht
      rw [rr_call] at ht
      by_cases h : t.val < n.val
      · simp only [h, ↓reduceIte] at ht; exact hx ht.symm
      · simp only [h, ↓reduceIte] at ht; exact hy ht.symm

/-- Privacy of the installed function: for any `x, y`, every outcome is at
most `2^e` times as frequent on `x` as on `y`, so `MaxDivLe` holds at `e`. -/
theorem rr_maxDivLe (n : Std.U8) (hn : 128 ≤ n.val) (e : ℕ)
    (he : n.val ≤ 2 ^ e * (256 - n.val)) (x y : Bool) :
    MaxDivLe (fun t => rrF.call n (x, t)) (fun t => rrF.call n (y, t)) e := by
  apply maxDivLe_of_count_le _ _ (2 ^ e) e (two_pow_le_exp e)
  intro o
  rw [tapeCount_rr, tapeCount_rr]
  cases x <;> cases y <;>
    by_cases h1 : o = .ok (.Ok true) <;> by_cases h2 : o = .ok (.Ok false) <;>
    simp_all <;> nlinarith [Nat.one_le_two_pow (n := e)]

/-! ## Discharging the generic obligation -/

/-- `MeasurementValid` for the components that
`make_randomized_response_bool_certified n` installs, for every supported `n`
and every `e` satisfying `rr_epsilon`'s contract. -/
theorem rr_measurement_valid (n : Std.U8) (hn : 128 ≤ n.val) (e : Std.U32)
    (he : n.val ≤ 2 ^ e.val * (256 - n.val)) :
    (core.measurement_valid core.AtomDomainBool.Insts.Opendp_hax_pocCoreDomainBool
      core.DiscreteDistance.Insts.Opendp_hax_pocCoreMetricU32
      core.MaxDivergence.Insts.Opendp_hax_pocCoreMeasureU32 rrF rrP () () () n e).holds := by
  simp only [core.measurement_valid, holds_ok]
  refine ⟨fun d => ⟨_, rrP_call e d⟩, ?_⟩
  intro x y d_in d_out _ _ hclose hmap
  simp only [core.MaxDivergence.Insts.Opendp_hax_pocCoreMeasureU32.bounded, holds_ok]
  rw [rr_map_call, RustM.ok.injEq] at hmap
  by_cases hd : d_in.val = 0
  · -- distance 0: the metric forces x = y, and the map reports 0.
    simp only [hd, ite_true] at hmap
    cases hmap
    have hxy : x = y := by
      revert hclose
      simp only [core.DiscreteDistance.Insts.Opendp_hax_pocCoreMetricU32.close,
        core.Shared1A.Insts.CoreCmpPartialEqShared0B.eq, core.Bool.Insts.CoreCmpPartialEqBool]
      cases x <;> cases y <;> simp [hd, RustM.ok.injEq]
    subst hxy
    intro o; simp
  · simp only [hd, ite_false] at hmap
    cases hmap
    exact rr_maxDivLe n hn e.val he x y

end OpenDPHax
