/-
Fixed-width uniform tapes (`opendp::core::certified::UniformTape`).

A certified measurement's function takes one tape `t : T`. `T` is uniform over its `2^BITS`
values `from_index i`, `i < 2^BITS`: this is the entropy assumption of `UniformTape::sample`,
which is not extracted. The outcome ranges over all of `RustM O`: a panic or divergence is an
observable outcome, not lost probability mass. Nothing enumerates the tapes: proofs count them.
-/
module
public import Aeneas
public import Mathlib.Data.Finset.Card
public import Mathlib.Order.Interval.Finset.Nat
public import Opendp.Extraction.Types
@[expose] public section

open Aeneas Aeneas.Std Std.Do

namespace OpenDP

open scoped Classical

/-- The tape with index `i`. -/
def tapeAt {T : Type} (U : opendp.core.certified.UniformTape T) (i : ℕ) : RustM T :=
  U.from_index ⟨BitVec.ofNat 128 i⟩

/-- Number of the `2^k` tapes on which `g` produces outcome `o`. -/
noncomputable def tapeCount {T O : Type} (U : opendp.core.certified.UniformTape T) (k : ℕ)
    (g : T → RustM O) (o : RustM O) : ℕ :=
  ((Finset.range (2 ^ k)).filter (fun i => (tapeAt U i >>= g) = o)).card

theorem card_filter_lt (N t : ℕ) (ht : t ≤ N) :
    ((Finset.range N).filter (fun i => i < t)).card = t := by
  have : (Finset.range N).filter (fun i => i < t) = Finset.range t := by
    ext i; simp; omega
  rw [this]; simp

theorem card_filter_not_lt (N t : ℕ) :
    ((Finset.range N).filter (fun i => ¬ i < t)).card = N - t := by
  have : (Finset.range N).filter (fun i => ¬ i < t) = Finset.Ico t N := by
    ext i; simp; omega
  rw [this]; simp

end OpenDP
