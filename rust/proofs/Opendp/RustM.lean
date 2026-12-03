/-
Error propagation in extracted code: facts about Aeneas's `RustM` monad and hax's models of
`Result` and the `?` operator, used by every proof that follows a Rust function step by step.
-/
module
public import Aeneas
public import Hax
public import CoreModels
@[expose] public section

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do

namespace OpenDP

/-- A bind returns a value only if its first action does. -/
theorem bind_eq_ok {α β : Type} {m : RustM α} {k : α → RustM β} {v : β}
    (h : (m >>= k) = .ok v) : ∃ a, m = .ok a ∧ k a = .ok v := by
  cases m with
  | ret a => exact ⟨a, rfl, by simpa using h⟩
  | vis i c => exfalso; simp at h
  | div => exfalso; simp at h

/-- A Hoare triple on a computation gives its value. -/
theorem spec_exists_ok {α : Type _} {m : RustM α} {p : α → Prop} (h : m ⦃ v => p v ⦄) :
    ∃ v, m = .ok v ∧ p v := by
  cases m with
  | ret v => exact ⟨v, rfl, (WP.spec_ok v).1 h⟩
  | vis i k => exact ((WP.spec_vis i k).1 h).elim
  | div => exact (WP.spec_div.1 h).elim

/-! ## The `?` operator -/

@[simp] theorem try_branch_Ok {T E : Type} (v : T) :
    CoreModels.core.result.Result.Insts.CoreOpsTry_traitTry.branch
      (CoreModels.core.result.Result.Ok v : CoreModels.core.result.Result T E) =
      .ok (.Continue v) := rfl

@[simp] theorem try_branch_Err {T E : Type} (e : E) :
    CoreModels.core.result.Result.Insts.CoreOpsTry_traitTry.branch
      (CoreModels.core.result.Result.Err e : CoreModels.core.result.Result T E) =
      .ok (.Break (.Err e)) := rfl

/-- The error path of `?` never produces `Ok`. -/
@[simp] theorem from_residual_ne_Ok {X E : Type}
    (r : CoreModels.core.result.Result CoreModels.core.convert.Infallible E) (x : X) :
    CoreModels.core.result.Result.Insts.CoreOpsTry_traitFromResidualResultNeverE.from_residual X
      (CoreModels.core.convert.From.Blanket E) r ≠ .ok (.Ok x) := by
  cases r with
  | Ok v =>
    simp [CoreModels.core.result.Result.Insts.CoreOpsTry_traitFromResidualResultInfallibleE.from_residual,
      CoreModels.core.panicking.internal.panic]
  | Err e =>
    simp [CoreModels.core.result.Result.Insts.CoreOpsTry_traitFromResidualResultInfallibleE.from_residual,
      CoreModels.core.convert.From.Blanket, CoreModels.core.convert.From.Blanket.from]

/-- **`m?` followed by `k`.** If `let r ← m; r?` and then the continuation return `Ok v`, then
`m` returned `Ok a` and the continuation returned `Ok v` from `a`. (The error branch of `?`
never returns `Ok`: pass `fun _ => from_residual_ne_Ok _ _` for `hk`.) -/
theorem bind_try_eq_ok {T Y E : Type} {m : RustM (CoreModels.core.result.Result T E)}
    {k : CoreModels.core.ops.control_flow.ControlFlow
      (CoreModels.core.result.Result CoreModels.core.convert.Infallible E) T →
      RustM (CoreModels.core.result.Result Y E)} {v : Y}
    (h : (m >>= fun r => CoreModels.core.result.Result.Insts.CoreOpsTry_traitTry.branch r >>= k) =
      .ok (.Ok v))
    (hk : ∀ e, k (.Break (.Err e)) ≠ .ok (.Ok v)) :
    ∃ a, m = .ok (.Ok a) ∧ k (.Continue a) = .ok (.Ok v) := by
  obtain ⟨r, hr, h⟩ := bind_eq_ok h
  obtain ⟨cf, hcf, h⟩ := bind_eq_ok h
  cases r with
  | Err e => rw [try_branch_Err, RustM.ok.injEq] at hcf; subst hcf; exact absurd h (hk e)
  | Ok a => rw [try_branch_Ok, RustM.ok.injEq] at hcf; subst hcf; exact ⟨a, hr, h⟩

end OpenDP
