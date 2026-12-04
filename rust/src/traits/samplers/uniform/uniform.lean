import Opendp.SamplingBytes
import Mathlib.Data.Int.CardIntervalMod
import Mathlib.Data.Nat.Size
open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open opendp
open scoped ENNReal Classical
namespace OpenDP

/-- One iteration of the rejection loop of `sample_uniform_ubig_below_from`, with ideal entropy. -/
abbrev ubigBody (upper threshold : Nat) : Trace × alloc.vec.Vec Std.U8 →
    RustM (ControlFlow (Trace × alloc.vec.Vec Std.U8) (core.result.Result Nat opendp.error.Error × Trace)) :=
  fun p => traits.samplers.uniform.sample_uniform_ubig_below_from_loop.body entropy upper threshold p.1 p.2

/-- What an iteration does with the bytes `l` it draws. -/
def ubigOutcome (upper threshold : Nat) (l : Trace) :
    ControlFlow (alloc.vec.Vec Std.U8) (core.result.Result Nat opendp.error.Error) :=
  if h : l.length ≤ Usize.max then
    if beValue l < threshold then .done (.Ok (beValue l % upper)) else .cont (Slice.from l h)
  else .cont (Slice.from [] (by simp))

theorem ubig_step (upper threshold : Nat) (hu : 0 < upper) (buf : Slice Std.U8) :
    stepS (ubigBody upper threshold) (sliceVec buf) = readS buf.val.length (ubigOutcome upper threshold) := by
  funext t
  simp only [stepS, ubigBody, traits.samplers.uniform.sample_uniform_ubig_below_from_loop.body, entropy,
    deref_mut_eq, deref_eq, bind_tc_ok, bind_ok, uncurry, readS, vecSlice_sliceVec]
  split_ifs with h h2 h2
  · have hlen : (t.take buf.val.length).length ≤ Usize.max := le_trans (by simp) buf.property
    simp only [bind_tc_ok, bind_ok, uncurry, try_branch_Ok, ubigOutcome, Slice.from_val, dite_eq_left_iff, hlen, h, ite_true,
      dashu_int.convert.UBig.from_be_bytes, core.cmp.PartialOrd.lt.default,
      dashu_int.ubig.UBig.Insts.CoreCmpPartialOrdUBig, sliceVec_val,
      dashu_int.ubig.UBig.Insts.CoreOpsArithRemSharedRUBigUBig.rem]
    by_cases hlt : beValue (t.take buf.val.length) < threshold <;>
      simp [hlt, Nat.pos_iff_ne_zero.1 hu, ubigRem]
    by_cases heq : beValue (t.take buf.val.length) = threshold <;> simp [heq] <;> rfl
  all_goals first | (exfalso; tauto) | simp

/-! ## One iteration under ideal entropy -/

theorem ubig_stepV (upper threshold : ℕ) (hu : 0 < upper) (s : alloc.vec.Vec Std.U8) :
    stepS (ubigBody upper threshold) s = readS (vecSlice s).val.length (ubigOutcome upper threshold) :=
  ubig_step upper threshold hu (vecSlice s)

theorem ubigOutcome_done {upper threshold : ℕ} {l : Trace} (hl : l.length ≤ Usize.max) (b) :
    ubigOutcome upper threshold l = .done b ↔ beValue l < threshold ∧ b = .Ok (beValue l % upper) := by
  unfold ubigOutcome; rw [dif_pos hl]; split_ifs with h <;> simp [h, eq_comm]

theorem ubigOutcome_isCont {upper threshold : ℕ} {l : Trace} (hl : l.length ≤ Usize.max) :
    isCont (ubigOutcome upper threshold l) = true ↔ ¬ beValue l < threshold := by
  unfold ubigOutcome; rw [dif_pos hl]; split_ifs with h <;> simp [h, isCont]

/-- The mass with which one iteration on a buffer of length `n` accepts with result `b`. -/
noncomputable def ubigAccept (upper threshold n : ℕ) (b : core.result.Result Nat opendp.error.Error) : ℝ≥0∞ :=
  ∑' l : Trace, if l.length = n ∧ ubigOutcome upper threshold l = .done b then 256⁻¹ ^ n else 0

