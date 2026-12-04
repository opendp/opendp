-- [opendp]: external functions.
-- Seeded by hax from Extraction/FunsExternal_Template.lean, then edited by hand.
-- Nothing here is postulated: each item is a definition, or an uninterpreted `opaque`
-- constant whose behavior no proof can assume.
-- hax never modifies this file; after re-extraction, compare it against the
-- regenerated template to see what changed.
module
public import Aeneas
public import CoreModels
public import Opendp.Extraction.Types
public import Opendp.Privacy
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
open opendp

/-- [core::f64::{f64}::to_bits]: the identity on the bit pattern (see `F64`). -/
def core.f64.F64.to_bits (x : F64) : RustM Std.U64 := ok x

/-- [core::f64::{f64}::from_bits]: the identity on the bit pattern (see `F64`). -/
def core.f64.F64.from_bits (b : Std.U64) : RustM F64 := ok b

/-- [std::backtrace::Backtrace::capture]: uninterpreted. -/
opaque std.backtrace.Backtrace.capture : RustM std.backtrace.Backtrace

/-- [core::fmt::Arguments::from_str]: missing from hax-lean's CoreModels (Aeneas defines it
in its own `core` namespace, which extracted code does not open). Modeled like CoreModels'
`fmt::Arguments::new`: `Arguments` is `Unit`. -/
def CoreModels.core.fmt.Arguments.from_str (_ : Str) : RustM CoreModels.core.fmt.Arguments := ok ()

/-- [alloc::fmt::format]: uninterpreted. -/
opaque alloc.fmt.format : core.fmt.Arguments → RustM String

/-- [opendp::core::certified::{impl opendp::core::certified::UniformTape for u64}::sample]:
    Source: 'src/core/certified.rs', lines 52:4-54:5
    Visibility: public -/
opaque U64.Insts.OpendpCoreCertifiedUniformTape.sample
  : RustM (core.result.Result Std.U64 error.Error)

/-- [opendp::metrics::{impl core::fmt::Debug for opendp::metrics::DiscreteDistance}::fmt]:
    Source: 'src/metrics/mod.rs', lines 551:4-553:5
    Visibility: public -/
opaque metrics.DiscreteDistance.Insts.CoreFmtDebug.fmt
  :
  metrics.DiscreteDistance → core.fmt.Formatter → RustM
    ((core.result.Result Unit core.fmt.Error) × core.fmt.Formatter)

/-- [opendp::measures::{impl core::fmt::Debug for opendp::measures::MaxDivergence}::fmt]:
    Source: 'src/measures/mod.rs', lines 35:25-35:30
    Visibility: public -/
opaque measures.MaxDivergence.Insts.CoreFmtDebug.fmt
  :
  measures.MaxDivergence → core.fmt.Formatter → RustM ((core.result.Result
    Unit core.fmt.Error) × core.fmt.Formatter)

/-- [opendp::core::certified::{impl CertifiedMeasure<f64> for MaxDivergence}::bounded]:
the output distributions of `f(x, ·)` and `f(y, ·)` over a uniform tape are within
max-divergence `d`, read as an extended real (`OpenDP.MaxDivF64`). -/
def
  measures.MaxDivergence.Insts.OpendpCoreCertifiedCertifiedMeasureF64.bounded
  {TI : Type} {TO : Type} {T : Type} {F : Type _} (UniformTapeInst :
  core.certified.UniformTape T)
  (FInst : core.ops.function.Fn F
  (TI × T) (core.result.Result TO error.Error)) :
  measures.MaxDivergence → F → TI → TI → F64 → RustM
    hax_lib.prop.Prop :=
  fun _ f x y d => ok (OpenDP.MaxDivF64 UniformTapeInst (fun a t => FInst.call f (a, t)) x y d)


/-- [opendp::domains::{impl core::fmt::Debug for opendp::domains::AtomDomain<T>}::fmt]:
    Source: 'src/domains/mod.rs', lines 91:4-99:5
    Visibility: public -/
opaque domains.AtomDomain.Insts.CoreFmtDebug.fmt
  {T : Type _} (traitsoperationsCheckAtomInst : traits.operations.CheckAtom T)
  :
  domains.AtomDomain T → core.fmt.Formatter → RustM ((core.result.Result
    Unit core.fmt.Error) × core.fmt.Formatter)

