#!/usr/bin/env bash
# Each mutation must be rejected, by the check named in its expectation.
# The script restores all sources afterwards and re-verifies the baseline.
set -uo pipefail
cd "$(dirname "$0")/.."
RR=src/measurements/randomized_response.rs
FILES="$RR src/core.rs src/erasure.rs proofs/lean/OpendpHaxPoc/Verification/Theorems.lean"
BK=$(mktemp -d)
for f in $FILES; do mkdir -p "$BK/$(dirname $f)"; cp "$f" "$BK/$f"; done
restore() { for f in $FILES; do cp "$BK/$f" "$f"; done; }
trap restore EXIT
status=0

# mutate FILE PYTHON_OLD PYTHON_NEW
mutate() {
  python3 - "$1" "$2" "$3" <<'PY' || return 1
import sys
p, old, new = sys.argv[1:]
s = open(p).read()
if s.count(old) != 1: sys.exit(f"pattern not found exactly once in {p}: {old!r}")
open(p, "w").write(s.replace(old, new))
PY
}

# case NAME EXPECT_REGEX FILE OLD NEW [ENV]: verification must fail, and the
# first failure line must match EXPECT_REGEX.
case_() {
  local name=$1 expect=$2 file=$3 old=$4 new=$5
  restore
  mutate "$file" "$old" "$new" || { echo "[$name] could not apply mutation"; status=1; return; }
  local log=.mutation-$name.log
  # Lean alone must reject it (the runtime tests are skipped here).
  SKIP_CARGO_TEST=1 ./scripts/check.sh >"$log" 2>&1
  if [ $? -eq 0 ]; then echo "[$name] NOT REJECTED"; status=1; return; fi
  local first
  first=$(grep -m1 -E 'error|FAIL' "$log")
  if echo "$first" | grep -qE "$expect"; then
    echo "[$name] rejected as expected: $first"
  else
    echo "[$name] rejected for an UNEXPECTED reason: $first"; status=1
  fi
}

case_ leak_input 'Verification/RandomizedResponse.lean' $RR \
  'Ok(if tape < numerator { *arg } else { !*arg })' 'Ok(if tape < numerator { *arg } else { *arg })'
case_ zero_privacy_map 'Verification/RandomizedResponse.lean' $RR \
  '{ 0 } else { epsilon }' '{ 0 } else { epsilon - epsilon }'
case_ substitute_callable 'Verification/RandomizedResponse.lean' $RR \
  'if tape < numerator {' 'if tape < (numerator | 255) {'
case_ drop_generic_requires 'Verification/Core.lean' src/core.rs \
  '    #[hax_lib::requires(measurement_valid(&input_domain, &input_metric, &output_measure, &function, &privacy_map))]
' ''
case_ map_panics 'Verification/RandomizedResponse.lean' $RR \
  '{ 0 } else { epsilon }' '{ 0 } else { epsilon + u32::MAX }'
case_ map_diverges 'Verification/RandomizedResponse.lean' $RR \
  'move |d_in: &u32| Ok(if *d_in == 0 { 0 } else { epsilon })' \
  'move |d_in: &u32| Ok(if *d_in == 0 { 0 } else { let mut e = epsilon; while e > 0 { e = e | 1; } e })'
case_ map_refuses 'Verification/RandomizedResponse.lean' $RR \
  'Ok(if *d_in == 0 { 0 } else { epsilon })' 'if *d_in == 0 { Ok(epsilon - epsilon) } else { Err(Error) }'
case_ drop_rr_contract 'Unknown (identifier|constant).*rr_certified_spec|rr_certified_spec' \
  proofs/lean/OpendpHaxPoc/Verification/Theorems.lean \
  'theorem rr_certified_spec (n' 'theorem rr_certified_spec_removed (n'
case_ uncovered_caller 'has no certified theorem' $RR \
  '/// Public OpenDP-style constructor' 'pub fn uncovered() -> bool {
    CertifiedMeasurement::new(AtomDomainBool, DiscreteDistance, MaxDivergence,
        |a: &bool, _t: Tape| Ok::<bool, Error>(*a), |_d: &u32| Ok::<u32, Error>(0));
    true
}

/// Public OpenDP-style constructor'

# Control: a semantics-preserving rewrite of the installed function must be
# ACCEPTED, so the rejections above are semantic, not syntactic.
restore
mutate $RR 'Ok(if tape < numerator { *arg } else { !*arg })' 'Ok(if tape >= numerator { !*arg } else { *arg })'
if SKIP_CARGO_TEST=1 ./scripts/check.sh > .mutation-control_equivalent.log 2>&1; then
  echo "[control_equivalent] accepted, as required"
else
  echo "[control_equivalent] REJECTED: $(grep -m1 -E 'error|FAIL' .mutation-control_equivalent.log)"; status=1
fi

restore
mutate $RR 'Ok(if *d_in == 0 { 0 } else { epsilon })' 'Ok(if *d_in != 0 { epsilon } else { 0 })'
if SKIP_CARGO_TEST=1 ./scripts/check.sh > .mutation-control_equivalent_map.log 2>&1; then
  echo "[control_equivalent_map] accepted, as required"
else
  echo "[control_equivalent_map] REJECTED: $(grep -m1 -E 'error|FAIL' .mutation-control_equivalent_map.log)"; status=1
fi

# Erasure lies inside the trusted boundary: Lean cannot see it.
restore
mutate src/erasure.rs 'function(arg, sample_tape()?)' 'function(arg, 0)'
if SKIP_CARGO_TEST=1 ./scripts/check.sh > .mutation-erasure_fixed_tape-lean.log 2>&1; then
  echo "[erasure_fixed_tape] Lean ACCEPTS (trusted boundary: erasure is not extracted)"
else
  echo "[erasure_fixed_tape] Lean rejected unexpectedly"; status=1
fi
if cargo test -q > .mutation-erasure_fixed_tape-test.log 2>&1; then
  echo "[erasure_fixed_tape] runtime tests ACCEPT"; status=1
else
  echo "[erasure_fixed_tape] runtime test rejects: $(grep -m1 -oE 'erased_[a-z_]+' .mutation-erasure_fixed_tape-test.log)"
fi

restore; trap - EXIT
./scripts/check.sh > .mutation-baseline.log 2>&1 && echo "[baseline] verification succeeds: $(tail -1 .mutation-baseline.log)" \
  || { echo "[baseline] FAILED"; status=1; }
exit $status
