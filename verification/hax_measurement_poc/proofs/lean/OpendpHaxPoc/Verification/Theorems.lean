/- End-to-end theorems about the extracted constructor
`make_randomized_response_bool_certified`. -/
import OpendpHaxPoc.Verification.RandomizedResponse

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do
open opendp_hax_poc opendp_hax_poc.measurements.randomized_response

namespace OpenDPHax

abbrev DomI := core.AtomDomainBool.Insts.Opendp_hax_pocCoreDomainBool
abbrev MetI := core.DiscreteDistance.Insts.Opendp_hax_pocCoreMetricU32
abbrev MeaI := core.MaxDivergence.Insts.Opendp_hax_pocCoreMeasureU32

abbrev RRCertified :=
  core.CertifiedMeasurement core.AtomDomainBool core.DiscreteDistance core.MaxDivergence
    make_randomized_response_bool_certified.closure
    make_randomized_response_bool_certified.closure_1

/-- What the constructor guarantees (its contract, in hax's triple form). -/
def RRPost (n : Std.U8) : core.result.Result RRCertified core.Error → Prop
  | .Ok m =>
      (core.CertifiedMeasurement.valid DomI MetI MeaI rrF rrP m).holds ∧
      ∀ d, ∃ d', core.CertifiedMeasurement.map DomI MetI MeaI rrF rrP m d = .ok (.Ok d')
  | .Err _ => n.val < 128

/-- **Constructor contract.** For every runtime `numerator`, the extracted
constructor terminates without panicking; on success the measurement it
returns is valid (`CertifiedMeasurement::new`'s generic obligation, discharged
for the closures it installs) and its privacy map succeeds on every distance;
it fails only for `numerator < 128`.

This is the contract a Rust `ensures` would state; see the README for why it
is stated here (an Aeneas crash on `ensures` with `impl Fn` return types). -/
theorem rr_certified_spec (n : Std.U8) :
    ⦃ ⌜ True ⌝ ⦄ make_randomized_response_bool_certified n ⦃ ⇓ r => ⌜ RRPost n r ⌝ ⦄ := by
  unfold make_randomized_response_bool_certified
  by_cases hlt : n < 128#u8
  · simp only [hlt, ↓reduceIte, triple_iff_exists_ok]
    refine ⟨_, rfl, ?_⟩
    simpa [RRPost, UScalar.lt_equiv] using hlt
  · have hn : 128 ≤ n.val := by simp [UScalar.lt_equiv] at hlt; omega
    obtain ⟨e, he_eq, -, -, he⟩ := spec_exists_ok (rr_epsilon_spec n hn)
    -- The generic constructor's contract, with its precondition discharged.
    have hnew := core.CertifiedMeasurement.new.spec.proof DomI MetI MeaI rrF rrP
      () () () n e (rr_measurement_valid n hn e he)
    obtain ⟨m, hm_eq, hm_valid⟩ := triple_iff_exists_ok.1 hnew
    simp only [hlt, ↓reduceIte, he_eq]
    rw [triple_iff_exists_ok]
    refine ⟨.Ok m, by simp [hm_eq], hm_valid, fun d => ?_⟩
    simp only [core.CertifiedMeasurement.new, RustM.ok.injEq] at hm_eq
    subst hm_eq
    exact ⟨_, rrP_call e d⟩

/-- **Privacy through the measurement's API.** Derived from the contract
alone (not by unfolding the constructor): for neighbouring inputs, the output
distributions of `invoke_with_tape` over a uniform tape are within the
max-divergence that `map` reports. -/
theorem rr_private (n : Std.U8) (hn : 128 ≤ n.val) :
    ∃ m, make_randomized_response_bool_certified n = .ok (.Ok m) ∧
      ∀ (x y : Bool) (d_in d_out : Std.U32), (x = y ∨ 1 ≤ d_in.val) →
        core.CertifiedMeasurement.map DomI MetI MeaI rrF rrP m d_in = .ok (.Ok d_out) →
        MaxDivLe (fun t => core.CertifiedMeasurement.invoke_with_tape DomI MetI MeaI rrF rrP m x t)
          (fun t => core.CertifiedMeasurement.invoke_with_tape DomI MetI MeaI rrF rrP m y t)
          d_out.val := by
  obtain ⟨r, hr, hpost⟩ := triple_iff_exists_ok.1 (rr_certified_spec n)
  cases r with
  | Err _ => simp [RRPost] at hpost; omega
  | Ok m =>
    refine ⟨m, hr, fun x y d_in d_out hxy hmap => ?_⟩
    obtain ⟨hvalid, -⟩ := hpost
    simp only [core.CertifiedMeasurement.valid, core.measurement_valid, holds_ok] at hvalid
    have hclose : MetI.close core.Bool.Insts.CoreCmpPartialEqBool () x y d_in = .ok true := by
      simp only [core.DiscreteDistance.Insts.Opendp_hax_pocCoreMetricU32.close,
        core.Shared1A.Insts.CoreCmpPartialEqShared0B.eq, core.Bool.Insts.CoreCmpPartialEqBool]
      rcases hxy with h | h
      · subst h; cases x <;> simp
      · cases x <;> cases y <;> simp [h]
    have := hvalid.2 x y d_in d_out rfl rfl hclose hmap
    simpa [core.MaxDivergence.Insts.Opendp_hax_pocCoreMeasureU32.bounded, holds_ok,
      core.CertifiedMeasurement.invoke_with_tape] using this

/-- **Exact semantics of the installed function**, for every supported
`numerator`: the truth with probability `n/256`, the flipped bit with
probability `(256 - n)/256`, never an error, panic or divergence. -/
theorem rr_distribution (n : Std.U8) (hn : 128 ≤ n.val) :
    ∃ m, make_randomized_response_bool_certified n = .ok (.Ok m) ∧ ∀ x : Bool,
      tapeProb (fun t => core.CertifiedMeasurement.invoke_with_tape DomI MetI MeaI rrF rrP m x t)
          (.ok (.Ok x)) = n.val / 256 ∧
      tapeProb (fun t => core.CertifiedMeasurement.invoke_with_tape DomI MetI MeaI rrF rrP m x t)
          (.ok (.Ok (!x))) = (256 - n.val : ℕ) / 256 := by
  have hlt : ¬ n < 128#u8 := by simp [UScalar.lt_equiv]; omega
  obtain ⟨e, he_eq, -⟩ := spec_exists_ok (rr_epsilon_spec n hn)
  refine ⟨⟨(), (), (), n, e⟩, ?_, fun x => ?_⟩
  · simp [make_randomized_response_bool_certified, hlt, he_eq, core.CertifiedMeasurement.new]
  · have hinv : (fun t => core.CertifiedMeasurement.invoke_with_tape DomI MetI MeaI rrF rrP
        ⟨(), (), (), n, e⟩ x t) = fun t => rrF.call n (x, t) := rfl
    rw [hinv]
    unfold tapeProb
    rw [tapeCount_rr, tapeCount_rr, card_u8]
    cases x <;> simp [RustM.ok.injEq]

end OpenDPHax
