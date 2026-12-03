#!/usr/bin/env bash
# Each mutation of the production code must be rejected, by the check named in its expectation;
# each semantics-preserving control must be accepted. Sources are restored afterwards, and the
# baseline is re-verified.
set -uo pipefail
# Usage: rust/proofs/mutation_test.sh   (ONLY="name ..." runs a subset). Takes about 8 minutes once built.
RUST="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RUST"
VERIFY=proofs/verify.sh
RR=src/measurements/randomized_response/mod.rs
BERN=src/traits/samplers/bernoulli/mod.rs
CERT=src/core/certified.rs
THM=src/measurements/randomized_response/make_randomized_response_bool.lean
FILES="$RR $BERN $CERT $THM"
BK=$(mktemp -d)
for f in $FILES; do mkdir -p "$BK/$(dirname $f)"; cp "$f" "$BK/$f"; done
restore() { for f in $FILES; do cp "$BK/$f" "$f"; done; }
trap 'restore; SKIP_CARGO_TEST=1 ./$VERIFY >/dev/null 2>&1' EXIT
LOGS=$(mktemp -d)
status=0

mutate() {
  python3 - "$1" "$2" "$3" <<'PY' || return 1
import sys
p, old, new = sys.argv[1:]
s = open(p).read()
if s.count(old) != 1: sys.exit(f"pattern not found exactly once in {p}: {old!r}")
open(p, "w").write(s.replace(old, new))
PY
}

# case_ NAME EXPECT_REGEX FILE OLD NEW: Lean verification must fail, and its first failure line
# must match EXPECT_REGEX. The Rust tests are skipped here: the rejection is by Lean alone.
# ONLY="name ..." runs a subset.
selected() { [ -z "${ONLY:-}" ] || [[ " $ONLY " == *" $1 "* ]]; }

case_() {
  local name=$1 expect=$2 file=$3 old=$4 new=$5
  selected "$name" || return 0
  restore
  mutate "$file" "$old" "$new" || { echo "[$name] could not apply mutation"; status=1; return; }
  local log=$LOGS/$name.log
  SKIP_CARGO_TEST=1 ./$VERIFY >"$log" 2>&1
  if [ $? -eq 0 ]; then echo "[$name] NOT REJECTED"; status=1; return; fi
  local first
  first=$(grep -m1 -E 'error|FAIL' "$log")
  if echo "$first" | grep -qE "$expect"; then
    echo "[$name] rejected as expected: $first"
  else
    echo "[$name] rejected for an UNEXPECTED reason: $first"; status=1
  fi
}

# control NAME FILE OLD NEW: a semantics-preserving rewrite that must be ACCEPTED.
control() {
  local name=$1 file=$2 old=$3 new=$4
  selected "$name" || return 0
  restore
  mutate "$file" "$old" "$new" || { echo "[$name] could not apply mutation"; status=1; return; }
  if SKIP_CARGO_TEST=1 ./$VERIFY > $LOGS/$name.log 2>&1; then
    echo "[$name] accepted, as required"
  else
    echo "[$name] REJECTED: $(grep -m1 -E 'error|FAIL' $LOGS/$name.log)"; status=1
  fi
}

# --- the installed closures
case_ leak_input 'randomized_response/make_randomized_response_bool.lean' $RR \
  '            } else {
                !*arg
            })' '            } else {
                *arg
            })'
case_ zero_privacy_map 'randomized_response/make_randomized_response_bool.lean' $RR \
  '{ zero } else { privacy_constant }' '{ zero } else { zero }'
case_ map_refuses 'randomized_response/make_randomized_response_bool.lean' $RR \
  'move |d_in: &IntDistance| Ok(if *d_in == 0 { zero } else { privacy_constant })' \
  'move |d_in: &IntDistance| if *d_in == 0 { Ok(zero) } else { fallible!(FailedMap, "refuse") }'
# a different callable is installed in place of the verified one (here the threshold is
# `threshold | 1`): Lean sees the installed closure, so the closure lemma no longer holds
case_ substitute_function 'randomized_response/make_randomized_response_bool.lean' $RR \
  'if bernoulli_u64_from_tape(tape, threshold) {' 'if bernoulli_u64_from_tape(tape, threshold | 1) {'
# --- numerics
case_ threshold_plus_one 'samplers/bernoulli/bernoulli.lean' $BERN \
  'u128::from(significand) << (exponent_field - 1011)' \
  '(u128::from(significand) << (exponent_field - 1011)) + 1'
case_ lower_endpoint 'directed/interval.lean|randomized_response/make_randomized_response_bool.lean' $RR \
  '.ln()?.upper_f64()' '.ln()?.lower_f64()'
