/-
Reusable lemmas for extracted samplers that read bytes into a `Vec<u8>` buffer and interpret them
as a big-endian unsigned integer (`UBig::from_be_bytes`, modelled by `beValue`).

* The byte strings of length `n` are in bijection with the numbers below `256 ^ n` (`beBytes`), so
  a mass over such strings is a count (`tsum_bytes`, `law_readS_be`).
* `law_readS_tape` relates this to the tape counts of `UniformTape.lean`: a sampler that reads 8
  bytes and indexes a `u64` tape with them has law `tapeCount · 2^-64`.
* `Vec`/`Slice` conversions and `vec![x; n]` in the extraction.
-/
import Opendp.Sampling
import Opendp.UniformTape

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open opendp
open scoped ENNReal Classical

namespace OpenDP

/-- In CoreModels a `Vec` is its slice; these name the two directions, so rewriting stays
type-correct. -/
def vecSlice {α : Type} (v : alloc.vec.Vec α) : Slice α := v
def sliceVec {α : Type} (s : Slice α) : alloc.vec.Vec α := s

theorem deref_mut_eq {α : Type} (v : alloc.vec.Vec α) :
    alloc.vec.Vec.Insts.CoreOpsDerefDerefMutSlice.deref_mut v = .ok (vecSlice v, sliceVec) := by
  simp only [alloc.vec.Vec.Insts.CoreOpsDerefDerefMutSlice.deref_mut, alloc.vec.Vec.as_mut_slice,
    rust_primitives.sequence.seq_to_slice_mut]; exact (bind_tc_ok _ _).trans rfl
theorem deref_eq {α : Type} (v : alloc.vec.Vec α) :
    alloc.vec.Vec.Insts.CoreOpsDerefDerefSlice.deref v = .ok (vecSlice v) := by
  simp only [alloc.vec.Vec.Insts.CoreOpsDerefDerefSlice.deref, alloc.vec.Vec.as_slice,
    rust_primitives.sequence.seq_to_slice]; rfl
@[simp] theorem sliceVec_val {α : Type} (s : Slice α) : Slice.val (sliceVec s : Slice α) = s.val := rfl
theorem vecSlice_val {α : Type} (v : alloc.vec.Vec α) : (vecSlice v).val = Slice.val (v : Slice α) := rfl
@[simp] theorem vecSlice_sliceVec {α : Type} (s : Slice α) : vecSlice (sliceVec s) = s := rfl

theorem sliceVec_vecSlice {α : Type} (v : alloc.vec.Vec α) : sliceVec (vecSlice v) = v := rfl

/-! ## Big-endian byte strings of length `n` are the numbers below `256 ^ n` -/

theorem u8_lt (b : Std.U8) : b.val < 256 := b.bv.isLt

theorem beValue_append (l : List Std.U8) (b : Std.U8) : beValue (l ++ [b]) = beValue l * 256 + b.val := by
  simp [beValue, List.foldl_append]

theorem beValue_lt (l : List Std.U8) : beValue l < 256 ^ l.length := by
  induction l using List.reverseRecOn with
  | nil => simp [beValue]
  | append_singleton l b ih =>
    rw [beValue_append, List.length_append, List.length_singleton, pow_succ]
    have := u8_lt b
    nlinarith

/-- The `n` big-endian bytes of `v % 256 ^ n`. -/
def beBytes : ℕ → ℕ → List Std.U8
  | 0, _ => []
  | n + 1, v => beBytes n (v / 256) ++ [UScalar.ofNatCore (ty := .U8) (v % 256) (by simp; omega)]

theorem beBytes_length (n v : ℕ) : (beBytes n v).length = n := by
  induction n generalizing v with
  | zero => rfl
  | succ n ih => simp [beBytes, ih]

