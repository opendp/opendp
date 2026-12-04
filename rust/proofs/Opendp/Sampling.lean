/-
Probability laws of extracted samplers.

A sampler generic over `R: Entropy` extracts (Aeneas, state passing) to a function of the entropy
state. Lean instantiates the state with a `Trace`, the finite list of bytes still to be drawn,
and `fill_bytes` with `entropy`, which takes bytes from the front. A trace that runs out has not
finished (`div`): it is not an error, and finitely many more bytes may complete it.

The law of a sampler assigns to each outcome the total weight of the traces that produce it while
consuming exactly that trace, whatever follows (`Consumes`). Its values are SampCert `SLang`
masses: missing mass is divergence, panics, or runs that never finish, and is never renormalized.
The laws compose like SampCert's monad (`law_bind`, `law_loopS`) for samplers that read entropy
only from the front (`Sequential`), which is proved for each extracted function from the rules
below, never assumed: Lean cannot prove parametricity, so nothing here relies on the code being
generic in `R`.
-/
import SampCert.SLang
import Opendp.RustM
import Opendp.Extraction

open Aeneas Aeneas.Std CoreModels
open scoped ENNReal Classical

namespace OpenDP

/-- The entropy still to be drawn. -/
abbrev Trace := List Std.U8

/-- A computation that draws entropy, in extracted (state-passing) form. -/
abbrev Sampler (α : Type) := Trace → RustM (α × Trace)

variable {α β : Type}

/-- `f` consumes exactly `l` and returns `a`, whatever entropy follows. -/
def Consumes (f : Sampler α) (l : Trace) (a : α) : Prop := ∀ m, f (l ++ m) = .ok (a, m)

/-- `f` reads entropy only from the front: every run that returns has consumed a prefix of its
trace, and that prefix alone determines the result. -/
def Sequential (f : Sampler α) : Prop :=
  ∀ t a t', f t = .ok (a, t') → ∃ l, t = l ++ t' ∧ Consumes f l a

/-- The probability of drawing the bytes `l`, for independent bytes of law `μ`. -/
noncomputable def weight (μ : Std.U8 → ℝ≥0∞) (l : Trace) : ℝ≥0∞ := (l.map μ).prod

/-- The (sub-probability) law of `f` when the entropy is independent bytes of law `μ`. -/
noncomputable def law (μ : Std.U8 → ℝ≥0∞) (f : Sampler α) : SLang α :=
  fun a => ∑' l, if Consumes f l a then weight μ l else 0

/-- Ideal entropy: uniform bytes. -/
noncomputable def uniformByte : Std.U8 → ℝ≥0∞ := fun _ => 256⁻¹

/-- Sequential composition, as the extraction writes `let (a, rng) ← f rng; g a rng`. -/
def bindS (f : Sampler α) (g : α → Sampler β) : Sampler β := fun t => f t >>= fun p => g p.1 p.2

/-- A computation that draws nothing. -/
def liftS (x : RustM α) : Sampler α := fun t => x >>= fun a => .ok (a, t)

@[simp] theorem weight_nil (μ : Std.U8 → ℝ≥0∞) : weight μ [] = 1 := rfl

