
-- Experimental lean backend for Hax
-- The Hax prelude library can be found in hax/proof-libs/lean
import Hax
import OpenDPHax.Prelude
import Std.Tactic.Do
import Std.Do.Triple
import Std.Tactic.Do.Syntax
open Std.Do
open Std.Tactic

set_option mvcgen.warning false
set_option linter.unusedVariables false


namespace opendp_hax_poc.core

--  The random tape. Randomness is explicit: a measurement's
--  function receives one uniformly random byte (`u8`) as its tape.
abbrev Tape : Type := u8

--  OpenDP: `Function { function: Arc<dyn Fn(&TI) -> Fallible<TO>> }`.
--  Here: a statically known function pointer with an explicit random tape.
structure Function (TI : Type) (TO : Type) where
  function : (TI -> u8 -> RustM TO)

--  OpenDP `AtomDomain<bool>` (no bounds, no NaN for bools).
structure AtomDomainBool where
  -- no fields

--  OpenDP `DiscreteDistance`: d(x, y) = 0 if x == y else 1.
structure DiscreteDistance where
  -- no fields

--  OpenDP `MaxDivergence` (pure DP). Deviation: epsilon is a `u32`, not `f64`.
structure MaxDivergence where
  -- no fields

end opendp_hax_poc.core


namespace opendp_hax_poc.measurements.randomized_response

--  Report `arg` with probability 192/256 = 3/4, otherwise its negation.
@[spec]
def rr_function (arg : Bool) (tape : u8) : RustM Bool := do
  if (← (tape <? (64 : u8))) then do (!? arg) else do (pure arg)

--  ln(3) <= 2, so a conservative epsilon of 2 suffices.
@[spec]
def rr_privacy_map (d_in : u32) : RustM u32 := do
  if (← (d_in ==? (0 : u32))) then do (pure (0 : u32)) else do (pure (2 : u32))

end opendp_hax_poc.measurements.randomized_response


namespace opendp_hax_poc.core

--  A set of values. As in OpenDP, membership is executable.
class Domain.AssociatedTypes (Self : Type) where
  Carrier : Type

attribute [reducible] Domain.AssociatedTypes.Carrier

abbrev Domain.Carrier :=
  Domain.AssociatedTypes.Carrier

class Domain (Self : Type)
  [associatedTypes : outParam (Domain.AssociatedTypes (Self : Type))]
  where
  member (Self) : (Self -> associatedTypes.Carrier -> RustM Bool)

--  A distance between datasets.
class Metric.AssociatedTypes (Self : Type) where
  Distance : Type

attribute [reducible] Metric.AssociatedTypes.Distance

abbrev Metric.Distance :=
  Metric.AssociatedTypes.Distance

class Metric (Self : Type)
  [associatedTypes : outParam (Metric.AssociatedTypes (Self : Type))]
  where
  close (Self) (T : Type) :
    (Self -> T -> T -> associatedTypes.Distance -> RustM hax_lib.prop.Prop)

--  A divergence between output distributions.
class Measure.AssociatedTypes (Self : Type) where
  Distance : Type

attribute [reducible] Measure.AssociatedTypes.Distance

abbrev Measure.Distance :=
  Measure.AssociatedTypes.Distance

class Measure (Self : Type)
  [associatedTypes : outParam (Measure.AssociatedTypes (Self : Type))]
  where
  bounded (Self) (TI : Type) (TO : Type) :
    (Self ->
    (TI -> u8 -> RustM TO) ->
    TI ->
    TI ->
    associatedTypes.Distance ->
    RustM hax_lib.prop.Prop)

--  OpenDP: `PrivacyMap(Arc<dyn Fn(&MI::Distance) -> Fallible<MO::Distance>>)`.
structure PrivacyMap
  (MI : Type)
  (MO : Type)
  [trait_constr_PrivacyMap_associated_type_i0 : Metric.AssociatedTypes MI]
  [trait_constr_PrivacyMap_i0 : Metric MI ]
  [trait_constr_PrivacyMap_associated_type_i1 : Measure.AssociatedTypes MO]
  [trait_constr_PrivacyMap_i1 : Measure MO ]
  where
  map : ((Metric.Distance MI) -> RustM (Measure.Distance MO))

