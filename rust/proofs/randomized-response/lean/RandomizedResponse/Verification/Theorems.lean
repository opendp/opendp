/-
End-to-end theorems about the production constructor `make_randomized_response_bool_certified`,
over its extracted closures, for every runtime `prob : f64`.

The only premise is the directed-rounding contract of the `SoftFloat` scalar (`DirectedContract`).
The constructor calls opaque formatting and `SoftFloat` operations, which might panic or diverge;
so every statement is about the results it *returns* (partial correctness).
-/
module
public import RandomizedResponse.Verification.Core
public import RandomizedResponse.Verification.RandomizedResponse
@[expose] public section

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do
open opendp opendp.measurements.randomized_response

namespace OpenDP

abbrev DomI := domains.AtomDomain.Insts.OpendpCoreDomain Bool.Insts.OpendpTraitsOperationsCheckAtom
abbrev EqI := core.Bool.Insts.CoreCmpPartialEqBool
abbrev MetI := metrics.DiscreteDistance.Insts.OpendpCoreCertifiedCertifiedMetricU32
abbrev MeaI := measures.MaxDivergence.Insts.OpendpCoreCertifiedCertifiedMeasureF64

abbrev RRCertified :=
  core.certified.CertifiedMeasurement (domains.AtomDomain Bool) metrics.DiscreteDistance
    measures.MaxDivergence Std.U64 make_randomized_response_bool_certified.closure
    make_randomized_response_bool_certified.closure_1

/-- `measurement.valid()`. -/
abbrev rrValid (m : RRCertified) : Prop :=
  (core.certified.CertifiedMeasurement.valid DomI EqI MetI MeaI TapeU64 rrF rrP m).holds

/-- `measurement.invoke_with_tape(x, ·)`. -/
abbrev rrInvoke (m : RRCertified) (x : Bool) (t : Std.U64) :=
  core.certified.CertifiedMeasurement.invoke_with_tape DomI EqI MetI MeaI TapeU64 rrF rrP m x t

/-- `measurement.map(d_in)`. -/
abbrev rrMap (m : RRCertified) (d : Std.U32) :=
  core.certified.CertifiedMeasurement.map DomI EqI MetI MeaI TapeU64 rrF rrP m d

/-- `prob` is a binary64 in `[0.5, 1]` (non-negative, so the bit order is the value order). -/
def Supported (prob : F64) : Prop := 0x3FE0000000000000 ≤ prob.val ∧ prob.val ≤ 0x3FF0000000000000

/-- What a returned measurement satisfies: `prob` is supported, `valid()` holds (the generic
obligation of `CertifiedMeasurement::new`, for the installed closures), the installed threshold is
exactly `prob · 2^64`, the input domain is all of `bool`, and the map never fails. -/
def RRPost (prob : F64) : CoreModels.core.result.Result RRCertified opendp.error.Error → Prop
  | .Ok m =>
      Supported prob ∧ rrValid m ∧
      (m.function.val : ℝ) = f64Real prob.val * 2 ^ 64 ∧
      (∀ x, DomI.member m.input_domain x = .ok (.Ok true)) ∧
      (∀ d, ∃ d', rrMap m d = .ok (.Ok d'))
  | .Err _ => True

theorem spec_exists_ok {α : Type _} {m : RustM α} {p : α → Prop} (h : m ⦃ v => p v ⦄) :
    ∃ v, m = .ok v ∧ p v := by
  cases m with
  | ret v => exact ⟨v, rfl, (WP.spec_ok v).1 h⟩
  | vis i k => exact ((WP.spec_vis i k).1 h).elim
  | div => exact (WP.spec_div.1 h).elim

/-- Every boolean is a member of `AtomDomain::<bool>::default()`. -/
theorem rr_member (x : Bool) :
    DomI.member { bounds := .None, nan := Bool.Insts.OpendpTraitsOperationsCheckNull.NULLABLE } x =
      .ok (.Ok true) := by
  simp [DomI, domains.AtomDomain.Insts.OpendpCoreDomain.member,
    CoreModels.core.option.Option.Insts.CoreCloneClone.clone,
    traits.operations.CheckAtom.check_member.default, traits.operations.CheckNull.is_null.default,
    Bool.Insts.OpendpTraitsOperationsCheckNull.NULLABLE]

