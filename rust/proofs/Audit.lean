/- Axiom audit. `proofs/verify.sh` requires a line of output for each theorem below (and for every
certified constructor's theorem), each listing exactly `[propext, Classical.choice, Quot.sound]`. -/
module
public import core.certified
public import traits.binary64
public import traits.directed.interval
public import traits.samplers.bernoulli.bernoulli
public import measurements.randomized_response.make_randomized_response_bool
public import measurements.randomized_response.test

-- core/certified.rs
#print axioms opendp.core.certified.CertifiedMeasurement.new.spec.proof
#print axioms OpenDP.tapeAt_u64
#print axioms OpenDP.discrete_close_bool
-- traits/binary64.rs
#print axioms OpenDP.bits_in_range_eq
-- traits/directed/mod.rs (Interval)
#print axioms OpenDP.sub_encloses
#print axioms OpenDP.div_upper
#print axioms OpenDP.ln_upper
#print axioms OpenDP.upper_f64_ok
-- traits/samplers/bernoulli/mod.rs
#print axioms OpenDP.threshold_from_bits_spec
#print axioms OpenDP.thresholdNat_exact
#print axioms OpenDP.bernoulli_u64_from_tape_eq
-- measurements/randomized_response/mod.rs
#print axioms OpenDP.rr_epsilon_bound
#print axioms OpenDP.tapeCount_rr
#print axioms OpenDP.rr_new_pre
#print axioms OpenDP.rr_certified
#print axioms OpenDP.rr_private
#print axioms OpenDP.rr_distribution
-- measurements/randomized_response/test.lean (semantic negative controls)
#print axioms OpenDP.finite_eps_at_one_invalid
#print axioms OpenDP.threshold_off_by_one_invalid
#print axioms OpenDP.zero_map_invalid
#print axioms OpenDP.leak_invalid
#print axioms OpenDP.refusing_map_violates_rr_post
