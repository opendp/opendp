/-
Comparing a loop with a SampCert program.

SampCert proves the laws of its own `probWhile` programs. To reuse such a theorem for an extracted
loop (whose law is a `probWhile` by `law_loopS`), map SampCert's states into the loop's (`φ`) and
compare the two kernels. If the loop's kernel is at most the image of SampCert's, so is the loop's
law (`probWhile_le_map`). This direction holds even when the extracted code can fail where the
ideal program does not (a capacity overflow, say): failures only remove mass.
-/
import SampCert.SLang

open scoped ENNReal Classical

namespace OpenDP

open SLang

variable {σ τ : Type}

/-- The image of a mass function under `φ`. -/
noncomputable def pushforward (φ : σ → τ) (μ : SLang σ) : SLang τ :=
  fun y => ∑' x, if φ x = y then μ x else 0

theorem tsum_pushforward_mul (φ : σ → τ) (μ : SLang σ) (g : τ → ℝ≥0∞) :
    ∑' y, pushforward φ μ y * g y = ∑' x, μ x * g (φ x) := by
  simp only [pushforward, ← ENNReal.tsum_mul_right]
  rw [ENNReal.tsum_comm]
  refine tsum_congr (fun x => ?_)
  rw [tsum_eq_single (φ x) (fun y hy => by simp [Ne.symm hy])]
  simp

/-- **Sub-simulation.** If, on states where the loop continues, the kernel at `φ s` is at most the
image of SampCert's kernel at `s`, the law of the loop from `φ s` is at most the image of
SampCert's law from `s`. -/
theorem probWhile_le_map (c₁ : σ → Bool) (b₁ : σ → SLang σ) (c₂ : τ → Bool) (b₂ : τ → SLang τ)
    (φ : σ → τ) (hc : ∀ s, c₂ (φ s) = c₁ s)
    (hb : ∀ s, c₁ s = true → ∀ y, b₂ (φ s) y ≤ pushforward φ (b₁ s) y) (s : σ) (y : τ) :
    probWhile c₂ b₂ (φ s) y ≤ pushforward φ (probWhile c₁ b₁ s) y := by
  have cut : ∀ n s, probWhileCut c₂ b₂ n (φ s) y ≤ pushforward φ (probWhileCut c₁ b₁ n s) y := by
    intro n
    induction n with
    | zero => intro s; simp [probZero]
    | succ n ih =>
      intro s
      simp only [probWhileCut_succ, probWhileFunctional, hc]
      split_ifs with h
      · show ∑' y', b₂ (φ s) y' * probWhileCut c₂ b₂ n y' y ≤ _
        calc ∑' y', b₂ (φ s) y' * probWhileCut c₂ b₂ n y' y
            ≤ ∑' y', pushforward φ (b₁ s) y' * probWhileCut c₂ b₂ n y' y :=
              ENNReal.tsum_le_tsum (fun y' => by gcongr; exact hb s h y')
          _ = ∑' x, b₁ s x * probWhileCut c₂ b₂ n (φ x) y := tsum_pushforward_mul _ _ _
          _ ≤ ∑' x, b₁ s x * pushforward φ (probWhileCut c₁ b₁ n x) y :=
              ENNReal.tsum_le_tsum (fun x => by gcongr; exact ih x)
          _ = pushforward φ (fun z => ∑' x, b₁ s x * probWhileCut c₁ b₁ n x z) y := by
              simp only [pushforward, ← ENNReal.tsum_mul_left]
              rw [ENNReal.tsum_comm]
              exact tsum_congr (fun z => by split_ifs <;> simp)
          _ = _ := rfl
      · show probPure (φ s) y ≤ pushforward φ (probPure s) y
        simp only [probPure, pushforward]
        rw [tsum_eq_single s (fun x hx => by simp [hx])]
        by_cases hy : y = φ s <;> simp [hy, eq_comm]
  refine iSup_le (fun n => le_trans (cut n s) ?_)
  exact ENNReal.tsum_le_tsum (fun x => by
    split_ifs
    · exact le_iSup (fun i => probWhileCut c₁ b₁ i s x) n
    · exact le_rfl)

end OpenDP
