# Iteration1382 — C083 grouped dispatch-trace stage

Outcome: PARTIAL. Final start10/10, interval3/3. Original C083 acceptance remains unchanged and unmet. No product source, tests, or documentation changed.

## Acceptance crosswalk

1. **Native-backed nonlethal LIFE consequence in the existing RL_5 viewer — UNMET.** No new input, attack, result, LIFE transition, target-specific upper bound, or viewer change occurred. The missing attack command remains a planned capability gap, not a reproduced regression.
2. **Same-session settled walk and current-camera Zemfira entry/close after the attack — UNMET.** The attack prerequisite remains unmet; no separate movement/dialogue defect was reproduced.
3. **Invalid/stale refusal and single-application fault coverage — UNMET.** No supported attack boundary exists. No unrelated refusal matrix or test floor was added.

## Grouped static trace

Five bounded read-only Ghidra queries ran in disposable copies with passing positive-control, query-verifier, cleanup, and unchanged-project-hash checks.

- `FUN_14017aa4` (entry `14017aa4`, body through `140182bd`) has one DATA entry reference at `0x1408e4b0` and no direct callers. A `GlobalDataRefs` query for `0x1408e4b0` returned zero decoded references; a query for the adjacent table base `0x1408e4a4` also returned zero. The zero is a directional matcher result: the address is the value stored in a slot, not the operand of a decoded instruction.
- `VtableSlotDump` at table base `0x1408e4a4` reads slot `+0x0c` bytes `a4 7a 01 14`, resolving the target `0x14017aa4`. That slot confirms the stored-function relationship without resolving ordinary dispatch: nothing in these results identifies which register holds the table, where the table base is loaded, which receiver loads it, or whether a live object dispatches through this slot.
- The handler dumps the full selected-handler path: admission/type flags, producer/global dispatch, row-bitmap checks, two distance computations, a distance comparison, then the writer call `CALL 0x1401d690` at `14017e47` in the comparison-taken arm. Static ordering only; no execution, no target identity, no branch outcome, and no selected result.
- The writer caller `FUN_14019b84` has exactly one direct caller, `FUN_1401c0f8` at `1401c1cc`. Its dumped body confirms the writer call site `1401a08c` and no decomposable ordinary entry point was established. Decompile output was empty for that function with this query; only string/instruction information was recorded.
- Class names were not recovered. There is no target-specific nonlethal upper bound, no active calculator result, and no LIFE application evidence from this trace.

No action was delivered because no ordinary input path and no target-specific safe upper bound were proven.

## Limits

- No runtime launch, input, hover, memory write, memory capture, gameplay action, product edit, test/doc change, or new requirement/test floor occurred in this iteration.
- Upstream `find` judgment failures remain external infrastructure limits; local exact reads and bounded Ghidra queries replaced the affected work. No negative conclusion depends on `find`.
- The mandatory boundary review follows immediately because start10/10 is consumed.
