#!/usr/bin/env bash
# Full pipeline: Rust tests -> extraction -> gates -> Lean build -> axiom audit.
set -euo pipefail
RUST="$(cd "$(dirname "$0")/../../.." && pwd)"
L="$RUST/proofs/randomized-response/lean"
P="$L/RandomizedResponse"
cd "$RUST"

if [ -z "${SKIP_CARGO_TEST:-}" ]; then
  T='randomized_response|bernoulli'
  cargo test -q --features contrib --lib -- measurements::randomized_response traits::samplers::bernoulli >/dev/null 2>&1 \
    || { echo "FAIL: cargo test ($T)"; exit 1; }
  echo "cargo test OK"
fi
"$RUST/proofs/randomized-response/scripts/extract.sh"

# 1. Hand-written Lean: no sorry/admit/axiom/native_decide/bv_decide (bv_decide adds a native axiom).
HAND="$P/Semantics.lean $P/Assumptions/FunsExternal.lean $P/Assumptions/TypesExternal.lean $(ls $P/Verification/*.lean | grep -v Axioms.lean)"
if grep -nwE 'sorry|admit|axiom|native_decide|bv_decide|implemented_by|extern' $HAND; then
  echo "FAIL: forbidden keyword in hand-written Lean"; exit 1
fi

# 2. Coverage. hax checks a callee's `requires` only inside a proof that uses its spec, and
#    dependency selection extracts only what the scenario's roots reach: a constructor that is
#    not a root is invisible to Lean. So, outside `core/certified.rs`:
#    (a) every Rust fn whose code mentions `CertifiedMeasurement` at all (turbofish, alias, return
#        type) is in COVERED, with an audited theorem;
#    (b) every COVERED fn is a `--start-from-if-exists` root of the scenario;
#    (c) every extracted caller of `CertifiedMeasurement::new` is in COVERED;
#    (d) no `use ... as` renames it.
COVERED="make_randomized_response_bool_certified=OpenDP.rr_certified"
EXPECTED_THEOREMS="opendp.core.certified.CertifiedMeasurement.new.spec.proof"
if grep -rnE 'CertifiedMeasurement[^;]* as ' src | grep -v '^src/core/certified.rs:'; then
  echo "FAIL: CertifiedMeasurement is renamed; the coverage gate cannot track it"; exit 1
fi
SRC_USERS=$(find src -name '*.rs' ! -path src/core/certified.rs -print0 | xargs -0 awk '
  FNR == 1 { fn = "" }
  /^[ \t]*\/\// { next }
  /^[ \t]*(pub(\([a-z]+\))? )?use / { next }
  match($0, /fn [A-Za-z_0-9]+/) { fn = substr($0, RSTART + 3, RLENGTH - 3) }
  /CertifiedMeasurement/ { print (fn == "" ? FILENAME ":<item>" : fn) }
' | sort -u)
for c in $SRC_USERS; do
  t=$(echo "$COVERED" | tr ' ' '\n' | grep "^$c=" | cut -d= -f2 || true)
  [ -n "$t" ] || { echo "FAIL: $c uses CertifiedMeasurement but has no certified theorem"; exit 1; }
  grep -qE "\"--start-from-if-exists=[a-z_:]*::$c\"" hax.toml \
    || { echo "FAIL: $c is not a root of the randomized-response scenario"; exit 1; }
  EXPECTED_THEOREMS="$EXPECTED_THEOREMS $t"
done
LEAN_CALLERS=$(awk '
  /^def[ \t]*$/ { getline; name=$1; next }
  /^def / { name=$2; next }
  /core\.certified\.CertifiedMeasurement\.new([ \t]|$)/ && name != "core.certified.CertifiedMeasurement.new" { print name }
' $P/Extraction/Funs.lean | sort -u)
for c in $LEAN_CALLERS; do
  echo "$COVERED" | tr ' ' '\n' | grep -q "^${c##*.}=" \
    || { echo "FAIL: extracted $c calls CertifiedMeasurement::new but has no certified theorem"; exit 1; }
done
# (e) the public constructor is exactly the certified constructor, erased (trusted wrapper, not extracted)
grep -qF 'make_randomized_response_bool_certified(prob)?.into_measurement()' src/measurements/randomized_response/mod.rs \
  || { echo "FAIL: make_randomized_response_bool no longer wraps the certified constructor"; exit 1; }
echo "coverage: users of CertifiedMeasurement = $(echo $SRC_USERS); extracted callers of new = $(echo $LEAN_CALLERS)"

# 3. Build and audit.
BLOG="$L/.lake/build.log"; mkdir -p "$L/.lake"
(cd "$L" && lake build) > "$BLOG" 2>&1 || { grep -E 'error' "$BLOG" | head -20; echo "FAIL: lake build"; exit 1; }
if grep -E "declaration uses .sorry." "$BLOG"; then echo "FAIL: sorry"; exit 1; fi
EXPECTED_THEOREMS="$EXPECTED_THEOREMS OpenDP.threshold_from_bits_spec OpenDP.thresholdNat_exact
  OpenDP.sub_encloses OpenDP.div_upper OpenDP.ln_upper OpenDP.rr_epsilon_bound OpenDP.tapeCount_rr
  OpenDP.rr_new_pre OpenDP.rr_private OpenDP.rr_distribution
  OpenDP.finite_eps_at_one_invalid OpenDP.threshold_off_by_one_invalid
  OpenDP.zero_map_invalid OpenDP.leak_invalid OpenDP.refusing_map_violates_rr_post"
for t in $EXPECTED_THEOREMS; do
  grep -qF "'$t' depends on axioms: [propext, Classical.choice, Quot.sound]" "$BLOG" \
    || { echo "FAIL: missing or non-standard axiom audit for $t"; grep -F -A4 "'$t'" "$BLOG"; exit 1; }
done
if grep 'depends on axioms' "$BLOG" | grep -vF '[propext, Classical.choice, Quot.sound]'; then
  echo "FAIL: unexpected axioms"; exit 1
fi
echo "OK: verified; $(echo $EXPECTED_THEOREMS | wc -w | tr -d ' ') theorems audited, axioms limited to propext, Classical.choice, Quot.sound"
