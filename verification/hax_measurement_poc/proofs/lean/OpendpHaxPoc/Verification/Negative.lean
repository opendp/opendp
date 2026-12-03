/- The obligations of the mutated programs are false, not merely unproved:
no proof of `MeasurementValid` can exist for them. -/
import OpendpHaxPoc.Verification.Theorems

open CoreModels Aeneas
open Aeneas.Std hiding namespace core alloc
open Std.Do
open opendp_hax_poc opendp_hax_poc.measurements.randomized_response

namespace OpenDPHax

/-- The obligation, as `core.measurement_valid` states it for the RR
domain, metric and measure, on a function `f` and a map `map`. -/
abbrev RRValidFor (f : Bool → Std.U8 → RustM (core.result.Result Bool core.Error))
    (map : Std.U32 → RustM (core.result.Result Std.U32 core.Error)) : Prop :=
  MeasurementValid (DomI.member ())
    (fun x y d => MetI.close core.Bool.Insts.CoreCmpPartialEqBool () x y d)
    (fun x y d => .ok (MaxDivLe (f x) (f y) d.val)) map

/-- `RRValidFor` is exactly the extracted obligation `core.measurement_valid`
for the RR domain, metric and measure, on any function and map. So the
theorems below say the mutated programs' actual obligations are false. -/
theorem measurement_valid_iff_RRValidFor {F P : Type}
    (FInst : core.ops.function.Fn F (Bool × Std.U8) (core.result.Result Bool core.Error))
    (PInst : core.ops.function.Fn P Std.U32 (core.result.Result Std.U32 core.Error))
    (f : F) (p : P) :
    (core.measurement_valid DomI MetI MeaI FInst PInst () () () f p).holds ↔
      RRValidFor (fun x t => FInst.call f (x, t)) (PInst.call p) := by
  simp [core.measurement_valid, holds_ok, RRValidFor,
    core.MaxDivergence.Insts.Opendp_hax_pocCoreMeasureU32.bounded]

/-- Mutation "the map refuses (`Err`) on some distance": `MeasurementValid`
allows refusals (OpenDP semantics), but the RR contract does not. -/
theorem refusing_map_violates_rr_post (n : Std.U8) (m : RRCertified) (d : Std.U32)
    (err : core.Error)
    (hmap : core.CertifiedMeasurement.map DomI MetI MeaI rrF rrP m d = .ok (.Err err)) :
    ¬ RRPost n (.Ok m) := by
  rintro ⟨-, hsucc⟩
  obtain ⟨d', hd'⟩ := hsucc d
  rw [hmap, RustM.ok.injEq] at hd'
  cases hd'

theorem close_true_false : MetI.close core.Bool.Insts.CoreCmpPartialEqBool () true false 1#u32 = .ok true := by
  simp [core.DiscreteDistance.Insts.Opendp_hax_pocCoreMetricU32.close,
    core.Shared1A.Insts.CoreCmpPartialEqShared0B.eq, core.Bool.Insts.CoreCmpPartialEqBool]

/-- Mutation "leak the input": a function that returns its input is invalid
with every map that certifies distance 1. -/
theorem leak_invalid (map : Std.U32 → RustM (core.result.Result Std.U32 core.Error)) (d : Std.U32)
    (hmap : map 1#u32 = .ok (.Ok d)) :
    ¬ RRValidFor (fun x _ => .ok (.Ok x)) map := by
  intro hv
  have h := hv.2 true false 1#u32 d rfl rfl close_true_false hmap
  rw [holds_ok] at h
  have h1 := h (.ok (.Ok true))
  unfold tapeProb tapeCount at h1
  simp [RustM.ok.injEq, card_u8] at h1
  linarith [Real.exp_pos (d.val : ℝ)]

/-- Mutation "report zero privacy loss": invalid for the installed RR
function at every non-trivial `numerator` (at 128 the output is independent
of the input, so 0 is correct). -/
theorem zero_map_invalid (n : Std.U8) (hn : 128 < n.val) :
    ¬ RRValidFor (fun x t => rrF.call n (x, t)) (fun _ => .ok (.Ok 0#u32)) := by
  intro hv
  have h := hv.2 true false 1#u32 0#u32 rfl rfl close_true_false rfl
  rw [holds_ok] at h
  have h1 := h (.ok (.Ok true))
  unfold tapeProb at h1
  rw [tapeCount_rr, tapeCount_rr] at h1
  have hle : n.val ≤ 255 := by have := n.hBounds; simp at this; omega
  simp [RustM.ok.injEq, card_u8] at h1
  have : ((256 - n.val : ℕ) : ℝ) < n.val := by
    rw [Nat.cast_sub (by omega)]; push_cast; linarith [(show (128 : ℝ) < n.val by exact_mod_cast hn)]
  linarith

/-- Mutation "the map panics on a distance": invalid for any components. -/
theorem fail_map_invalid {C Din Dout E : Type _} (member : C → RustM Bool)
    (close : C → C → Din → RustM Bool) (bounded : C → C → Dout → RustM Prop)
    (map : Din → RustM (core.result.Result Dout E)) (d : Din) (err : Error)
    (hmap : map d = .fail err) : ¬ MeasurementValid member close bounded map := by
  intro hv
  obtain ⟨r, hr⟩ := hv.1 d
  rw [hmap] at hr
  exact fail_not_ok hr

/-- Mutation "the map diverges on a distance": invalid for any components. -/
theorem div_map_invalid {C Din Dout E : Type _} (member : C → RustM Bool)
    (close : C → C → Din → RustM Bool) (bounded : C → C → Dout → RustM Prop)
    (map : Din → RustM (core.result.Result Dout E)) (d : Din)
    (hmap : map d = .div) : ¬ MeasurementValid member close bounded map := by
  intro hv
  obtain ⟨r, hr⟩ := hv.1 d
  rw [hmap] at hr
  exact div_not_ok hr

end OpenDPHax
