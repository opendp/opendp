/-
`CertifiedMeasurement::new`: its hax specification, proved once for every domain, metric,
measure, tape type and pair of closures.
-/
module
public import RandomizedResponse.Extraction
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
