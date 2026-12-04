/- Axiom audit of the advertised theorems. `lake build` fails unless each depends on exactly the
standard axioms: a `sorry` (`sorryAx`), a postulated model (`axiom`), or native evaluation
(`Lean.ofReduceBool`, from `native_decide`/`bv_decide`) anywhere in its proof changes the message.
Lemmas need no entry: they are audited through the theorems that use them. -/
import core.certified
import measurements.randomized_response.make_randomized_response_bool
import traits.samplers.uniform.uniform
import Opendp.SamplingControls
import traits.samplers.bernoulli.rational
import traits.samplers.cks20.cks20
import measurements.randomized_response.rr_law

/-- info: 'opendp.core.certified.CertifiedMeasurement.new.spec.proof' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms opendp.core.certified.CertifiedMeasurement.new.spec.proof

/-- info: 'OpenDP.tapeEventCount_le' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.tapeEventCount_le

/-- info: 'OpenDP.MaxDivLe.nonneg' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.MaxDivLe.nonneg

-- make_randomized_response_bool
/-- info: 'OpenDP.rr_certified' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.rr_certified

/-- info: 'OpenDP.rr_private' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.rr_private

/-- info: 'OpenDP.rr_distribution' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.rr_distribution

/-- info: 'OpenDP.rr_public' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.rr_public

/-- info: 'OpenDP.finite_eps_at_one_invalid' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.finite_eps_at_one_invalid

/-- info: 'OpenDP.threshold_off_by_one_invalid' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.threshold_off_by_one_invalid

-- probability semantics of extracted samplers (Sampling.lean)
/-- info: 'OpenDP.law_bindS' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.law_bindS

/-- info: 'OpenDP.law_loopS' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.law_loopS

/-- info: 'OpenDP.law_loopS_rejection' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.law_loopS_rejection

/-- info: 'OpenDP.failMass_of_fail' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.failMass_of_fail

-- sample_uniform_ubig_below
/-- info: 'OpenDP.ubig_uniform' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.ubig_uniform

/-- info: 'OpenDP.ubig_no_err' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.ubig_no_err

/-- info: 'OpenDP.ubig_total' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.ubig_total

/-- info: 'OpenDP.ubig_zero_failMass' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.ubig_zero_failMass

/-- info: 'OpenDP.ubig_public' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.ubig_public

-- the bridge to the tape counts of randomized response
/-- info: 'OpenDP.law_readS_tape' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.law_readS_tape

/-- info: 'OpenDP.rr_law' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.rr_law

-- sample_bernoulli_rational
/-- info: 'OpenDP.bernRat_law' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.bernRat_law

/-- info: 'OpenDP.bernRat_true' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.bernRat_true

/-- info: 'OpenDP.bernRat_total' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.bernRat_total

/-- info: 'OpenDP.bernRat_public' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.bernRat_public

-- sample_bernoulli_exp1 (CKS20): exact up to x^K/K! when draws up to counter K+1 fit
/-- info: 'OpenDP.exp1_le' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.exp1_le

/-- info: 'OpenDP.exp1_true_le' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.exp1_true_le

/-- info: 'OpenDP.exp1_false_le' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.exp1_false_le

/-- info: 'OpenDP.exp1_ge' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.exp1_ge

/-- info: 'OpenDP.exp1_true_ge' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.exp1_true_ge

/-- info: 'OpenDP.exp1_false_ge' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.exp1_false_ge

/-- info: 'OpenDP.exp1_fits' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.exp1_fits

/-- info: 'OpenDP.exp1_total_ge' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.exp1_total_ge

/-- info: 'OpenDP.exp1_no_err' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.exp1_no_err

-- controls: each must hold, or a semantics or sampler that should be rejected is accepted
/-- info: 'OpenDP.const_not_uniform' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.const_not_uniform

/-- info: 'OpenDP.off_by_one_not_uniform' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.off_by_one_not_uniform

/-- info: 'OpenDP.Controls.law_drawByte' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.Controls.law_drawByte

/-- info: 'OpenDP.Controls.biased_not_uniform' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.Controls.biased_not_uniform

/-- info: 'OpenDP.Controls.law_drawTwo' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.Controls.law_drawTwo

/-- info: 'OpenDP.Controls.dup_not_independent' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.Controls.dup_not_independent

/-- info: 'OpenDP.Controls.never_law' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.Controls.never_law

/-- info: 'OpenDP.Controls.never_failMass' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.Controls.never_failMass

/-- info: 'OpenDP.bernRat_out_of_range' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in #print axioms OpenDP.bernRat_out_of_range
