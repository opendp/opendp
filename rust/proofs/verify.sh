#!/usr/bin/env bash
# Verify the hax-certified parts of OpenDP. One command, from any directory:
#
#     rust/proofs/verify.sh
#
# 1. checks that the installed tools match the pins (cargo-hax, Aeneas, Charon, Lean, hax-lean);
# 2. runs the Rust tests of the verified code (skip with SKIP_CARGO_TEST=1);
# 3. regenerates the extraction (`cargo hax extract opendp`) and checks it: the generic
#    specification is present, no `sorry` is imported, the models postulate nothing;
# 4. checks coverage: every function that builds a `CertifiedMeasurement` is a registered,
#    extracted, proved constructor (or the registered public wrapper of one);
# 5. builds the Lean package and audits the axioms of every theorem.
#
# Exit status 0 means every step passed. See proofs/README.md.
set -euo pipefail
RUST="$(cd "$(dirname "$0")/.." && pwd)"
P="$RUST/proofs"
E="$P/Opendp/Extraction"
OUT="$RUST/.lake/verify"
cd "$RUST"
mkdir -p "$OUT"
export PATH="${HAX_BIN:-$HOME/.local/hax-0.5/bin}:$PATH"
fail() { echo "FAIL: $*"; exit 1; }
strip() { sed 's/\x1b\[[0-9;]*m//g'; }

# Certified constructors: `rust fn=Lean theorem` (the theorem must be in proofs/Audit.lean),
# and their public, erased wrappers: `public fn=certified fn`. See README.md, "Adding a
# certified constructor".
COVERED="make_randomized_response_bool_certified=OpenDP.rr_certified"
WRAPPERS="make_randomized_response_bool=make_randomized_response_bool_certified"
# Every theorem the audit must report (with the constructors' theorems from COVERED). Removing a
# theorem, or its `#print axioms` line in proofs/Audit.lean, fails verification.
REQUIRED_THEOREMS="opendp.core.certified.CertifiedMeasurement.new.spec.proof
  OpenDP.tapeAt_u64 OpenDP.discrete_close_bool OpenDP.bits_in_range_eq
  OpenDP.sub_encloses OpenDP.div_upper OpenDP.ln_upper OpenDP.upper_f64_ok
  OpenDP.threshold_from_bits_spec OpenDP.thresholdNat_exact OpenDP.bernoulli_u64_from_tape_eq
  OpenDP.rr_epsilon_bound OpenDP.tapeCount_rr OpenDP.rr_new_pre OpenDP.rr_private OpenDP.rr_distribution
  OpenDP.finite_eps_at_one_invalid OpenDP.threshold_off_by_one_invalid OpenDP.zero_map_invalid
  OpenDP.leak_invalid OpenDP.refusing_map_violates_rr_post"

lookup() { echo "$2" | tr ' ' '\n' | grep "^$1=" | cut -d= -f2 || true; }

# --- 1. tool pins --------------------------------------------------------------------------
cargo hax --version 2>/dev/null | grep -q 'version=0.5.0' \
  || fail "need cargo-hax 0.5.0 (see proofs/README.md, 'Installing the toolchain')"
TOOLS=$(cargo hax tools show 2>&1 | strip)
[ "$(echo "$TOOLS" | grep -c 'pinned in .*/hax.toml')" = 4 ] \
  || { echo "$TOOLS"; fail "hax.toml must pin aeneas, charon, lean and hax-lean-lib"; }
pin() { echo "$TOOLS" | awk -v k="$1" '$1 == k { print $2 }'; }
req_rev() { awk -v n="$1" '/^\[\[require\]\]/ { r = "" } /^name/ { r = $3 } /^rev/ && r == "\"" n "\"" { gsub(/"/, "", $3); print $3 }' lakefile.toml; }
[ "$(pin aeneas)" = "$(req_rev aeneas)" ] \
  || fail "cargo-hax uses Aeneas $(pin aeneas), lakefile.toml pins $(req_rev aeneas)"
[ "$(pin hax-lean-lib)" = "$(req_rev hax)" ] \
  || fail "cargo-hax uses hax-lean $(pin hax-lean-lib), lakefile.toml pins $(req_rev hax)"
[ "$(pin lean)" = "$(cat lean-toolchain)" ] \
  || fail "cargo-hax uses Lean $(pin lean), lean-toolchain pins $(cat lean-toolchain)"
CHARON="$HOME/.cache/hax/tools/charon/$(pin charon)/charon"
[ -x "$CHARON" ] || fail "Charon $(pin charon) is not installed at $CHARON (run cargo hax extract once)"
echo "tools: cargo-hax 0.5.0, aeneas $(pin aeneas), charon $(pin charon), $(pin lean), hax-lean $(pin hax-lean-lib)"

