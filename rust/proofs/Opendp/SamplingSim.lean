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

/-- **Sub-simulation in reverse, up to a rank.** Suppose SampCert's kernel raises a rank `r` by one
on every step, and the loop's kernel at `φ s` is at least the image of SampCert's while
`r s ≤ N`. Then truncations of SampCert's law that cannot pass rank `N` are at most the
corresponding truncations of the loop's law. With `probWhile_le_map`, this bounds the loop's law
from both sides when the extracted code is exact only below a capacity limit. -/
theorem probWhileCut_ge_map (c₁ : σ → Bool) (b₁ : σ → SLang σ) (c₂ : τ → Bool) (b₂ : τ → SLang τ)
    (φ : σ → τ) (r : σ → ℕ) (N : ℕ) (hc : ∀ s, c₂ (φ s) = c₁ s)
    (hb : ∀ s, c₁ s = true → r s ≤ N → ∀ y, pushforward φ (b₁ s) y ≤ b₂ (φ s) y)
    (hr : ∀ s, c₁ s = true → ∀ s', b₁ s s' ≠ 0 → r s' = r s + 1) :
    ∀ m s, r s + m ≤ N + 1 → ∀ y,
      pushforward φ (probWhileCut c₁ b₁ m s) y ≤ probWhileCut c₂ b₂ m (φ s) y := by
  intro m
  induction m with
  | zero => intro s _ y; simp [probZero, pushforward]
  | succ m ih =>
    intro s hs y
    simp only [probWhileCut_succ, probWhileFunctional, hc]
    split_ifs with h
    · show pushforward φ (fun z => ∑' x, b₁ s x * probWhileCut c₁ b₁ m x z) y
          ≤ ∑' y', b₂ (φ s) y' * probWhileCut c₂ b₂ m y' y
      calc pushforward φ (fun z => ∑' x, b₁ s x * probWhileCut c₁ b₁ m x z) y
          = ∑' x, b₁ s x * pushforward φ (probWhileCut c₁ b₁ m x) y := by
              simp only [pushforward, ← ENNReal.tsum_mul_left]
              rw [ENNReal.tsum_comm]
              exact tsum_congr (fun z => by split_ifs <;> simp)
        _ ≤ ∑' x, b₁ s x * probWhileCut c₂ b₂ m (φ x) y :=
            ENNReal.tsum_le_tsum (fun x => by
              by_cases hx : b₁ s x = 0
              · simp [hx]
              · gcongr; exact ih x (by have := hr s h x hx; omega) y)
        _ = ∑' y', pushforward φ (b₁ s) y' * probWhileCut c₂ b₂ m y' y :=
            (tsum_pushforward_mul φ (b₁ s) (fun y' => probWhileCut c₂ b₂ m y' y)).symm
        _ ≤ ∑' y', b₂ (φ s) y' * probWhileCut c₂ b₂ m y' y :=
            ENNReal.tsum_le_tsum (fun y' => by gcongr; exact hb s h (by omega) y')
    · show pushforward φ (probPure s) y ≤ probPure (φ s) y
      simp only [probPure, pushforward]
      rw [tsum_eq_single s (fun x hx => by simp [hx])]
      by_cases hy : y = φ s <;> simp [hy, eq_comm]

theorem probWhileCut_le_probWhile (c : σ → Bool) (b : σ → SLang σ) (m : ℕ) (s y : σ) :
    probWhileCut c b m s y ≤ probWhile c b s y :=
  le_iSup (fun i => probWhileCut c b i s y) m

end OpenDP