/-- The mass with which one iteration on a buffer of length `n` rejects. -/
noncomputable def ubigReject (upper threshold n : ℕ) : ℝ≥0∞ :=
  ∑' l : Trace, if l.length = n ∧ isCont (ubigOutcome upper threshold l) = true then 256⁻¹ ^ n else 0

theorem ubig_law_step (upper threshold n : ℕ) (hu : 0 < upper) (s : alloc.vec.Vec Std.U8)
    (hs : (vecSlice s).val.length = n) (c) :
    law uniformByte (stepS (ubigBody upper threshold) s) c
      = ∑' l : Trace, if l.length = n ∧ ubigOutcome upper threshold l = c then 256⁻¹ ^ n else 0 := by
  rw [ubig_stepV upper threshold hu, law_readS, hs]
  refine tsum_congr (fun l => ?_)
  by_cases hl : l.length = n <;> simp [hl, weight_uniform]

theorem ubig_accept_ok (upper threshold n k : ℕ) (hn : n ≤ Usize.max) :
    ubigAccept upper threshold n (.Ok k)
      = ((Finset.range (256 ^ n)).filter (fun v => v < threshold ∧ v % upper = k)).card * 256⁻¹ ^ n := by
  unfold ubigAccept
  convert tsum_bytes n (fun v => v < threshold ∧ v % upper = k) (256⁻¹ ^ n) using 1
  case e'_3 => congr
  refine tsum_congr (fun l => ?_)
  by_cases hl : l.length = n
  · simp only [hl, true_and, ubigOutcome_done (hl ▸ hn), core.result.Result.Ok.injEq, eq_comm (a := k)]
  · simp [hl]

theorem ubig_accept_err (upper threshold n : ℕ) (hn : n ≤ Usize.max) (e) :
    ubigAccept upper threshold n (.Err e) = 0 := by
  refine ENNReal.tsum_eq_zero.2 (fun l => ?_)
  by_cases hl : l.length = n
  · simp [hl, ubigOutcome_done (hl ▸ hn)]
  · simp [hl]

theorem ubig_reject_eq (upper threshold n : ℕ) (hn : n ≤ Usize.max) :
    ubigReject upper threshold n
      = ((Finset.range (256 ^ n)).filter (fun v => ¬ v < threshold)).card * 256⁻¹ ^ n := by
  unfold ubigReject
  convert tsum_bytes n (fun v => ¬ v < threshold) (256⁻¹ ^ n) using 1
  case e'_3 => congr
  refine tsum_congr (fun l => ?_)
  by_cases hl : l.length = n
  · simp only [hl, true_and, ubigOutcome_isCont (hl ▸ hn)]
  · simp [hl]

/-! ## Counting -/

theorem card_accept (N t u k : ℕ) (hu : 0 < u) (htN : t ≤ N) (htu : t % u = 0) :
    ((Finset.range N).filter (fun v => v < t ∧ v % u = k)).card = if k < u then t / u else 0 := by
  split_ifs with hk
  · have : (Finset.range N).filter (fun v => v < t ∧ v % u = k) = (Finset.range t).filter (· ≡ k [MOD u]) := by
      ext v; simp only [Finset.mem_filter, Finset.mem_range, Nat.ModEq, Nat.mod_eq_of_lt hk]; omega
    rw [this, ← Nat.count_eq_card_filter_range, Nat.count_modEq_card _ hu, htu]; simp
  · rw [Finset.card_eq_zero, Finset.filter_eq_empty_iff]
    intro v _ h; have := Nat.mod_lt v hu; omega

theorem card_reject (N t : ℕ) (htN : t ≤ N) :
    ((Finset.range N).filter (fun v => ¬ v < t)).card = N - t := by
  have : (Finset.range N).filter (fun v => ¬ v < t) = Finset.Ico t N := by
    ext v; simp only [Finset.mem_filter, Finset.mem_range, Finset.mem_Ico]; omega
  rw [this, Nat.card_Ico]

/-! ## Before the loop: the byte length and the threshold -/

theorem div_ceil_8 (i : Std.Usize) :
    ∃ d : Std.Usize, core.num.Usize.div_ceil i 8#usize = .ok d ∧ d.val = (i.val + 7) / 8 := by
  apply spec_exists
  unfold core.num.Usize.div_ceil
  step*

/-- The number of bytes the sampler draws per attempt: `⌈bit_len(upper) / 8⌉`. -/
def ubigLen (upper : ℕ) : ℕ := (Nat.size upper + 7) / 8

