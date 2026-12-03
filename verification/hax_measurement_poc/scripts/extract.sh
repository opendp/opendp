#!/usr/bin/env bash
# Extract the crate to Lean with stock cargo-hax, then add ONE import line.
#
# Why: the Hax Lean backend hard-codes the generated file's imports
# (`HEADER` in hax/rust-engine/src/backends/lean.rs, no CLI option), so the
# extracted code cannot see Mathlib or our semantics module. We insert
# `import OpenDPHax.Prelude` after `import Hax` and check that this is the
# only difference from the raw Hax output.
set -euo pipefail
cd "$(dirname "$0")/.."

OUT=proofs/lean/extraction/opendp_hax_poc.lean
EXPECTED_HAX_COMMIT=1f0259212fa994fb351853026397042c497d07b9

if ! cargo hax --version | grep -q "$EXPECTED_HAX_COMMIT"; then
  echo "error: expected cargo-hax at commit $EXPECTED_HAX_COMMIT" >&2
  cargo hax --version >&2
  exit 1
fi

rm -rf proofs/lean/extraction
cargo hax into lean
cp "$OUT" "$OUT.raw"

awk '{ print } /^import Hax$/ && !done { print "import OpenDPHax.Prelude"; done = 1 }' \
  "$OUT.raw" > "$OUT"

# The patch must be exactly one added line and nothing else.
CHANGED=$(diff "$OUT.raw" "$OUT" | grep '^[<>]' || true)
if [ "$CHANGED" != "> import OpenDPHax.Prelude" ]; then
  echo "error: unexpected header patch diff:" >&2
  diff "$OUT.raw" "$OUT" >&2 || true
  exit 1
fi
rm "$OUT.raw"

# Hax emits `sorry` for constructs it cannot translate (e.g. `dyn Fn`).
if grep -n '\bsorry\b' "$OUT"; then
  echo "error: extraction contains sorry" >&2
  exit 1
fi
echo "extracted: $OUT"
