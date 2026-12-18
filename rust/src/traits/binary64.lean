/-
Proofs about `binary64.rs`: the bit-pattern range check. (The numerical value of a pattern,
`OpenDP.f64Val`, is defined in `proofs/Opendp/Binary64.lean`.)
-/
module
public import Opendp
@[expose] public section

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do
open opendp

namespace OpenDP

/-- `bits_in_range(x, lo, hi)` is `lo <= x.to_bits() <= hi`. -/
theorem bits_in_range_eq (x : F64) (lo hi : Std.U64) :
    traits.binary64.bits_in_range x lo hi = .ok (decide (lo.val ≤ x.val ∧ x.val ≤ hi.val)) := by
  simp only [traits.binary64.bits_in_range, core.f64.F64.to_bits, bind_ok]
  by_cases h : lo.val ≤ x.val
  · have : (lo ≤ x) = True := by simp [UScalar.le_equiv, h]
    simp [this, h, UScalar.le_equiv]
  · have : (lo ≤ x) = False := by simp [UScalar.le_equiv, h]
    simp [this, h]

end OpenDP
