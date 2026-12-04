/-
`sample_bernoulli_rational`: for `prob` in `[0, 1]`, under ideal entropy, the extracted
`sample_bernoulli_rational_from` returns `Ok true` with probability exactly `prob`.
-/
import traits.samplers.uniform.uniform

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open opendp
open scoped ENNReal Classical

namespace OpenDP

/-- `sample_bernoulli_rational_from` as a sampler. -/
def bernRatSampler (p : ℚ) : Sampler (core.result.Result Bool opendp.error.Error) :=
  fun t => traits.samplers.bernoulli.sample_bernoulli_rational_from entropy p t

theorem ubig_gt_eq (a b : ℕ) :
    core.cmp.PartialOrd.gt.default dashu_int.ubig.UBig.Insts.CoreCmpPartialOrdUBig a b
      = .ok (decide (b < a)) := by
  simp only [core.cmp.PartialOrd.gt.default, dashu_int.ubig.UBig.Insts.CoreCmpPartialOrdUBig]
  rw [bind_ok]
  by_cases h1 : a < b
  · simp [h1, show ¬ b < a by omega]
  · by_cases h2 : a = b
    · subst h2; simp
    · simp [h1, h2, show b < a by omega]

/-- What the sampler does with the draw `r` of `sample_uniform_ubig_below_from(denom)`. -/
def bernRatMap (numer : ℕ) : core.result.Result Nat opendp.error.Error → core.result.Result Bool opendp.error.Error
  | .Ok k => .Ok (decide (k < numer))
  | .Err e => .Err e

theorem numer_le_den (p : ℚ) (h0 : 0 ≤ p) (h1 : p ≤ 1) : p.num.natAbs ≤ p.den := by
  have hq : (p.num : ℚ) ≤ p.den := by
    rw [← Rat.mul_den_eq_num]
    exact mul_le_of_le_one_left (by positivity) h1
  have hz : p.num ≤ (p.den : ℤ) := by exact_mod_cast hq
  have := Rat.num_nonneg.2 h0
  omega

/-- For `0 ≤ p ≤ 1` the sampler draws `u` uniform below the denominator and returns `u < numer`. -/
theorem bernRat_eq (p : ℚ) (h0 : 0 ≤ p) (h1 : p ≤ 1) :
    bernRatSampler p = bindS (ubigSampler p.den) (fun r => liftS (.ok (bernRatMap p.num.natAbs r))) := by
  have hn : ¬ p.num < 0 := not_lt.2 (Rat.num_nonneg.2 h0)
  have hle := numer_le_den p h0 h1
  funext t
  simp only [bernRatSampler, traits.samplers.bernoulli.sample_bernoulli_rational_from,
    dashu_ratio.rbig.RBig.into_parts, dashu_int.ibig.IBig.into_parts, bind_ok, uncurry, hn, if_false,
    ubig_gt_eq, decide_eq_true_eq, show ¬ p.den < p.num.natAbs by omega]
  simp only [bindS, ubigSampler, liftS]
  cases traits.samplers.uniform.sample_uniform_ubig_below_from entropy p.den t using RustM.cases with
  | ret r =>
    obtain ⟨r, t'⟩ := r
    cases r <;> simp [core.result.Result.map, bernRatMap,
      traits.samplers.bernoulli.sample_bernoulli_rational_from.closure.Insts.CoreOpsFunctionFnOnceTupleUBigBool.call_once,
      ubig_gt_eq]
  | vis i k =>
    cases i
    simp only [bind_tc_vis, bind_vis]
    congr 1; funext x; nomatch x
  | div => simp

