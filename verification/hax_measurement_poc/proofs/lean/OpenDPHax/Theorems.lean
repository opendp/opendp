/-
End-to-end statements about the extracted Rust code.

Everything here is derived from the Hax-generated `Spec`s (i.e. from the
verified Rust contracts), plus unfolding of extracted definitions. The final
results are the theorems in the "Main results" section; `#print axioms`
for each is in `OpenDPHax/Axioms.lean`.
-/
import extraction.opendp_hax_poc

open Std.Do
open OpenDPHax
open opendp_hax_poc.core
open opendp_hax_poc.measurements.randomized_response

/-! ## From Hax `Spec`s to plain statements -/

theorem RustM.exists_ok_of_triple {α : Type} {P : Prop} {x : RustM α} {Q : α → Prop}
    (h : ⦃⌜P⌝⦄ x ⦃⇓ r => ⌜Q r⌝⦄) (hP : P) : ∃ v, x = RustM.ok v ∧ Q v := by
  cases x with
  | ok v => exact ⟨v, rfl, by simpa [Triple, WP.wp, hP] using h⟩
  | fail e => simp [Triple, WP.wp, throw, throwThe, MonadExceptOf.throw, ExceptT.run, Id.run, hP] at h
  | div => simp [Triple, WP.wp, hP] at h

/-- A verified Hax contract with a trivially true precondition yields a
successful run whose result satisfies the postcondition. -/
theorem Spec.exists_ok {α : Type} {req : RustM Prop} {ens : α → RustM Prop} {f : RustM α}
    (s : Spec req ens f) (hreq : req = pure True) :
    ∃ v, f = RustM.ok v ∧ Holds (ens v) := by
  have hval : s.pureRequires.val := by
    obtain ⟨r, hr, hrp⟩ := RustM.exists_ok_of_triple s.pureRequires.property trivial
    rw [hreq] at hr
    cases hr
    exact hrp ▸ trivial
  obtain ⟨v, hv, hq⟩ := RustM.exists_ok_of_triple s.contract hval
  obtain ⟨r, hr, hrq⟩ := RustM.exists_ok_of_triple (s.pureEnsures.property hval v) trivial
  exact ⟨v, hv, r, hr, hrq ▸ hq⟩

/-! ## Main results -/

abbrev RRMeasurement := Measurement AtomDomainBool Bool DiscreteDistance MaxDivergence

/-- **Constructor verification.** `make_randomized_response_bool()` returns a
measurement, and the Rust ghost predicate `Measurement::valid` holds for the
domain, function, metric, measure and privacy map that it actually installs.
Derived from the Hax `Spec` of `make_randomized_response_bool`, whose proof
discharges `Measurement::new`'s generic precondition. -/
theorem make_randomized_response_bool_valid :
    ∃ m : RRMeasurement, make_randomized_response_bool ⟨⟩ = RustM.ok m ∧
      MeasurementValid
        (Domain.member _ m.input_domain)
        (Metric.close _ _ m.input_metric)
        (fun x y d => Measure.bounded _ _ _ m.output_measure m.function.function x y d)
        m.privacy_map.map := by
  obtain ⟨m, hm, h⟩ := Spec.exists_ok (make_randomized_response_bool.spec ⟨⟩) rfl
  exact ⟨m, hm, by simpa [Impl_3.valid, measurement_valid] using h⟩

/-- **Invocation preserves the verified semantics.** The guarantee, stated
through the public `invoke` and `map` methods of the returned measurement:
for neighbouring inputs, the output distributions of `invoke` (over a uniform
tape) are within the max-divergence reported by `map`. -/
theorem make_randomized_response_bool_private :
    ∃ m : RRMeasurement, make_randomized_response_bool ⟨⟩ = RustM.ok m ∧
      ∀ (x y : Bool) (d_in d_out : u32),
        (x = y ∨ 1 ≤ d_in.toNat) →
        Impl_3.map _ _ _ _ m d_in = RustM.ok d_out →
        MaxDivLe (Impl_3.invoke _ _ _ _ m x) (Impl_3.invoke _ _ _ _ m y) d_out.toNat := by
  obtain ⟨m, hm, hv⟩ := make_randomized_response_bool_valid
  refine ⟨m, hm, fun x y d_in d_out hxy hmap => ?_⟩
  have h := hv x y d_in d_out rfl rfl (by simpa [Metric.close] using hxy) hmap
  simpa [Measure.bounded, Impl_3.invoke] using h

