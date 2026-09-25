# Research brief

## Goal

Recover the native drawable registration, sorting, phase dispatch, and door/compositor behavior from `Client.dll`, then build a replayable model. The output must explain the closed-door case at world position `(254,110)` without importing assumptions from the current TypeScript port.

## First milestone

Record one reproducible native scene. Capture:

1. drawable registration ordinal and stable resource/object identifiers;
2. object pointer only as diagnostic metadata;
3. `kind = object[0x14] & 0x3e`;
4. comparator key and the source field used to obtain it;
5. phase number and dispatch entrypoint;
6. phase-7 arguments and object field snapshots;
- type-4 entrypoint `0x1202e410` arguments;
8. downstream `0x1202c6f0` arguments and relevant resource flags;
9. a bounded memory window around every door object;
10. camera, door state, person position, frame number, and output frame hash.

The saved trace is the contract. Replay must consume it without a native process.

## Proven address facts

| Address | Fact | Confidence |
|---|---|---|
| `0x1202effc` | queue setup; qsort with comparator `0x1202bbdc`; phase driver | PROVEN |
| `0x1202bbdc` | comparator dispatch on `[object+0x14] & 0x3e` | PROVEN |
| `0x1202bb88` | comparator helper for `kind 4`; reads `[object+0x6cc]` | PROVEN |
| `0x1202e148` | phase-7 dispatch over the sorted drawable array | PROVEN |
| `0x1202e410` | `kind 4` renderer entrypoint; static label data identifies kind 4 as `EF_MAGIC` | PROVEN |
| `0x1202e1fc` | `kind 0x20` / `EF_DOOR` renderer entrypoint; resource lookup, coordinate derivation, and branch targets recovered statically | PROVEN |
| `0x12015c98` | shared four-word rectangle intersection/clipping helper used by `0x1200d7f0` | PROVEN |
| `0x12110f3c + vtable 0x1c` | shared service operation called by `0x1202e1fc` with `[EBP+0x0c]`; selector semantics unresolved | PROVEN |
| `0x1202dd6c` | `kind 8` renderer entrypoint | PROVEN |
| `0x1202c6f0` | low-level renderer called by the type-4 path with mode `4` | PROVEN |
| `0x1202f17c` | mask-piece scene read/chroma comparison loop | PROVEN |
| `0x1202f774` | mask parity loop using local counters | PROVEN |
| `0x1202f317` | main/alternate mask selection via bit `0x40000000` | PROVEN |
| `0x1202b4b0` | door state bit toggle path | PROVEN |

## Claim matrix

### PROVEN

- `kind 4` is distinct from `kind 8`.
- `kind 4` is dispatched by `0x1202e148` and enters `0x1202e410`; this is not sufficient to call it a door renderer.
- `kind 0x20` is dispatched by `0x1202e148` into `0x1202e1fc` when the masked kind `(object+0x14)&0x3e` equals `0x20`; this is the statically verified `EF_DOOR` renderer path, but its concrete resource record and runtime scene linkage remain open.
- The comparator uses `object+0x6cc` for `kind 4`, `object+0x1a8` for `kind 8`, and `object+0x1c` for `kind 2`.
- `0x120c1ef8` type-4 factory allocates a `0x6e4`-byte object and calls constructor `0x12038470`; the type-based identity helper maps raw kind 4 to `EF_MAGIC`.
- Constructor `0x12038470` installs vtable `0x12125bc0`; slot `+0x08` is `0x12037f8c`.
- `0x12037f8c` is the only decoded direct-displacement writer of `object+0x6cc`, at `0x120380d8`; indirect/base-derived writers remain unexcluded.

- The type-4 path reaches `0x1202c6f0` with mode `4`; its `BLK_DOOR` interpretation is unverified.
- `0x12015c98` clips an overlapping source rectangle, adjusts the output origin and dimensions, and returns a boolean; it is shared and not door-specific.
- The `0x1202e1fc` service call uses global `0x12110f3c` and vtable slot `+0x1c`; the same slot/global appears in unrelated routines, so it is not yet a door-specific resource selector.
- `0x1202c6f0` masks descriptor field `+0x2c` with `0x1f8`; flags `0x08/0x10/0x20/0x40/0x80/0x100` dispatch to decoded handler addresses recorded in the ledger, with `+0x24` selecting the `0x08` and `0x80` subpaths.
- `0x120c2484` maps the raw kind word to static per-kind identity-label data; `0x120c6130` is also present in a function table at `0x121332f0`, so direct-call xrefs are incomplete.
- The mask-piece loop reads scene pixels and compares a chroma value before writing mask data.

- `object+0x6cc` belongs to the type-4 comparator path; its door-specific meaning is not established.

- `object+0x6cc` is a comparator sort field. Its exact semantic unit/source is not recovered.

- The `EF_DOOR` identity label is selected by kind `0x20`, not kind `4`.
- The alternate sheet association with a closed-door state remains unverified.

### OPEN
- Fresh approved DXWnd launch reached the main menu with visible foreground window; automated Load activation did not advance to a save or gameplay scene, so no native target-scene trace is claimed.

- Whether `+0x6cc` is an authored anchor, expanded barrier depth, or another value.
- Handler semantics and runtime resource correlation for the mode-4 flag branches.
- Runtime/resource linkage from the registered descriptor to a specific `BLK_DOOR` record and execution correlation remain unverified.
- Exact ordering between door leaf, person passes, mask pieces, and scenery static-list.
- Whether door dither is performed by the door renderer, mask pass, or both.

## Forbidden shortcuts

Do not use `max(door.cells.y)`, `position.y + image.height`, or a TypeScript render layer as the native door depth until a trace proves the mapping. Do not infer behavior from a frame whose animation frame, camera, or door state differs from the comparison frame.
