/-
Controls for the probability semantics of `Sampling.lean`: small samplers built on the extracted
`Entropy::fill_bytes` interface (`entropy`), each paired with a negative result that a weaker
semantics would get wrong.

* One draw is uniform under ideal entropy (`law_drawByte`) and not under biased entropy
  (`biased_not_uniform`).
* Two draws are independent (`law_drawTwo`); one draw returned twice is not (`dup_not_independent`).
* A loop that never accepts has no outcome and no failure (`never_law`, `never_failMass`): its
  whole mass is divergence, which is not renormalized away.
-/
import Opendp.Sampling

open Aeneas Aeneas.Std CoreModels
open scoped ENNReal Classical

namespace OpenDP.Controls

open OpenDP

/-- A one-byte buffer, as `[0u8; 1]`. -/
def buf1 : Slice Std.U8 := Slice.from [0#u8] (by simp; scalar_tac)

/-- `rng.fill_bytes(&mut [0u8; 1])?`, returning the byte. -/
def drawByte : Sampler Std.U8 := fun t =>
  entropy.fill_bytes t buf1 >>= fun p => .ok (p.2.2.val.headD 0#u8, p.2.1)

theorem drawByte_eq : drawByte = readS 1 (fun l => l.headD 0#u8) := by
  funext t
  simp only [drawByte, entropy, readS, buf1, Slice.from_val, List.length_singleton]
  split_ifs <;> simp

theorem Sequential.drawByte : Sequential drawByte := drawByte_eq ▸ Sequential.readS _ _

/-- The law of one draw under bytes of law `μ` is `μ`. -/
theorem law_drawByte_mu (μ : Std.U8 → ℝ≥0∞) (b : Std.U8) : law μ drawByte b = μ b := by
  rw [drawByte_eq, law_readS, tsum_eq_single [b]]
  · simp [weight]
  · intro l hl
    match l with
    | [] => simp
    | [x] => simp only [List.length_singleton, List.headD_cons, true_and]; simp [show x ≠ b by simpa using hl]
    | _ :: _ :: _ => simp

/-- **Slice A.** One draw is uniform under ideal entropy. -/
theorem law_drawByte (b : Std.U8) : law uniformByte drawByte b = 256⁻¹ := law_drawByte_mu _ b

/-- Bytes that are always `0`. -/
noncomputable def biasedByte : Std.U8 → ℝ≥0∞ := fun b => if b = 0#u8 then 1 else 0

/-- Under biased entropy the same draw is not uniform. -/
theorem biased_not_uniform : law biasedByte drawByte 1#u8 ≠ 256⁻¹ := by
  rw [law_drawByte_mu]
  have h0 : biasedByte 1#u8 = 0 := by simp [biasedByte]
  rw [h0]
  exact (ENNReal.inv_ne_zero.2 (by norm_num : (256 : ℝ≥0∞) ≠ ⊤)).symm

/-- Two draws, as `let a = draw(rng)?; let b = draw(rng)?; (a, b)`. -/
def drawTwo : Sampler (Std.U8 × Std.U8) :=
  bindS drawByte (fun a => bindS drawByte (fun b => liftS (.ok (a, b))))

/-- One draw, returned twice. -/
def drawDup : Sampler (Std.U8 × Std.U8) := bindS drawByte (fun a => liftS (.ok (a, a)))

/-- **Slice B.** Two draws are independent: the law of the pair is the product of the laws. -/
theorem law_drawTwo (a b : Std.U8) :
    law uniformByte drawTwo (a, b) = law uniformByte drawByte a * law uniformByte drawByte b := by
  have hinner : ∀ a', law uniformByte (bindS drawByte (fun b' => liftS (.ok (a', b')))) (a, b)
      = if a' = a then 256⁻¹ else 0 := by
    intro a'
    rw [law_bindS _ Sequential.drawByte (fun _ => Sequential.liftS _)]
    simp only [SLang.probBind, law_drawByte, law_liftS, RustM.ok.injEq, Prod.mk.injEq]
    rw [tsum_eq_single b (fun b' hb' => by simp [hb'])]
    by_cases h : a' = a <;> simp [h]
  rw [drawTwo, law_bindS _ Sequential.drawByte
    (fun _ => Sequential.bindS Sequential.drawByte (fun _ => Sequential.liftS _))]
  simp only [SLang.probBind, hinner, law_drawByte]
  rw [tsum_eq_single a (fun a' ha' => by simp [ha'])]
  simp

theorem law_drawDup (a b : Std.U8) : law uniformByte drawDup (a, b) = if a = b then 256⁻¹ else 0 := by
  rw [drawDup, law_bindS _ Sequential.drawByte (fun _ => Sequential.liftS _)]
  simp only [SLang.probBind, law_drawByte, law_liftS, RustM.ok.injEq, Prod.mk.injEq]
  rw [tsum_eq_single a (fun a' ha' => by simp [ha'])]
  by_cases h : a = b <;> simp [h]

/-- Reusing one draw does not give independent values. -/
theorem dup_not_independent :
    law uniformByte drawDup (0#u8, 1#u8) ≠ law uniformByte drawByte 0#u8 * law uniformByte drawByte 1#u8 := by
  rw [law_drawDup, law_drawByte, law_drawByte]
  simp

/-! ## A loop that never accepts -/

/-- `loop { rng.fill_bytes(&mut [0u8; 1])?; }` -/
def neverBody (p : Trace × Unit) : RustM (ControlFlow (Trace × Unit) (Unit × Trace)) :=
  entropy.fill_bytes p.1 buf1 >>= fun q => .ok (.cont (q.2.1, ()))

theorem never_step (s : Unit) : stepS neverBody s = readS 1 (fun _ => .cont ()) := by
  funext t
  simp only [stepS, neverBody, entropy, readS, buf1, Slice.from_val, List.length_singleton]
  split_ifs <;> simp

theorem never_seq (s : Unit) : Sequential (stepS neverBody s) := never_step s ▸ Sequential.readS _ _

theorem never_progress : Progress (body := neverBody) := by
  intro s l s' h
  rw [never_step, consumes_readS] at h
  intro hl; simp [hl] at h

/-- The loop has no outcome under any entropy. -/
theorem never_law (μ : Std.U8 → ℝ≥0∞) (b : Unit) : law μ (loopS neverBody ()) b = 0 := by
  have h := law_loopS_rejection μ never_seq never_progress (fun _ => True) (fun _ => 0)
    (∑' s', law μ (stepS neverBody ()) (.cont s'))
    (fun s _ b => by rw [never_step, law_readS]; simp)
    (fun s _ => by cases s; rfl) (fun _ _ _ _ => trivial) () trivial b
  simpa using h

/-- ... and never fails: its whole mass is divergence (here, running out of entropy). -/
theorem never_failMass (μ : Std.U8 → ℝ≥0∞) (e : Error) : failMass μ (loopS neverBody ()) e = 0 := by
  have nf : ∀ t, loopS neverBody () t ≠ .fail e := by
    intro t
    induction t with
    | nil =>
      rw [loopS_eq, bindS, never_step]
      simp [readS]
    | cons x t ih =>
      rw [loopS_eq, bindS, never_step]
      simpa [readS, afterS] using ih
  refine ENNReal.tsum_eq_zero.2 (fun l => ?_)
  have : ¬ FailsAfter (loopS neverBody ()) l e := fun h => nf _ (h [])
  simp [this]

end OpenDP.Controls
