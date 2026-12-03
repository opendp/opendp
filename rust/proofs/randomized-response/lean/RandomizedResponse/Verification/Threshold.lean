module
public import RandomizedResponse.Extraction
public import RandomizedResponse.Semantics
@[expose] public section

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do
open opendp

namespace OpenDP

/-- `u128::from(u64)` preserves the value. -/
@[step]
theorem u128_from_u64_spec (x : Std.U64) :
    core.U128.Insts.CoreConvertFromU64.from x ⦃ y => y.val = x.val ⦄ := by
  simp only [core.U128.Insts.CoreConvertFromU64.from, WP.spec_ok]
  exact UScalar.cast_val_mod_pow_greater_numBits_eq _ x (by decide)

/-- `bernoulli_u64_threshold_from_bits`, on naturals: the exponent field `e`, fraction `f`,
significand `s` and its exponent `ef` of a non-negative binary64 `n`, then
`ceil(s * 2^(ef - 1011))`. -/
def thresholdNat (n : ℕ) : ℕ :=
  let e := n / 2 ^ 52
  let f := n % 2 ^ 52
  let s := if e = 0 then f else 2 ^ 52 + f
  let ef := if e = 0 then 1 else e
  if 1011 ≤ ef then s * 2 ^ (ef - 1011)
  else if 1011 - ef < 64 then (s + 2 ^ (1011 - ef) - 1) / 2 ^ (1011 - ef)
  else if s = 0 then 0 else 1