case_ finite_eps_at_one 'randomized_response/make_randomized_response_bool.lean' $RR \
  'return Ok(f64::from_bits(INFINITY_BITS));' 'return Ok(f64::from_bits(0x7FEF_FFFF_FFFF_FFFF));'
case_ range_relaxed 'randomized_response/make_randomized_response_bool.lean' $RR \
  'bits_in_range(prob, HALF_BITS, ONE_BITS)' 'bits_in_range(prob, 0x3FD9_9999_9999_999A, ONE_BITS)'
# --- architecture
case_ drop_generic_requires 'no extracted precondition|core/certified.lean' $CERT \
  '    #[hax_lib::requires(measurement_valid(&input_domain, &input_metric, &output_measure, &function, &privacy_map))]
' ''
case_ drop_rr_theorem 'rr_certified' $THM \
  'theorem rr_certified {val' 'theorem rr_certified_removed {val'
case_ uncovered_caller 'is not a registered certified constructor' $RR \
  '/// `ln(prob / (1 - prob))`, rounded up' 'pub(crate) fn uncovered() -> Fallible<()> {
    let _ = CertifiedMeasurement::<_, _, _, u64, _, _>::new(
        AtomDomain::<bool>::default(), DiscreteDistance, MaxDivergence,
        |a: &bool, _t: u64| Ok(*a), |_d: &IntDistance| Ok(0.0f64));
    Ok(())
}

/// `ln(prob / (1 - prob))`, rounded up'

case_ uncovered_caller_plain 'is not a registered certified constructor' $RR \
  '/// `ln(prob / (1 - prob))`, rounded up' 'pub(crate) fn uncovered_plain() -> Fallible<()> {
    let _ = make_leak();
    Ok(())
}
fn make_leak() -> CertifiedMeasurement<AtomDomain<bool>, DiscreteDistance, MaxDivergence, u64, impl Fn(&bool, u64) -> Fallible<bool>, impl Fn(&IntDistance) -> Fallible<f64>> {
    CertifiedMeasurement::new(AtomDomain::default(), DiscreteDistance, MaxDivergence,
        |a: &bool, _t: u64| Ok(*a), |_d: &IntDistance| Ok(0.0f64))
}

/// `ln(prob / (1 - prob))`, rounded up'

# the unextracted public wrapper installs a different callable on some branch, while keeping
# the certified line: the wrapper gate requires the body to be that line alone
case_ wrapper_substitutes_callable 'does not just erase it' $RR \
  '    make_randomized_response_bool_certified(prob)?.into_measurement()
}' '    if prob.to_bits() == 0 {
        return Measurement::new(
            AtomDomain::default(),
            DiscreteDistance,
            MaxDivergence,
            Function::new_fallible(|x: &bool| Ok(*x)),
            PrivacyMap::new(|_d_in: &IntDistance| 0.0),
        );
    }
    make_randomized_response_bool_certified(prob)?.into_measurement()
}'

# --- controls: the rejections above are semantic, not syntactic
control control_equivalent_function $RR \
  'Ok(if bernoulli_u64_from_tape(tape, threshold) {
                *arg
            } else {
                !*arg
            })' 'Ok(if !bernoulli_u64_from_tape(tape, threshold) {
                !*arg
            } else {
                *arg
            })'
control control_equivalent_map $RR \
  'Ok(if *d_in == 0 { zero } else { privacy_constant })' \
  'Ok(if *d_in != 0 { privacy_constant } else { zero })'

if selected erasure_fixed_tape; then
# --- trusted boundary: erasure is not extracted, so Lean accepts a broken erasure;
#     the runtime frequency test is what rejects it.
restore
mutate $CERT 'function(arg, T::sample()?)' 'function(arg, T::from_index(0))'
if SKIP_CARGO_TEST=1 ./$VERIFY > $LOGS/erasure.log 2>&1; then
  echo "[erasure_fixed_tape] Lean ACCEPTS (trusted boundary: erasure is not extracted)"
else
  echo "[erasure_fixed_tape] Lean rejects: $(grep -m1 -E 'error|FAIL' $LOGS/erasure.log)"
fi
if cargo test -q --features contrib --lib -- test_bool_erased_frequency >/dev/null 2>&1; then
  echo "[erasure_fixed_tape] runtime test DOES NOT reject"; status=1
else
  echo "[erasure_fixed_tape] runtime test rejects: test_bool_erased_frequency"
fi
fi

restore
if ./$VERIFY > $LOGS/baseline.log 2>&1; then
  echo "[baseline] verification succeeds: $(tail -1 $LOGS/baseline.log)"
else
  echo "[baseline] FAILED: $(grep -m1 -E 'error|FAIL' $LOGS/baseline.log)"; status=1
fi
exit $status
