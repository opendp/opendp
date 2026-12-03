#!/usr/bin/env bash
# Extract the `randomized-response` scenario (rust/hax.toml) to Lean with stock cargo-hax 0.5.0.
# Set HAX_BIN to the directory holding cargo-hax 0.5.0 if it is not on PATH.
set -euo pipefail
RUST="$(cd "$(dirname "$0")/../../.." && pwd)"
L="$RUST/proofs/randomized-response/lean"
P="$L/RandomizedResponse"
export PATH="${HAX_BIN:-$HOME/.local/hax-0.5/bin}:$PATH"

cargo hax --version | grep -q 'version=0.5.0' \
  || { echo "need cargo-hax 0.5.0 (cargo install --locked cargo-hax --version 0.5.0)"; exit 1; }

# Aeneas does not rewrite a stale error log on a clean run
rm -f "$L/aeneas-error.log"
LOG=$(mktemp)
if ! (cd "$RUST" && cargo hax extract randomized-response) >"$LOG" 2>&1; then
  sed 's/\x1b\[[0-9;]*m//g' "$LOG" | grep -E 'Error|error' | head -20
  echo "FAIL: extraction"; exit 1
fi
if [ -s "$L/aeneas-error.log" ] || sed 's/\x1b\[[0-9;]*m//g' "$LOG" | grep -qE '\[Error|\[Warn'; then
  sed 's/\x1b\[[0-9;]*m//g' "$LOG" | grep -E '\[Error|\[Warn' | head
  head -20 "$L/aeneas-error.log" 2>/dev/null
  echo "FAIL: aeneas reported errors or warnings"; exit 1
fi

E=$P/Extraction
# The generic precondition must be present: under dependency selection, hax drops
# `requires` decorations unless the scenario roots them (`--start-from-attribute=_hax::json`).
grep -q '^def core.certified.CertifiedMeasurement.new.pre' $E/Specs.lean \
  || { echo "FAIL: CertifiedMeasurement::new has no extracted precondition"; exit 1; }
# Extraction/ProofObligations.lean holds hax's `sorry` stubs; it must stay out of the import graph.
if grep -rnE 'import .*Extraction\.ProofObligations' $P $L/RandomizedResponse.lean; then
  echo "FAIL: Extraction/ProofObligations.lean (sorry stubs) is imported"; exit 1
fi
if grep -nw 'sorry' $E/Types.lean $E/Funs.lean $E/Specs.lean; then
  echo "FAIL: sorry in imported extraction"; exit 1
fi
# Seeded external declarations must have been given a definition or an `opaque`, never an axiom.
if grep -nw 'axiom' $P/Assumptions/*.lean; then
  echo "FAIL: axiom in Assumptions"; exit 1
fi
echo "extraction OK ($(grep -c '^def\|^  [a-z_.]*$' $E/Funs.lean | tr -d ' ') Funs entries)"
