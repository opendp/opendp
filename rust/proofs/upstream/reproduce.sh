#!/usr/bin/env bash
# Reproduce the upstream limitations that shape the verification design (see ../README.md,
# "Upstream limitations"). Each reproducer is a standalone crate; nothing here is part of OpenDP.
set -uo pipefail
cd "$(dirname "$0")"
export PATH="${HAX_BIN:-$HOME/.local/hax-0.5/bin}:$PATH"
strip() { sed 's/\x1b\[[0-9;]*m//g'; }
run() { rm -rf proofs; cargo hax into lean 2>&1 | strip | grep -E '\[Error|Raised at|^error|panicked' | sort -u | head -5; }

echo "== ensures_impl_trait: an \`ensures\` on a function returning \`impl Fn\` (expected: Aeneas crash)"
(cd ensures_impl_trait && run)
echo "== dyn_fn_erasure: a struct holding \`Arc<dyn Fn>\` (expected: Aeneas error)"
(cd dyn_fn_erasure && run)
rm -rf ensures_impl_trait/proofs dyn_fn_erasure/proofs
true
