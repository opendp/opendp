#!/usr/bin/env bash
# Full pipeline: extract with stock Hax, verify with Lean, audit axioms.
set -euo pipefail
cd "$(dirname "$0")/.."

cargo build --quiet
./scripts/extract.sh

cd proofs/lean

# Hand-written Lean must not contain escape hatches.
if grep -nE '\b(sorry|admit|axiom|native_decide)\b' OpenDPHax/*.lean | grep -v '^OpenDPHax/Axioms.lean'; then
  echo "error: escape hatch in hand-written Lean" >&2
  exit 1
fi

lake build 2>&1 | tee .lake/build.log | grep -E '^(error|info: .*axioms)' || true
if grep -q '^error' .lake/build.log || ! grep -q 'Build completed successfully' .lake/build.log; then
  echo "FAIL: Lean verification failed" >&2
  exit 1
fi

# Every audited result must depend only on Lean's standard axioms.
BAD=$(grep 'depends on axioms' -A3 .lake/build.log | tr -d '\n' \
      | grep -oE '\[[^]]*\]' | tr -d '[] ' | tr ',' '\n' | sort -u \
      | grep -vxE 'propext|Classical\.choice|Quot\.sound' || true)
if [ -n "$BAD" ]; then
  echo "FAIL: unexpected axioms: $BAD" >&2
  exit 1
fi
echo "OK: verified; axioms limited to propext, Classical.choice, Quot.sound"