/-- The largest value of `ubigLen upper` bytes. -/
def ubigMax (upper : ℕ) : ℕ := 256 ^ ubigLen upper - 1

/-- The acceptance threshold: the largest multiple of `upper` not above `ubigMax upper`. -/
def ubigThreshold (upper : ℕ) : ℕ := ubigMax upper - ubigMax upper % upper

/-- `sample_uniform_ubig_below_from` as a sampler: the entropy provider reads the trace. -/
def ubigSampler (upper : ℕ) : Sampler (core.result.Result Nat opendp.error.Error) :=
  fun t => traits.samplers.uniform.sample_uniform_ubig_below_from entropy upper t

/-- Before its loop, the sampler computes `ubigThreshold` and a zeroed buffer of `ubigLen` bytes. -/
theorem ubig_setup (upper : ℕ) (hu : 0 < upper) (hs : Nat.size upper < 2 ^ UScalarTy.Usize.numBits) :
    ∃ buf : alloc.vec.Vec Std.U8, (vecSlice buf).val.length = ubigLen upper ∧
      ubigSampler upper = loopS (ubigBody upper (ubigThreshold upper)) buf := by
  obtain ⟨d, hd, hdv⟩ := div_ceil_8 (UScalar.ofNatCore (Nat.size upper) hs)
  obtain ⟨vmax, hvmax, hvmaxv⟩ := from_elem_u8 core.num.U8.MAX d
  simp only [UScalar.ofNatCore_val_eq] at hdv
  -- The buffer is left for the extracted code to determine: its initial bytes are never read.
  refine ⟨?buf, ?len, funext fun t => ?eq⟩
  case eq =>
    simp only [ubigSampler, traits.samplers.uniform.sample_uniform_ubig_below_from,
      dashu_int.ubig.UBig.Insts.Dashu_baseBitBitTest.bit_len, dif_pos hs,
      deref_eq, dashu_int.convert.UBig.from_be_bytes,
      dashu_int.SharedLUBig.Insts.CoreOpsArithRemSharedRUBigUBig.rem, ubigRem, hu.ne', if_false,
      dashu_int.SharedLUBig.Insts.CoreOpsArithSubUBigUBig.sub, ubigSub, Nat.mod_le, if_true,
      traits.samplers.uniform.sample_uniform_ubig_below_from_loop, loopS]
    rw [bind_ok, hd, bind_ok, hvmax, bind_ok, bind_ok, bind_ok, bind_ok,
      if_pos (Nat.mod_le _ _), bind_ok, from_elem_u8_eq _ d, bind_ok]
    have hm : beValue (vecSlice vmax).val = ubigMax upper := by
      rw [hvmaxv, beValue_replicate_max, hdv]; rfl
    change loop (fun x => traits.samplers.uniform.sample_uniform_ubig_below_from_loop.body entropy upper
      (beValue (vecSlice vmax).val - beValue (vecSlice vmax).val % upper) x.1 x.2) (t, _) = _
    rw [hm]
    rfl
  case len => simp [vecSlice, sliceVec, hdv, ubigLen]

/-! ## Arithmetic facts about the threshold -/

theorem ubigLen_pos {upper : ℕ} (hu : 0 < upper) : 0 < ubigLen upper := by
  have := Nat.size_pos.2 hu; unfold ubigLen; omega

theorem upper_lt_pow (upper : ℕ) : upper < 256 ^ ubigLen upper :=
  calc upper < 2 ^ Nat.size upper := Nat.lt_size_self upper
    _ ≤ 2 ^ (8 * ubigLen upper) := Nat.pow_le_pow_right (by norm_num) (by unfold ubigLen; omega)
    _ = 256 ^ ubigLen upper := by rw [pow_mul]; norm_num

theorem ubigThreshold_eq (upper : ℕ) : ubigThreshold upper = upper * (ubigMax upper / upper) := by
  have := Nat.mod_add_div (ubigMax upper) upper; unfold ubigThreshold; omega

theorem ubigThreshold_le (upper : ℕ) : ubigThreshold upper ≤ 256 ^ ubigLen upper := by
  unfold ubigThreshold ubigMax; exact le_trans (Nat.sub_le _ _) (Nat.sub_le _ _)

