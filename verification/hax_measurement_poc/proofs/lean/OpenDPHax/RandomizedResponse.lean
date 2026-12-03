/-
Privacy of Boolean randomized response with p = 3/4, stated over plain Lean
functions so that the extracted Rust code can use it to discharge the
`Measurement::new` obligation for the function and map it actually installs.
-/
import OpenDPHax.Semantics

namespace OpenDPHax

open scoped Classical

/-- Reference randomized response on an explicit tape: flip the input on the
64 tapes below 64 (probability 1/4), report it truthfully on the other 192. -/
def rrSpec (x : Bool) (r : u8) : RustM Bool :=
  if r < 64 then pure (!x) else pure x

/-- Reference privacy map: epsilon 2 for any positive input distance. -/
def rrMapSpec (d : u32) : RustM u32 :=
  if d = 0 then pure 0 else pure 2

theorem card_tape_ge_64 : (Finset.univ.filter (fun r : u8 => ¬ r < 64)).card = 192 := by
  decide +kernel

theorem card_tape_lt_64 : (Finset.univ.filter (fun r : u8 => r < 64)).card = 64 := by
  decide +kernel

/-- Exact output distribution of `rrSpec`, as tape counts. -/
theorem tapeCount_rrSpec (x : Bool) (o : RustM Bool) :
    tapeCount (rrSpec x) o =
      if o = RustM.ok x then 192 else if o = RustM.ok (!x) then 64 else 0 := by
  unfold tapeCount
  rcases o with b | e | _
  · by_cases hb : b = x
    · subst hb
      simp only [if_true]
      rw [← card_tape_ge_64]
      congr 1; ext r
      cases b <;> by_cases h : r < 64 <;> simp [rrSpec, pure]
    · have hb' : b = !x := by cases b <;> cases x <;> simp_all
      subst hb'
      simp only [show (RustM.ok (!x) = RustM.ok x) ↔ False by cases x <;> simp, if_false, if_true]
      rw [← card_tape_lt_64]
      congr 1; ext r
      cases x <;> by_cases h : r < 64 <;> simp [rrSpec, h, pure]
  · simp only [reduceCtorEq, if_false]
    rw [Finset.card_eq_zero]; ext r
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.notMem_empty, iff_false]
    unfold rrSpec; split <;> simp [pure]
  · simp only [reduceCtorEq, if_false]
    rw [Finset.card_eq_zero]; ext r
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.notMem_empty, iff_false]
    unfold rrSpec; split <;> simp [pure]

/-- Every outcome is at most 3 times as frequent under `rrSpec x` as under
`rrSpec y` (192 / 64 = 3). -/
theorem tapeCount_rrSpec_le (x y : Bool) (o : RustM Bool) :
    tapeCount (rrSpec x) o ≤ 3 * tapeCount (rrSpec y) o := by
  rw [tapeCount_rrSpec, tapeCount_rrSpec]
  cases o with
  | ok b => cases b <;> cases x <;> cases y <;> simp
  | fail e => simp
  | div => simp

theorem three_le_exp_two : (3 : ℝ) ≤ Real.exp 2 := by
  have := Real.add_one_le_exp (2 : ℝ)
  linarith

/-- Ratio bound on counts gives a max-divergence bound. -/
theorem maxDivLe_of_count_le {O : Type} (p q : u8 → RustM O) (k ε : ℕ)
    (hk : (k : ℝ) ≤ Real.exp ε) (h : ∀ o, tapeCount p o ≤ k * tapeCount q o) :
    MaxDivLe p q ε := by
  intro o
  unfold tapeProb
  rw [mul_div_assoc']
  apply div_le_div_of_nonneg_right _ (by positivity)
  calc (tapeCount p o : ℝ) ≤ (k : ℝ) * tapeCount q o := by exact_mod_cast h o
    _ ≤ Real.exp ε * tapeCount q o := by gcongr

theorem maxDivLe_refl {O : Type} (p : u8 → RustM O) : MaxDivLe p p 0 := by
  intro o; simp

/-- `rrSpec` is 2-DP under max-divergence, for every pair of inputs. -/
theorem rrSpec_maxDivLe (x y : Bool) : MaxDivLe (rrSpec x) (rrSpec y) 2 :=
  maxDivLe_of_count_le _ _ 3 2 (by exact_mod_cast three_le_exp_two) (tapeCount_rrSpec_le x y)

/-- **Obligation discharge.** Any measurement whose
* membership accepts some inputs (any `member`),
* closeness is OpenDP's discrete distance,
* divergence bound is max-divergence of the installed function,
* installed function behaves as `rrSpec`, and
* privacy map behaves as `rrMapSpec`

satisfies the generic validity predicate. -/
theorem rr_measurement_valid
    (member : Bool → RustM Bool)
    (close : Bool → Bool → u32 → RustM Prop)
    (bounded : Bool → Bool → u32 → RustM Prop)
    (f : Bool → u8 → RustM Bool) (map : u32 → RustM u32)
    (hclose : ∀ x y d, close x y d = pure (x = y ∨ 1 ≤ d.toNat))
    (hbounded : ∀ x y d, bounded x y d = pure (MaxDivLe (f x) (f y) d.toNat))
    (hf : ∀ x r, f x r = rrSpec x r)
    (hmap : ∀ d, map d = rrMapSpec d) :
    MeasurementValid member close bounded map := by
  intro x y d_in d_out _ _ hc hm
  rw [hclose, holds_pure] at hc
  rw [hbounded, holds_pure]
  have hfx : f = rrSpec := funext fun x => funext fun r => hf x r
  subst hfx
  rw [hmap] at hm
  unfold rrMapSpec at hm
  by_cases hd : d_in = 0
  · simp only [hd, if_true, pure, RustM.ok.injEq] at hm
    subst hm
    have hxy : x = y := by
      rcases hc with h | h
      · exact h
      · simp [hd] at h
    subst hxy
    simpa using maxDivLe_refl (rrSpec x)
  · simp only [hd, if_false, pure, RustM.ok.injEq] at hm
    subst hm
    simpa using rrSpec_maxDivLe x y

end OpenDPHax