set_option hygiene false in
/-- The refusal branches (format a message, capture a backtrace, return `Err`) never return `Ok`. -/
macro "refusal" : tactic => `(tactic| (
  obtain ⟨_, -, h⟩ := bind_eq_ok h
  obtain ⟨_, -, h⟩ := bind_eq_ok h
  obtain ⟨_, -, h⟩ := bind_eq_ok h
  obtain ⟨_, -, h⟩ := bind_eq_ok h
  simp at h))

/-- **Constructor contract.** Every measurement that the production constructor returns, for
any runtime `prob : f64`, satisfies `RRPost`: in particular it is only returned for supported
`prob`, and `CertifiedMeasurement::new`'s guarantee holds for it. Given the `SoftFloat`
contract. -/
theorem rr_certified {val : traits.directed.soft_float.SoftFloat → EReal}
    (C : DirectedContract SFT val) (prob : F64) {r}
    (h : make_randomized_response_bool_certified prob = .ok r) : RRPost prob r := by
  cases r with
  | Err _ => trivial
  | Ok m =>
  unfold make_randomized_response_bool_certified at h
  simp only [core.f64.F64.to_bits, bind_ok] at h
  by_cases hlt : prob < HALF_BITS
  · simp only [hlt, ↓reduceIte] at h; refusal
  by_cases hgt : prob > ONE_BITS
  · simp only [hlt, hgt, ↓reduceIte] at h; refusal
  simp only [hlt, hgt, ↓reduceIte] at h
  have hlo : 0x3FE0000000000000 ≤ prob.val := by
    simp [UScalar.lt_equiv, HALF_BITS] at hlt; omega
  have hhi : prob.val ≤ 0x3FF0000000000000 := by
    simp [gt_iff_lt, UScalar.lt_equiv, ONE_BITS] at hgt; omega
  -- threshold
  obtain ⟨th, hth_eq, h⟩ := bind_eq_ok h
  have hth : th.val = thresholdNat prob.val := by
    obtain ⟨th', h', hp⟩ := spec_exists_ok (threshold_from_bits_spec prob hhi)
    rw [hth_eq, RustM.ok.injEq] at h'; subst h'; exact hp
  -- privacy constant
  obtain ⟨r, hr, h⟩ := bind_eq_ok h
  obtain ⟨cf, hcf, h⟩ := bind_eq_ok h
  cases r with
  | Err e =>
    rw [try_branch_Err, RustM.ok.injEq] at hcf; subst hcf
    exact absurd h (from_residual_ne_Ok _ _)
  | Ok eps =>
  rw [try_branch_Ok, RustM.ok.injEq] at hcf; subst hcf; dsimp only at h
  simp only [core.f64.F64.from_bits, bind_ok, domains.AtomDomain.Insts.CoreDefaultDefault.default,
    Bool.Insts.OpendpTraitsOperationsCheckAtom, Bool.Insts.OpendpTraitsOperationsCheckNull] at h
  obtain ⟨cm, hcm, h⟩ := bind_eq_ok h
  rw [RustM.ok.injEq, CoreModels.core.result.Result.Ok.injEq] at h
  subst h
  -- `new`'s contract, with its precondition discharged for these closures; the map's closure
  -- state `S` is whatever the constructor captured
  have key : ∀ S : make_randomized_response_bool_certified.closure_1, MapSpec S eps →
      core.certified.CertifiedMeasurement.new DomI EqI MetI MeaI TapeU64 rrF rrP
        { bounds := .None, nan := Bool.Insts.OpendpTraitsOperationsCheckNull.NULLABLE } () () th S =
        .ok cm → RRPost prob (.Ok cm) := by
    intro S hS hcm
    have hnew := core.certified.CertifiedMeasurement.new.spec.proof DomI EqI MetI MeaI TapeU64
      rrF rrP { bounds := .None, nan := Bool.Insts.OpendpTraitsOperationsCheckNull.NULLABLE } () () th S
      (rr_new_pre C prob hlo hhi th hth eps hr _ S hS)
    obtain ⟨m', hm', hpost⟩ := triple_iff_exists_ok.1 hnew
    simp only [core.certified.CertifiedMeasurement.new, RustM.ok.injEq] at hcm hm'
    subst hcm; subst hm'
    refine ⟨⟨hlo, hhi⟩, hpost, ?_, fun x => ?_, fun d => ⟨_, hS d⟩⟩
    · rw [hth]; exact_mod_cast thresholdNat_exact prob.val hlo hhi
    · exact rr_member x
  exact key _ (by map_spec) hcm

/-- **Privacy, through the measurement's API.** For every runtime `prob`, if the constructor returns
a measurement `m`, then for neighbouring booleans (`x = y`, or `d_in ≥ 1`) and every `d_out` that
`m.map(d_in)` returns, `d_out` is a binary64 `ε` and the outcome distributions of
`m.invoke_with_tape(x, ·)` and `m.invoke_with_tape(y, ·)` over the `2^64` tapes are within
max-divergence `ε`. Derived from `RRPost` alone. -/
theorem rr_private {val : traits.directed.soft_float.SoftFloat → EReal}
    (C : DirectedContract SFT val) (prob : F64) (m : RRCertified)
    (h : make_randomized_response_bool_certified prob = .ok (.Ok m))
    (x y : Bool) (d_in : Std.U32) (d_out : F64) (hxy : x = y ∨ 1 ≤ d_in.val)
    (hmap : rrMap m d_in = .ok (.Ok d_out)) :
    ∃ ε, f64Val d_out = some ε ∧
      MaxDivLe (tapeCount TapeU64 64 (rrInvoke m x)) (tapeCount TapeU64 64 (rrInvoke m y)) ε := by
  obtain ⟨-, hvalid, -, hmem, -⟩ := rr_certified C prob h
  simp only [rrValid, core.certified.CertifiedMeasurement.valid, core.certified.measurement_valid,
    holds_ok] at hvalid
  have hclose : MetI.close EqI m.input_metric x y d_in = .ok true := by
    simp only [MetI, EqI]; rw [show m.input_metric = () from rfl, rr_close]; simpa using hxy
  have := hvalid.2 x y d_in d_out (hmem x) (hmem y) hclose hmap
  simp only [measures.MaxDivergence.Insts.OpendpCoreCertifiedCertifiedMeasureF64.bounded, holds_ok] at this
  obtain ⟨k, hk, -, ε, hε, hdiv⟩ := this
  rw [tapeBits_u64, RustM.ok.injEq] at hk
  subst hk
  exact ⟨ε, hε, hdiv⟩

/-- **Exact output distribution**, for every supported `prob`: if the constructor returns `m`,
then `m.invoke_with_tape(x, ·)` returns `x` on `prob · 2^64` of the `2^64` tapes, `!x` on the
rest, and nothing else (no error, panic or divergence). -/
theorem rr_distribution {val : traits.directed.soft_float.SoftFloat → EReal}
    (C : DirectedContract SFT val) (prob : F64) (m : RRCertified)
    (h : make_randomized_response_bool_certified prob = .ok (.Ok m)) (x : Bool) :
    (tapeCount TapeU64 64 (rrInvoke m x) (.ok (.Ok x)) : ℝ) = f64Real prob.val * 2 ^ 64 ∧
    (tapeCount TapeU64 64 (rrInvoke m x) (.ok (.Ok (!x))) : ℝ) = (1 - f64Real prob.val) * 2 ^ 64 ∧
    ∀ o, o ≠ .ok (.Ok x) → o ≠ .ok (.Ok (!x)) → tapeCount TapeU64 64 (rrInvoke m x) o = 0 := by
  obtain ⟨⟨hlo, hhi⟩, -, hth, -, -⟩ := rr_certified C prob h
  have hle : m.function.val ≤ 2 ^ 64 := by
    have hp : f64Real prob.val ≤ 1 := by
      rcases Nat.lt_or_ge prob.val 0x3FF0000000000000 with h' | h'
      · exact (f64Real_bounds _ hlo h').2.le
      · rw [show prob.val = 0x3FF0000000000000 by omega, f64Real_one]
    have : (m.function.val : ℝ) ≤ 2 ^ 64 := by rw [hth]; nlinarith
    exact_mod_cast this
  obtain ⟨h1, h2, h3⟩ := tapeCount_rr m.function hle x
  refine ⟨?_, ?_, h3⟩
  · rw [show rrInvoke m x = fun t => rrF.call m.function (x, t) from rfl, h1, hth]
  · rw [show rrInvoke m x = fun t => rrF.call m.function (x, t) from rfl, h2, Nat.cast_sub hle, hth]
    push_cast; ring

end OpenDP