/-- [opendp::traits::directed::soft_float::{impl opendp::traits::directed::scalar::DirectedTranscendental for opendp::traits::directed::soft_float::SoftFloat}::ln_1p_round]:
    Source: 'src/traits/directed/soft_float.rs', lines 216:4-227:5
    Visibility: public -/
opaque
  traits.directed.soft_float.SoftFloat.Insts.OpendpTraitsDirectedScalarDirectedTranscendental.ln_1p_round
  :
  traits.directed.soft_float.SoftFloat → traits.directed.Direction → RustM
    (core.result.Result traits.directed.soft_float.SoftFloat error.Error)

/-- [opendp::traits::directed::soft_float::{impl opendp::traits::directed::scalar::DirectedTranscendental for opendp::traits::directed::soft_float::SoftFloat}::ln_round]:
    Source: 'src/traits/directed/soft_float.rs', lines 206:4-214:5
    Visibility: public -/
opaque
  traits.directed.soft_float.SoftFloat.Insts.OpendpTraitsDirectedScalarDirectedTranscendental.ln_round
  :
  traits.directed.soft_float.SoftFloat → traits.directed.Direction → RustM
    (core.result.Result traits.directed.soft_float.SoftFloat error.Error)

/-- [opendp::traits::directed::soft_float::{impl opendp::traits::directed::scalar::DirectedTranscendental for opendp::traits::directed::soft_float::SoftFloat}::exp_m1_round]:
    Source: 'src/traits/directed/soft_float.rs', lines 202:4-204:5
    Visibility: public -/
opaque
  traits.directed.soft_float.SoftFloat.Insts.OpendpTraitsDirectedScalarDirectedTranscendental.exp_m1_round
  :
  traits.directed.soft_float.SoftFloat → traits.directed.Direction → RustM
    (core.result.Result traits.directed.soft_float.SoftFloat error.Error)

/-- [opendp::traits::directed::soft_float::{impl opendp::traits::directed::scalar::DirectedTranscendental for opendp::traits::directed::soft_float::SoftFloat}::exp_round]:
    Source: 'src/traits/directed/soft_float.rs', lines 198:4-200:5
    Visibility: public -/
opaque
  traits.directed.soft_float.SoftFloat.Insts.OpendpTraitsDirectedScalarDirectedTranscendental.exp_round
  :
  traits.directed.soft_float.SoftFloat → traits.directed.Direction → RustM
    (core.result.Result traits.directed.soft_float.SoftFloat error.Error)

/-- [opendp::traits::directed::soft_float::{impl opendp::traits::directed::scalar::DirectedScalar for opendp::traits::directed::soft_float::SoftFloat}::abs]:
    Source: 'src/traits/directed/soft_float.rs', lines 190:4-194:5
    Visibility: public -/
opaque
  traits.directed.soft_float.SoftFloat.Insts.OpendpTraitsDirectedScalarDirectedScalar.abs
  :
  traits.directed.soft_float.SoftFloat → RustM
    traits.directed.soft_float.SoftFloat

/-- [opendp::traits::directed::soft_float::{impl opendp::traits::directed::scalar::DirectedScalar for opendp::traits::directed::soft_float::SoftFloat}::sqrt_round]:
    Source: 'src/traits/directed/soft_float.rs', lines 175:4-188:5
    Visibility: public -/
opaque
  traits.directed.soft_float.SoftFloat.Insts.OpendpTraitsDirectedScalarDirectedScalar.sqrt_round
  :
  traits.directed.soft_float.SoftFloat → traits.directed.Direction → RustM
    (core.result.Result traits.directed.soft_float.SoftFloat error.Error)

/-- [opendp::traits::directed::soft_float::{impl opendp::traits::directed::scalar::DirectedScalar for opendp::traits::directed::soft_float::SoftFloat}::div_round]:
    Source: 'src/traits/directed/soft_float.rs', lines 151:4-173:5
    Visibility: public -/
opaque
  traits.directed.soft_float.SoftFloat.Insts.OpendpTraitsDirectedScalarDirectedScalar.div_round
  :
  traits.directed.soft_float.SoftFloat → traits.directed.soft_float.SoftFloat
    → traits.directed.Direction → RustM (core.result.Result
    traits.directed.soft_float.SoftFloat error.Error)

/-- [opendp::traits::directed::soft_float::{impl opendp::traits::directed::scalar::DirectedScalar for opendp::traits::directed::soft_float::SoftFloat}::mul_round]:
    Source: 'src/traits/directed/soft_float.rs', lines 136:4-149:5
    Visibility: public -/
