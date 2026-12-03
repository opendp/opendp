/-
Axiom audit. Building this module prints the axioms each result depends on.
Expected: only `propext`, `Classical.choice`, `Quot.sound` (Lean/Mathlib's
standard classical foundations). In particular no `sorryAx` and no
`Lean.ofReduceBool` (`native_decide` / `bv_decide`).
-/
import OpenDPHax.Theorems

-- The Hax-generated contracts.
#print axioms opendp_hax_poc.core.Impl_3.new.spec
#print axioms opendp_hax_poc.measurements.randomized_response.make_randomized_response_bool.spec

-- End-to-end results.
#print axioms make_randomized_response_bool_valid
#print axioms make_randomized_response_bool_private
#print axioms make_randomized_response_bool_distribution
#print axioms leak_invalid
#print axioms zero_map_invalid