theorem weight_append (μ : Std.U8 → ℝ≥0∞) (l l' : Trace) :
    weight μ (l ++ l') = weight μ l * weight μ l' := by simp [weight]

/-! ## Consumption -/

/-- Two consumptions of `f` along the same trace agree. -/
theorem Consumes.unique {f : Sampler α} {l l' m m' : Trace} {a a' : α}
    (h : Consumes f l a) (h' : Consumes f l' a') (he : l ++ m = l' ++ m') : l = l' ∧ a = a' := by
  have key : ∀ {l l' : Trace} {a a'} (d : Trace), Consumes f l a → Consumes f l' a' →
      l' = l ++ d → l = l' ∧ a = a' := by
    intro l l' a a' d h h' hd
    have h2 := h' []
    rw [List.append_nil, hd, h d] at h2
    simp only [RustM.ok.injEq, Prod.mk.injEq] at h2
    obtain ⟨rfl, rfl⟩ := h2
    simp [hd]
  rcases List.append_eq_append_iff.1 he with ⟨d, hd, -⟩ | ⟨d, hd, -⟩
  · exact key d h h' hd
  · exact (key d h' h hd).imp Eq.symm Eq.symm

theorem consumes_liftS {x : RustM α} {l : Trace} {a : α} :
    Consumes (liftS x) l a ↔ l = [] ∧ x = .ok a := by
  constructor
  · intro h
    have h1 := h []
    simp only [liftS, List.append_nil] at h1
    obtain ⟨a', hx, h1⟩ := bind_eq_ok h1
    rw [RustM.ok.injEq, Prod.mk.injEq] at h1
    obtain ⟨rfl, hl⟩ := h1
    exact ⟨by simpa using congrArg List.length hl, hx⟩
  · rintro ⟨rfl, rfl⟩ m; simp [liftS, bind_tc_ok]

theorem Sequential.liftS (x : RustM α) : Sequential (liftS x) := by
  intro t a t' h
  simp only [OpenDP.liftS] at h
  obtain ⟨a', hx, h⟩ := bind_eq_ok h
  rw [RustM.ok.injEq, Prod.mk.injEq] at h
  obtain ⟨rfl, rfl⟩ := h
  exact ⟨[], rfl, consumes_liftS.2 ⟨rfl, hx⟩⟩

/-- Deterministic computations: a point mass on their value, or nothing if they fail. -/
theorem law_liftS (μ : Std.U8 → ℝ≥0∞) (x : RustM α) (a : α) :
    law μ (liftS x) a = if x = .ok a then 1 else 0 := by
  simp only [law, consumes_liftS]
  rw [tsum_eq_single []]
  · simp
  · intro l hl; simp [hl]

theorem consumes_bindS_of {f : Sampler α} {g : α → Sampler β} {l₁ l₂ : Trace} {a : α} {b : β}
    (hf : Consumes f l₁ a) (hg : Consumes (g a) l₂ b) : Consumes (bindS f g) (l₁ ++ l₂) b := by
  intro m
  simp only [bindS, List.append_assoc, hf (l₂ ++ m), bind_tc_ok]
  exact hg m

theorem consumes_bindS {f : Sampler α} {g : α → Sampler β} (hf : Sequential f)
    (hg : ∀ a, Sequential (g a)) {l : Trace} {b : β} :
    Consumes (bindS f g) l b ↔ ∃ l₁ a l₂, l = l₁ ++ l₂ ∧ Consumes f l₁ a ∧ Consumes (g a) l₂ b := by
  constructor
  · intro h
    have h0 := h []
    simp only [bindS, List.append_nil] at h0
    obtain ⟨⟨a, t'⟩, hfa, hga⟩ := bind_eq_ok h0
    obtain ⟨l₁, rfl, hc₁⟩ := hf _ _ _ hfa
    obtain ⟨l₂, rfl, hc₂⟩ := hg a _ _ _ hga
    exact ⟨l₁, a, l₂, by simp, hc₁, by simpa using hc₂⟩
  · rintro ⟨l₁, a, l₂, rfl, h₁, h₂⟩; exact consumes_bindS_of h₁ h₂

theorem Sequential.bindS {f : Sampler α} {g : α → Sampler β} (hf : Sequential f)
    (hg : ∀ a, Sequential (g a)) : Sequential (OpenDP.bindS f g) := by
  intro t b t' h
  simp only [OpenDP.bindS] at h
  obtain ⟨⟨a, t₁⟩, hfa, hga⟩ := bind_eq_ok h
  obtain ⟨l₁, rfl, hc₁⟩ := hf _ _ _ hfa
  obtain ⟨l₂, rfl, hc₂⟩ := hg a _ _ _ hga
  exact ⟨l₁ ++ l₂, by simp, consumes_bindS_of hc₁ hc₂⟩

/-! ## Composition -/

/-- **Sequential composition**: fresh entropy is independent of what was already drawn. -/
theorem law_bindS (μ : Std.U8 → ℝ≥0∞) {f : Sampler α} {g : α → Sampler β} (hf : Sequential f)
    (hg : ∀ a, Sequential (g a)) :
    law μ (bindS f g) = SLang.probBind (law μ f) (fun a => law μ (g a)) := by
  funext b
  simp only [law, SLang.probBind]
  -- the right side, as one sum over decompositions `(a, l₁, l₂)`
  let F : α → Trace × Trace → ℝ≥0∞ := fun a q =>
    if Consumes f q.1 a ∧ Consumes (g a) q.2 b then weight μ (q.1 ++ q.2) else 0
  have rhs : (∑' a, (∑' l, if Consumes f l a then weight μ l else 0) *
      ∑' l, if Consumes (g a) l b then weight μ l else 0) = ∑' p : α × (Trace × Trace), F p.1 p.2 := by
    rw [ENNReal.tsum_prod (f := F)]
    refine tsum_congr fun a => ?_
    rw [ENNReal.tsum_prod (f := fun l₁ l₂ => F a (l₁, l₂)), ← ENNReal.tsum_mul_right]
    refine tsum_congr fun l₁ => ?_
    rw [← ENNReal.tsum_mul_left]
    refine tsum_congr fun l₂ => ?_
    by_cases h₁ : Consumes f l₁ a <;> by_cases h₂ : Consumes (g a) l₂ b <;>
      simp [F, h₁, h₂, weight_append]
  rw [rhs]
  refine tsum_eq_tsum_of_ne_zero_bij (g := fun p : α × (Trace × Trace) => F p.1 p.2) (fun p => p.1.2.1 ++ p.1.2.2) ?_ ?_ ?_
  · rintro ⟨⟨a, l₁, l₂⟩, hp⟩ ⟨⟨a', l₁', l₂'⟩, hp'⟩ he
    simp only [F, Function.mem_support, ne_eq, ite_eq_right_iff, Classical.not_imp] at hp hp'
    obtain ⟨rfl, rfl⟩ := hp.1.1.unique hp'.1.1 he
    simp_all
  · intro l hl
    simp only [Function.mem_support, ne_eq, ite_eq_right_iff, Classical.not_imp] at hl
    obtain ⟨l₁, a, l₂, rfl, h₁, h₂⟩ := (consumes_bindS hf hg).1 hl.1
    exact ⟨⟨⟨a, l₁, l₂⟩, by simpa [F, h₁, h₂] using hl.2⟩, rfl⟩
  · rintro ⟨⟨a, l₁, l₂⟩, hp⟩
    simp only [F, Function.mem_support, ne_eq, ite_eq_right_iff, Classical.not_imp] at hp
    simp [F, hp.1, consumes_bindS_of hp.1.1 hp.1.2]

/-! ## Loops

Aeneas extracts a loop as `loop body (rng, s)`, where `s` is the rest of its state. `stepS` is one
iteration, in sampler form; `loopS` is the loop. -/

section Loop

variable {σ : Type} (body : Trace × σ → RustM (ControlFlow (Trace × σ) (β × Trace)))

/-- One iteration, with the entropy state moved out of the loop state. -/
def stepS (s : σ) : Sampler (ControlFlow σ β) := fun t =>
  body (t, s) >>= fun c => .ok (match c with
    | .cont (t', s') => (.cont s', t')
    | .done (b, t') => (.done b, t'))

/-- The loop, from loop state `s`. -/
def loopS (s : σ) : Sampler β := fun t => loop body (t, s)

/-- What follows an iteration: the next iteration (`k`), or the result. -/
def afterS (k : σ → Sampler β) : ControlFlow σ β → Sampler β
  | .cont s => k s
  | .done b => liftS (.ok b)

/-- The loop, unrolled at most `n` times (it diverges after that). -/
def loopN : ℕ → σ → Sampler β
  | 0, _ => fun _ => .div
  | n + 1, s => bindS (stepS body s) (afterS (loopN n))

theorem loopS_eq (s : σ) : loopS body s = bindS (stepS body s) (afterS (loopS body)) := by
  funext t
  simp only [loopS, bindS, stepS]
  rw [loop.eq_1]
  cases body (t, s) using RustM.cases with
  | ret r => rcases r with ⟨t', s'⟩ | ⟨b, t'⟩ <;> simp [afterS, loopS, liftS]
  | vis i k =>
    cases i
    simp only [bind_tc_vis, bind_vis]
    congr 1; funext x; nomatch x
  | div => simp

theorem Sequential.afterS {k : σ → Sampler β} (hk : ∀ s, Sequential (k s)) :
    ∀ c, Sequential (OpenDP.afterS k c)
  | .cont s => hk s
  | .done b => Sequential.liftS _

variable {body}

theorem Sequential.loopN (hstep : ∀ s, Sequential (stepS body s)) :
    ∀ n s, Sequential (OpenDP.loopN body n s)
  | 0, _ => by intro t a t' h; simp [OpenDP.loopN] at h
  | n + 1, s => (hstep s).bindS (Sequential.afterS (Sequential.loopN hstep n))

/-- Each iteration that continues draws at least one byte. -/
def Progress : Prop := ∀ s l s', Consumes (stepS body s) l (.cont s') → l ≠ []

theorem Sequential.loopS (hstep : ∀ s, Sequential (stepS body s)) (hprog : Progress (body := body)) :
    ∀ s, Sequential (OpenDP.loopS body s) := by
  suffices ∀ N t s, t.length ≤ N → ∀ b t', OpenDP.loopS body s t = .ok (b, t') →
      ∃ l, t = l ++ t' ∧ Consumes (OpenDP.loopS body s) l b from
    fun s t b t' h => this _ t s le_rfl b t' h
  intro N
  induction N with
  | zero =>
    intro t s ht b t' h
    rw [loopS_eq] at h
    obtain ⟨⟨c, t₁⟩, hc, hk⟩ := bind_eq_ok h
    obtain ⟨l₁, rfl, hl₁⟩ := hstep s _ _ _ hc
    rcases c with s' | b'
    · exact absurd (by simp at ht; exact ht.1) (hprog s l₁ s' hl₁)
    · obtain ⟨l₂, rfl, hl₂⟩ := Sequential.liftS _ _ _ _ hk
      exact ⟨l₁ ++ l₂, by simp, loopS_eq body s ▸ consumes_bindS_of hl₁ hl₂⟩
  | succ N ih =>
    intro t s ht b t' h
    rw [loopS_eq] at h
    obtain ⟨⟨c, t₁⟩, hc, hk⟩ := bind_eq_ok h
    obtain ⟨l₁, rfl, hl₁⟩ := hstep s _ _ _ hc
    rcases c with s' | b'
    · have hne := hprog s l₁ s' hl₁
      have hlen : t₁.length ≤ N := by
        have : 0 < l₁.length := List.length_pos_iff.2 hne
        simp at ht; omega
      obtain ⟨l₂, rfl, hl₂⟩ := ih t₁ s' hlen b t' hk
      exact ⟨l₁ ++ l₂, by simp, loopS_eq body s ▸ consumes_bindS_of hl₁ hl₂⟩
    · obtain ⟨l₂, rfl, hl₂⟩ := Sequential.liftS _ _ _ _ hk
      exact ⟨l₁ ++ l₂, by simp, loopS_eq body s ▸ consumes_bindS_of hl₁ hl₂⟩

theorem consumes_loopN_succ (hstep : ∀ s, Sequential (stepS body s)) :
    ∀ n s l b, Consumes (OpenDP.loopN body n s) l b → Consumes (OpenDP.loopN body (n + 1) s) l b
  | 0, _, _, _, h => by have := h []; simp [OpenDP.loopN] at this
  | n + 1, s, l, b, h => by
    rw [OpenDP.loopN, consumes_bindS (hstep s) (Sequential.afterS (Sequential.loopN hstep n))] at h
    obtain ⟨l₁, c, l₂, rfl, h₁, h₂⟩ := h
    refine consumes_bindS_of h₁ ?_
    rcases c with s' | b'
    · exact consumes_loopN_succ hstep n s' l₂ b h₂
    · exact h₂

theorem consumes_loopS (hstep : ∀ s, Sequential (stepS body s)) (hprog : Progress (body := body))
    (s : σ) (l : Trace) (b : β) :
    Consumes (OpenDP.loopS body s) l b ↔ ∃ n, Consumes (OpenDP.loopN body n s) l b := by
  have hloop := Sequential.loopS hstep hprog
  constructor
  · suffices ∀ N s l, l.length ≤ N → Consumes (OpenDP.loopS body s) l b →
        ∃ n, Consumes (OpenDP.loopN body n s) l b from this _ s l le_rfl
    intro N
    induction N with
    | zero =>
      intro s l hl h
      rw [loopS_eq, consumes_bindS (hstep s) (Sequential.afterS hloop)] at h
      obtain ⟨l₁, c, l₂, rfl, h₁, h₂⟩ := h
      rcases c with s' | b'
      · exact absurd (by simp at hl; exact hl.1) (hprog s l₁ s' h₁)
      · exact ⟨1, consumes_bindS_of h₁ h₂⟩
    | succ N ih =>
      intro s l hl h
      rw [loopS_eq, consumes_bindS (hstep s) (Sequential.afterS hloop)] at h
      obtain ⟨l₁, c, l₂, rfl, h₁, h₂⟩ := h
      rcases c with s' | b'
      · have : 0 < l₁.length := List.length_pos_iff.2 (hprog s l₁ s' h₁)
        obtain ⟨n, hn⟩ := ih s' l₂ (by simp at hl; omega) h₂
        exact ⟨n + 1, consumes_bindS_of h₁ hn⟩
      · exact ⟨1, consumes_bindS_of h₁ h₂⟩
  · rintro ⟨n, h⟩
    induction n generalizing s l with
    | zero => have := h []; simp [OpenDP.loopN] at this
    | succ n ih =>
      rw [OpenDP.loopN, consumes_bindS (hstep s) (Sequential.afterS (Sequential.loopN hstep n))] at h
      obtain ⟨l₁, c, l₂, rfl, h₁, h₂⟩ := h
      rw [loopS_eq]
      refine consumes_bindS_of h₁ ?_
      rcases c with s' | b'
      · exact ih s' l₂ h₂
      · exact h₂

/-- The loop's law is the limit of its unrollings'. -/
theorem law_loopS_iSup (μ : Std.U8 → ℝ≥0∞) (hstep : ∀ s, Sequential (stepS body s))
    (hprog : Progress (body := body)) (s : σ) (b : β) :
    law μ (OpenDP.loopS body s) b = ⨆ n, law μ (OpenDP.loopN body n s) b := by
  simp only [law, consumes_loopS hstep hprog]
  have hmono : ∀ l, Monotone fun n => if Consumes (OpenDP.loopN body n s) l b then weight μ l else 0 :=
    fun l => monotone_nat_of_le_succ fun n => by
      by_cases h : Consumes (OpenDP.loopN body n s) l b
      · simp [h, consumes_loopN_succ hstep n s l b h]
      · simp [h]
  have hsup : ∀ l, (if ∃ n, Consumes (OpenDP.loopN body n s) l b then weight μ l else 0) =
      ⨆ n, if Consumes (OpenDP.loopN body n s) l b then weight μ l else 0 := by
    intro l
    by_cases h : ∃ n, Consumes (OpenDP.loopN body n s) l b
    · obtain ⟨n, hn⟩ := h
      have hex : ∃ n, Consumes (OpenDP.loopN body n s) l b := ⟨n, hn⟩
      simp only [hex, ite_true]
      refine le_antisymm (le_iSup_of_le n (by simp [hn])) (iSup_le fun k => ?_)
      split_ifs <;> simp
    · push Not at h; simp [h]
  simp_rw [hsup]
  rw [ENNReal.tsum_eq_iSup_sum]
  simp_rw [ENNReal.finsetSum_iSup_of_monotone hmono]
  rw [iSup_comm]
  simp_rw [← ENNReal.tsum_eq_iSup_sum]

/-! ## The loop as SampCert's `probWhile` -/

/-- The loop guard: run the body on `cont`, stop on `done`. -/
def isCont : ControlFlow σ β → Bool
  | .cont _ => true
  | .done _ => false

variable (body) in
/-- The loop body, as an `SLang` kernel on loop states. -/
noncomputable def loopKernel (μ : Std.U8 → ℝ≥0∞) : ControlFlow σ β → SLang (ControlFlow σ β)
  | .cont s => law μ (stepS body s)
  | .done b => SLang.probPure (.done b)

theorem law_loopN (μ : Std.U8 → ℝ≥0∞) (hstep : ∀ s, Sequential (stepS body s)) :
    ∀ n s b, law μ (OpenDP.loopN body n s) b =
      SLang.probWhileCut isCont (loopKernel body μ) (n + 1) (.cont s) (.done b)
  | 0, s, b => by
    simp [law, Consumes, OpenDP.loopN, SLang.probWhileCut, SLang.probWhileFunctional, isCont,
      SLang.probZero, Bind.bind, SLang.probBind]
  | n + 1, s, b => by
    rw [OpenDP.loopN, law_bindS μ (hstep s) (Sequential.afterS (Sequential.loopN hstep n)),
      SLang.probWhileCut_succ]
    simp only [SLang.probWhileFunctional, isCont, ite_true]
    show ∑' c, _ = ∑' c, _
    refine tsum_congr fun c => ?_
    rcases c with s' | b'
    · simp only [OpenDP.afterS, loopKernel]; rw [law_loopN μ hstep n s' b]
    · simp [OpenDP.afterS, loopKernel, law_liftS, SLang.probWhileCut, SLang.probWhileFunctional,
        isCont, SLang.probPure, Pure.pure, eq_comm]

/-- **Loops**: the law of an extracted loop is SampCert's `probWhile` of its body's law. -/
theorem law_loopS (μ : Std.U8 → ℝ≥0∞) (hstep : ∀ s, Sequential (stepS body s))
    (hprog : Progress (body := body)) (s : σ) (b : β) :
    law μ (OpenDP.loopS body s) b = SLang.probWhile isCont (loopKernel body μ) (.cont s) (.done b) := by
  rw [law_loopS_iSup μ hstep hprog, SLang.probWhile]
  simp_rw [law_loopN μ hstep]
  refine le_antisymm (iSup_le fun n => le_iSup_of_le (n + 1) le_rfl) (iSup_le fun n => ?_)
  rcases n with _ | n
  · simp [SLang.probZero]
  · exact le_iSup_of_le n le_rfl

theorem tsum_controlFlow (F : ControlFlow σ β → ℝ≥0∞) :
    ∑' c, F c = ∑' s, F (.cont s) + ∑' b, F (.done b) := by
  let e : σ ⊕ β ≃ ControlFlow σ β :=
    { toFun := Sum.elim .cont .done
      invFun := fun | .cont s => .inl s | .done b => .inr b
      left_inv := fun | .inl _ => rfl | .inr _ => rfl
      right_inv := fun | .cont _ => rfl | .done _ => rfl }
  rw [← e.tsum_eq, Summable.tsum_sum ENNReal.summable ENNReal.summable]
  rfl

/-- **Rejection sampling.** If, from every state in `P`, an iteration returns `b` with mass `A b`
and otherwise continues to states in `P` with total mass `r`, the loop returns `b` with mass
`A b / (1 - r)`. (Normalization, and so termination, is a separate fact about `A` and `r`.) -/
theorem law_loopS_rejection (μ : Std.U8 → ℝ≥0∞) (hstep : ∀ s, Sequential (stepS body s))
    (hprog : Progress (body := body)) (P : σ → Prop) (A : β → ℝ≥0∞) (r : ℝ≥0∞)
    (hdone : ∀ s, P s → ∀ b, law μ (stepS body s) (.done b) = A b)
    (hcont : ∀ s, P s → ∑' s', law μ (stepS body s) (.cont s') = r)
    (hstay : ∀ s s', P s → law μ (stepS body s) (.cont s') ≠ 0 → P s')
    (s : σ) (hs : P s) (b : β) :
    law μ (OpenDP.loopS body s) b = A b * (1 - r)⁻¹ := by
  have cut : ∀ n s, P s → law μ (OpenDP.loopN body n s) b = A b * ∑ k ∈ Finset.range n, r ^ k := by
    intro n
    induction n with
    | zero => intro s _; simp [law, Consumes, OpenDP.loopN]
    | succ n ih =>
      intro s hs
      rw [OpenDP.loopN, law_bindS μ (hstep s) (Sequential.afterS (Sequential.loopN hstep n))]
      simp only [SLang.probBind]
      rw [tsum_controlFlow]
      have hd : ∑' b', law μ (stepS body s) (.done b') * law μ (OpenDP.afterS (OpenDP.loopN body n) (.done b')) b
          = A b := by
        rw [tsum_eq_single b (fun b' hb' => by simp [OpenDP.afterS, law_liftS, hb'])]
        simp [OpenDP.afterS, law_liftS, hdone s hs b]
      have hc : ∑' s', law μ (stepS body s) (.cont s') * law μ (OpenDP.afterS (OpenDP.loopN body n) (.cont s')) b
          = r * (A b * ∑ k ∈ Finset.range n, r ^ k) := by
        calc _ = ∑' s', law μ (stepS body s) (.cont s') * (A b * ∑ k ∈ Finset.range n, r ^ k) :=
              tsum_congr fun s' => by
                by_cases h0 : law μ (stepS body s) (.cont s') = 0
                · simp [h0]
                · show _ * law μ (OpenDP.loopN body n s') b = _
                  rw [ih s' (hstay s s' hs h0)]
          _ = _ := by rw [ENNReal.tsum_mul_right, hcont s hs]
      rw [hd, hc, Finset.sum_range_succ', mul_add]
      simp only [Finset.mul_sum, pow_zero, mul_one]
      congr 1
      exact Finset.sum_congr rfl fun k _ => by ring
  rw [law_loopS_iSup μ hstep hprog]
  simp_rw [cut _ s hs]
  rw [← ENNReal.mul_iSup, ← ENNReal.tsum_eq_iSup_nat, ENNReal.tsum_geometric]

end Loop

end OpenDP

namespace OpenDP

variable {α : Type}

/-! ## Ideal entropy -/

/-- The model of `R: Entropy`: `fill_bytes` takes the next bytes of the trace. A trace that is
too short has not finished (`div`); the model never returns a Rust `Err`, so these laws are for
infallible entropy. -/
def entropy : opendp.traits.samplers.Entropy Trace where
  fill_bytes t buf :=
    if buf.val.length ≤ t.length then
      .ok (.Ok (), t.drop buf.val.length,
        Slice.from (t.take buf.val.length) (by simpa using le_trans (min_le_left _ _) buf.property))
    else .div

/-- A computation that reads the next `n` bytes and returns `g` of them. -/
def readS (n : ℕ) (g : Trace → α) : Sampler α := fun t =>
  if n ≤ t.length then .ok (g (t.take n), t.drop n) else .div

theorem consumes_readS {n : ℕ} {g : Trace → α} {l : Trace} {a : α} :
    Consumes (readS n g) l a ↔ l.length = n ∧ g l = a := by
  constructor
  · intro h
    have h0 := h []
    simp only [readS, List.append_nil] at h0
    split_ifs at h0 with hn
    · simp only [RustM.ok.injEq, Prod.mk.injEq] at h0
      have hl : l.length = n := by have := congrArg List.length h0.2; simp at this; omega
      exact ⟨hl, by simpa [← hl] using h0.1⟩
    · simp at h0
  · rintro ⟨rfl, rfl⟩ m; simp [readS]

theorem Sequential.readS (n : ℕ) (g : Trace → α) : Sequential (readS n g) := by
  intro t a t' h
  simp only [OpenDP.readS] at h
  split_ifs at h with hn
  · simp only [RustM.ok.injEq, Prod.mk.injEq] at h
    obtain ⟨rfl, rfl⟩ := h
    exact ⟨t.take n, by simp, consumes_readS.2 ⟨by simp; omega, rfl⟩⟩
  · simp at h

theorem law_readS (μ : Std.U8 → ℝ≥0∞) (n : ℕ) (g : Trace → α) (a : α) :
    law μ (readS n g) a = ∑' l, if l.length = n ∧ g l = a then weight μ l else 0 := by
  simp only [law, consumes_readS]

theorem weight_uniform (l : Trace) : weight uniformByte l = 256⁻¹ ^ l.length := by
  simp only [weight]
  induction l with
  | nil => simp
  | cons b l ih => simp [ih, pow_succ, mul_comm, uniformByte]


/-! ## Failures

`law` counts only runs that return. The rest of the mass is split into Rust failures (a panic, or
undefined behaviour), counted by `failMass`, and divergence, which includes exhausted entropy and
is what remains. Neither is renormalized. -/

/-- `f` fails with `e` once it has seen `l`, whatever follows. -/
def FailsAfter (f : Sampler α) (l : Trace) (e : Error) : Prop := ∀ m, f (l ++ m) = .fail e

/-- The mass of the runs of `f` that fail with `e`: the weight of the shortest traces after which
`f` fails whatever follows. -/
noncomputable def failMass (μ : Std.U8 → ℝ≥0∞) (f : Sampler α) (e : Error) : ℝ≥0∞ :=
  ∑' l, if FailsAfter f l e ∧ (l = [] ∨ ¬ FailsAfter f l.dropLast e) then weight μ l else 0

/-- A computation that fails before drawing anything has failure mass `1`. -/
theorem failMass_of_fail (μ : Std.U8 → ℝ≥0∞) {f : Sampler α} {e : Error} (h : ∀ t, f t = .fail e) :
    failMass μ f e = 1 := by
  rw [failMass, tsum_eq_single []]
  · simp [FailsAfter, h]
  · intro l hl; simp [FailsAfter, h, hl]

/-- ... and returns nothing. -/
theorem law_of_fail (μ : Std.U8 → ℝ≥0∞) {f : Sampler α} {e : Error} (h : ∀ t, f t = .fail e) (a : α) :
    law μ f a = 0 := by
  refine ENNReal.tsum_eq_zero.2 (fun l => ?_)
  have : ¬ Consumes f l a := fun hc => fail_not_ok ((h _).symm.trans (hc []))
  simp [this]


/-- A computation that always fails reads only from the front (vacuously). -/
theorem Sequential.of_fail {f : Sampler α} {e : Error} (h : ∀ t, f t = .fail e) : Sequential f :=
  fun t a t' hr => absurd (hr ▸ h t).symm fail_not_ok

theorem not_consumes_of_fail {f : Sampler α} {e : Error} (h : ∀ t, f t = .fail e) (l : Trace) (a : α) :
    ¬ Consumes f l a := fun hc => fail_not_ok ((h _).symm.trans (hc []))

end OpenDP
