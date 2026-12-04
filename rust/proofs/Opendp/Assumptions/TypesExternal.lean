-- [opendp]: external types.
-- Seeded by hax from Extraction/TypesExternal_Template.lean, then edited by hand.
-- Nothing here is postulated: every item is a definition or an uninterpreted `opaque` constant.
-- hax never modifies this file; after re-extraction, compare it against the
-- regenerated template to see what changed.
module
public import Aeneas
public import CoreModels
@[expose] public section
open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open RustM ControlFlow Error
open Std.Do
set_option linter.dupNamespace false
set_option linter.hashCommand false
set_option linter.unusedVariables false
set_option linter.style.whitespace false
set_option linter.style.setOption false
set_option linter.style.longLine false
set_option linter.internalConstructors false

/- You can set the `maxHeartbeats` value with the `-max-heartbeats` CLI option -/
set_option maxHeartbeats 1000000

/- You can set the `maxRecDepth` value with the `-max-recdepth` CLI option -/
set_option maxRecDepth 2048

/-- A binary64 value, represented by its IEEE 754 bit pattern.
Rust's `f64::to_bits`/`f64::from_bits` are bit-preserving bijections, so this loses nothing;
the numerical meaning of a pattern is `OpenDP.f64Val` (`Opendp/Binary64.lean`).
Lean equality on `F64` is bit equality, *not* IEEE `==`: the verified code never compares floats. -/
@[reducible] def F64 : Type := Std.U64

/-- [std::backtrace::Backtrace]: uninterpreted (it only appears in error values). -/
opaque std.backtrace.Backtrace : Type

/-- [opendp::traits::directed::soft_float::SoftFloat]: uninterpreted.
Its operations are uninterpreted too; the Lean theorem takes their directed-rounding
contract (`OpenDP.DirectedContract`) as a hypothesis. -/
opaque traits.directed.soft_float.SoftFloat : Type

/-- [opendp::core::Measurement]: uninterpreted. Its closures are `Arc<dyn Fn>`, which Aeneas does
not model; certified constructors are verified before erasure into it (`into_measurement`). -/
opaque core.Measurement (DI : Type _) (MI : Type _) (MO : Type _) (TO : Type _)
  (Clause0_Carrier : Type _) (Clause1_Distance : Type _) (Clause2_Distance : Type _) : Type

/-- [dashu_int::ubig::UBig]: an arbitrary-precision unsigned integer is a natural number.
Its operations are modelled exactly in `FunsExternal.lean` (Dashu itself is trusted). -/
@[reducible] def dashu_int.ubig.UBig : Type := Nat

/-- [dashu_int::ibig::IBig]: an arbitrary-precision integer is an integer. -/
@[reducible] def dashu_int.ibig.IBig : Type := Int

/-- [dashu_ratio::rbig::RBig]: an arbitrary-precision rational is a rational. Like Lean's `Rat`,
Dashu keeps it reduced with a positive denominator. -/
@[reducible] def dashu_ratio.rbig.RBig : Type := Rat

/-- [dashu_base::sign::Sign]. -/
inductive dashu_base.sign.Sign where
  | Positive
  | Negative
