#!/usr/bin/env bash
# Reproduce the higher-order findings (README, "Task 1").
set -uo pipefail
cd "$(dirname "$0")/../probes"
export PATH="${HAX_BIN:-$HOME/.local/hax-0.5/bin}:$PATH"
strip() { sed 's/\x1b\[[0-9;]*m//g'; }
run() { rm -rf proofs; cargo hax "$@" 2>&1 | strip | grep -E '\[Error|Raised at|^error' | sort -u; }

echo "== closures: generic F: Fn, capturing closures, Callable trait (named + FromFn adapter), forall over a closure"
(cd closures && run into lean; grep -c 'sorry' proofs/lean/*/Extraction/Funs.lean | sed 's/^/sorry count in Funs.lean: /')
echo "== closures + Arc<dyn Fn> erasure"
(cd closures && RUSTFLAGS="--cfg dyn_probe" run into lean)
echo "== ensures on a function returning impl Fn (expected: Aeneas crash)"
(cd ensures_impl_trait && run into lean)
true
