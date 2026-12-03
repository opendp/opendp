/-
The directed-rounding contract of a `DirectedScalar` (`scalar.rs`): a *trusted premise*, not a
proof.

`Interval<S>` (`interval.lean`) is verified for every scalar `S` whose operations satisfy this
contract with respect to a valuation `val : S → EReal`. It lists exactly the scalar operations
that the verified code reaches. For `SoftFloat` (`soft_float.rs`, backed by Dashu) those operations
are not extracted: they are uninterpreted `opaque` constants (`proofs/Opendp/Assumptions/`), so
every theorem that depends on them takes `DirectedContract` for `SoftFloat` as a hypothesis.

Each field is a property of `soft_float.rs` as written: comparisons are `FBig`'s numerical order
(no NaN is representable); `exact` rejects NaN and is otherwise exact (`-0.0` has value `0`);
`to_f64(Up)` returns `±∞` for infinite values and otherwise rounds up or fails; `sub_round` is
`add_round` of the exact negation, which passes infinite operands through and rejects `∞ - ∞`;
`div_round` and `ln_round` use Dashu's directed contexts, and `ln_round` returns `+∞` for `+∞`.
Only `Ok` results are constrained: an `Err` is a refusal and is always sound. The exceptions are
`clone`, `neg` and the comparisons, which are stated as total: `SoftFloat` derives them from
dashu-float 0.6.2's `FBig`, whose `Neg` and `Ord` are total (`cmp.rs` orders `±∞` first, then sign,
zero, and exact magnitude; `sign.rs` negates the special exponents of `±∞`).
-/
module
public import Opendp
@[expose] public section

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do
open opendp

namespace OpenDP

/-- Directed rounding of a scalar implementation, relative to `val`. -/
structure DirectedContract {S : Type} (T : traits.directed.scalar.DirectedTranscendental S)
    (val : S → EReal) : Prop where
  /-- `clone` returns its argument. -/
  clone : ∀ a, T.DirectedScalarInst.corecloneCloneInst.clone a = .ok a
  /-- `neg` negates. -/
  neg : ∀ a, ∃ b, T.DirectedScalarInst.coreopsarithNegInst.neg a = .ok b ∧ val b = - val a
  /-- Comparisons are the numerical order. -/
  gt : ∀ a b, T.DirectedScalarInst.corecmpOrdInst.PartialOrdInst.gt a b = .ok (decide (val b < val a))
  ge : ∀ a b, T.DirectedScalarInst.corecmpOrdInst.PartialOrdInst.ge a b = .ok (decide (val b ≤ val a))
  le : ∀ a b, T.DirectedScalarInst.corecmpOrdInst.PartialOrdInst.le a b = .ok (decide (val a ≤ val b))
  /-- `exact` is exact. -/
  exact : ∀ v s, T.DirectedScalarInst.exact v = .ok (.Ok s) → f64Val v = some (val s)
  /-- `to_f64(Up)` rounds up (possibly to `+∞`). -/
  to_f64_up : ∀ a f, T.DirectedScalarInst.to_f64 a .Up = .ok (.Ok f) →
    ∃ e, f64Val f = some e ∧ val a ≤ e
  /-- `sub_round` rounds in the requested direction (extended-real subtraction). -/
  sub_down : ∀ a b r, T.DirectedScalarInst.sub_round a b .Down = .ok (.Ok r) →
    val r ≤ val a - val b
  sub_up : ∀ a b r, T.DirectedScalarInst.sub_round a b .Up = .ok (.Ok r) →
    val a - val b ≤ val r
  /-- `div_round(Up)` rounds up, for finite operands and a nonzero divisor. -/
  div_up : ∀ a b r (x y : ℝ), val a = x → val b = y → y ≠ 0 →
    T.DirectedScalarInst.div_round a b .Up = .ok (.Ok r) → ((x / y : ℝ) : EReal) ≤ val r
  /-- `ln_round(Up)` rounds up: `ln(+∞) = +∞`, and `ln x` for finite `x > 0`. -/
  ln_up : ∀ a r, T.ln_round a .Up = .ok (.Ok r) →
    (val a = ⊤ → val r = ⊤) ∧ ∀ x : ℝ, val a = x → 0 < x → ((Real.log x : ℝ) : EReal) ≤ val r

/-- The `SoftFloat` scalar, as `DirectedTranscendental`. -/
abbrev SFT := traits.directed.soft_float.SoftFloat.Insts.OpendpTraitsDirectedScalarDirectedTranscendental

end OpenDP
