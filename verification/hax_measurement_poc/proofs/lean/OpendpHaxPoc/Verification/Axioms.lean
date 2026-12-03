/- Axiom audit. `scripts/check.sh` requires one line per theorem below, each
listing exactly `[propext, Classical.choice, Quot.sound]`. -/
import OpendpHaxPoc.Verification.Negative

#print axioms opendp_hax_poc.core.CertifiedMeasurement.new.spec.proof
#print axioms OpenDPHax.rr_measurement_valid
#print axioms OpenDPHax.rr_certified_spec
#print axioms OpenDPHax.rr_private
#print axioms OpenDPHax.rr_distribution
#print axioms OpenDPHax.leak_invalid
#print axioms OpenDPHax.zero_map_invalid
#print axioms OpenDPHax.fail_map_invalid
#print axioms OpenDPHax.div_map_invalid
#print axioms OpenDPHax.measurement_valid_iff_RRValidFor
#print axioms OpenDPHax.refusing_map_violates_rr_post
