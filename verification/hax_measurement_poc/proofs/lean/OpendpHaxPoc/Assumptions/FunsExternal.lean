-- [opendp_hax_poc]: external functions.
-- Seeded by hax from Extraction/FunsExternal_Template.lean, then edited by hand:
-- the two opaque Rust ghost items get *definitions* here (nothing is postulated), which
-- give them their mathematical meaning (see OpendpHaxPoc/Semantics.lean).
-- hax never modifies this file; after re-extraction, compare it against the
-- regenerated template to see whether a signature changed.
module
public import Aeneas
public import CoreModels
public import OpendpHaxPoc.Extraction.Types
public import OpendpHaxPoc.Semantics
@[expose] public section
open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open RustM ControlFlow Error
open Std.Do
set_option linter.unusedVariables false
open opendp_hax_poc

/-- [opendp_hax_poc::core::measurement_valid]: the generic obligation,
`OpenDPHax.MeasurementValid` applied to the domain's `member`, the metric's
`close`, the measure's `bounded` on the installed function, and the
installed privacy map. -/
def core.measurement_valid
  {DI : Type _} {MI : Type _} {MO : Type _} {TO : Type _} {F : Type _} {P :
  Type _} {Clause0_Carrier : Type} {Clause1_Distance : Type _}
  {Clause2_Distance : Type _} (DomainInst : core.Domain DI Clause0_Carrier)
  (MetricInst : core.Metric MI Clause1_Distance) (MeasureInst : core.Measure MO
  Clause2_Distance)
  (FInst : core.ops.function.Fn F (Clause0_Carrier × Std.U8)
    (core.result.Result TO core.Error))
  (PInst : core.ops.function.Fn P Clause1_Distance
    (core.result.Result Clause2_Distance core.Error)) :
  DI → MI → MO → F → P → RustM hax_lib.prop.Prop :=
  fun input_domain input_metric output_measure function privacy_map =>
    ok (OpenDPHax.MeasurementValid
      (DomainInst.member input_domain)
      (fun x y d => MetricInst.close DomainInst.corecmpPartialEqInst input_metric x y d)
      (fun x y d => MeasureInst.bounded FInst output_measure function x y d)
      (PInst.call privacy_map))

/-- [opendp_hax_poc::core::{impl Measure<u32> for MaxDivergence}::bounded]:
the output distributions of `f` on `x` and `y`, over a uniform tape, are
within max-divergence `d`. -/
def core.MaxDivergence.Insts.Opendp_hax_pocCoreMeasureU32.bounded
  {TI : Type _} {TO : Type _} {F : Type _}
  (FInst : core.ops.function.Fn F (TI × Std.U8) (core.result.Result TO core.Error)) :
  core.MaxDivergence → F → TI → TI → Std.U32 → RustM hax_lib.prop.Prop :=
  fun _ f x y d =>
    ok (OpenDPHax.MaxDivLe (fun t => FInst.call f (x, t)) (fun t => FInst.call f (y, t)) d.val)