opaque
  traits.directed.soft_float.SoftFloat.Insts.OpendpTraitsDirectedScalarDirectedScalar.mul_round
  :
  traits.directed.soft_float.SoftFloat → traits.directed.soft_float.SoftFloat
    → traits.directed.Direction → RustM (core.result.Result
    traits.directed.soft_float.SoftFloat error.Error)

/-- [opendp::traits::directed::soft_float::{impl opendp::traits::directed::scalar::DirectedScalar for opendp::traits::directed::soft_float::SoftFloat}::sub_round]:
    Source: 'src/traits/directed/soft_float.rs', lines 132:4-134:5
    Visibility: public -/
opaque
  traits.directed.soft_float.SoftFloat.Insts.OpendpTraitsDirectedScalarDirectedScalar.sub_round
  :
  traits.directed.soft_float.SoftFloat → traits.directed.soft_float.SoftFloat
    → traits.directed.Direction → RustM (core.result.Result
    traits.directed.soft_float.SoftFloat error.Error)

/-- [opendp::traits::directed::soft_float::{impl opendp::traits::directed::scalar::DirectedScalar for opendp::traits::directed::soft_float::SoftFloat}::add_round]:
    Source: 'src/traits/directed/soft_float.rs', lines 105:4-130:5
    Visibility: public -/
opaque
  traits.directed.soft_float.SoftFloat.Insts.OpendpTraitsDirectedScalarDirectedScalar.add_round
  :
  traits.directed.soft_float.SoftFloat → traits.directed.soft_float.SoftFloat
    → traits.directed.Direction → RustM (core.result.Result
    traits.directed.soft_float.SoftFloat error.Error)

/-- [opendp::traits::directed::soft_float::{impl opendp::traits::directed::scalar::DirectedScalar for opendp::traits::directed::soft_float::SoftFloat}::to_f64]:
    Source: 'src/traits/directed/soft_float.rs', lines 88:4-103:5
    Visibility: public -/
opaque
  traits.directed.soft_float.SoftFloat.Insts.OpendpTraitsDirectedScalarDirectedScalar.to_f64
  :
  traits.directed.soft_float.SoftFloat → traits.directed.Direction → RustM
    (core.result.Result F64 error.Error)

/-- [opendp::traits::directed::soft_float::{impl opendp::traits::directed::scalar::DirectedScalar for opendp::traits::directed::soft_float::SoftFloat}::exact]:
    Source: 'src/traits/directed/soft_float.rs', lines 81:4-86:5
    Visibility: public -/
opaque
  traits.directed.soft_float.SoftFloat.Insts.OpendpTraitsDirectedScalarDirectedScalar.exact
  :
  F64 → RustM (core.result.Result traits.directed.soft_float.SoftFloat
    error.Error)

/-- [opendp::traits::directed::soft_float::{impl core::ops::arith::Neg<opendp::traits::directed::soft_float::SoftFloat> for opendp::traits::directed::soft_float::SoftFloat}::neg]:
    Source: 'src/traits/directed/soft_float.rs', lines 38:4-40:5
    Visibility: public -/
opaque traits.directed.soft_float.SoftFloat.Insts.CoreOpsArithNegSoftFloat.neg
  :
  traits.directed.soft_float.SoftFloat → RustM
    traits.directed.soft_float.SoftFloat

/-- [opendp::traits::directed::soft_float::{impl core::cmp::Ord for opendp::traits::directed::soft_float::SoftFloat}::cmp]:
    Source: 'src/traits/directed/soft_float.rs', lines 21:43-21:46
    Visibility: public -/
opaque traits.directed.soft_float.SoftFloat.Insts.CoreCmpOrd.cmp
  :
  traits.directed.soft_float.SoftFloat → traits.directed.soft_float.SoftFloat
    → RustM core.cmp.Ordering

/-- [opendp::traits::directed::soft_float::{impl core::cmp::PartialOrd<opendp::traits::directed::soft_float::SoftFloat> for opendp::traits::directed::soft_float::SoftFloat}::partial_cmp]:
    Source: 'src/traits/directed/soft_float.rs', lines 21:31-21:41
    Visibility: public -/
opaque
  traits.directed.soft_float.SoftFloat.Insts.CoreCmpPartialOrdSoftFloat.partial_cmp
  :
  traits.directed.soft_float.SoftFloat → traits.directed.soft_float.SoftFloat
    → RustM (core.option.Option core.cmp.Ordering)

