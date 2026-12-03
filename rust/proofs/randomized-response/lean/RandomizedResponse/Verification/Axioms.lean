/- Axiom audit. `scripts/check.sh` requires one line per theorem below, each listing exactly
`[propext, Classical.choice, Quot.sound]`. -/
module
public import RandomizedResponse.Verification.Negative

#print axioms opendp.core.certified.CertifiedMeasurement.new.spec.proof
#print axioms OpenDP.threshold_from_bits_spec
#print axioms OpenDP.thresholdNat_exact
#print axioms OpenDP.sub_encloses
#print axioms OpenDP.div_upper
#print axioms OpenDP.ln_upper
#print axioms OpenDP.rr_epsilon_bound
#print axioms OpenDP.tapeCount_rr
#print axioms OpenDP.rr_new_pre
#print axioms OpenDP.rr_certified
#print axioms OpenDP.rr_private
#print axioms OpenDP.rr_distribution
#print axioms OpenDP.finite_eps_at_one_invalid
#print axioms OpenDP.threshold_off_by_one_invalid
#print axioms OpenDP.zero_map_invalid
#print axioms OpenDP.leak_invalid
#print axioms OpenDP.refusing_map_violates_rr_post