theorem ubigThreshold_mod (upper : ℕ) : ubigThreshold upper % upper = 0 := by
  rw [ubigThreshold_eq]; simp

theorem ubigMax_div_pos {upper : ℕ} (hu : 0 < upper) : 0 < ubigMax upper / upper :=
  Nat.div_pos (by have := upper_lt_pow upper; unfold ubigMax; omega) hu

theorem ubigThreshold_pos {upper : ℕ} (hu : 0 < upper) : 0 < ubigThreshold upper := by
  rw [ubigThreshold_eq]; exact Nat.mul_pos hu (ubigMax_div_pos hu)

theorem ubigLen_le_max {upper : ℕ} (hu : 0 < upper) (hs : Nat.size upper < 2 ^ UScalarTy.Usize.numBits) :
    ubigLen upper ≤ Usize.max := by
  obtain ⟨buf, hbuf, -⟩ := ubig_setup upper hu hs
  exact hbuf ▸ (vecSlice buf).property

/-! ## The law of `sample_uniform_ubig_below_from` -/

theorem ubig_hstep {upper : ℕ} (hu : 0 < upper) (s : alloc.vec.Vec Std.U8) :
    Sequential (stepS (ubigBody upper (ubigThreshold upper)) s) := by
  rw [ubig_stepV _ _ hu]; exact Sequential.readS _ _

/-- An attempt that draws nothing accepts (the empty string has value `0 < threshold`). -/
theorem ubig_hprog {upper : ℕ} (hu : 0 < upper) : Progress (body := ubigBody upper (ubigThreshold upper)) := by
  intro s l s' hc hl
  rw [ubig_stepV _ _ hu, consumes_readS] at hc
  subst hl
  have h0 : ubigOutcome upper (ubigThreshold upper) [] = .done (.Ok (0 % upper)) := by
    unfold ubigOutcome
    rw [dif_pos (by simp), if_pos (by simpa [beValue] using ubigThreshold_pos hu)]; rfl
  rw [h0] at hc; cases hc.2

/-- The sampler reads entropy only from the front, so it composes by `law_bindS`. -/
theorem ubig_sequential {upper : ℕ} (hu : 0 < upper) (hs : Nat.size upper < 2 ^ UScalarTy.Usize.numBits) :
    Sequential (ubigSampler upper) := by
  obtain ⟨buf, -, heq⟩ := ubig_setup upper hu hs
  rw [heq]; exact Sequential.loopS (ubig_hstep hu) (ubig_hprog hu) buf

