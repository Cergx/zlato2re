# Iteration1383 — C084 door-lead inspection stage

Outcome: PARTIAL. First start1/10, interval1/4. C084 acceptance unchanged and unmet. No product source, tests, or documentation changed.

## Acceptance crosswalk

1. **Native same-instance door contract — UNMET.** No current door identity, initial state, ordinary action, admitted result, reverse result, or consumed semantics were established.
2. **Existing L1_3 viewer reversible transition — UNMET.** No implementation; no scene pixels consume live door state.
3. **Same-session Kotar continuation — UNMET.** The door prerequisite is absent; no separate movement/dialogue defect reproduced.
4. **Refusal/fault coverage — UNMET.** No supported door boundary exists to exercise.

## Bounded trace

Two read-only Ghidra queries in disposable copies passed positive-control, query-verifier, cleanup, and unchanged-project-hash checks.

- Server `FUN_140315f4` (body `140315f4..14031841`) re-confirms the BLK_DOOR publication path: factory `0x1405c83c` call at `14031680`, record-stream dispatch. Decompile output was empty for this query; only string/instruction information recorded. No runtime hit, level transition, or interaction edge.
- Client `FUN_120c6130` (body `120c6130..120c6308`, `__thiscall (this, uint*)`) has one DATA entry reference at `0x121332f0` and no direct callers. Nearby listing shows trigger-adjacent dispatch context, not an ordinary input path. No door identity, admission, or polarity.

Retained leads remain starting points only: five BLK_DOOR records with open/close trigger strings, the Server publication contract, one temporal field transition without proven open/closed mapping, and a fixture coordinate that is not an admitted target. The existing viewer (`replay/interaction.py`, `replay/native_interaction.py`) records no door action; recorded clicks near doors/doorways are move-only.

No runtime launch, input, memory write, gameplay action, or implementation occurred. No target-specific bound or visual identity exists to support an action.

## Next

Iter1384: one grouped bounded trace from the Client trigger-adjacent dispatch toward any ordinary input admission, resolving whether a supported reversible door action exists in the current configuration. No runtime/input/implementation without a proven ordinary path and reversible bound.
