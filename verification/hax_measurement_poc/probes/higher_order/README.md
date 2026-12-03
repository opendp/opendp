# Can the extractors handle OpenDP's higher-order `Function`?

`src/lib.rs` stores a function in a struct and calls it, three ways.
Reproduce with `scripts/probe_higher_order.sh` (set `CHARON`/`AENEAS` to also run Aeneas).

| Representation | Hax Lean backend (cargo-hax `1f0259212f`) | Aeneas Lean backend (Aeneas `2241f974`, Charon 0.1.174) |
|---|---|---|
| `Arc<dyn Fn(&TI) -> TO>` (what OpenDP uses) | **Silent `sorry`**: the closure and the call extract as `sorry`, and the struct isn't emitted. Hax prints **no diagnostic**. | Rejected: "Dynamic trait types are not supported yet"; "Invalid inputs for unsized cast". Emits `sorry`. |
| Generic `F: Fn(TI) -> TO` field | Struct and constructor are fine. A bounded caller fails with **HAX0001** "Unsupported equality constraints on associated types of parent trait" ([hax#1923](https://github.com/hacspec/hax/issues/1923)) and emits `with sorry` for the `Fn::Output` constraint. | **Works.** The closure becomes a unit type with `Fn`/`FnMut`/`FnOnce` instances, and the caller takes the `Fn` instance as an argument. |
| `fn(&TI) -> TO` pointer | **Works.** The field is a Lean function `TI → RustM TO`, and the call is a plain application. | Rejected: "Arrow types are not supported yet". Emits `sorry`. |

The precise missing feature for faithful OpenDP extraction is trait objects
(`dyn Fn`) for Hax, and also for Aeneas. Hax additionally lacks equality
constraints on a parent trait's associated types (`F: Fn(A) -> B` means
`FnOnce::Output = B`), which blocks the static-dispatch alternative. Aeneas
lacks function-pointer (arrow) types.

The proof of concept therefore uses `fn` pointers with Hax. Separately, `dyn Fn`
producing `sorry` with no Hax diagnostic is why `scripts/extract.sh` rejects
any extraction containing `sorry`.
