#!/usr/bin/env bash
# Reproduce the higher-order findings in probes/higher_order/README.md.
# Hax always runs; Aeneas runs if CHARON and AENEAS point to binaries.
set -uo pipefail
cd "$(dirname "$0")/../probes/higher_order"

echo "== Hax (Lean backend) =="
rm -rf proofs
cargo hax into lean 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E 'HAX[0-9]+|issues/' || true
echo "-- sorry in extracted Lean:"
grep -n 'sorry' proofs/lean/extraction/*.lean || echo "(none)"

if [ -n "${CHARON:-}" ] && [ -n "${AENEAS:-}" ]; then
  echo "== Charon + Aeneas (Lean backend) =="
  OUT=$(mktemp -d)
  "$CHARON" cargo --preset=aeneas --dest-file "$OUT/probe.llbc" >/dev/null 2>&1
  "$AENEAS" -backend lean "$OUT/probe.llbc" -dest "$OUT" 2>&1 \
    | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^\[Error\]' | sort | uniq -c
  echo "-- sorry in extracted Lean:"
  grep -n 'sorry' "$OUT"/*.lean || echo "(none)"
fi
