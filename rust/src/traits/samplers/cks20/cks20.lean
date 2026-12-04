/-
CKS20 samplers. `sample_bernoulli_exp1_from(x)`, for `0 ≤ x ≤ 1`, returns `Ok true` with
probability at most `exp(-x)` and `Ok false` with probability at most `1 - exp(-x)`, by comparison
with SampCert's proof of the same algorithm (`BernoulliExpNegSampleUnit`).
-/
import traits.samplers.bernoulli.rational
import Opendp.SamplingSim
import SampCert.Samplers.BernoulliNegativeExponential.Properties

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open opendp
open scoped ENNReal Classical

namespace OpenDP

/-- The loop of `sample_bernoulli_exp1_from(x)`; its state is the counter `k`. -/
abbrev exp1Body (x : ℚ) : Trace × ℕ →
    RustM (ControlFlow (Trace × ℕ) (core.result.Result Bool opendp.error.Error × Trace)) :=
  fun p => traits.samplers.cks20.sample_bernoulli_exp1_from_loop.body entropy 1 x p.1 p.2

/-- What an iteration at counter `k` does with the Bernoulli draw. -/
def exp1Next (k : ℕ) : core.result.Result Bool opendp.error.Error →
    ControlFlow ℕ (core.result.Result Bool opendp.error.Error)
  | .Ok true => .cont (k + 1)
  | .Ok false => .done (.Ok (decide (k % 2 = 1)))
  | .Err e => .done (.Err e)

