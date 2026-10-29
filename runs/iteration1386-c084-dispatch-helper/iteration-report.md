# Iteration1386 — C084 dispatch-helper trace stage

Outcome: PARTIAL. Start4/10, interval4/4. C084 acceptance unchanged and unmet. Review due now at N4. No product source, tests, or documentation changed.

## Acceptance crosswalk

1. **Native same-instance door contract — UNMET.** No door identity, initial state, ordinary action, admitted result, or reverse result.
2. **Existing L1_3 viewer reversible transition — UNMET.** No implementation.
3. **Same-session Kotar continuation — UNMET.** Door prerequisite absent.
4. **Refusal/fault coverage — UNMET.** No supported door boundary.

## Grouped trace

Two bounded read-only Ghidra queries in disposable Client copies passed positive-control, query-verifier, cleanup, and unchanged-project-hash checks.

- `FUN_120c1ef8` (body `120c1ef8..120c20c9`) is the flag-mask dispatch helper called from the handler at `120c614b`. Body contains branch/string refs and three factory-style calls (`0x12039410`, `0x12038b10`, `0x12038470`). Decompile output empty. No door identity, admission, or state semantics.
- `FUN_120c1ef8` has exactly one direct caller: `FUN_120c6130` at `120c614b`. The static chain terminates inside the handler; no external door-state reader or ordinary input admission is proven.

No runtime/input/implementation. Four interval starts produced static handler/slot/helper ordering only. Mandatory N4 review follows.

## Next

Request mandatory re-strategist @slow review: assess evidence completeness, verification proportionality, repeated partial/no-product starts, and gameplay value. No C084 start beyond review without its executable decision.