/-- Under ideal entropy the sampler is a rejection loop: its law is the acceptance mass of one
attempt divided by the mass that the attempt does not reject. -/
theorem ubig_law_eq {upper : ℕ} (hu : 0 < upper) (hs : Nat.size upper < 2 ^ UScalarTy.Usize.numBits) (b) :
    law uniformByte (ubigSampler upper) b
      = ubigAccept upper (ubigThreshold upper) (ubigLen upper) b
        * (1 - ubigReject upper (ubigThreshold upper) (ubigLen upper))⁻¹ := by
  obtain ⟨buf, hbuf, heq⟩ := ubig_setup upper hu hs
  have hn := ubigLen_le_max hu hs
  have hthr := ubigThreshold_pos hu
  rw [heq]
  refine law_loopS_rejection uniformByte (ubig_hstep hu) (ubig_hprog hu)
    (fun s => (vecSlice s).val.length = ubigLen upper) _ _ ?_ ?_ ?_ buf hbuf b
  · intro s hs b; rw [ubig_law_step _ _ _ hu s hs]; rfl
  · intro s hs
    simp_rw [ubig_law_step _ _ _ hu s hs]
    rw [ENNReal.tsum_comm]; unfold ubigReject
    exact tsum_congr (fun l => by convert tsum_cont_eq (l.length = ubigLen upper) (ubigOutcome upper _ l) _)
  · intro s s' hs hne
    rw [ubig_law_step _ _ _ hu s hs] at hne
    obtain ⟨l, hl⟩ : ∃ l : Trace, (if l.length = ubigLen upper ∧ ubigOutcome upper (ubigThreshold upper) l
        = .cont s' then (256⁻¹ : ℝ≥0∞) ^ ubigLen upper else 0) ≠ 0 := by
      by_contra h; push Not at h; exact hne (ENNReal.tsum_eq_zero.2 h)
    split_ifs at hl with hc
    · obtain ⟨hlen, hout⟩ := hc
      unfold ubigOutcome at hout
      rw [dif_pos (hlen ▸ hn)] at hout
      split_ifs at hout
      cases hout
      simpa [vecSlice] using hlen
    · exact absurd rfl hl

/-- **Uniformity.** For every `upper > 0` (whose bit length fits a `usize`), under ideal entropy
`sample_uniform_ubig_below` returns `Ok k` with probability exactly `1 / upper` for `k < upper`. -/
theorem ubig_uniform {upper : ℕ} (hu : 0 < upper) (hs : Nat.size upper < 2 ^ UScalarTy.Usize.numBits) (k : ℕ) :
    law uniformByte (ubigSampler upper) (.Ok k) = if k < upper then (upper : ℝ≥0∞)⁻¹ else 0 := by
  have hn := ubigLen_le_max hu hs
  have hle := ubigThreshold_le upper
  rw [ubig_law_eq hu hs, ubig_accept_ok _ _ _ _ hn, ubig_reject_eq _ _ _ hn,
    card_accept _ _ _ _ hu hle (ubigThreshold_mod upper), card_reject _ _ hle]
  have h1r : 1 - (((256 ^ ubigLen upper - ubigThreshold upper : ℕ) : ℝ≥0∞) * 256⁻¹ ^ ubigLen upper)
      = (ubigThreshold upper : ℝ≥0∞) * 256⁻¹ ^ ubigLen upper := by
    refine ENNReal.sub_eq_of_eq_add (ENNReal.mul_ne_top (ENNReal.natCast_ne_top _) (w_ne_top _)) ?_
    rw [← add_mul, ← Nat.cast_add, Nat.add_sub_cancel' hle, pow_mul_w]
  rw [h1r]
  split_ifs with hk
  · rw [ubigThreshold_eq, Nat.mul_div_cancel_left _ hu]
    exact ennreal_ratio _ _ _ hu.ne' (ubigMax_div_pos hu).ne' (w_ne_zero _) (w_ne_top _)
  · simp

/-- The algorithm itself returns no `Err`: under the (infallible) entropy model, no trace leads to one.
In production an `Err` can still come from `SystemEntropy`, i.e. from the entropy assumption. -/
theorem ubig_no_err {upper : ℕ} (hu : 0 < upper) (hs : Nat.size upper < 2 ^ UScalarTy.Usize.numBits) (e) :
    law uniformByte (ubigSampler upper) (.Err e) = 0 := by
  rw [ubig_law_eq hu hs, ubig_accept_err _ _ _ (ubigLen_le_max hu hs), zero_mul]

/-- **Almost-sure termination.** The outcomes have total mass `1`: the loop terminates with
probability `1`, and no mass is lost to divergence. -/
theorem ubig_total {upper : ℕ} (hu : 0 < upper) (hs : Nat.size upper < 2 ^ UScalarTy.Usize.numBits) :
    ∑' b, law uniformByte (ubigSampler upper) b = 1 := by
  have hg : (∑' k : ℕ, if k < upper then (upper : ℝ≥0∞)⁻¹ else 0) = 1 := by
    rw [tsum_eq_sum (s := Finset.range upper) (fun k hk => by simp at hk; simp [hk]),
      Finset.sum_congr rfl (fun k hk => if_pos (Finset.mem_range.1 hk)), Finset.sum_const, Finset.card_range,
      nsmul_eq_mul, ENNReal.mul_inv_cancel (by exact_mod_cast hu.ne') (ENNReal.natCast_ne_top _)]
  rw [← hg]
  refine tsum_eq_tsum_of_ne_zero_bij (fun k => .Ok k.1) ?_ ?_ ?_
  · rintro ⟨a, _⟩ ⟨b, _⟩ h; simp only [core.result.Result.Ok.injEq] at h; exact Subtype.ext h
  · intro b hb
    cases b with
    | Ok k => exact ⟨⟨k, by simpa [Function.mem_support, ubig_uniform hu hs] using hb⟩, rfl⟩
    | Err e => exact absurd (ubig_no_err hu hs e) hb
  · rintro ⟨k, _⟩; exact ubig_uniform hu hs k

/-! ## `upper = 0` -/

/-- With `upper = 0` the sampler panics (on `0 % 0`) before drawing anything, although the Rust
documentation promised a sample "for any non-negative setting of `upper`". -/
theorem ubig_zero_panics (t : Trace) : ubigSampler 0 t = .fail .panic := by
  have hs : Nat.size 0 < 2 ^ UScalarTy.Usize.numBits := by simp
  obtain ⟨d, hd, -⟩ := div_ceil_8 (UScalar.ofNatCore (Nat.size 0) hs)
  obtain ⟨vmax, hvmax, -⟩ := from_elem_u8 core.num.U8.MAX d
  simp only [ubigSampler, traits.samplers.uniform.sample_uniform_ubig_below_from,
    dashu_int.ubig.UBig.Insts.Dashu_baseBitBitTest.bit_len, dif_pos hs, deref_eq,
    dashu_int.convert.UBig.from_be_bytes, dashu_int.SharedLUBig.Insts.CoreOpsArithRemSharedRUBigUBig.rem,
    ubigRem, if_true]
  rw [bind_ok, hd, bind_ok, hvmax, bind_ok, bind_ok, bind_ok, bind_fail]

/-- Its whole mass is a panic: no outcome, and no divergence. -/
theorem ubig_zero_failMass (μ : Std.U8 → ℝ≥0∞) :
    failMass μ (ubigSampler 0) .panic = 1 ∧ ∀ b, law μ (ubigSampler 0) b = 0 :=
  ⟨failMass_of_fail μ ubig_zero_panics, law_of_fail μ ubig_zero_panics⟩

/-! ## Capacity

When `bit_len(upper)` does not fit a `usize` the model panics before drawing; in production a
`UBig` that large cannot be allocated. Either way a failure only removes mass, so the laws below
hold as upper bounds for every `upper > 0`. -/

theorem ubig_big_panics {upper : ℕ} (hs : ¬ Nat.size upper < 2 ^ UScalarTy.Usize.numBits) (t : Trace) :
    ubigSampler upper t = .fail .panic := by
  simp only [ubigSampler, traits.samplers.uniform.sample_uniform_ubig_below_from,
    dashu_int.ubig.UBig.Insts.Dashu_baseBitBitTest.bit_len, dif_neg hs]
  rw [bind_fail]

theorem ubig_sequential' {upper : ℕ} (hu : 0 < upper) : Sequential (ubigSampler upper) := by
  by_cases hs : Nat.size upper < 2 ^ UScalarTy.Usize.numBits
  · exact ubig_sequential hu hs
  · exact Sequential.of_fail (ubig_big_panics hs)

theorem ubig_law_le {upper : ℕ} (hu : 0 < upper) (k : ℕ) :
    law uniformByte (ubigSampler upper) (.Ok k) ≤ if k < upper then (upper : ℝ≥0∞)⁻¹ else 0 := by
  by_cases hs : Nat.size upper < 2 ^ UScalarTy.Usize.numBits
  · exact (ubig_uniform hu hs k).le
  · rw [law_of_fail _ (ubig_big_panics hs)]; exact bot_le

theorem ubig_no_err' {upper : ℕ} (hu : 0 < upper) (e) : law uniformByte (ubigSampler upper) (.Err e) = 0 := by
  by_cases hs : Nat.size upper < 2 ^ UScalarTy.Usize.numBits
  · exact ubig_no_err hu hs e
  · exact law_of_fail _ (ubig_big_panics hs) _

/-- Every run that returns has drawn at least one byte. -/
theorem ubig_consumes_ne_nil {upper : ℕ} (hu : 0 < upper) {l : Trace} {r}
    (h : Consumes (ubigSampler upper) l r) : l ≠ [] := by
  by_cases hs : Nat.size upper < 2 ^ UScalarTy.Usize.numBits
  · obtain ⟨buf, hbuf, heq⟩ := ubig_setup upper hu hs
    rw [heq, consumes_loopS (ubig_hstep hu) (ubig_hprog hu)] at h
    obtain ⟨n, hn⟩ := h
    cases n with
    | zero => have := hn []; simp [loopN] at this
    | succ n =>
      rw [loopN, consumes_bindS (ubig_hstep hu buf) (Sequential.afterS (Sequential.loopN (ubig_hstep hu) n))] at hn
      obtain ⟨l₁, c, l₂, rfl, h₁, -⟩ := hn
      rw [ubig_stepV _ _ hu, consumes_readS] at h₁
      have := ubigLen_pos hu
      intro hl
      have : l₁ = [] := (List.append_eq_nil_iff.1 hl).1
      subst this
      have h0 := h₁.1
      simp only [List.length_nil] at h0
      rw [hbuf] at h0; omega
  · exact absurd h (not_consumes_of_fail (ubig_big_panics hs) _ _)

/-! ## Controls -/

/-- A sampler that always returns `Ok 0`. -/
def constSampler : Sampler (core.result.Result Nat opendp.error.Error) := liftS (.ok (.Ok 0))

/-- The statement of `ubig_uniform` fails for a constant sampler, for every `upper ≥ 2`. -/
theorem const_not_uniform {upper : ℕ} (h2 : 2 ≤ upper) :
    ¬ ∀ k, law uniformByte constSampler (.Ok k) = if k < upper then (upper : ℝ≥0∞)⁻¹ else 0 := by
  intro h
  have h0 := h 0
  rw [constSampler, law_liftS, if_pos rfl, if_pos (by omega)] at h0
  have : (upper : ℝ≥0∞) = 1 := ENNReal.inv_eq_one.1 h0.symm
  norm_cast at this; omega

/-- **Off-by-one control.** With `sample <= threshold` in place of `sample < threshold`, an attempt
for `upper = 3` (one byte, threshold `255`) accepts residue `0` from 86 byte values and residue `1`
from 85, so the acceptance masses differ. By `law_loopS_rejection` the law of the loop is the
acceptance mass times a factor that does not depend on the outcome, so the mutated sampler is not
uniform. The real comparison accepts 85 values of each residue (`card_accept`). -/
theorem off_by_one_not_uniform :
    (∑' l : Trace, if l.length = 1 ∧ (beValue l ≤ 255 ∧ beValue l % 3 = 0) then (256⁻¹ : ℝ≥0∞) ^ 1 else 0)
      ≠ ∑' l : Trace, if l.length = 1 ∧ (beValue l ≤ 255 ∧ beValue l % 3 = 1) then (256⁻¹ : ℝ≥0∞) ^ 1 else 0 := by
  have e : ∀ k, (∑' l : Trace, if l.length = 1 ∧ (beValue l ≤ 255 ∧ beValue l % 3 = k)
      then (256⁻¹ : ℝ≥0∞) ^ 1 else 0)
      = ((Finset.range (256 ^ 1)).filter (fun v => v ≤ 255 ∧ v % 3 = k)).card * 256⁻¹ ^ 1 := by
    intro k; convert tsum_bytes 1 (fun v => v ≤ 255 ∧ v % 3 = k) _
  have h0 : ((Finset.range (256 ^ 1)).filter (fun v => v ≤ 255 ∧ v % 3 = 0)).card = 86 := by decide
  have h1 : ((Finset.range (256 ^ 1)).filter (fun v => v ≤ 255 ∧ v % 3 = 1)).card = 85 := by decide
  rw [e, e, h0, h1]
  intro h
  have := (ENNReal.mul_left_inj (w_ne_zero 1) (w_ne_top 1)).1 h
  norm_num at this

theorem exact_threshold_balanced (k : ℕ) (hk : k < 3) :
    ((Finset.range (256 ^ 1)).filter (fun v => v < 255 ∧ v % 3 = k)).card = 85 := by
  rw [card_accept _ _ _ _ (by norm_num) (by norm_num) (by norm_num), if_pos hk]

/-! ## The public entry point -/

/-- `sample_uniform_ubig_below(upper)` is `sample_uniform_ubig_below_from(upper, &mut SystemEntropy)`:
the theorems above apply to it once `SystemEntropy` is taken to behave like `entropy` with
`uniformByte` (the trusted entropy assumption; conditioning on ideal entropy). -/
theorem ubig_public (upper : ℕ) :
    traits.samplers.uniform.sample_uniform_ubig_below upper
      = traits.samplers.uniform.sample_uniform_ubig_below_from
          traits.samplers.SystemEntropy.Insts.OpendpTraitsSamplersEntropy upper () >>= fun p => .ok p.1 := by
  simp only [traits.samplers.uniform.sample_uniform_ubig_below]
  rfl

end OpenDP
