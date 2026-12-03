#!/usr/bin/env bash
# Mutations of the verified Rust code: each must fail `proofs/verify.sh`; each control (a change
# that keeps the code correct) must pass. Sources are restored afterwards.
#
#     rust/proofs/mutation_test.sh        (ONLY="name ..." runs a subset; about 5 minutes)
set -uo pipefail
RUST="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RUST"
RR=src/measurements/randomized_response/mod.rs
BERN=src/traits/samplers/bernoulli/mod.rs
CERT=src/core/certified.rs
FILES="$RR $BERN $CERT"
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
# the privacy constant is rounded the wrong way
run lower_endpoint reject $RR '.ln()?.upper_f64()' '.ln()?.lower_f64()'
# the generic obligation of `CertifiedMeasurement::new` is dropped
run drop_generic_requires reject $CERT \
  '    #[hax_lib::requires(measurement_valid(&input_domain, &input_metric, &output_measure, &function, &privacy_map))]
' ''
# the public constructor erases the measurement for a different `prob`
run wrapper_ignores_prob reject $RR 'make_randomized_response_bool_certified(prob)?.into_measurement()' \
  'make_randomized_response_bool_certified(f64::from_bits(ONE_BITS))?.into_measurement()'
# controls: an equivalent map, and a map that refuses (sound: a refusal certifies nothing)
run equivalent_map accept $RR 'Ok(if *d_in == 0 { zero } else { privacy_constant })' \
  'Ok(if *d_in != 0 { privacy_constant } else { zero })'
run refusing_map accept $RR 'move |d_in: &IntDistance| Ok(if *d_in == 0 { zero } else { privacy_constant })' \
  'move |d_in: &IntDistance| if *d_in == 0 { Ok(zero) } else { fallible!(FailedMap, "refuse") }'
exit $status
