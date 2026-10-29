# Iteration1384 — C084 trigger-slot trace stage

Outcome: PARTIAL. Start2/10, interval2/4. C084 acceptance unchanged and unmet. No product source, tests, or documentation changed.

## Acceptance crosswalk

1. **Native same-instance door contract — UNMET.** No current door identity, initial state, ordinary action, admitted result, or reverse result.
2. **Existing L1_3 viewer reversible transition — UNMET.** No implementation.
3. **Same-session Kotar continuation — UNMET.** Door prerequisite absent.
4. **Refusal/fault coverage — UNMET.** No supported door boundary.

## Grouped trace

Three bounded read-only Ghidra queries in disposable Client copies passed positive-control, query-verifier, cleanup, and unchanged-project-hash checks.

- `FUN_120c6130` entry reference at `0x121332f0` is DATA with no instruction; `GlobalDataRefs` at that address returned zero decoded references. The zero is directional: the address holds the stored handler pointer, not an instruction operand.
- `VtableSlotDump` at table base `0x121332e4` reads slot `+0x0c` bytes `30 61 0c 12`, target `0x120c6130`. Stored-pointer relation confirmed; no table-base load, receiver, or live dispatch proven.
- Handler body dumps the trigger-adjacent sequence: flag mask `AND EAX,0x3e`, helper call `0x120c1ef8` at `120c614b`, vtable slot `+0x04` dispatch at `120c615d`, and indexed store at `120c6186`. Static ordering only.
- Helper `FUN_120c1ef8` has exactly one direct caller: `FUN_120c6130` at `120c614b`. No ordinary input admission, door identity, polarity, or reversible bound.

No runtime/input/implementation. No action support proven.

## Next

Iter1385: one grouped bounded trace from the indexed store at `120c6186` toward any state-read/visible-result consumer, resolving whether the handler writes an observable door state. No runtime/input without a proven ordinary path and reversible bound.
