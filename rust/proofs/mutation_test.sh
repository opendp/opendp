#!/usr/bin/env bash
# Mutations of the verified Rust code: each must fail `proofs/verify.sh`; each control (a change
# that keeps the code correct) must pass. Sources are restored afterwards.
#
#     rust/proofs/mutation_test.sh        (ONLY="name ..." runs a subset; about 7 minutes)
set -uo pipefail
RUST="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RUST"
RR=src/measurements/randomized_response/mod.rs
BERN=src/traits/samplers/bernoulli/mod.rs
CERT=src/core/certified.rs
UNI=src/traits/samplers/uniform/mod.rs
CKS=src/traits/samplers/cks20/mod.rs
FILES="$RR $BERN $CERT $UNI $CKS"
BK=$(mktemp -d)
for f in $FILES; do mkdir -p "$BK/$(dirname $f)"; cp "$f" "$BK/$f"; done
restore() { for f in $FILES; do cp "$BK/$f" "$f"; done; }
trap 'restore; SKIP_CARGO_TEST=1 proofs/verify.sh >/dev/null 2>&1' EXIT
status=0

# run NAME EXPECT FILE OLD NEW: replace OLD (exactly once) by NEW; EXPECT is reject or accept.
run() {
  local name=$1 expect=$2 file=$3 old=$4 new=$5 got
  [ -z "${ONLY:-}" ] || [[ " $ONLY " == *" $name "* ]] || return 0
  restore
  python3 - "$file" "$old" "$new" <<'PY' || { echo "[$name] could not apply"; status=1; return; }
import sys
p, old, new = sys.argv[1:]
s = open(p).read()
if s.count(old) != 1: sys.exit(1)
open(p, "w").write(s.replace(old, new))
PY
  if SKIP_CARGO_TEST=1 proofs/verify.sh >/dev/null 2>&1; then got=accept; else got=reject; fi
  if [ $got = "$expect" ]; then echo "[$name] ${got}ed, as required"
  else echo "[$name] ${got}ed, EXPECTED $expect"; status=1; fi
}

# the installed function releases its input on every tape
run leak_input reject $RR '            } else {
                !*arg
            })' '            } else {
                *arg
            })'
# the privacy map under-reports
run zero_privacy_map reject $RR '{ zero } else { privacy_constant }' '{ zero } else { zero }'
# the threshold is off by one
run threshold_plus_one reject $BERN 'u128::from(significand) << (exponent_field - 1011)' \
  '(u128::from(significand) << (exponent_field - 1011)) + 1'
# the privacy constant is computed from the inverted ratio (1 - prob) / prob: under-reported
run inverted_ratio reject $RR '(prob.clone() / (one - prob)?)?.ln()?.upper_f64()' \
  '((one - prob.clone())? / prob)?.ln()?.upper_f64()'
# the generic obligation of `CertifiedMeasurement::new` is dropped
run drop_generic_requires reject $CERT \
  '    #[hax_lib::requires(measurement_valid(&input_domain, &input_metric, &output_measure, &function, &privacy_map))]
' ''
# the public constructor erases the measurement for a different `prob`
run wrapper_ignores_prob reject $RR 'make_randomized_response_bool_certified(prob)?.into_measurement()' \
  'make_randomized_response_bool_certified(f64::from_bits(ONE_BITS))?.into_measurement()'
# control: an equivalent map (also reorders the closure's captures)
run equivalent_map accept $RR 'Ok(if *d_in == 0 { zero } else { privacy_constant })' \
  'Ok(if *d_in != 0 { privacy_constant } else { zero })'
# sample_uniform_ubig_below: accepts the threshold itself (biased: see off_by_one_not_uniform)
run ubig_off_by_one reject $UNI 'if sample < threshold {
            break sample % &upper;' 'if sample <= threshold {
            break sample % &upper;'
# returns the raw sample, not its residue
run ubig_no_mod reject $UNI 'break sample % &upper;' 'break sample;'
# the threshold is max, so the residues of max - max % upper ..= max are favoured
run ubig_threshold_max reject $UNI 'let threshold = &max - &max % &upper;' 'let threshold = &max - &max % &max;'
# entropy is drawn once, before the loop: a rejected sample is retried forever
run ubig_fill_once reject $UNI '    Ok(loop {
        rng.fill_bytes(&mut buffer)?;
' '    rng.fill_bytes(&mut buffer)?;
    Ok(loop {
'
# sample_bernoulli_rational: true on s <= numer, i.e. probability (numer + 1) / denom
run bernrat_off_by_one reject $BERN 'sample_uniform_ubig_below_from(denom, rng).map(|s| numer > s)' \
  'sample_uniform_ubig_below_from(denom, rng).map(|s| numer >= s)'
# refuses prob = 1
run bernrat_refuses_one reject $BERN 'if numer > denom {' 'if numer >= denom {'

# exp1 returns the wrong parity, or draws Bernoulli(x) instead of Bernoulli(x / k)
run exp1_parity_flip reject $CKS 'return Ok(k % 2u8 == 1);' 'return Ok(k % 2u8 == 0);'
run exp1_no_div reject $CKS 'sample_bernoulli_rational_from(x.clone() / &k, rng)?' \
  'sample_bernoulli_rational_from(x.clone(), rng)?'
# control: the buffer's initial bytes are overwritten before they are read
run ubig_buffer_init accept $UNI 'let mut buffer = vec![0; byte_len];' 'let mut buffer = vec![1; byte_len];'
exit $status