# --- 2. Rust tests of the verified code ----------------------------------------------------
if [ -z "${SKIP_CARGO_TEST:-}" ]; then
  cargo test -q --features contrib --lib -- measurements::randomized_response \
    traits::samplers::bernoulli >"$OUT/cargo-test.log" 2>&1 \
    || { tail -20 "$OUT/cargo-test.log"; fail "cargo test"; }
  echo "cargo test: OK"
fi

# --- 3. extraction -------------------------------------------------------------------------
# Aeneas does not rewrite a stale error log on a clean run.
rm -f "$P/aeneas-error.log"
cargo hax extract opendp >"$OUT/extract.log" 2>&1 \
  || { strip <"$OUT/extract.log" | grep -iE 'error' | head -20; fail "cargo hax extract opendp"; }
if [ -s "$P/aeneas-error.log" ] || strip <"$OUT/extract.log" | grep -qE '\[Error|\[Warn'; then
  strip <"$OUT/extract.log" | grep -E '\[Error|\[Warn' | head; head -20 "$P/aeneas-error.log" 2>/dev/null
  fail "Aeneas reported errors or warnings"
fi
# Under dependency selection, hax drops `requires` unless the scenario roots `_hax::json`.
grep -q '^def core.certified.CertifiedMeasurement.new.pre' "$E/Specs.lean" \
  || fail "CertifiedMeasurement::new has no extracted precondition"
# hax's placeholder obligations (`sorry` stubs) must stay out of the import graph.
grep -rnE 'import .*Extraction\.ProofObligations' "$P" src --include='*.lean' \
  && fail "Extraction/ProofObligations.lean (sorry stubs) is imported"
grep -nw 'sorry' "$E/Types.lean" "$E/Funs.lean" "$E/Specs.lean" && fail "sorry in the imported extraction"
echo "extraction: OK ($(grep -c '^def ' "$E/Funs.lean" | tr -d ' ') definitions)"

# --- 4. handwritten Lean -------------------------------------------------------------------
# No postulates and no trust in native code (bv_decide and native_decide add native axioms).
HAND=$(find src proofs -name '*.lean' ! -path 'proofs/Opendp/Extraction/*' ! -path 'proofs/upstream/*' ! -path '*/.lake/*' | sort)
grep -nwE 'sorry|admit|axiom|native_decide|bv_decide|implemented_by|extern' $HAND \
  && fail "forbidden keyword in handwritten Lean"

# --- 5. coverage ---------------------------------------------------------------------------
# hax checks a callee's `requires` only in a proof that uses its specification, and dependency
# selection extracts only what the scenario roots reach: a constructor that is not a root is
# invisible to Lean. So every function that builds or returns a `CertifiedMeasurement` must be a
# registered certified constructor, rooted in the scenario, with an audited theorem; or the
# registered public wrapper of one, which only erases it.
#
# (a) Compiler-derived: Charon translates the whole crate (verified feature set) and prints LLBC,
#     in which types are resolved (no aliases, no `use ... as`, inferred types explicit).
RUSTFLAGS="--cfg hax --cfg hax_backend_lean -Zcrate-attr=feature(register_tool) \
-Zcrate-attr=register_tool(_hax) -Zcrate-attr=register_tool(charon)" \
  "$CHARON" cargo --preset=aeneas --print-llbc --dest-file "$OUT/crate.llbc" \
    --rustc-arg=--cfg=hax_compilation --rustc-arg=--cfg=hax_backend_lean --start-from crate \
    -- -Zhost-config -Ztarget-applies-to-host \
    --config 'host.rustflags=["--cfg","hax","--cfg","hax_backend_lean","--cfg","anodized_hax"]' \
    --no-default-features --features contrib >"$OUT/crate.llbc.txt" 2>"$OUT/charon.log" \
  || { tail -20 "$OUT/charon.log"; fail "whole-crate Charon translation"; }
grep -q '^// Full name: opendp::core::certified::CertifiedMeasurement$' "$OUT/crate.llbc.txt" \
  || fail "the whole-crate LLBC does not define CertifiedMeasurement"