/-- [opendp::traits::directed::soft_float::{impl core::cmp::PartialEq<opendp::traits::directed::soft_float::SoftFloat> for opendp::traits::directed::soft_float::SoftFloat}::eq]:
    Source: 'src/traits/directed/soft_float.rs', lines 21:16-21:25
    Visibility: public -/
opaque traits.directed.soft_float.SoftFloat.Insts.CoreCmpPartialEqSoftFloat.eq
  :
  traits.directed.soft_float.SoftFloat → traits.directed.soft_float.SoftFloat
    → RustM Bool

/-- [opendp::traits::directed::soft_float::{impl core::clone::Clone for opendp::traits::directed::soft_float::SoftFloat}::clone]:
    Source: 'src/traits/directed/soft_float.rs', lines 21:9-21:14
    Visibility: public -/
opaque traits.directed.soft_float.SoftFloat.Insts.CoreCloneClone.clone
  :
  traits.directed.soft_float.SoftFloat → RustM
    traits.directed.soft_float.SoftFloat

/-- [opendp::core::certified::measurement_valid]: `OpenDP.MeasurementValid` applied to
the domain's `member`, the metric's `close`, the measure's `bounded` on the installed
function, and the installed privacy map. -/
def core.certified.measurement_valid
  {DI : Type _} {MI : Type _} {MO : Type _} {TO : Type} {T : Type} {F :
  Type _} {P : Type _} {Clause0_Carrier : Type} {Clause2_Clause0_Distance :
  Type} {Clause3_Clause0_Distance : Type} (DomainInst : core.Domain DI
  Clause0_Carrier) (corecmpPartialEqInst : core.cmp.PartialEq Clause0_Carrier
  Clause0_Carrier) (CertifiedMetricInst : core.certified.CertifiedMetric MI
  Clause2_Clause0_Distance) (CertifiedMeasureInst :
  core.certified.CertifiedMeasure MO Clause3_Clause0_Distance) (UniformTapeInst
  : core.certified.UniformTape T)
  (FInst : core.ops.function.Fn F (Clause0_Carrier × T) (core.result.Result TO
  error.Error))
  (PInst : core.ops.function.Fn P Clause2_Clause0_Distance (core.result.Result
  Clause3_Clause0_Distance error.Error)) :
  DI → MI → MO → F → P → RustM hax_lib.prop.Prop :=
  fun input_domain input_metric output_measure function privacy_map =>
    ok (OpenDP.MeasurementValid
      (DomainInst.member input_domain)
      (fun x y d => CertifiedMetricInst.close corecmpPartialEqInst input_metric x y d)
      (fun x y d => CertifiedMeasureInst.bounded UniformTapeInst FInst output_measure function x y d)
      (PInst.call privacy_map))


/-- [opendp::domains::{impl core::clone::Clone for opendp::domains::AtomDomain<T>}::clone]:
    Source: 'src/domains/mod.rs', lines 84:9-84:14
    Visibility: public -/
opaque domains.AtomDomain.Insts.CoreCloneClone.clone
  {T : Type _} (corecloneCloneInst : core.clone.Clone T)
  (traitsoperationsCheckAtomInst : traits.operations.CheckAtom T) :
  domains.AtomDomain T → RustM (domains.AtomDomain T)

/-- [opendp::domains::{impl core::cmp::PartialEq<opendp::domains::AtomDomain<T>> for opendp::domains::AtomDomain<T>}::eq]:
    Source: 'src/domains/mod.rs', lines 84:16-84:25
    Visibility: public -/
opaque domains.AtomDomain.Insts.CoreCmpPartialEqAtomDomain.eq
  {T : Type _} (corecmpPartialEqInst : core.cmp.PartialEq T T)
  (traitsoperationsCheckAtomInst : traits.operations.CheckAtom T) :
  domains.AtomDomain T → domains.AtomDomain T → RustM Bool

/-- [opendp::domains::{impl core::clone::Clone for opendp::domains::Bounds<T>}::clone]:
    Source: 'src/domains/mod.rs', lines 203:9-203:14
    Visibility: public -/
opaque domains.Bounds.Insts.CoreCloneClone.clone
  {T : Type _} (corecloneCloneInst : core.clone.Clone T) :
  domains.Bounds T → RustM (domains.Bounds T)

