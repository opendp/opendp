#!/usr/bin/env bash
# Mutation tests: each mutation of the Rust source must FAIL verification.
set -uo pipefail
cd "$(dirname "$0")/.."

SRC=src/measurements/randomized_response.rs
BACKUP=$(mktemp)
cp "$SRC" "$BACKUP"
restore() { cp "$BACKUP" "$SRC"; rm -f "$BACKUP"; }
trap restore EXIT

mutate() { # $1 = python expression rewriting `s`
  python3 - "$SRC" "$1" <<'PY'
import sys
path, expr = sys.argv[1], sys.argv[2]
s = open(path).read()
t = eval(expr)
assert t != s, "mutation did not apply"
open(path, "w").write(t)
PY
}

run_case() { # $1 = name, $2 = mutation
  cp "$BACKUP" "$SRC"
  mutate "$2" || { echo "[$1] could not apply mutation"; return 1; }
  if ./scripts/check.sh > ".mutation-$1.log" 2>&1; then
    echo "[$1] UNEXPECTED: verification succeeded"
    return 1
  fi
  echo "[$1] verification failed as required. First Lean error:"
  grep -m1 -A4 '^error' ".mutation-$1.log" | sed 's/^/    /'
  return 0
}

status=0
run_case leak_input \
  's.replace("    if tape < 64 {\n        !*arg\n    }", "    if tape < 64 {\n        *arg\n    }")' || status=1
run_case zero_privacy_map \
  's.replace("    } else {\n        2\n    }", "    } else {\n        0\n    }")' || status=1
# Negative control: dropping the constructor's contract removes the call-site
# obligation in Hax (callers without a spec are not checked), but the
# end-to-end theorem in OpenDPHax/Theorems.lean depends on that contract.
run_case drop_constructor_contract \
  '__import__("re").sub(r"#\[hax_lib::ensures\(\|m\| m\.valid\(\)\)\]\n.*?#\[hax_lib::lean::proof\(.*?\"\s*\)\]\n", "", s, count=1, flags=__import__("re").S)' || status=1

trap - EXIT; restore
./scripts/check.sh > .mutation-baseline.log 2>&1 && echo "[baseline] verification succeeds" || { echo "[baseline] FAILED"; status=1; }
exit $status