/-- The extracted threshold computation never panics on `[+0, 1]` and computes `thresholdNat`. -/
theorem threshold_from_bits_spec (bits : Std.U64) (h : bits.val ≤ 0x3FF0000000000000) :
    traits.samplers.bernoulli.bernoulli_u64_threshold_from_bits bits
      ⦃ t => t.val = thresholdNat bits.val ⦄ := by
  unfold traits.samplers.bernoulli.bernoulli_u64_threshold_from_bits
  step*
  have hb : bits.bv.toNat ≤ 0x3FF0000000000000 := h
  have hmag : magnitude.bv = bits.bv := by
    subst i1_post
    simp at magnitude_post1 i_post1
    rw [magnitude_post1, i_post1]
    -- bit 63 of `bits` is clear, so masking it out changes nothing
    apply BitVec.eq_of_getLsbD_eq
    intro i hi
    simp only [BitVec.getLsbD_and, BitVec.getLsbD_not, hi, decide_true, Bool.true_and]
    by_cases h63 : i = 63
    · subst h63
      have : bits.bv.getLsbD 63 = false := by
        rw [BitVec.getLsbD, Nat.testBit_lt_two_pow (by omega)]
      simpa [BitVec.getLsbD_eq_getElem] using this
    · have : (9223372036854775808#64).getLsbD i = false := by
        rw [BitVec.getLsbD, BitVec.toNat_ofNat]
        rw [show 9223372036854775808 % 2 ^ 64 = 2 ^ 63 by norm_num, Nat.testBit_two_pow]
        simpa using Ne.symm h63
      simp [this]
  have hmagv : magnitude.val = bits.val := by
    simp only [UScalar.val, hmag]
  have hi3 : i3.val = 2 ^ 52 := by simp at i3_post; simpa [U64.size, U64.numBits] using i3_post
  have hfrac : fraction.val = bits.val % 2 ^ 52 := by
    rw [fraction_post, UScalar.val_and, hmagv, i4_post, hi3, Nat.and_two_pow_sub_one_eq_mod]
  have he : i2.val = bits.val / 2 ^ 52 := by
    rw [i2_post, hmagv, Nat.shiftRight_eq_div_pow]
  have he_lt : bits.val / 2 ^ 52 ≤ 1023 := by omega
  have hbe : biased_exponent.val = bits.val / 2 ^ 52 := by
    rw [biased_exponent_post, UScalar.cast_val_mod_pow_of_inBounds_eq]
    · exact he
    · simp [he]; omega
  have hf_lt : bits.val % 2 ^ 52 < 2 ^ 52 := Nat.mod_lt _ (by norm_num)
  unfold thresholdNat
  by_cases h0 : bits.val / 2 ^ 52 = 0
  · -- zero or subnormal: significand = fraction, exponent field 1, so a shift of 1010 ≥ 64
    have hz : biased_exponent = 0#u32 := by
      apply UScalar.eq_of_val_eq; rw [hbe, h0]; rfl
    simp only [hz, ↓reduceIte, h0]
    step*
    have hfz : ¬ fraction = 0#u64 := ‹_›
    have : bits.val % 2 ^ 52 ≠ 0 := fun hc =>
      hfz (UScalar.eq_of_val_eq (by rw [hfrac, hc]; rfl))
    simp only [Nat.reducePow] at this
    simpa using this
  · -- normal: significand = fraction | 2^52 = 2^52 + fraction
    have hne : biased_exponent ≠ 0#u32 := by
      intro hc; apply h0; rw [← hbe, hc]; rfl
    simp only [hne, ↓reduceIte, h0]
    have hor : ∀ y : Std.U64, y.val = (fraction ||| i3).val → y.val = 2 ^ 52 + bits.val % 2 ^ 52 := by
      intro y hy
      rw [hy, UScalar.val_or, hfrac, hi3, Nat.lor_comm]
      have := Nat.two_pow_add_eq_or_of_lt hf_lt 1
      simpa using this.symm
    step*
    all_goals first
    | -- exponent field ≥ 1011: exact left shift, no overflow
      have hge : biased_exponent ≥ 1011#u32 := ‹_›
      have hx := hor x x_post
      have hge' : 1011 ≤ bits.val / 2 ^ 52 := by
        have := hge; simp only [ge_iff_le, UScalar.le_equiv] at this; rw [← hbe]; simpa using this
      simp only [hge', ↓reduceIte]
      rw [t_post, i5_post, hx, i6_post, hbe, Nat.shiftLeft_eq]
      apply Nat.mod_eq_of_lt
      have hk : bits.val / 2 ^ 52 - 1011 ≤ 12 := by omega
      calc (2 ^ 52 + bits.val % 2 ^ 52) * 2 ^ (bits.val / 2 ^ 52 - 1011)
          < 2 ^ 53 * 2 ^ 12 := by
            apply Nat.mul_lt_mul_of_lt_of_le (by omega)
              (Nat.pow_le_pow_right (by norm_num) hk) (by positivity)
        _ < U128.size := by simp [U128.size, U128.numBits]
    | -- no overflow in significand + 2^shift
      have hlt : shift < 64#u32 := ‹_›
      have hx := hor x x_post
      have hs : shift.val < 64 := by simpa [UScalar.lt_equiv] using hlt
      have h6 : (i6 : Std.U128).val = 2 ^ shift.val := by
        rw [i6_post, Nat.one_shiftLeft]; apply Nat.mod_eq_of_lt
        calc 2 ^ shift.val < 2 ^ 64 := Nat.pow_lt_pow_right (by norm_num) hs
          _ ≤ U128.size := by simp [U128.size, U128.numBits]
      rw [i5_post, hx, h6]
      have : 2 ^ shift.val ≤ 2 ^ 63 := Nat.pow_le_pow_right (by norm_num) (by omega)
      simp [U128.max, U128.numBits]; omega
    | -- ceiling division by 2^shift
      have hlt : shift < 64#u32 := ‹_›
      have hnge : ¬ biased_exponent ≥ 1011#u32 := ‹_›
      have hx := hor x x_post
      have hs : shift.val < 64 := by simpa [UScalar.lt_equiv] using hlt
      have hlt' : ¬ 1011 ≤ bits.val / 2 ^ 52 := by
        intro hc; apply hnge; simp only [ge_iff_le, UScalar.le_equiv]; rw [hbe]; simpa using hc
      have hsh : shift.val = 1011 - bits.val / 2 ^ 52 := by rw [shift_post, hbe]
      have hs' : 1011 - bits.val / 2 ^ 52 < 64 := by omega
      have hi6 : (i6 : Std.U128).val = 2 ^ shift.val := by
        rw [i6_post, Nat.one_shiftLeft]; apply Nat.mod_eq_of_lt
        calc 2 ^ shift.val < 2 ^ 64 := Nat.pow_lt_pow_right (by norm_num) hs
          _ ≤ U128.size := by simp [U128.size, U128.numBits]
      simp only [hlt', hs', ↓reduceIte]
      rw [t_post, i8_post, i7_post, i5_post, hx, hi6, Nat.shiftRight_eq_div_pow, hsh]
    | -- shift ≥ 64: the value is below 2^-64 and positive
      have hnlt : ¬ shift < 64#u32 := ‹_›
      have hnge : ¬ biased_exponent ≥ 1011#u32 := ‹_›
      have hs : ¬ shift.val < 64 := by simpa [UScalar.lt_equiv] using hnlt
      have hlt' : ¬ 1011 ≤ bits.val / 2 ^ 52 := by
        intro hc; apply hnge; simp only [ge_iff_le, UScalar.le_equiv]; rw [hbe]; simpa using hc
      have hsh : shift.val = 1011 - bits.val / 2 ^ 52 := by rw [shift_post, hbe]
      have hs' : ¬ 1011 - bits.val / 2 ^ 52 < 64 := by omega
      simp only [hlt', hs', ↓reduceIte]
      simp

/-! ## `thresholdNat` is `ceil(value * 2^64)` -/

/-- The value of a non-negative, finite binary64 bit pattern `n`. -/
noncomputable def f64Real (n : ℕ) : ℝ :=
  if n / 2 ^ 52 = 0 then ((n % 2 ^ 52 : ℕ) : ℝ) * (2 : ℝ) ^ (-1074 : ℤ)
  else ((2 ^ 52 + n % 2 ^ 52 : ℕ) : ℝ) * (2 : ℝ) ^ (((n / 2 ^ 52 : ℕ) : ℤ) - 1075)

/-- On `[+0, 1]`, `f64Val` is the finite value `f64Real`. -/
theorem f64Val_of_le_one (bits : Std.U64) (h : bits.val ≤ 0x3FF0000000000000) :
    f64Val bits = some ((f64Real bits.val : ℝ) : EReal) := by
  have he : bits.val / 2 ^ 52 % 2 ^ 11 = bits.val / 2 ^ 52 := Nat.mod_eq_of_lt (by omega)
  have hne : bits.val / 2 ^ 52 ≠ 2047 := by omega
  have hpos : ¬ 2 ^ 63 ≤ bits.val := by omega
  unfold f64Val f64Real
  simp only [he, hne, ↓reduceIte, hpos]

/-- `ceil(s / 2^k)` in naturals. -/
theorem ceil_div_two_pow (s k : ℕ) :
    ⌈(s : ℝ) / (2 : ℝ) ^ k⌉ = (((s + 2 ^ k - 1) / 2 ^ k : ℕ) : ℤ) := by
  have hD : 0 < 2 ^ k := Nat.two_pow_pos k
  have h1 : (s + 2 ^ k - 1) / 2 ^ k * 2 ^ k ≤ s + 2 ^ k - 1 := Nat.div_mul_le_self _ _
  have h2 : s + 2 ^ k - 1 < (s + 2 ^ k - 1) / 2 ^ k * 2 ^ k + 2 ^ k := Nat.lt_div_mul_add hD
  generalize hq : (s + 2 ^ k - 1) / 2 ^ k = q at h1 h2
  generalize hm : q * 2 ^ k = m at h1 h2
  have hmR : (m : ℝ) = q * (2 : ℝ) ^ k := by rw [← hm]; push_cast; ring
  have hDR : (0 : ℝ) < (2 : ℝ) ^ k := by positivity
  rw [Int.ceil_eq_iff]
  constructor
  · -- q - 1 < s / 2^k, i.e. m < s + 2^k
    have : m < s + 2 ^ k := by omega
    have hR : (m : ℝ) < s + (2 : ℝ) ^ k := by exact_mod_cast this
    rw [lt_div_iff₀ hDR]; push_cast; nlinarith
  · -- s / 2^k ≤ q, i.e. s ≤ m
    have : s ≤ m := by omega
    have hR : (s : ℝ) ≤ m := by exact_mod_cast this
    rw [div_le_iff₀ hDR]; push_cast; nlinarith

/-- **Exact threshold conversion.** For every binary64 `prob` in `[0, 1]` (bit pattern at most
that of `1.0`), the integer threshold is `ceil(prob * 2^64)`. -/
theorem thresholdNat_eq_ceil (n : ℕ) (h : n ≤ 0x3FF0000000000000) :
    (thresholdNat n : ℤ) = ⌈f64Real n * (2 : ℝ) ^ (64 : ℕ)⌉ := by
  have he_lt : n / 2 ^ 52 ≤ 1023 := by omega
  have hf_lt : n % 2 ^ 52 < 2 ^ 52 := Nat.mod_lt _ (by norm_num)
  -- value * 2^64 = s * 2^(ef - 1011)
  set e := n / 2 ^ 52 with he_def
  set f := n % 2 ^ 52 with hf_def
  set sig : ℕ := if e = 0 then f else 2 ^ 52 + f with hsig
  set ef : ℕ := if e = 0 then 1 else e with hef
  have hsig_lt : sig < 2 ^ 53 := by simp only [hsig]; split <;> omega
  have hef_le : ef ≤ 1023 := by simp only [hef]; split <;> omega
  have hval : f64Real n * (2 : ℝ) ^ (64 : ℕ) = (sig : ℝ) * (2 : ℝ) ^ ((ef : ℤ) - 1011) := by
    unfold f64Real
    simp only [← he_def, ← hf_def, hsig, hef]
    split
    · rw [mul_assoc, ← zpow_natCast, ← zpow_add₀ (by norm_num)]; norm_num
    · rw [mul_assoc, ← zpow_natCast, ← zpow_add₀ (by norm_num)]; congr 2; push_cast; ring
  unfold thresholdNat
  simp only [← he_def, ← hf_def, ← hsig, ← hef]
  rw [hval]
  split
  · -- exact: ef ≥ 1011
    rename_i hge
    have : ((ef : ℤ) - 1011) = ((ef - 1011 : ℕ) : ℤ) := by omega
    rw [this, zpow_natCast]
    have : (sig : ℝ) * (2 : ℝ) ^ (ef - 1011) = ((sig * 2 ^ (ef - 1011) : ℕ) : ℝ) := by push_cast; ring
    rw [this, Int.ceil_natCast]
  · rename_i hlt
    have hk : ((ef : ℤ) - 1011) = -((1011 - ef : ℕ) : ℤ) := by omega
    have hdiv : (sig : ℝ) * (2 : ℝ) ^ ((ef : ℤ) - 1011) = (sig : ℝ) / (2 : ℝ) ^ (1011 - ef) := by
      rw [hk, zpow_neg, zpow_natCast, div_eq_mul_inv]
    rw [hdiv]
    split
    · exact (ceil_div_two_pow sig (1011 - ef)).symm
    · rename_i hge64
      have hbig : (sig : ℝ) < (2 : ℝ) ^ (1011 - ef) := by
        have : sig < 2 ^ (1011 - ef) :=
          lt_of_lt_of_le hsig_lt (Nat.pow_le_pow_right (by norm_num) (by omega))
        exact_mod_cast this
      have hDR : (0 : ℝ) < (2 : ℝ) ^ (1011 - ef) := by positivity
      split
      · rename_i hs0; simp [hs0]
      · rename_i hs0
        symm; rw [Int.ceil_eq_iff]
        have hspos : (0 : ℝ) < sig := by exact_mod_cast Nat.pos_of_ne_zero hs0
        constructor
        · push_cast; norm_num; positivity
        · push_cast; rw [div_le_iff₀ hDR]; linarith

/-- On `[0.5, 1]` the conversion is exact: `threshold = prob * 2^64`, an integer. -/
theorem thresholdNat_exact (n : ℕ) (hlo : 0x3FE0000000000000 ≤ n) (h : n ≤ 0x3FF0000000000000) :
    (thresholdNat n : ℝ) = f64Real n * (2 : ℝ) ^ (64 : ℕ) := by
  have hc := thresholdNat_eq_ceil n h
  have he : 1022 ≤ n / 2 ^ 52 := by omega
  -- value * 2^64 = (2^52 + f) * 2^(e - 1011) is a natural number
  have hint : f64Real n * (2 : ℝ) ^ (64 : ℕ) =
      (((2 ^ 52 + n % 2 ^ 52) * 2 ^ (n / 2 ^ 52 - 1011) : ℕ) : ℝ) := by
    unfold f64Real
    simp only [show n / 2 ^ 52 ≠ 0 by omega, ↓reduceIte]
    rw [mul_assoc, ← zpow_natCast (2 : ℝ) 64, ← zpow_add₀ (by norm_num)]
    have : (((n / 2 ^ 52 : ℕ) : ℤ) - 1075 + ((64 : ℕ) : ℤ)) = ((n / 2 ^ 52 - 1011 : ℕ) : ℤ) := by
      omega
    rw [this, zpow_natCast]; push_cast; ring
  rw [hint, Int.ceil_natCast] at hc
  rw [hint]; exact_mod_cast hc

end OpenDP
