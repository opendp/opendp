
-- Experimental lean backend for Hax
-- The Hax prelude library can be found in hax/proof-libs/lean
import Hax
import Std.Tactic.Do
import Std.Do.Triple
import Std.Tactic.Do.Syntax
open Std.Do
open Std.Tactic

set_option mvcgen.warning false
set_option linter.unusedVariables false


namespace higher_order_probe.dyn_closure

@[spec]
def make (_ : rust_primitives.hax.Tuple0) : RustM (Function Bool Bool) := do
  (pure (Function.mk (function := sorry)))

@[spec]
def eval (f : (Function Bool Bool)) (x : Bool) : RustM Bool := do (pure sorry)

end higher_order_probe.dyn_closure


namespace higher_order_probe.generic_closure

structure Function (F : Type) where
  function : F

@[spec]
def make (_ : rust_primitives.hax.Tuple0) :
    RustM (Function (Bool -> RustM Bool)) := do
  (pure (Function.mk (function := (fun x => (do (!? x) : RustM Bool)))))

@[spec]
def eval
    (F : Type)
    [trait_constr_eval_associated_type_i0 :
      core_models.ops.function.Fn.AssociatedTypes
      F
      (rust_primitives.hax.Tuple1 Bool)]
    [trait_constr_eval_i0 : core_models.ops.function.Fn
      F
      (rust_primitives.hax.Tuple1 Bool)
      (associatedTypes := {
        show
          core_models.ops.function.Fn.AssociatedTypes
          F
          (rust_primitives.hax.Tuple1 Bool)
        by infer_instance
        with sorry})]
    (f : (Function F))
    (x : Bool) :
    RustM Bool := do
  (core_models.ops.function.Fn.call
    F
    (rust_primitives.hax.Tuple1 Bool)
    (Function.function f)
    (rust_primitives.hax.Tuple1.mk x))

end higher_order_probe.generic_closure


namespace higher_order_probe.fn_pointer

structure Function (TI : Type) (TO : Type) where
  function : (TI -> RustM TO)

@[spec]
def not (x : Bool) : RustM Bool := do (!? x)

@[spec]
def make (_ : rust_primitives.hax.Tuple0) : RustM (Function Bool Bool) := do
  (pure (Function.mk (function := not)))

@[spec]
def eval (f : (Function Bool Bool)) (x : Bool) : RustM Bool := do
  ((Function.function f) x)

end higher_order_probe.fn_pointer