theorem exp1_step (x : ℚ) (k : ℕ) (hk : k ≠ 0) :
    stepS (exp1Body x) k = bindS (bernRatSampler (x / k)) (fun r => liftS (.ok (exp1Next k r))) := by
  funext t
  simp only [stepS, exp1Body, traits.samplers.cks20.sample_bernoulli_exp1_from_loop.body,
    dashu_ratio.rbig.RBig.Insts.CoreCloneClone.clone,
    dashu_ratio.rbig.RBig.Insts.CoreOpsArithDivSharedRUBigRBig.div, hk, ite_false, bind_ok,
    bindS, liftS, bernRatSampler]
  cases traits.samplers.bernoulli.sample_bernoulli_rational_from entropy (x / ↑k) t using RustM.cases with
  | ret r =>
    obtain ⟨r, t'⟩ := r
    rcases r with (_ | _) | e
    · -- Ok false
      have h2 : ¬ (2#u8 : Std.U8).val = 0 := by decide
      have hd : ∀ h, (UScalar.ofNatCore (ty := .U8) (k % 2) h = 1#u8) ↔ k % 2 = 1 := by
        intro h
        constructor
        · intro he; have := congrArg UScalar.val he; simpa using this
        · intro he; exact UScalar.eq_of_val_eq (by simpa using he)
      simp only [bind_ok, bind_tc_ok, dashu_int.ubig.UBig.Insts.CoreOpsArithRemU8U8.rem,
        dif_neg h2, exp1Next]
      simp
      exact hd _
    · simp [try_branch_Ok, exp1Next, dashu_int.ubig.UBig.Insts.CoreOpsArithAddAssignUBig.add_assign]
    · simp [core.result.Result.Insts.CoreOpsTry_traitTry.branch, exp1Next,
        core.result.Result.Insts.CoreOpsTry_traitFromResidualResultInfallibleE.from_residual,
        core.convert.From.Blanket, core.convert.From.Blanket.from]
  | vis i k' =>
    cases i
    simp only [bind_tc_vis, bind_vis]
    congr 1; funext x; nomatch x
  | div => simp

/-! ## The loop -/

/-- `sample_bernoulli_exp1_from` as a sampler. -/
def exp1Sampler (x : ℚ) : Sampler (core.result.Result Bool opendp.error.Error) :=
  fun t => traits.samplers.cks20.sample_bernoulli_exp1_from entropy x t

theorem exp1_loop (x : ℚ) : exp1Sampler x = loopS (exp1Body x) 1 := by
  funext t
  simp only [exp1Sampler, traits.samplers.cks20.sample_bernoulli_exp1_from,
    traits.samplers.cks20.sample_bernoulli_exp1_from_loop, dashu_int.ubig.UBig.ONE, bind_ok, loopS]

theorem div_mem (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) {k : ℕ} (hk : k ≠ 0) : 0 ≤ x / k ∧ x / k ≤ 1 := by
  have hk1 : (1 : ℚ) ≤ k := by exact_mod_cast Nat.one_le_iff_ne_zero.2 hk
  exact ⟨div_nonneg h0 (by positivity), div_le_one_of_le₀ (le_trans h1 hk1) (by positivity)⟩

/-- A step from `k = 0` divides by zero. -/
theorem exp1_step_zero (x : ℚ) (t : Trace) : stepS (exp1Body x) 0 t = .fail .panic := by
  simp only [stepS, exp1Body, traits.samplers.cks20.sample_bernoulli_exp1_from_loop.body,
    dashu_ratio.rbig.RBig.Insts.CoreCloneClone.clone,
    dashu_ratio.rbig.RBig.Insts.CoreOpsArithDivSharedRUBigRBig.div, ite_true, bind_ok, bind_fail, bind_tc_fail]

theorem exp1_hstep (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) (k : ℕ) : Sequential (stepS (exp1Body x) k) := by
  by_cases hk : k = 0
  · subst hk; exact Sequential.of_fail (exp1_step_zero x)
  · obtain ⟨a, b⟩ := div_mem x h0 h1 hk
    rw [exp1_step x k hk]
    exact Sequential.bindS (bernRat_sequential _ a b) (fun _ => Sequential.liftS _)

theorem exp1_hprog (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) : Progress (body := exp1Body x) := by
  intro k l s' h
  by_cases hk : k = 0
  · subst hk; exact absurd h (not_consumes_of_fail (exp1_step_zero x) _ _)
  · obtain ⟨a, b⟩ := div_mem x h0 h1 hk
    rw [exp1_step x k hk, consumes_bindS (bernRat_sequential _ a b) (fun _ => Sequential.liftS _)] at h
    obtain ⟨l₁, _r, l₂, rfl, hc, -⟩ := h
    intro hl
    exact bernRat_consumes_ne_nil _ a b hc (List.append_eq_nil_iff.1 hl).1

/-! ## Comparison with SampCert -/

/-- SampCert's state `(b, n)` as a state of the extracted loop. -/
def exp1Phi : Bool × ℕ+ → ControlFlow ℕ (core.result.Result Bool opendp.error.Error)
  | (true, n) => .cont n
  | (false, n) => .done (.Ok (decide (n.val % 2 = 0)))

theorem exp1Next_phi (n : ℕ+) (A : Bool) : exp1Next n (.Ok A) = exp1Phi (A, n + 1) := by
  cases A
  · show ControlFlow.done (core.result.Result.Ok (decide ((n : ℕ) % 2 = 1)))
      = ControlFlow.done (core.result.Result.Ok (decide (((n : ℕ) + 1) % 2 = 0)))
    congr 2; exact decide_eq_decide.2 (by omega)
  · rfl

theorem ofReal_frac (q : ℚ) (h0 : 0 ≤ q) : (q.num.natAbs : ℝ≥0∞) * (q.den : ℝ≥0∞)⁻¹ = ENNReal.ofReal q := by
  have : (q : ℝ) = (q.num.natAbs : ℝ) / q.den := by
    rw [Rat.cast_def]; congr 1
    rw [Nat.cast_natAbs, Int.cast_abs, abs_of_nonneg (by exact_mod_cast Rat.num_nonneg.2 h0)]
  rw [this, ENNReal.ofReal_div_of_pos (by exact_mod_cast q.den_pos), ENNReal.ofReal_natCast,
    ENNReal.ofReal_natCast, div_eq_mul_inv]

theorem ofReal_frac_compl (q : ℚ) (h0 : 0 ≤ q) (h1 : q ≤ 1) :
    ((q.den - q.num.natAbs : ℕ) : ℝ≥0∞) * (q.den : ℝ≥0∞)⁻¹ = 1 - ENNReal.ofReal q := by
  rw [← ofReal_frac q h0]
  have hd : (q.den : ℝ≥0∞) ≠ 0 := by exact_mod_cast q.den_pos.ne'
  have ht : (q.num.natAbs : ℝ≥0∞) * (q.den : ℝ≥0∞)⁻¹ ≠ ⊤ :=
    ENNReal.mul_ne_top (ENNReal.natCast_ne_top _) (ENNReal.inv_ne_top.2 hd)
  refine (ENNReal.sub_eq_of_eq_add ht ?_).symm
  rw [← add_mul, ← Nat.cast_add, Nat.sub_add_cancel (numer_le_den q h0 h1),
    ENNReal.mul_inv_cancel (by exact_mod_cast q.den_pos.ne') (ENNReal.natCast_ne_top _)]

/-- SampCert's parameter: `x = num / den`. -/
def expNum (x : ℚ) : ℕ := x.num.natAbs
def expDen (x : ℚ) : ℕ+ := ⟨x.den, x.den_pos⟩

theorem exp_wf (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) : expNum x ≤ (expDen x : ℕ) := numer_le_den x h0 h1

theorem pushforward_bind_pure {σ τ α : Type} (φ : σ → τ) (μ : SLang α) (g : α → σ) (y : τ) :
    pushforward φ (fun z => ∑' a, μ a * if z = g a then 1 else 0) y
      = ∑' a, μ a * if φ (g a) = y then 1 else 0 := by
  simp only [pushforward]
  rw [show (fun x => if φ x = y then ∑' a, μ a * (if x = g a then (1 : ℝ≥0∞) else 0) else 0)
      = fun x => ∑' a, (if φ x = y then μ a * (if x = g a then (1 : ℝ≥0∞) else 0) else 0) from
      funext fun x => by split_ifs <;> simp]
  rw [ENNReal.tsum_comm]
  refine tsum_congr (fun a => ?_)
  rw [tsum_eq_single (g a) (fun z hz => by simp [hz])]
  by_cases h : φ (g a) = y <;> simp [h]

theorem sampcert_frac (x : ℚ) (h0 : 0 ≤ x) (n : ℕ+) :
    (expNum x : ℝ≥0∞) / ((n * expDen x : ℕ+) : ℝ≥0∞) = ENNReal.ofReal ((x / (n : ℕ) : ℚ) : ℝ) := by
  have hx : ((x / (n : ℕ) : ℚ) : ℝ) = (expNum x : ℝ) / ((n : ℝ) * x.den) := by
    rw [Rat.cast_div, Rat.cast_natCast, Rat.cast_def, div_div, mul_comm (x.den : ℝ)]
    congr 1
    unfold expNum
    rw [Nat.cast_natAbs, Int.cast_abs, abs_of_nonneg (by exact_mod_cast Rat.num_nonneg.2 h0)]
  rw [hx, ENNReal.ofReal_div_of_pos (by positivity), ENNReal.ofReal_natCast]
  congr 1
  rw [← Nat.cast_mul, ENNReal.ofReal_natCast, PNat.mul_coe]; rfl

/-- One iteration of the extracted loop is at most SampCert's. -/
theorem exp1_kernel_le (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) (n : ℕ+) (y) :
    loopKernel (exp1Body x) uniformByte (exp1Phi (true, n)) y
      ≤ pushforward exp1Phi (SLang.BernoulliExpNegSampleUnitLoop (expNum x) (expDen x)
          (exp_wf x h0 h1) (true, n)) y := by
  have hn : (n : ℕ) ≠ 0 := n.ne_zero
  obtain ⟨a, b⟩ := div_mem x h0 h1 hn
  simp only [exp1Phi, loopKernel]
  rw [exp1_step x n hn, law_bindS _ (bernRat_sequential _ a b) (fun _ => Sequential.liftS _)]
  simp only [SLang.probBind, law_liftS, RustM.ok.injEq]
  rw [← Function.Injective.tsum_eq (g := fun A : Bool => (core.result.Result.Ok A : core.result.Result Bool opendp.error.Error))
    (fun _ _ h => by simpa using h)]
  · simp only [SLang.BernoulliExpNegSampleUnitLoop, Bind.bind, Pure.pure, exp1Next_phi]
    unfold SLang.probBind SLang.probPure
    rw [pushforward_bind_pure]
    refine ENNReal.tsum_le_tsum (fun A => ?_)
    by_cases hy : exp1Phi (A, n + 1) = y
    · simp only [hy, ite_true, mul_one]
      refine le_trans (bernRat_law_le _ a b A) (le_of_eq ?_)
      rw [SLang.BernoulliSample_apply, sampcert_frac x h0 n]
      cases A
      · simp only [Bool.false_eq_true, ite_false]; exact ofReal_frac_compl _ a b
      · simp only [ite_true]; exact ofReal_frac _ a
    · simp [hy]
  · intro r hr
    cases r with
    | Ok A => exact ⟨A, rfl⟩
    | Err e => exact absurd (by simp [bernRat_no_err _ a b]) hr

theorem exp1_law_loop (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) (b) :
    law uniformByte (exp1Sampler x) b
      = SLang.probWhile isCont (loopKernel (exp1Body x) uniformByte) (.cont 1) (.done b) := by
  rw [exp1_loop]; exact law_loopS _ (exp1_hstep x h0 h1) (exp1_hprog x h0 h1) 1 b

/-- SampCert's `BernoulliExpNegSampleUnit b` sums its loop's law over the final states whose
counter has the right parity. -/
theorem sampcert_unit_eq (num : ℕ) (den : ℕ+) (wf : num ≤ den) (b : Bool) :
    SLang.BernoulliExpNegSampleUnit num den wf b
      = ∑' r : Bool × ℕ+, SLang.probWhile (fun st : Bool × ℕ+ => st.1)
          (SLang.BernoulliExpNegSampleUnitLoop num den wf) (true, 1) r
          * (if decide ((r.2 : ℕ) % 2 = 0) = b then 1 else 0) := by
  simp only [SLang.BernoulliExpNegSampleUnit, SLang.BernoulliExpNegSampleUnitAux, Bind.bind, Pure.pure]
  unfold SLang.probBind SLang.probPure
  simp only [← ENNReal.tsum_mul_right]
  rw [ENNReal.tsum_comm]
  refine tsum_congr (fun r => ?_)
  rw [tsum_eq_single (r.2 : ℕ) (fun K hK => by simp [hK])]
  simp only [ite_true, mul_one]
  congr 1
  by_cases h : (r.2 : ℕ) % 2 = 0 <;> cases b <;> simp [h]

/-- **Upper bound.** For `0 ≤ x ≤ 1`, under ideal entropy, `sample_bernoulli_exp1_from(x)` returns
`Ok b` with probability at most SampCert's `BernoulliExpNegSampleUnit b`. -/
theorem exp1_le (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) (b : Bool) :
    law uniformByte (exp1Sampler x) (.Ok b)
      ≤ SLang.BernoulliExpNegSampleUnit (expNum x) (expDen x) (exp_wf x h0 h1) b := by
  rw [exp1_law_loop x h0 h1, sampcert_unit_eq]
  have hc : ∀ s, isCont (exp1Phi s) = s.1 := by rintro ⟨_ | _, n⟩ <;> rfl
  have hb : ∀ s : Bool × ℕ+, s.1 = true → ∀ y, loopKernel (exp1Body x) uniformByte (exp1Phi s) y
      ≤ pushforward exp1Phi (SLang.BernoulliExpNegSampleUnitLoop (expNum x) (expDen x) (exp_wf x h0 h1) s) y := by
    rintro ⟨c, n⟩ hc y
    cases c
    · cases hc
    · exact exp1_kernel_le x h0 h1 n y
  refine le_trans (probWhile_le_map _ _ _ _ exp1Phi hc hb (true, 1) _) ?_
  refine ENNReal.tsum_le_tsum (fun r => ?_)
  obtain ⟨c, n⟩ := r
  cases c
  · by_cases h : decide ((n : ℕ) % 2 = 0) = b
    · simp [exp1Phi, h]
    · have : exp1Phi (false, n) ≠ .done (.Ok b) := by simp [exp1Phi, h]
      simp [this]
  · simp [exp1Phi]

/-- `Ok true` has probability at most `exp(-x)`. -/
theorem exp1_true_le (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) :
    law uniformByte (exp1Sampler x) (.Ok true) ≤ ENNReal.ofReal (Real.exp (-(x : ℝ))) := by
  refine le_trans (exp1_le x h0 h1 true) (le_of_eq ?_)
  rw [SLang.BernoulliExpNegSampleUnit_apply_true _ _ _ _ rfl]
  have h : (expNum x : ℝ≥0∞) / ((expDen x : ℕ) : ℝ≥0∞) = ENNReal.ofReal x := by
    rw [div_eq_mul_inv]; exact ofReal_frac x h0
  rw [h, ENNReal.toReal_ofReal (by exact_mod_cast h0)]

/-- `Ok false` has probability at most `1 - exp(-x)`. -/
theorem exp1_false_le (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) :
    law uniformByte (exp1Sampler x) (.Ok false) ≤ 1 - ENNReal.ofReal (Real.exp (-(x : ℝ))) := by
  refine le_trans (exp1_le x h0 h1 false) (le_of_eq ?_)
  rw [SLang.BernoulliExpNegSampleUnit_apply_false _ _ _ _ rfl]
  have h : (expNum x : ℝ≥0∞) / ((expDen x : ℕ) : ℝ≥0∞) = ENNReal.ofReal x := by
    rw [div_eq_mul_inv]; exact ofReal_frac x h0
  rw [h, ENNReal.toReal_ofReal (by exact_mod_cast h0)]

/-! ## Lower bound below a capacity limit

`bit_len` panics once a denominator outgrows `usize` bit capacity, so the loop is exact only while
its counter `k` keeps `den(x / k)` within capacity. Below a cap on `k` the kernels agree with
SampCert's (`exp1_kernel_ge`); SampCert's truncations that stay below the cap already carry the
exact mass of each final counter (`BernoulliExpNegSampleUnitAux_characterization`); the rest is
SampCert's own tail, `x^K / K!`. -/

/-- The capacity hypothesis of `bernRat_law` for the draw at counter `k`. -/
def Fits (x : ℚ) (k : ℕ) : Prop := Nat.size (x / k).den < 2 ^ UScalarTy.Usize.numBits

/-- The kernel of `exp1_kernel_le` is exact when the draw fits. -/
theorem exp1_kernel_ge (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) (n : ℕ+) (hs : Fits x n) (y) :
    pushforward exp1Phi (SLang.BernoulliExpNegSampleUnitLoop (expNum x) (expDen x)
        (exp_wf x h0 h1) (true, n)) y
      ≤ loopKernel (exp1Body x) uniformByte (exp1Phi (true, n)) y := by
  have hn : (n : ℕ) ≠ 0 := n.ne_zero
  obtain ⟨a, b⟩ := div_mem x h0 h1 hn
  simp only [exp1Phi, loopKernel]
  rw [exp1_step x n hn, law_bindS _ (bernRat_sequential _ a b) (fun _ => Sequential.liftS _)]
  simp only [SLang.probBind, law_liftS, RustM.ok.injEq]
  rw [← Function.Injective.tsum_eq (g := fun A : Bool => (core.result.Result.Ok A : core.result.Result Bool opendp.error.Error))
    (fun _ _ h => by simpa using h)]
  · simp only [SLang.BernoulliExpNegSampleUnitLoop, Bind.bind, Pure.pure, exp1Next_phi]
    unfold SLang.probBind SLang.probPure
    rw [pushforward_bind_pure]
    refine ENNReal.tsum_le_tsum (fun A => ?_)
    by_cases hy : exp1Phi (A, n + 1) = y
    · simp only [hy, ite_true, mul_one]
      refine le_trans (le_of_eq ?_) (bernRat_law _ a b hs A).ge
      rw [SLang.BernoulliSample_apply, sampcert_frac x h0 n]
      cases A
      · simp only [Bool.false_eq_true, ite_false]; exact (ofReal_frac_compl _ a b).symm
      · simp only [ite_true]; exact (ofReal_frac _ a).symm
    · simp [hy]
  · intro r hr
    cases r with
    | Ok A => exact ⟨A, rfl⟩
    | Err e => exact absurd (by simp [bernRat_no_err _ a b]) hr

/-- Each step of SampCert's loop raises the counter by one. -/
theorem sampcert_step_rank (num : ℕ) (den : ℕ+) (wf : num ≤ den) (s s' : Bool × ℕ+)
    (h : SLang.BernoulliExpNegSampleUnitLoop num den wf s s' ≠ 0) : (s'.2 : ℕ) = s.2 + 1 := by
  by_contra hne
  apply h
  simp only [SLang.BernoulliExpNegSampleUnitLoop, Bind.bind, Pure.pure]
  unfold SLang.probBind SLang.probPure
  refine ENNReal.tsum_eq_zero.2 (fun A => ?_)
  have : s' ≠ (A, s.2 + 1) := fun he => hne (by rw [he]; simp)
  simp [this]

/-- **Lower bound over truncations.** If every draw at counter `k ≤ K + 1` fits, the sampler
returns `Ok b` with at least SampCert's probability that the final counter is at most `K + 1`
with the right parity. -/
theorem exp1_ge_partial (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) (K : ℕ)
    (hcap : ∀ k : ℕ+, (k : ℕ) ≤ K + 1 → Fits x k) (b : Bool) :
    ∑ n ∈ Finset.range K, (if decide ((n + 2) % 2 = 0) = b
        then SLang.BernoulliExpNegSampleUnitAux (expNum x) (expDen x) (exp_wf x h0 h1) (n + 2) else 0)
      ≤ law uniformByte (exp1Sampler x) (.Ok b) := by
  have hc : ∀ s, isCont (exp1Phi s) = s.1 := by rintro ⟨_ | _, n⟩ <;> rfl
  have hb : ∀ s : Bool × ℕ+, s.1 = true → (s.2 : ℕ) ≤ K + 1 → ∀ y,
      pushforward exp1Phi (SLang.BernoulliExpNegSampleUnitLoop (expNum x) (expDen x) (exp_wf x h0 h1) s) y
        ≤ loopKernel (exp1Body x) uniformByte (exp1Phi s) y := by
    rintro ⟨c, n⟩ hc' hn y
    cases c
    · cases hc'
    · exact exp1_kernel_ge x h0 h1 n (hcap n hn) y
  have hr : ∀ s : Bool × ℕ+, s.1 = true → ∀ s', SLang.BernoulliExpNegSampleUnitLoop (expNum x) (expDen x)
      (exp_wf x h0 h1) s s' ≠ 0 → (s'.2 : ℕ) = s.2 + 1 :=
    fun s _ s' h => sampcert_step_rank _ _ _ s s' h
  have key := probWhileCut_ge_map _ _ _ _ exp1Phi (fun s => (s.2 : ℕ)) (K + 1) hc hb hr (K + 1) (true, 1)
    (by simp; omega) (.done (.Ok b))
  rw [exp1_law_loop x h0 h1]
  refine le_trans ?_ (le_trans key (probWhileCut_le_probWhile _ _ _ _ _))
  let g : ℕ → Bool × ℕ+ := fun n => (false, ⟨n + 2, by omega⟩)
  have hg : Function.Injective g := fun a b h => by
    have := congrArg (fun p : Bool × ℕ+ => (p.2 : ℕ)) h
    simpa [g] using this
  refine le_trans (Finset.sum_le_sum (fun n hn => ?_))
    (le_trans (ENNReal.sum_le_tsum _) (ENNReal.tsum_comp_le_tsum_of_injective hg _))
  have hn : n < K := Finset.mem_range.1 hn
  by_cases hp : decide ((n + 2) % 2 = 0) = b
  · have hphi : exp1Phi (g n) = .done (.Ok b) := by simp [g, exp1Phi, ← hp]
    rw [if_pos hp, if_pos hphi]
    have hch := SLang.BernoulliExpNegSampleUnitAux_characterization (expNum x) (expDen x) (n + 2)
      (K - 1 - n) (exp_wf x h0 h1) (by omega)
    rw [show K - 1 - n + (n + 2) = K + 1 by omega] at hch
    have ha := SLang.BernoulliExpNegSampleUnitAux_apply (expNum x) (expDen x) ⟨n + 2, by omega⟩ (exp_wf x h0 h1)
    have hne : (⟨n + 2, by omega⟩ : ℕ+) ≠ 1 := fun h => by
      have : n + 2 = 1 := congrArg PNat.val h
      omega
    refine le_of_eq (ha.trans ?_)
    simp only [g]
    rw [hch]
    split_ifs with h
    · exact absurd h hne
    · rfl
  · rw [if_neg hp]; exact bot_le

theorem tsum_split (f : ℕ → ℝ≥0∞) (k : ℕ) :
    ∑' i, f i = (∑ i ∈ Finset.range k, f i) + ∑' i, f (i + k) :=
  (ENNReal.summable.sum_add_tsum_nat_add' (f := f) (k := k)).symm

section Tail
variable (num : ℕ) (den : ℕ+) (wf : num ≤ den)

theorem aux_shift (n : ℕ) :
    SLang.BernoulliExpNegSampleUnitAux num den wf (n + 2)
      = SLang.mass' n ((num : ℝ≥0∞) / den) - SLang.mass' (n + 1) ((num : ℝ≥0∞) / den) := by
  rw [SLang.BernoulliExpNegSampleUnitAux_apply' num den (n + 2) wf (by omega) _ rfl,
    SLang.mass_simpl _ _ (by omega)]
  rfl

include wf in
theorem mass'_le_one (n : ℕ) : SLang.mass' n ((num : ℝ≥0∞) / den) ≤ 1 := by
  induction n with
  | zero => simp [SLang.mass']
  | succ n ih => exact le_trans (SLang.mass'_antitone n _ (SLang.γ_le_1 num den wf rfl)) ih

theorem aux_partial (K : ℕ) :
    ∑ n ∈ Finset.range K, SLang.BernoulliExpNegSampleUnitAux num den wf (n + 2)
      = 1 - SLang.mass' K ((num : ℝ≥0∞) / den) := by
  induction K with
  | zero => simp [SLang.mass']
  | succ K ih =>
    rw [Finset.sum_range_succ, ih, aux_shift]
    exact tsub_add_tsub_cancel (mass'_le_one num den wf K)
      (SLang.mass'_antitone K _ (SLang.γ_le_1 num den wf rfl))

theorem aux_total : ∑' n, SLang.BernoulliExpNegSampleUnitAux num den wf (n + 2) = 1 := by
  have h := SLang.BernoulliExpNegSampleUnitAux_normalizes num den wf (γ := (num : ℝ≥0∞) / den) rfl
  rw [tsum_split _ 2] at h
  simpa [Finset.sum_range_succ] using h

/-- SampCert's probability that the final counter exceeds `K + 1`, i.e. that the loop runs more
than `K` rounds: `γ^K / K!`. -/
theorem aux_tail (K : ℕ) :
    ∑' i, SLang.BernoulliExpNegSampleUnitAux num den wf (i + K + 2) = SLang.mass' K ((num : ℝ≥0∞) / den) := by
  have h := aux_total num den wf
  rw [tsum_split _ K, aux_partial] at h
  have hm := mass'_le_one num den wf K
  have h' : ∑' i, SLang.BernoulliExpNegSampleUnitAux num den wf (i + K + 2)
      + (1 - SLang.mass' K ((num : ℝ≥0∞) / den)) = 1 := by
    rw [add_comm]; simpa [add_assoc] using h
  rw [ENNReal.eq_sub_of_add_eq (by simp) h', ENNReal.sub_sub_cancel ENNReal.one_ne_top hm]

theorem unit_eq_sum (b : Bool) :
    SLang.BernoulliExpNegSampleUnit num den wf b
      = ∑' n, if decide (n % 2 = 0) = b then SLang.BernoulliExpNegSampleUnitAux num den wf n else 0 := by
  simp only [SLang.BernoulliExpNegSampleUnit, Bind.bind, Pure.pure]
  unfold SLang.probBind
  refine tsum_congr (fun n => ?_)
  by_cases h : n % 2 = 0 <;> cases b <;> simp [h, SLang.probPure]

end Tail

theorem expGamma (x : ℚ) (h0 : 0 ≤ x) : (expNum x : ℝ≥0∞) / ((expDen x : ℕ) : ℝ≥0∞) = ENNReal.ofReal x := by
  rw [div_eq_mul_inv]; exact ofReal_frac x h0

/-- **Lower bound.** If every draw at counter `k ≤ K + 1` fits, `Ok b` has at least SampCert's
probability less `x^K / K!`, SampCert's own probability of running more than `K` rounds. -/
theorem exp1_ge (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) (K : ℕ)
    (hcap : ∀ k : ℕ+, (k : ℕ) ≤ K + 1 → Fits x k) (b : Bool) :
    SLang.BernoulliExpNegSampleUnit (expNum x) (expDen x) (exp_wf x h0 h1) b
      ≤ law uniformByte (exp1Sampler x) (.Ok b) + ENNReal.ofReal x ^ K * (K.factorial : ℝ≥0∞)⁻¹ := by
  rw [unit_eq_sum, tsum_split _ 2]
  have h01 : ∑ n ∈ Finset.range 2, (if decide (n % 2 = 0) = b
      then SLang.BernoulliExpNegSampleUnitAux (expNum x) (expDen x) (exp_wf x h0 h1) n else 0) = 0 := by
    simp [Finset.sum_range_succ, SLang.BernoulliExpNegSampleUnitAux_at_zero]
  rw [h01, zero_add, tsum_split _ K]
  gcongr
  · exact exp1_ge_partial x h0 h1 K hcap b
  · have ht := aux_tail (expNum x) (expDen x) (exp_wf x h0 h1) K
    rw [expGamma x h0, SLang.mass'] at ht
    rw [← ht]
    refine ENNReal.tsum_le_tsum (fun i => ?_)
    split_ifs <;> simp [add_assoc]

/-- **`sample_bernoulli_exp1`, two-sided.** For `0 ≤ x ≤ 1`, if every draw up to counter `K + 1`
fits, `Ok true` has probability in `[exp(-x) - x^K/K!, exp(-x)]`. -/
theorem exp1_true_ge (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) (K : ℕ)
    (hcap : ∀ k : ℕ+, (k : ℕ) ≤ K + 1 → Fits x k) :
    ENNReal.ofReal (Real.exp (-(x : ℝ)))
      ≤ law uniformByte (exp1Sampler x) (.Ok true) + ENNReal.ofReal x ^ K * (K.factorial : ℝ≥0∞)⁻¹ := by
  refine le_trans (le_of_eq ?_) (exp1_ge x h0 h1 K hcap true)
  rw [SLang.BernoulliExpNegSampleUnit_apply_true _ _ _ _ rfl, expGamma x h0,
    ENNReal.toReal_ofReal (by exact_mod_cast h0)]

/-- ... and `Ok false` has probability in `[1 - exp(-x) - x^K/K!, 1 - exp(-x)]`. -/
theorem exp1_false_ge (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) (K : ℕ)
    (hcap : ∀ k : ℕ+, (k : ℕ) ≤ K + 1 → Fits x k) :
    1 - ENNReal.ofReal (Real.exp (-(x : ℝ)))
      ≤ law uniformByte (exp1Sampler x) (.Ok false) + ENNReal.ofReal x ^ K * (K.factorial : ℝ≥0∞)⁻¹ := by
  refine le_trans (le_of_eq ?_) (exp1_ge x h0 h1 K hcap false)
  rw [SLang.BernoulliExpNegSampleUnit_apply_false _ _ _ _ rfl, expGamma x h0,
    ENNReal.toReal_ofReal (by exact_mod_cast h0)]

/-- The sampler never returns `Err` of its own: SampCert's image under `exp1Phi` has no `Err`. -/
theorem exp1_no_err (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) (e) :
    law uniformByte (exp1Sampler x) (.Err e) = 0 := by
  rw [exp1_law_loop x h0 h1]
  have hc : ∀ s, isCont (exp1Phi s) = s.1 := by rintro ⟨_ | _, n⟩ <;> rfl
  have hb : ∀ s : Bool × ℕ+, s.1 = true → ∀ y, loopKernel (exp1Body x) uniformByte (exp1Phi s) y
      ≤ pushforward exp1Phi (SLang.BernoulliExpNegSampleUnitLoop (expNum x) (expDen x) (exp_wf x h0 h1) s) y := by
    rintro ⟨c, n⟩ hc y
    cases c
    · cases hc
    · exact exp1_kernel_le x h0 h1 n y
  refine le_antisymm (le_trans (probWhile_le_map _ _ _ _ exp1Phi hc hb (true, 1) _) (le_of_eq ?_)) bot_le
  refine ENNReal.tsum_eq_zero.2 (fun r => ?_)
  obtain ⟨_ | _, n⟩ := r <;> simp [exp1Phi]

/-- **Total mass.** If every draw up to counter `K + 1` fits, the sampler returns `Ok` with
probability at least `1 - x^K / K!`: panics, `Err` and nontermination together have at most that
mass. With `exp1_true_le`, `exp1_false_le` this is the form that composes. -/
theorem exp1_total_ge (x : ℚ) (h0 : 0 ≤ x) (h1 : x ≤ 1) (K : ℕ)
    (hcap : ∀ k : ℕ+, (k : ℕ) ≤ K + 1 → Fits x k) :
    1 - ENNReal.ofReal x ^ K * (K.factorial : ℝ≥0∞)⁻¹
      ≤ law uniformByte (exp1Sampler x) (.Ok true) + law uniformByte (exp1Sampler x) (.Ok false) := by
  have hp := aux_partial (expNum x) (expDen x) (exp_wf x h0 h1) K
  rw [expGamma x h0] at hp
  rw [← SLang.mass', ← hp]
  refine le_trans (le_of_eq ?_) (add_le_add (exp1_ge_partial x h0 h1 K hcap true)
    (exp1_ge_partial x h0 h1 K hcap false))
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl (fun n _ => ?_)
  rcases Nat.mod_two_eq_zero_or_one n with h | h <;> simp [h, Nat.add_mod]

/-- `exp1_ge` with a cap that is easy to check: `(K + 1) · den(x)` fits. -/
theorem exp1_fits (x : ℚ) (K : ℕ) (h : Nat.size ((K + 1) * x.den) < 2 ^ UScalarTy.Usize.numBits) :
    ∀ k : ℕ+, (k : ℕ) ≤ K + 1 → Fits x k := by
  intro k hk
  refine lt_of_le_of_lt (Nat.size_le_size ?_) h
  have hd : (x / (k : ℕ)).den ∣ x.den * k := by
    have := Rat.mul_den_dvd x ((k : ℕ) : ℚ)⁻¹
    rwa [Rat.inv_natCast_den, if_neg k.ne_zero, ← div_eq_mul_inv] at this
  calc (x / (k : ℕ)).den ≤ x.den * k := Nat.le_of_dvd (by positivity) hd
    _ ≤ (K + 1) * x.den := by rw [mul_comm]; gcongr

/-- The cap is satisfiable: for `x = 1/2`, every draw up to `k = 1000` fits. -/
example : ∀ k : ℕ+, (k : ℕ) ≤ 1000 → Fits (1 / 2) k := by
  refine exp1_fits _ 999 (lt_of_lt_of_le ?_ (Nat.pow_le_pow_right (by norm_num)
    (show 32 ≤ UScalarTy.Usize.numBits by
      simp only [UScalarTy.numBits]; rcases System.Platform.numBits_eq with h | h <;> simp [h])))
  exact lt_of_le_of_lt (Nat.size_le.2 (by norm_num : (999 + 1) * (1 / 2 : ℚ).den < 2 ^ 11)) (by norm_num)

end OpenDP
