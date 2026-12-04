#!/usr/bin/env bash
# Verify the hax-certified parts of OpenDP, from any directory:
#
#     rust/proofs/verify.sh
#
# 1. checks that the installed tools match the pins in hax.toml, lakefile.toml and lean-toolchain;
# 2. runs the Rust tests of the verified code (skip with SKIP_CARGO_TEST=1);
# 3. regenerates the extraction (`cargo hax extract opendp`), which must be free of errors and warnings;
# 4. builds the Lean package. The build checks the proofs against the fresh extraction, and
#    proofs/Audit.lean fails it unless every advertised theorem uses only the standard axioms.
#
# Exit status 0 means every step passed. See proofs/README.md.
set -euo pipefail
RUST="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$RUST/.lake/verify"
cd "$RUST"
mkdir -p "$OUT"
export PATH="${HAX_BIN:-$HOME/.local/hax-0.5/bin}:$PATH"
fail() { echo "FAIL: $*"; exit 1; }
strip() { sed 's/\x1b\[[0-9;]*m//g'; }

# --- 1. tool pins ------------------------------------------------------------------------------
cargo hax --version 2>/dev/null | grep -q 'version=0.5.0' \
  || fail "need cargo-hax 0.5.0 (see proofs/README.md)"
TOOLS=$(cargo hax tools show 2>&1 | strip)
pin() { echo "$TOOLS" | awk -v k="$1" '$1 == k && /pinned in/ { print $2 }'; }
lake_rev() { awk -v n="\"$1\"" '/^\[\[require\]\]/ { r = "" } /^name/ { r = $3 } /^rev/ && r == n { gsub(/"/, "", $3); print $3 }' lakefile.toml; }
[ -n "$(pin charon)" ] || fail "hax.toml must pin charon"
[ -n "$(pin aeneas)" ] && [ "$(pin aeneas)" = "$(lake_rev aeneas)" ] \
  || fail "hax.toml pins Aeneas '$(pin aeneas)', lakefile.toml '$(lake_rev aeneas)'"
[ -n "$(pin hax-lean-lib)" ] && [ "$(pin hax-lean-lib)" = "$(lake_rev hax)" ] \
  || fail "hax.toml pins hax-lean '$(pin hax-lean-lib)', lakefile.toml '$(lake_rev hax)'"
[ -n "$(pin lean)" ] && [ "$(pin lean)" = "$(cat lean-toolchain)" ] \
  || fail "hax.toml pins Lean '$(pin lean)', lean-toolchain '$(cat lean-toolchain)'"

# --- 2. Rust tests of the verified code ---------------------------------------------------------
if [ -z "${SKIP_CARGO_TEST:-}" ]; then
  cargo test -q --features contrib --lib -- measurements::randomized_response \
    traits::samplers::bernoulli traits::samplers::uniform traits::samplers::cks20 >"$OUT/cargo-test.log" 2>&1 \
    || { tail -20 "$OUT/cargo-test.log"; fail "cargo test"; }
fi

# --- 3. extraction ------------------------------------------------------------------------------
rm -f proofs/aeneas-error.log # Aeneas does not rewrite a stale log on a clean run
cargo hax extract opendp >"$OUT/extract.log" 2>&1 \
  || { strip <"$OUT/extract.log" | tail -20; fail "cargo hax extract opendp"; }
if [ -s proofs/aeneas-error.log ] || strip <"$OUT/extract.log" | grep -qE '\[Error|\[Warn'; then
  strip <"$OUT/extract.log" | grep -E '\[Error|\[Warn' | head; head -20 proofs/aeneas-error.log 2>/dev/null
  fail "Aeneas reported errors or warnings"
fi

# --- 4. Lean build, including the axiom audit ---------------------------------------------------
lake build >"$OUT/lake-build.log" 2>&1 \
  || { grep -E '^error' -A8 "$OUT/lake-build.log" | head -40; fail "lake build"; }
echo "OK: verified"