/-- **Exact law.** For `0 ≤ prob ≤ 1` (with the denominator's bit length fitting a `usize`),
under ideal entropy `sample_bernoulli_rational_from` returns `Ok true` with probability
`numer / denom = prob` and `Ok false` with probability `1 - prob`. -/
theorem bernRat_law (p : ℚ) (h0 : 0 ≤ p) (h1 : p ≤ 1) (hs : Nat.size p.den < 2 ^ UScalarTy.Usize.numBits)
    (b : Bool) :
    law uniformByte (bernRatSampler p) (.Ok b)
      = (if b then (p.num.natAbs : ℝ≥0∞) else ((p.den - p.num.natAbs : ℕ) : ℝ≥0∞)) * (p.den : ℝ≥0∞)⁻¹ := by
  have hu : 0 < p.den := p.den_pos
  have hle := numer_le_den p h0 h1
  rw [bernRat_eq p h0 h1, law_bindS _ (ubig_sequential hu hs) (fun _ => Sequential.liftS _)]
  simp only [SLang.probBind, law_liftS]
  rw [← Function.Injective.tsum_eq (g := fun k : ℕ => (core.result.Result.Ok k : core.result.Result Nat opendp.error.Error))
    (fun a b h => by simpa using h)]
  · simp only [ubig_uniform hu hs, bernRatMap, RustM.ok.injEq, core.result.Result.Ok.injEq]
    rw [tsum_eq_sum (s := Finset.range p.den) (fun k hk => by simp at hk; simp [show ¬ k < p.den by omega])]
    rw [Finset.sum_congr rfl (fun k hk => by rw [if_pos (Finset.mem_range.1 hk)]),
      ← Finset.mul_sum, Finset.sum_boole, mul_comm]
    congr 1
    cases b
    · simp only [decide_eq_false_iff_not, Bool.false_eq_true, if_false]
      rw [card_filter_not_lt]
    · simp only [decide_eq_true_eq, if_true]
      rw [card_filter_lt _ _ hle]
  · intro r hr
    cases r with
    | Ok k => exact ⟨k, rfl⟩
    | Err e => exact absurd (by simp [ubig_no_err hu hs]) hr

/-- The same law, as the rational `prob`. -/
theorem bernRat_true (p : ℚ) (h0 : 0 ≤ p) (h1 : p ≤ 1) (hs : Nat.size p.den < 2 ^ UScalarTy.Usize.numBits) :
    law uniformByte (bernRatSampler p) (.Ok true) = ENNReal.ofReal p := by
  rw [bernRat_law p h0 h1 hs, if_pos rfl, ← div_eq_mul_inv]
  have : (p : ℝ) = (p.num.natAbs : ℝ) / p.den := by
    have hn : (p.num.natAbs : ℤ) = p.num := Int.natAbs_of_nonneg (Rat.num_nonneg.2 h0)
    rw [Rat.cast_def]; congr 1
    rw [Nat.cast_natAbs, Int.cast_abs, abs_of_nonneg (by exact_mod_cast Rat.num_nonneg.2 h0)]
  rw [this, ENNReal.ofReal_div_of_pos (by exact_mod_cast p.den_pos), ENNReal.ofReal_natCast,
    ENNReal.ofReal_natCast]

/-- The two outcomes have total mass `1`: the sampler terminates almost surely and returns no
`Err` of its own. -/
theorem bernRat_total (p : ℚ) (h0 : 0 ≤ p) (h1 : p ≤ 1) (hs : Nat.size p.den < 2 ^ UScalarTy.Usize.numBits) :
    law uniformByte (bernRatSampler p) (.Ok true) + law uniformByte (bernRatSampler p) (.Ok false) = 1 := by
  rw [bernRat_law p h0 h1 hs, bernRat_law p h0 h1 hs, if_pos rfl, if_neg (by simp), ← add_mul,
    ← Nat.cast_add, Nat.add_sub_cancel' (numer_le_den p h0 h1),
    ENNReal.mul_inv_cancel (by exact_mod_cast p.den_pos.ne') (ENNReal.natCast_ne_top _)]

/-- A bind cannot return `ok a` if its continuation cannot. -/
theorem bind_ne_ok {α β : Type} {m : RustM α} {k : α → RustM β} {a : β} (h : ∀ x, k x ≠ .ok a) :
    Std.bind m k ≠ .ok a := by
  cases m using RustM.cases with
  | ret x => rw [bind_ok]; exact h x
  | vis i k' => cases i; rw [bind_vis]; intro hc; simpa using congrArg RustM.match hc
  | div => rw [bind_div]; simp

/-- **Control.** For `prob` outside `[0, 1]` the sampler never returns `Ok`. -/
theorem bernRat_out_of_range (p : ℚ) (hp : p < 0 ∨ 1 < p) (b : Bool) :
    law uniformByte (bernRatSampler p) (.Ok b) = 0 := by
  refine ENNReal.tsum_eq_zero.2 (fun l => ?_)
  suffices ∀ t, bernRatSampler p t ≠ .ok (.Ok b, t.drop l.length) by
    have : ¬ Consumes (bernRatSampler p) l (.Ok b) := fun hc => this (l ++ []) (by simpa using hc [])
    simp [this]
  intro t
  rcases hp with hp | hp
  · have hn : p.num < 0 := Rat.num_neg.2 hp
    simp only [bernRatSampler, traits.samplers.bernoulli.sample_bernoulli_rational_from,
      dashu_ratio.rbig.RBig.into_parts, dashu_int.ibig.IBig.into_parts, bind_ok, uncurry, hn, if_true]
    refine bind_ne_ok (fun _ => bind_ne_ok (fun _ => bind_ne_ok (fun _ => bind_ne_ok (fun _ => ?_))))
    exact fun h => by have := congrArg Prod.fst (RustM.ok_injective h); cases this
  · have hn : ¬ p.num < 0 := not_lt.2 (Rat.num_nonneg.2 (by linarith))
    have hgt : p.den < p.num.natAbs := by
      have hq : (p.den : ℚ) < p.num := by
        rw [← Rat.mul_den_eq_num]; exact lt_mul_of_one_lt_left (by exact_mod_cast p.den_pos) hp
      have hz : (p.den : ℤ) < p.num := by exact_mod_cast hq
      omega
    simp only [bernRatSampler, traits.samplers.bernoulli.sample_bernoulli_rational_from,
      dashu_ratio.rbig.RBig.into_parts, dashu_int.ibig.IBig.into_parts, bind_ok, uncurry, hn, if_false,
      ubig_gt_eq, decide_eq_true hgt, if_true]
    refine bind_ne_ok (fun _ => bind_ne_ok (fun _ => bind_ne_ok (fun _ => bind_ne_ok (fun _ => ?_))))
    exact fun h => by have := congrArg Prod.fst (RustM.ok_injective h); cases this

/-! ## Without the capacity hypothesis -/

theorem bernRat_sequential (p : ℚ) (h0 : 0 ≤ p) (h1 : p ≤ 1) : Sequential (bernRatSampler p) := by
  rw [bernRat_eq p h0 h1]; exact Sequential.bindS (ubig_sequential' p.den_pos) (fun _ => Sequential.liftS _)

/-- The law of `bernRat_law`, as an upper bound that needs no capacity hypothesis. -/
theorem bernRat_law_le (p : ℚ) (h0 : 0 ≤ p) (h1 : p ≤ 1) (b : Bool) :
    law uniformByte (bernRatSampler p) (.Ok b)
      ≤ (if b then (p.num.natAbs : ℝ≥0∞) else ((p.den - p.num.natAbs : ℕ) : ℝ≥0∞)) * (p.den : ℝ≥0∞)⁻¹ := by
  by_cases hs : Nat.size p.den < 2 ^ UScalarTy.Usize.numBits
  · exact (bernRat_law p h0 h1 hs b).le
  · rw [law_of_fail _ (e := .panic) (fun t => by
      rw [bernRat_eq p h0 h1]; simp [bindS, ubig_big_panics hs])]
    exact bot_le

theorem bernRat_no_err (p : ℚ) (h0 : 0 ≤ p) (h1 : p ≤ 1) (e) :
    law uniformByte (bernRatSampler p) (.Err e) = 0 := by
  rw [bernRat_eq p h0 h1, law_bindS _ (ubig_sequential' p.den_pos) (fun _ => Sequential.liftS _)]
  refine ENNReal.tsum_eq_zero.2 (fun r => ?_)
  cases r with
  | Ok k => simp [law_liftS, bernRatMap]
  | Err e' => simp [ubig_no_err' p.den_pos]

theorem bernRat_consumes_ne_nil (p : ℚ) (h0 : 0 ≤ p) (h1 : p ≤ 1) {l : Trace} {r}
    (h : Consumes (bernRatSampler p) l r) : l ≠ [] := by
  rw [bernRat_eq p h0 h1, consumes_bindS (ubig_sequential' p.den_pos) (fun _ => Sequential.liftS _)] at h
  obtain ⟨l₁, _a, l₂, rfl, hc, -⟩ := h
  intro hl
  exact ubig_consumes_ne_nil p.den_pos hc (List.append_eq_nil_iff.1 hl).1

/-- `sample_bernoulli_rational(prob)` is `sample_bernoulli_rational_from(prob, &mut SystemEntropy)`. -/
theorem bernRat_public (p : ℚ) :
    traits.samplers.bernoulli.sample_bernoulli_rational p
      = traits.samplers.bernoulli.sample_bernoulli_rational_from
          traits.samplers.SystemEntropy.Insts.OpendpTraitsSamplersEntropy p () >>= fun r => .ok r.1 := by
  simp only [traits.samplers.bernoulli.sample_bernoulli_rational]
  rfl

end OpenDP
