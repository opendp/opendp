#!/usr/bin/env bash
# Full pipeline: Rust tests -> extraction -> gates -> Lean build -> axiom audit.
set -euo pipefail
cd "$(dirname "$0")/.."
L=proofs/lean
P=$L/OpendpHaxPoc

if [ -z "${SKIP_CARGO_TEST:-}" ]; then
  cargo test -q >/dev/null 2>&1 || { cargo test -q 2>&1 | grep -E 'panicked|FAILED' | head; echo "FAIL: cargo test"; exit 1; }
  echo "cargo test OK"
fi
./scripts/extract.sh

# 1. Hand-written Lean: no sorry/admit/axiom/native_decide. The seeded
#    Assumptions files must define, not postulate, the opaque Rust items.
HAND="$P/Semantics.lean $P/Assumptions/FunsExternal.lean $P/Assumptions/TypesExternal.lean $(ls $P/Verification/*.lean | grep -v Axioms.lean)"
if grep -nwE 'sorry|admit|axiom|native_decide' $HAND; then
  echo "FAIL: forbidden keyword in hand-written Lean"; exit 1
fi

# 2. Enforcement coverage: every extracted function that calls
#    CertifiedMeasurement::new must have an audited theorem (hax checks a
#    callee's `requires` only inside a proof that uses its spec).
COVERED="measurements.randomized_response.make_randomized_response_bool_certified=OpenDPHax.rr_certified_spec"
CALLERS=$(awk '
  /^def[ \t]*$/ { getline; name=$1; next }
  /^def / { name=$2; next }
  /core\.CertifiedMeasurement\.new([ \t]|$)/ && name != "core.CertifiedMeasurement.new" { print name }
' $P/Extraction/Funs.lean | sort -u)
EXPECTED_THEOREMS="opendp_hax_poc.core.CertifiedMeasurement.new.spec.proof"
for c in $CALLERS; do
  t=$(echo "$COVERED" | tr ' ' '\n' | grep "^$c=" | cut -d= -f2 || true)
  [ -n "$t" ] || { echo "FAIL: $c calls CertifiedMeasurement::new but has no certified theorem"; exit 1; }
  EXPECTED_THEOREMS="$EXPECTED_THEOREMS $t"
done
echo "coverage: callers of CertifiedMeasurement::new = $(echo $CALLERS)"

# 3. Build and audit.
(cd $L && lake build) > $L/.lake/build.log 2>&1 || { grep -E 'error' $L/.lake/build.log | head -20; echo "FAIL: lake build"; exit 1; }
if grep -E "declaration uses .sorry." $L/.lake/build.log; then echo "FAIL: sorry"; exit 1; fi
EXPECTED_THEOREMS="$EXPECTED_THEOREMS OpenDPHax.rr_measurement_valid OpenDPHax.rr_private
  OpenDPHax.rr_distribution OpenDPHax.leak_invalid OpenDPHax.zero_map_invalid
  OpenDPHax.fail_map_invalid OpenDPHax.div_map_invalid
  OpenDPHax.measurement_valid_iff_RRValidFor OpenDPHax.refusing_map_violates_rr_post"
for t in $EXPECTED_THEOREMS; do
  grep -qF "'$t' depends on axioms: [propext, Classical.choice, Quot.sound]" $L/.lake/build.log \
    || { echo "FAIL: missing or non-standard axiom audit for $t"; grep -F "'$t'" $L/.lake/build.log; exit 1; }
done
if grep 'depends on axioms' $L/.lake/build.log | grep -vF '[propext, Classical.choice, Quot.sound]'; then
  echo "FAIL: unexpected axioms"; exit 1
fi
echo "OK: verified; $(echo $EXPECTED_THEOREMS | wc -w | tr -d ' ') theorems audited, axioms limited to propext, Classical.choice, Quot.sound"