LLBC_USERS=$(awk '
  /^\/\/ Full name: / { name = $4; next }
  /CertifiedMeasurement</ && name ~ /^opendp::/ && name !~ /^opendp::core::certified::/ {
    n = name; sub(/::\{.*$/, "", n); sub(/^.*::/, "", n); print n }
' "$OUT/crate.llbc.txt" | sort -u)
# (b) Textual, feature-independent backstop: Rust source mentioning `CertifiedMeasurement`
#     outside `core/certified.rs`, in code of any feature, including code Charon did not compile.
grep -rnE 'CertifiedMeasurement[^;]* as ' src --include='*.rs' | grep -v '^src/core/certified.rs:' \
  && fail "CertifiedMeasurement is renamed; the textual check cannot track it"
SRC_USERS=$(find src -name '*.rs' ! -path src/core/certified.rs -print0 | xargs -0 awk '
  FNR == 1 { fn = "" }
  /^[ \t]*\/\// { next }
  /^[ \t]*(pub(\([a-z]+\))? )?use / { next }
  match($0, /fn [A-Za-z_0-9]+/) { fn = substr($0, RSTART + 3, RLENGTH - 3) }
  /CertifiedMeasurement/ { print (fn == "" ? FILENAME ":<item>" : fn) }
' | sort -u)
EXPECTED_THEOREMS="$REQUIRED_THEOREMS"
for c in $(echo "$LLBC_USERS $SRC_USERS" | tr ' ' '\n' | sort -u); do
  w=$(lookup "$c" "$WRAPPERS")
  if [ -n "$w" ]; then
    # (e) a public wrapper's body is exactly `<certified>(...)?.into_measurement()`
    #     (trusted, not extracted): from its signature to the closing `}`, one statement.
    BODY=$(find src -name '*.rs' -print0 | xargs -0 awk -v f="$c" '
      $0 ~ "fn " f "[(<]" { sig = 1 }
      sig && !body && /\{$/ { body = 1; next }
      body && /^}$/ { exit }
      body && !/^[ \t]*(\/\/.*)?$/ { print }')
    echo "$BODY" | grep -qxE "^ *${w}\([a-z_, ]*\)\?\.into_measurement\(\)$" \
      && [ "$(echo "$BODY" | wc -l | tr -d ' ')" = 1 ] \
      || fail "$c is registered as the wrapper of $w but does not just erase it"
    [ -n "$(lookup "$w" "$COVERED")" ] || fail "$c wraps $w, which is not a certified constructor"
    continue
  fi
  t=$(lookup "$c" "$COVERED")
  [ -n "$t" ] || fail "$c builds a CertifiedMeasurement but is not a registered certified constructor"
  # (d) every certified constructor is a root of the scenario
  grep -qE "\"--start-from-if-exists=[a-z_:]*::$c\"" hax.toml \
    || fail "$c is not a root of the opendp scenario (hax.toml)"
  EXPECTED_THEOREMS="$EXPECTED_THEOREMS $t"
done
# (c) every extracted caller of `CertifiedMeasurement::new` is a certified constructor
LEAN_CALLERS=$(awk '
  /^def[ \t]*$/ { getline; name = $1; next }
  /^def / { name = $2; next }
  /core\.certified\.CertifiedMeasurement\.new([ \t]|$)/ && name != "core.certified.CertifiedMeasurement.new" { print name }
' "$E/Funs.lean" | sort -u)
for c in $LEAN_CALLERS; do
  [ -n "$(lookup "${c##*.}" "$COVERED")" ] \
    || fail "extracted $c calls CertifiedMeasurement::new but is not a certified constructor"
done
echo "coverage: Charon users: $(echo $LLBC_USERS); source users: $(echo $SRC_USERS); extracted callers of new: $(echo $LEAN_CALLERS)"

# --- 6. Lean build and axiom audit ---------------------------------------------------------
lake build >"$OUT/lake-build.log" 2>&1 \
  || { grep -E '^error' -A8 "$OUT/lake-build.log" | head -40; fail "lake build"; }
grep -E "declaration uses .sorry." "$OUT/lake-build.log" && fail "sorry"
STD='[propext, Classical.choice, Quot.sound]'
AUDITED=$(sed -n 's/^#print axioms //p' "$P/Audit.lean")
for t in $EXPECTED_THEOREMS; do
  echo "$AUDITED" | grep -qxF "$t" || fail "$t is not in proofs/Audit.lean"
done
for t in $AUDITED; do
  grep -qF "'$t' depends on axioms: $STD" "$OUT/lake-build.log" \
    || { grep -F "'$t'" "$OUT/lake-build.log"; fail "missing or non-standard axiom audit for $t"; }
done
grep 'depends on axioms' "$OUT/lake-build.log" | grep -vF "$STD" && fail "unexpected axioms"
echo "OK: verified; $(echo $AUDITED | wc -w | tr -d ' ') theorems audited, axioms limited to propext, Classical.choice, Quot.sound"
