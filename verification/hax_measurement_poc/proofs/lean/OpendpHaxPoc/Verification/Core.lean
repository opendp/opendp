/- Proof of the generic certified constructor's Rust contract. -/
import OpendpHaxPoc.Extraction

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do


namespace opendp_hax_poc

/-- `CertifiedMeasurement::new`: if the generic obligation holds for the
arguments, the returned measurement is valid (its installed components are
exactly the arguments). Proved once, for all `DI, MI, MO, TO, F, P`. -/
theorem core.CertifiedMeasurement.new.spec.proof {DI MI MO TO F P : Type _}
    {Clause0_Carrier : Type} {Clause1_Distance Clause2_Distance : Type _}
    (DomainInst : core.Domain DI Clause0_Carrier)
    (MetricInst : core.Metric MI Clause1_Distance)
    (MeasureInst : core.Measure MO Clause2_Distance)
    (FInst : core.ops.function.Fn F (Clause0_Carrier × Std.U8) (core.result.Result TO core.Error))
    (PInst : core.ops.function.Fn P Clause1_Distance (core.result.Result Clause2_Distance core.Error))
    (input_domain : DI) (input_metric : MI) (output_measure : MO) (function : F)
    (privacy_map : P) :
    core.CertifiedMeasurement.new.spec DomainInst MetricInst MeasureInst FInst PInst
      input_domain input_metric output_measure function privacy_map := by
  intro hpre
  unfold core.CertifiedMeasurement.new
  rw [triple_iff_exists_ok]
  refine ⟨_, rfl, ?_⟩
  simpa [core.CertifiedMeasurement.new.post, core.CertifiedMeasurement.valid] using hpre

end opendp_hax_poc
