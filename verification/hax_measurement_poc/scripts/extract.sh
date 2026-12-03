#!/usr/bin/env bash
# Extract the crate to Lean with stock cargo-hax 0.5.0 (Charon/Aeneas backend).
# Set HAX_BIN to the directory holding cargo-hax 0.5.0 if it is not on PATH.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="${HAX_BIN:-$HOME/.local/hax-0.5/bin}:$PATH"

cargo hax --version | grep -q 'version=0.5.0' \
  || { echo "need cargo-hax 0.5.0 (cargo install --locked cargo-hax --version 0.5.0)"; exit 1; }

LOG=$(mktemp)
if ! cargo hax into lean >"$LOG" 2>&1; then
  sed 's/\x1b\[[0-9;]*m//g' "$LOG" | grep -E 'Error|error' | head -20
  echo "FAIL: extraction"; exit 1
fi
if sed 's/\x1b\[[0-9;]*m//g' "$LOG" | grep -qE '\[Error|\[Warn'; then
  sed 's/\x1b\[[0-9;]*m//g' "$LOG" | grep -E '\[Error|\[Warn' | head
  echo "FAIL: aeneas reported errors or warnings"; exit 1
fi

E=proofs/lean/OpendpHaxPoc/Extraction
# ProofObligations.lean holds hax's `sorry` stubs; it must stay out of the import graph.
if grep -rn 'Extraction.ProofObligations' proofs/lean/OpendpHaxPoc proofs/lean/OpendpHaxPoc.lean; then
  echo "FAIL: Extraction/ProofObligations.lean (sorry stubs) is imported"; exit 1
fi
if grep -n 'sorry' $E/Types.lean $E/Funs.lean $E/Specs.lean $E/TypesExternal.lean $E/FunsExternal.lean; then
  echo "FAIL: sorry in imported extraction"; exit 1
fi
echo "extraction OK"