/-- [opendp::core::certified::CertifiedMeasurement::into_measurement]: uninterpreted (trusted
erasure, see `proofs/README.md`). -/
opaque core.certified.CertifiedMeasurement.into_measurement
  {DI : Type _} {MI : Type _} {MO : Type _} {TO : Type _} {T : Type _} {F :
  Type _} {P : Type _} {Clause0_Carrier : Type _} {Clause2_Clause0_Distance :
  Type _} {Clause3_Clause0_Distance : Type _} (DomainInst : core.Domain DI
  Clause0_Carrier) (corecmpPartialEqInst : core.cmp.PartialEq Clause0_Carrier
  Clause0_Carrier) (CertifiedMetricInst : core.certified.CertifiedMetric MI
  Clause2_Clause0_Distance) (CertifiedMeasureInst :
  core.certified.CertifiedMeasure MO Clause3_Clause0_Distance) (UniformTapeInst
  : core.certified.UniformTape T)
  (FInst : core.ops.function.Fn F (Clause0_Carrier × T) (core.result.Result TO error.Error))
  (PInst : core.ops.function.Fn P Clause2_Clause0_Distance
    (core.result.Result Clause3_Clause0_Distance error.Error))
  (MetricSpacePairInst : core.MetricSpace (DI × MI)) :
  core.certified.CertifiedMeasurement DI MI MO T F P → RustM
    (core.result.Result (core.Measurement DI MI MO TO Clause0_Carrier
    Clause2_Clause0_Distance Clause3_Clause0_Distance) error.Error)

/-! ## Dashu `UBig` as `ℕ`

Each operation is its exact mathematical counterpart. Where Lean's `ℕ` is total and Rust panics
(division by zero, subtraction underflow), the model fails instead. -/

/-- The big-endian value of a byte string. -/
def OpenDP.beValue (bytes : List Std.U8) : Nat := bytes.foldl (fun acc b => acc * 256 + b.val) 0

/-- [dashu_int::convert::{UBig}::from_be_bytes]. -/
def dashu_int.convert.UBig.from_be_bytes (bytes : Slice Std.U8) : RustM dashu_int.ubig.UBig :=
  ok (OpenDP.beValue bytes.val)

/-- [dashu_base::bit::BitTest::bit_len for UBig]: the number of bits, `0` for `0`. -/
def dashu_int.ubig.UBig.Insts.Dashu_baseBitBitTest.bit_len (n : dashu_int.ubig.UBig) :
    RustM Std.Usize :=
  if h : Nat.size n < 2 ^ UScalarTy.Usize.numBits then ok (UScalar.ofNatCore (Nat.size n) h)
  else fail .panic

/-- `UBig % UBig`: panics on division by zero. -/
def OpenDP.ubigRem (n m : dashu_int.ubig.UBig) : RustM dashu_int.ubig.UBig :=
  if m = 0 then fail .panic else ok (n % m)

/-- `UBig - UBig`: panics on underflow. -/
def OpenDP.ubigSub (n m : dashu_int.ubig.UBig) : RustM dashu_int.ubig.UBig :=
  if m ≤ n then ok (n - m) else fail .panic

/-- [`impl Rem<&UBig> for UBig`]. -/
def dashu_int.ubig.UBig.Insts.CoreOpsArithRemSharedRUBigUBig.rem := OpenDP.ubigRem
/-- [`impl Rem<&UBig> for &UBig`]. -/
def dashu_int.SharedLUBig.Insts.CoreOpsArithRemSharedRUBigUBig.rem := OpenDP.ubigRem
/-- [`impl Sub<&UBig> for &UBig`]. -/
def dashu_int.SharedLUBig.Insts.CoreOpsArithSubUBigUBig.sub := OpenDP.ubigSub

/-- [`impl PartialOrd for UBig`]: the order of `ℕ`. -/
def dashu_int.ubig.UBig.Insts.CoreCmpPartialOrdUBig :
    core.cmp.PartialOrd dashu_int.ubig.UBig dashu_int.ubig.UBig where
  PartialEqInst := { eq := fun a b => ok (decide (a = b)), ne := fun a b => ok (decide (a ≠ b)) }
  partial_cmp := fun a b => ok (.Some (if a < b then .Less else if a = b then .Equal else .Greater))
  lt := fun a b => ok (decide (a < b))
  le := fun a b => ok (decide (a ≤ b))
  gt := fun a b => ok (decide (b < a))
  ge := fun a b => ok (decide (b ≤ a))

