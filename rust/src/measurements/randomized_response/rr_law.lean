/-
Randomized response in the probability semantics of `Opendp/Sampling.lean`.

`rr_distribution` counts tapes. By `law_readS_tape`, the same statement is a law: for a sampler
that draws 8 bytes from the entropy provider and uses their big-endian value as the `u64` tape,
the certified function returns `x` with probability `prob` and `!x` with probability `1 - prob`.
Randomized response itself still receives its tape from `UniformTape::sample`; this file relates
the two foundations, it does not migrate the Rust code.
-/
import measurements.randomized_response.make_randomized_response_bool
import Opendp.SamplingBytes

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open opendp opendp.traits.directed opendp.measurements.randomized_response
open scoped ENNReal Classical

namespace OpenDP

/-- A count of `q · 2^64` tapes is a probability of `q`. -/
theorem count_mul_inv_pow (n : ℕ) (q : ℝ) (h : (n : ℝ) = q * 2 ^ 64) :
    (n : ℝ≥0∞) * (2 ^ 64 : ℝ≥0∞)⁻¹ = ENNReal.ofReal q := by
  have hq : 0 ≤ q := by
    by_contra hneg; push Not at hneg
    have : q * 2 ^ 64 < 0 := mul_neg_of_neg_of_pos hneg (by positivity)
    have : (0 : ℝ) ≤ n := Nat.cast_nonneg n
    linarith
  rw [← ENNReal.ofReal_natCast, h, ENNReal.ofReal_mul hq, ENNReal.ofReal_pow (by norm_num),
    ENNReal.ofReal_ofNat, mul_assoc, ENNReal.mul_inv_cancel (by positivity) (by simp), mul_one]

/-- **Randomized response as a law.** Drawing the tape as 8 big-endian bytes of ideal entropy,
the certified function returns `x` with probability `prob`, `!x` with probability `1 - prob`, and
nothing else (no error, panic or divergence). -/
theorem rr_law {val : traits.directed.soft_float.SoftFloat → EReal}
    (C : DirectedContract SFT val) (prob : F64) (m : RRCertified)
    (h : make_randomized_response_bool_certified prob = .ok (.Ok m)) (x : Bool) :
    law uniformByte (readS 8 (fun l => tapeAt TapeU64 (beValue l) >>= rrInvoke m x)) (.ok (.Ok x))
        = ENNReal.ofReal (f64Real prob.val) ∧
    law uniformByte (readS 8 (fun l => tapeAt TapeU64 (beValue l) >>= rrInvoke m x)) (.ok (.Ok (!x)))
        = ENNReal.ofReal (1 - f64Real prob.val) ∧
    ∀ o, o ≠ .ok (.Ok x) → o ≠ .ok (.Ok (!x)) →
      law uniformByte (readS 8 (fun l => tapeAt TapeU64 (beValue l) >>= rrInvoke m x)) o = 0 := by
  obtain ⟨h1, h2, h3⟩ := rr_distribution C prob m h x
  refine ⟨?_, ?_, fun o hx hnx => ?_⟩
  · rw [law_readS_tape]; exact count_mul_inv_pow _ _ h1
  · rw [law_readS_tape]; exact count_mul_inv_pow _ _ h2
  · rw [law_readS_tape, h3 o hx hnx]; simp

end OpenDP