--  Deviation: fields are private (OpenDP's are `pub`), so `Measurement::new`
--  is the only way to build one from outside this module.
structure Measurement
  (DI : Type)
  (TO : Type)
  (MI : Type)
  (MO : Type)
  [trait_constr_Measurement_associated_type_i0 : Domain.AssociatedTypes DI]
  [trait_constr_Measurement_i0 : Domain DI ]
  [trait_constr_Measurement_associated_type_i1 : Metric.AssociatedTypes MI]
  [trait_constr_Measurement_i1 : Metric MI ]
  [trait_constr_Measurement_associated_type_i2 : Measure.AssociatedTypes MO]
  [trait_constr_Measurement_i2 : Measure MO ]
  where
  input_domain : DI
  function : (Function (Domain.Carrier DI) TO)
  input_metric : MI
  output_measure : MO
  privacy_map : (PrivacyMap MI MO)

--  Ghost: the generic validity obligation of a measurement, i.e.
--  `OpenDPHax.MeasurementValid` (see `proofs/lean/OpenDPHax/Semantics.lean`)
--  applied to the *actual* domain, function, metric, measure and privacy map.
@[spec]
def measurement_valid
    (DI : Type)
    (TO : Type)
    (MI : Type)
    (MO : Type)
    [trait_constr_measurement_valid_associated_type_i0 : Domain.AssociatedTypes
      DI]
    [trait_constr_measurement_valid_i0 : Domain DI ]
    [trait_constr_measurement_valid_associated_type_i1 : Metric.AssociatedTypes
      MI]
    [trait_constr_measurement_valid_i1 : Metric MI ]
    [trait_constr_measurement_valid_associated_type_i2 : Measure.AssociatedTypes
      MO]
    [trait_constr_measurement_valid_i2 : Measure MO ]
    (input_domain : DI)
    (function : (Function (Domain.Carrier DI) TO))
    (input_metric : MI)
    (output_measure : MO)
    (privacy_map : (PrivacyMap MI MO)) :
    RustM hax_lib.prop.Prop := do
  (pure (OpenDPHax.MeasurementValid
              (Domain.member DI input_domain)
              (Metric.close MI _ input_metric)
              (fun x y d => Measure.bounded MO _ _ output_measure (Function.function function) x y d)
              (PrivacyMap.map privacy_map)))

--  Ghost: this measurement satisfies the generic validity predicate for
--  the function and privacy map it actually holds.
@[spec]
def Impl_3.valid
    (DI : Type)
    (TO : Type)
    (MI : Type)
    (MO : Type)
    [trait_constr_valid_associated_type_i0 : Domain.AssociatedTypes DI]
    [trait_constr_valid_i0 : Domain DI ]
    [trait_constr_valid_associated_type_i1 : Metric.AssociatedTypes MI]
    [trait_constr_valid_i1 : Metric MI ]
    [trait_constr_valid_associated_type_i2 : Measure.AssociatedTypes MO]
    [trait_constr_valid_i2 : Measure MO ]
    (self : (Measurement DI TO MI MO)) :
    RustM hax_lib.prop.Prop := do
  (measurement_valid DI TO MI MO
    (Measurement.input_domain self)
    (Measurement.function self)
    (Measurement.input_metric self)
    (Measurement.output_measure self)
    (Measurement.privacy_map self))

--  Run the installed function on `arg` with random tape `tape`.
@[spec]
def Impl_3.invoke
    (DI : Type)
    (TO : Type)
    (MI : Type)
    (MO : Type)
    [trait_constr_invoke_associated_type_i0 : Domain.AssociatedTypes DI]
    [trait_constr_invoke_i0 : Domain DI ]
    [trait_constr_invoke_associated_type_i1 : Metric.AssociatedTypes MI]
    [trait_constr_invoke_i1 : Metric MI ]
    [trait_constr_invoke_associated_type_i2 : Measure.AssociatedTypes MO]
    [trait_constr_invoke_i2 : Measure MO ]
    (self : (Measurement DI TO MI MO))
    (arg : (Domain.Carrier DI))
    (tape : u8) :
    RustM TO := do
  ((Function.function (Measurement.function self)) arg tape)

--  Evaluate the installed privacy map.
@[spec]
def Impl_3.map
    (DI : Type)
    (TO : Type)
    (MI : Type)
    (MO : Type)
    [trait_constr_map_associated_type_i0 : Domain.AssociatedTypes DI]
    [trait_constr_map_i0 : Domain DI ]
    [trait_constr_map_associated_type_i1 : Metric.AssociatedTypes MI]
    [trait_constr_map_i1 : Metric MI ]
    [trait_constr_map_associated_type_i2 : Measure.AssociatedTypes MO]
    [trait_constr_map_i2 : Measure MO ]
    (self : (Measurement DI TO MI MO))
    (d_in : (Metric.Distance MI)) :
    RustM (Measure.Distance MO) := do
  ((PrivacyMap.map (Measurement.privacy_map self)) d_in)

--  The only way to build a `Measurement`.
-- 
--  Obligation (`requires`): the supplied function and privacy map form a
--  valid measurement. Guarantee (`ensures`): the result installs exactly
--  that function and map, and is itself valid.
def Impl_3.new
    (DI : Type)
    (TO : Type)
    (MI : Type)
    (MO : Type)
    [trait_constr_new_associated_type_i0 : Domain.AssociatedTypes DI]
    [trait_constr_new_i0 : Domain DI ]
    [trait_constr_new_associated_type_i1 : Metric.AssociatedTypes MI]
    [trait_constr_new_i1 : Metric MI ]
    [trait_constr_new_associated_type_i2 : Measure.AssociatedTypes MO]
    [trait_constr_new_i2 : Measure MO ]
    (input_domain : DI)
    (function : (Function (Domain.Carrier DI) TO))
    (input_metric : MI)
    (output_measure : MO)
    (privacy_map : (PrivacyMap MI MO)) :
    RustM (Measurement DI TO MI MO) := do
  (pure (Measurement.mk
    (input_domain := input_domain)
    (function := function)
    (input_metric := input_metric)
    (output_measure := output_measure)
    (privacy_map := privacy_map)))

set_option hax_mvcgen.specset "bv" in
@[hax_spec]
def
      Impl_3.new.spec
      (DI : Type)
      (TO : Type)
      (MI : Type)
      (MO : Type)
      [trait_constr_new_associated_type_i0 : Domain.AssociatedTypes DI]
      [trait_constr_new_i0 : Domain DI ]
      [trait_constr_new_associated_type_i1 : Metric.AssociatedTypes MI]
      [trait_constr_new_i1 : Metric MI ]
      [trait_constr_new_associated_type_i2 : Measure.AssociatedTypes MO]
      [trait_constr_new_i2 : Measure MO ]
      (input_domain : DI)
      (function : (Function (Domain.Carrier DI) TO))
      (input_metric : MI)
      (output_measure : MO)
      (privacy_map : (PrivacyMap MI MO)) :
    Spec
      (requires := do
        (measurement_valid DI TO MI MO
          input_domain
          function
          input_metric
          output_measure
          privacy_map))
      (ensures := fun
          m => do
          (hax_lib.prop.constructors.and
            (m.function = function ∧ m.privacy_map = privacy_map)
            (← (Impl_3.valid DI TO MI MO m))))
      (Impl_3.new
        (DI : Type)
        (TO : Type)
        (MI : Type)
        (MO : Type)
        (input_domain : DI)
        (function : (Function (Domain.Carrier DI) TO))
        (input_metric : MI)
        (output_measure : MO)
        (privacy_map : (PrivacyMap MI MO))) := {
  pureRequires := by hax_construct_pure <;> bv_decide
  pureEnsures := by hax_construct_pure <;> bv_decide
  contract := by hax_mvcgen [Impl_3.new] <;> bv_decide
}

@[reducible] instance Impl.AssociatedTypes :
  Domain.AssociatedTypes AtomDomainBool
  where
  Carrier := Bool

instance Impl : Domain AtomDomainBool where
  member := fun (self : AtomDomainBool) (_val : Bool) => do (pure true)

@[reducible] instance Impl_1.AssociatedTypes :
  Metric.AssociatedTypes DiscreteDistance
  where
  Distance := u32

instance Impl_1 : Metric DiscreteDistance where
  close :=
    fun (T : Type) (self : DiscreteDistance) (_x : T) (_y : T) (_d : u32) => do
    (pure (_x = _y ∨ 1 ≤ (_d).toNat))

@[reducible] instance Impl_2.AssociatedTypes :
  Measure.AssociatedTypes MaxDivergence
  where
  Distance := u32

instance Impl_2 : Measure MaxDivergence where
  bounded :=
    fun (TI : Type) (TO : Type)
      (self : MaxDivergence)
      (_f : (TI -> u8 -> RustM TO))
      (_x : TI)
      (_y : TI)
      (_d : u32) => do
    (pure (OpenDPHax.MaxDivLe (_f _x) (_f _y) (_d).toNat))

end opendp_hax_poc.core


namespace opendp_hax_poc.measurements.randomized_response

--  OpenDP `make_randomized_response_bool(prob = 3/4, constant_time = false)`.
-- 
--  Guarantee: the returned measurement satisfies the generic validity
--  predicate for the function and privacy map it actually installs.
def make_randomized_response_bool (_ : rust_primitives.hax.Tuple0) :
    RustM
    (opendp_hax_poc.core.Measurement
      opendp_hax_poc.core.AtomDomainBool
      Bool
      opendp_hax_poc.core.DiscreteDistance
      opendp_hax_poc.core.MaxDivergence)
    := do
  (opendp_hax_poc.core.Impl_3.new
    opendp_hax_poc.core.AtomDomainBool
    Bool
    opendp_hax_poc.core.DiscreteDistance
    opendp_hax_poc.core.MaxDivergence
    opendp_hax_poc.core.AtomDomainBool.mk
    (opendp_hax_poc.core.Function.mk (function := rr_function))
    opendp_hax_poc.core.DiscreteDistance.mk
    opendp_hax_poc.core.MaxDivergence.mk
    (opendp_hax_poc.core.PrivacyMap.mk (map := rr_privacy_map)))

set_option hax_mvcgen.specset "bv" in
@[hax_spec]
def make_randomized_response_bool.spec (_ : rust_primitives.hax.Tuple0) :
    Spec
      (requires := do pure True)
      (ensures := fun
          m => do
          (opendp_hax_poc.core.Impl_3.valid
            opendp_hax_poc.core.AtomDomainBool
            Bool
            opendp_hax_poc.core.DiscreteDistance
            opendp_hax_poc.core.MaxDivergence m))
      (make_randomized_response_bool ⟨⟩) := {
  pureRequires := by hax_construct_pure <;> bv_decide
  pureEnsures := by hax_construct_pure <;> bv_decide
  contract :=
    by hax_mvcgen [make_randomized_response_bool] <;> first | exact OpenDPHax.rr_measurement_valid _ _ _ _ _ (fun _ _ _ => rfl) (fun _ _ _ => rfl) (by intro x r; simp [OpenDPHax.rrSpec]) (by intro d; simp [OpenDPHax.rrMapSpec]) | exact fun _ _ h => h
}

end opendp_hax_poc.measurements.randomized_response

