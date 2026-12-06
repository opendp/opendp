/-
Proofs about `certified.rs`:

* `CertifiedMeasurement::new`: its hax specification, proved once for every domain, metric,
  measure, tape type and pair of closures;
* `UniformTape for u64`: the tape with index `i` is `i`;
* `CertifiedMetric for DiscreteDistance`: `close` on booleans.
-/
module
public import Opendp
@[expose] public section

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do

namespace opendp

/-- If the generic obligation (`measurement_valid`) holds for the arguments, `new` returns
a measurement whose `valid()` holds: its installed components are exactly the arguments. -/
theorem core.certified.CertifiedMeasurement.new.spec.proof
    {DI MI MO : Type _} {TO T : Type} {F P : Type _}
    {Clause0_Carrier : Type} {Clause2_Clause0_Distance Clause3_Clause0_Distance : Type}
    (DomainInst : core.Domain DI Clause0_Carrier)
    (EqInst : core.cmp.PartialEq Clause0_Carrier Clause0_Carrier)
    (MetricInst : core.certified.CertifiedMetric MI Clause2_Clause0_Distance)
    (MeasureInst : core.certified.CertifiedMeasure MO Clause3_Clause0_Distance)
    (TapeInst : core.certified.UniformTape T)
    (FInst : core.ops.function.Fn F (Clause0_Carrier × T) (core.result.Result TO error.Error))
    (PInst : core.ops.function.Fn P Clause2_Clause0_Distance
      (core.result.Result Clause3_Clause0_Distance error.Error))
    (input_domain : DI) (input_metric : MI) (output_measure : MO) (function : F)
    (privacy_map : P) :
    core.certified.CertifiedMeasurement.new.spec DomainInst EqInst MetricInst MeasureInst
      TapeInst FInst PInst input_domain input_metric output_measure function privacy_map := by
  intro hpre
  unfold core.certified.CertifiedMeasurement.new
  rw [triple_iff_exists_ok]
  refine ⟨_, rfl, ?_⟩
  simpa [core.certified.CertifiedMeasurement.new.post, core.certified.CertifiedMeasurement.valid,
    core.certified.CertifiedMeasurement.new.pre] using hpre

end opendp

namespace OpenDP

open opendp

/-- `u64` as a `UniformTape`. -/
abbrev TapeU64 := U64.Insts.OpendpCoreCertifiedUniformTape

/-- The `u64` tape with index `i < 2^64` has value `i`. -/
theorem tapeAt_u64 (i : ℕ) (hi : i < 2 ^ 64) :
    ∃ t : Std.U64, tapeAt TapeU64 i = .ok t ∧ t.val = i := by
  refine ⟨_, rfl, ?_⟩
  simp only [UScalar.cast_val_eq, UScalarTy.numBits]
  show (BitVec.ofNat 128 i).toNat % 2 ^ 64 = i
  rw [BitVec.toNat_ofNat]; omega

theorem tapeBits_u64 : TapeU64.BITS = .ok 64#u32 := by
  simp [U64.Insts.OpendpCoreCertifiedUniformTape.BITS]

/-- `DiscreteDistance::close` on booleans: `x == y || d_in >= 1`. -/
theorem discrete_close_bool (x y : Bool) (d : Std.U32) :
    metrics.DiscreteDistance.Insts.OpendpCoreCertifiedCertifiedMetricU32.close
      core.Bool.Insts.CoreCmpPartialEqBool () x y d = .ok (x = y ∨ 1 ≤ d.val) := by
  simp only [metrics.DiscreteDistance.Insts.OpendpCoreCertifiedCertifiedMetricU32.close,
    core.Shared1A.Insts.CoreCmpPartialEqShared0B.eq, core.Bool.Insts.CoreCmpPartialEqBool, bind_ok]
  by_cases h : x = y
  · subst h; simp
  · have : (x == y) = false := by simpa using h
    simp only [this, Bool.false_eq_true, ↓reduceIte, h, false_or, RustM.ok.injEq]
    simp [ge_iff_le, UScalar.le_equiv]

end OpenDP