/-- **Function semantics.** `invoke` on the returned measurement reports the
true bit with probability exactly 3/4 and the flipped bit with probability 1/4,
and never fails. -/
theorem make_randomized_response_bool_distribution :
    ∃ m : RRMeasurement, make_randomized_response_bool ⟨⟩ = RustM.ok m ∧
      ∀ x : Bool,
        tapeProb (Impl_3.invoke _ _ _ _ m x) (RustM.ok x) = 3 / 4 ∧
        tapeProb (Impl_3.invoke _ _ _ _ m x) (RustM.ok (!x)) = 1 / 4 := by
  refine ⟨_, rfl, fun x => ?_⟩
  have hinv : Impl_3.invoke _ _ _ _
      (Measurement.mk AtomDomainBool.mk ⟨rr_function⟩ DiscreteDistance.mk MaxDivergence.mk
        ⟨rr_privacy_map⟩ : RRMeasurement) x = rrSpec x := by
    funext r; simp [Impl_3.invoke, rr_function, rrSpec, rust_primitives.cmp.lt]
  rw [hinv]
  unfold tapeProb
  rw [tapeCount_rrSpec, tapeCount_rrSpec, card_u8]
  cases x <;> norm_num

/-! ## The mutated obligations are false, not merely unproved

These show that the two required mutations (leak the input; report zero
privacy loss) violate `MeasurementValid` itself, so no proof can exist. -/

/-- The discrete-distance closeness relation and max-divergence bound, as
the extracted `DiscreteDistance` / `MaxDivergence` instances define them. -/
theorem rr_instances_unfold (f : Bool → u8 → RustM Bool) (x y : Bool) (d : u32) :
    Metric.close DiscreteDistance Bool DiscreteDistance.mk x y d = pure (x = y ∨ 1 ≤ d.toNat) ∧
    Measure.bounded MaxDivergence Bool Bool MaxDivergence.mk f x y d =
      pure (MaxDivLe (f x) (f y) d.toNat) := ⟨rfl, rfl⟩

/-- Mutation 1: installing a function that discloses its input is invalid for
every privacy map that returns any finite loss at distance 1. -/
theorem leak_invalid (map : u32 → RustM u32) (d_out : u32) (hmap : map 1 = RustM.ok d_out) :
    ¬ MeasurementValid
        (Domain.member AtomDomainBool AtomDomainBool.mk)
        (Metric.close DiscreteDistance Bool DiscreteDistance.mk)
        (fun x y d => Measure.bounded MaxDivergence Bool Bool MaxDivergence.mk
          (fun x _ => pure x) x y d)
        map := by
  intro hv
  have h := hv true false 1 d_out rfl rfl (by simp [Metric.close]) hmap
  simp only [Measure.bounded, holds_pure] at h
  have h1 := h (RustM.ok true)
  unfold tapeProb tapeCount at h1
  norm_num [pure] at h1

/-- Mutation 2: installing a privacy map that always reports zero loss. -/
theorem zero_map_invalid :
    ¬ MeasurementValid
        (Domain.member AtomDomainBool AtomDomainBool.mk)
        (Metric.close DiscreteDistance Bool DiscreteDistance.mk)
        (fun x y d => Measure.bounded MaxDivergence Bool Bool MaxDivergence.mk rrSpec x y d)
        (fun _ => pure 0) := by
  intro hv
  have h := hv true false 1 0 rfl rfl (by simp [Metric.close]) rfl
  simp only [Measure.bounded, holds_pure] at h
  have h1 := h (RustM.ok true)
  unfold tapeProb at h1
  rw [tapeCount_rrSpec, tapeCount_rrSpec] at h1
  norm_num at h1