theorem beValue_beBytes (n v : ℕ) : beValue (beBytes n v) = v % 256 ^ n := by
  induction n generalizing v with
  | zero => simp [beBytes, beValue, Nat.mod_one]
  | succ n ih =>
    rw [beBytes, beValue_append, ih, pow_succ', Nat.mod_mul]
    simp only [UScalar.ofNatCore_val_eq]
    ring

theorem beBytes_beValue (l : List Std.U8) : beBytes l.length (beValue l) = l := by
  induction l using List.reverseRecOn with
  | nil => rfl
  | append_singleton l b ih =>
    have hb := u8_lt b
    rw [List.length_append, List.length_singleton, beBytes, beValue_append]
    have h1 : (beValue l * 256 + b.val) / 256 = beValue l := by omega
    have h2 : (beValue l * 256 + b.val) % 256 = b.val := by omega
    rw [h1, ih]
    congr 2
    exact UScalar.eq_of_val_eq (by simp [h2])

/-- Summing a constant over the byte strings of length `n` whose value satisfies `p` counts the
numbers below `256 ^ n` that satisfy `p`. -/
theorem tsum_bytes (n : ℕ) (p : ℕ → Prop) (c : ℝ≥0∞) :
    (∑' l : Trace, if l.length = n ∧ p (beValue l) then c else 0)
      = ((Finset.range (256 ^ n)).filter p).card * c := by
  have hr : (∑' v : ℕ, if v < 256 ^ n ∧ p v then c else 0)
      = ((Finset.range (256 ^ n)).filter p).card * c := by
    rw [tsum_eq_sum (s := Finset.range (256 ^ n)) (fun v hv => by
      simp only [Finset.mem_range] at hv; simp [hv])]
    rw [Finset.sum_congr rfl (fun v hv => by rw [if_congr (and_iff_right (Finset.mem_range.1 hv)) rfl rfl]),
      Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.sum_const, nsmul_eq_mul]
  rw [← hr]
  refine tsum_eq_tsum_of_ne_zero_bij (fun v => beBytes n v.1) ?_ ?_ ?_
  · rintro ⟨v, hv⟩ ⟨w, hw⟩ he
    simp only [Function.mem_support, ne_eq, ite_eq_right_iff, Classical.not_imp] at hv hw
    have := congrArg beValue he
    simp only [beValue_beBytes, Nat.mod_eq_of_lt hv.1.1, Nat.mod_eq_of_lt hw.1.1] at this
    exact Subtype.ext this
  · intro l hl
    simp only [Function.mem_support, ne_eq, ite_eq_right_iff, Classical.not_imp] at hl
    obtain ⟨⟨hn, hp⟩, hc⟩ := hl
    refine ⟨⟨beValue l, ?_⟩, ?_⟩
    · simp only [Function.mem_support, ne_eq, ite_eq_right_iff, Classical.not_imp]
      exact ⟨⟨hn ▸ beValue_lt l, hp⟩, hc⟩
    · simp only; rw [← hn, beBytes_beValue]
  · rintro ⟨v, hv⟩
    simp only [Function.mem_support, ne_eq, ite_eq_right_iff, Classical.not_imp] at hv
    simp [beBytes_length, beValue_beBytes, Nat.mod_eq_of_lt hv.1.1, hv.1.2]
    intro h; omega

theorem tsum_cont_eq {σ β : Type} (P : Prop) (c : ControlFlow σ β) (w : ℝ≥0∞) :
    (∑' s', if P ∧ c = .cont s' then w else 0) = if P ∧ isCont c = true then w else 0 := by
  cases c with
  | cont s₀ =>
    rw [tsum_eq_single s₀ (fun s' h => by simp [Ne.symm h])]
    simp [isCont]
  | done b => simp [isCont]

open Aeneas.Std.WP in
theorem spec_exists {α : Type} {m : RustM α} {p : Post α} (h : spec m p) : ∃ v, m = .ok v ∧ p v := by
  cases m using RustM.cases with
  | ret v => exact ⟨v, rfl, (spec_ok v).1 h⟩
  | vis e k => exact ((spec_vis e k).1 h).elim
  | div => exact (spec_div.1 h).elim

theorem from_elem_u8 (x : Std.U8) (n : Std.Usize) :
    ∃ v : alloc.vec.Vec Std.U8, alloc.vec.from_elem core.U8.Insts.CoreCloneClone x n = .ok v ∧
      (vecSlice v).val = List.replicate n.val x := by
  have hc : ∀ l : List Std.U8, l.mapM core.U8.Insts.CoreCloneClone.clone = .ok l := by
    intro l
    induction l with
    | nil => rfl
    | cons a l ih => simp [List.mapM_cons, core.U8.Insts.CoreCloneClone.clone, ih]; exact map_pure _ _
  simp only [alloc.vec.from_elem, rust_primitives.sequence.seq_create]
  by_cases h0 : n.val = 0
  · simp only [h0, ite_true]
    exact ⟨Slice.new Std.U8, bind_tc_ok _ _, rfl⟩
  · simp [h0, hc]
    have hn : n.val - 1 < Usize.max := by scalar_tac
    rw [dif_pos hn]
    refine ⟨_, rfl, ?_⟩
    simp only [vecSlice, Slice.from_val, ← List.replicate_succ']
    congr 1; omega

theorem from_elem_u8_eq (x : Std.U8) (n : Std.Usize) :
    alloc.vec.from_elem core.U8.Insts.CoreCloneClone x n
      = .ok (sliceVec (Slice.from (List.replicate n.val x) (by simp; scalar_tac))) := by
  obtain ⟨v, hv, hval⟩ := from_elem_u8 x n
  rw [hv]; congr 1
  exact Slice.ext (vecSlice v) _ (by simpa using hval)

theorem beValue_replicate_max (n : ℕ) : beValue (List.replicate n core.num.U8.MAX) = 256 ^ n - 1 := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [List.replicate_succ', beValue_append, ih, pow_succ]
    have h1 : 1 ≤ 256 ^ n := Nat.one_le_pow _ _ (by norm_num)
    have h2 : core.num.U8.MAX.val = 255 := by rw [core.num.U8.MAX]; rfl
    rw [h2]; omega

theorem w_ne_zero (n : ℕ) : (256⁻¹ : ℝ≥0∞) ^ n ≠ 0 := pow_ne_zero _ (ENNReal.inv_ne_zero.2 (by norm_num))
theorem w_ne_top (n : ℕ) : (256⁻¹ : ℝ≥0∞) ^ n ≠ ⊤ := ENNReal.pow_ne_top (ENNReal.inv_ne_top.2 (by norm_num))
theorem pow_mul_w (n : ℕ) : ((256 ^ n : ℕ) : ℝ≥0∞) * 256⁻¹ ^ n = 1 := by
  push_cast; rw [← mul_pow, ENNReal.mul_inv_cancel (by norm_num) (by norm_num), one_pow]

theorem ennreal_ratio (u q : ℕ) (w : ℝ≥0∞) (hu : u ≠ 0) (hq : q ≠ 0) (hw0 : w ≠ 0) (hwt : w ≠ ⊤) :
    (q : ℝ≥0∞) * w * (((u * q : ℕ) : ℝ≥0∞) * w)⁻¹ = (u : ℝ≥0∞)⁻¹ := by
  have hx0 : (q : ℝ≥0∞) * w ≠ 0 := mul_ne_zero (by exact_mod_cast hq) hw0
  have hxt : (q : ℝ≥0∞) * w ≠ ⊤ := ENNReal.mul_ne_top (ENNReal.natCast_ne_top q) hwt
  rw [Nat.cast_mul, mul_assoc (u : ℝ≥0∞), ENNReal.mul_inv (Or.inl (by exact_mod_cast hu)) (Or.inl (ENNReal.natCast_ne_top u)),
    mul_left_comm, ENNReal.mul_inv_cancel hx0 hxt, mul_one]


/-! ## Laws of big-endian reads -/

/-- Reading `n` bytes and applying `g` to their big-endian value: the law counts the numbers
below `256 ^ n` that `g` sends to `a`. -/
theorem law_readS_be {α : Type} (n : ℕ) (g : ℕ → α) (a : α) :
    law uniformByte (readS n (fun l => g (beValue l))) a
      = ((Finset.range (256 ^ n)).filter (fun v => g v = a)).card * 256⁻¹ ^ n := by
  rw [law_readS]
  convert tsum_bytes n (fun v => g v = a) (256⁻¹ ^ n) using 1
  refine tsum_congr (fun l => ?_)
  by_cases hl : l.length = n <;> simp [hl, weight_uniform]

/-- **Bridge to tape counts.** A sampler that draws 8 bytes from the entropy provider and uses
their big-endian value as the index of a `u64` tape has law `tapeCount U 64 g o / 2^64` at every
outcome `o`, panics and divergence of `g` included (they are values of `RustM O` here). Results
stated as tape counts, such as `rr_distribution`, are therefore law statements for such a sampler. -/
theorem law_readS_tape {T O : Type} (U : opendp.core.certified.UniformTape T) (g : T → RustM O)
    (o : RustM O) :
    law uniformByte (readS 8 (fun l => tapeAt U (beValue l) >>= g)) o
      = tapeCount U 64 g o * (2 ^ 64 : ℝ≥0∞)⁻¹ := by
  rw [law_readS_be 8 (fun v => tapeAt U v >>= g) o, tapeCount]
  congr 1
  rw [← ENNReal.inv_pow]; norm_num

end OpenDP