/-- [opendp::traits::samplers::{impl Entropy for SystemEntropy}::fill_bytes]: the system entropy
source, uninterpreted. Its trusted behaviour (each byte uniform and independent, or an `Err`
independent of the data) is the entropy assumption; the laws of `Opendp/Sampling.lean` model it by
`entropy` with `uniformByte`. -/
opaque traits.samplers.SystemEntropy.Insts.OpendpTraitsSamplersEntropy.fill_bytes :
  traits.samplers.SystemEntropy → Slice Std.U8 →
    RustM ((core.result.Result Unit error.Error) × traits.samplers.SystemEntropy × (Slice Std.U8))

/-- [dashu_ratio::rbig::RBig::into_parts]: the numerator and the (positive) denominator of the
reduced fraction. -/
def dashu_ratio.rbig.RBig.into_parts (q : dashu_ratio.rbig.RBig) :
    RustM (dashu_int.ibig.IBig × dashu_int.ubig.UBig) :=
  ok (q.num, q.den)

/-- [dashu_int::ibig::IBig::into_parts]: the sign (zero is positive) and the magnitude. -/
def dashu_int.ibig.IBig.into_parts (z : dashu_int.ibig.IBig) :
    RustM (dashu_base.sign.Sign × dashu_int.ubig.UBig) :=
  ok (if z < 0 then .Negative else .Positive, z.natAbs)

/-- [`UBig::ONE`]. -/
def dashu_int.ubig.UBig.ONE : RustM dashu_int.ubig.UBig := ok 1

/-- [`impl AddAssign for UBig`]: addition (returns the new value). -/
def dashu_int.ubig.UBig.Insts.CoreOpsArithAddAssignUBig.add_assign (a b : dashu_int.ubig.UBig) :
    RustM dashu_int.ubig.UBig := ok (a + b)

/-- [`impl Rem<u8> for UBig`]: the remainder, as a `u8`; panics on division by zero. -/
def dashu_int.ubig.UBig.Insts.CoreOpsArithRemU8U8.rem (a : dashu_int.ubig.UBig) (m : Std.U8) :
    RustM Std.U8 :=
  if h : m.val = 0 then fail .panic
  else ok (UScalar.ofNatCore (a % m.val)
    (lt_of_lt_of_le (Nat.mod_lt a (Nat.pos_of_ne_zero h)) (le_of_lt m.bv.isLt)))

/-- [`RBig::ONE`]. -/
def dashu_ratio.rbig.RBig.ONE : RustM dashu_ratio.rbig.RBig := ok 1

/-- [`impl Clone for RBig`]. -/
def dashu_ratio.rbig.RBig.Insts.CoreCloneClone.clone (q : dashu_ratio.rbig.RBig) :
    RustM dashu_ratio.rbig.RBig := ok q

/-- [`impl Div<&UBig> for RBig`]: division; panics on division by zero. -/
def dashu_ratio.rbig.RBig.Insts.CoreOpsArithDivSharedRUBigRBig.div (q : dashu_ratio.rbig.RBig)
    (k : dashu_int.ubig.UBig) : RustM dashu_ratio.rbig.RBig :=
  if k = 0 then fail .panic else ok (q / (k : ℚ))

/-- [`impl SubAssign for RBig`]: subtraction (returns the new value). -/
def dashu_ratio.rbig.RBig.Insts.CoreOpsArithSubAssignRBig.sub_assign (a b : dashu_ratio.rbig.RBig) :
    RustM dashu_ratio.rbig.RBig := ok (a - b)

/-- [`impl From<i32> for RBig`]. -/
def dashu_ratio.rbig.RBig.Insts.CoreConvertFromI32 : core.convert.From dashu_ratio.rbig.RBig Std.I32 where
  «from» := fun i => ok (i.val : ℚ)

/-- [`impl PartialOrd for RBig`]: the order of `ℚ`. -/
def dashu_ratio.rbig.RBig.Insts.CoreCmpPartialOrdRBig :
    core.cmp.PartialOrd dashu_ratio.rbig.RBig dashu_ratio.rbig.RBig where
  PartialEqInst := { eq := fun a b => ok (decide (a = b)), ne := fun a b => ok (decide (a ≠ b)) }
  partial_cmp := fun a b => ok (.Some (if a < b then .Less else if a = b then .Equal else .Greater))
  lt := fun a b => ok (decide (a < b))
  le := fun a b => ok (decide (a ≤ b))
  gt := fun a b => ok (decide (b < a))
  ge := fun a b => ok (decide (b ≤ a))
