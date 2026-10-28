# RE-C082 Iteration 1370 — PARTIAL

## C081 reconciliation

C081 remains CLOSED COMPLETED (`acceptance_met:true`, `project_complete:false`); no original requirement remains. The existing single crosswalk, `runs/iteration1363-rl5-owner-capture/c081-acceptance-crosswalk.md`, is the consolidated list: all eight original gates map to accepted iteration1362 attempt4 evidence and are marked satisfied. It distinguishes the corrected evidence/checker failures from product behavior. No C081 product defect was demonstrated; no gate, requirement, or test floor was reopened. The `242/242` finalizer count is not an acceptance floor.

## Grouped C082 candidate, eligibility, and request stage

The bounded `.inv` scan parsed all 238 members in `scripts.pak` and all 4 in `scripts.update.3.pak`, with zero parse failures. Six base-archive rows resolve to `SWR_1_06_2`: five ordinary-looking NPC/trader inventory resources and `q68.inv`. Those resource names/rows are source clues, not proof that the item is non-quest or that a player source path exists. `scripts\inventory\hero_items.inv` is unchanged from retained evidence (103 bytes, SHA-256 `049a33352aa565aea1da593fc8f7d25258ec482a0ccbc144fb2ebe74504d3d8e`) and contains only `MON_1_0_1` → ref812. The exact packaged `items\data\548.itm` (195 bytes; SHA-256 `cdb4b4ab504ff23c6206faa005e51eba6cf958a5c3ef651aa336e2137d2e2bf5`) remains Tag4/template548 with unresolved header `[0,132,1]`, weight26, and opaque tail; quest/equip semantics remain unknown. The update archive has no candidate member. The retained iteration1368 same-session row is owner2/index99/kind0/ref548/amount1/flags132; membership does not establish non-quest status or a gate pass. Full probe output: `runs/iteration1370-c082-native-contract/contract-probe.json`.

A read-only Ghidra pointer-target query decoded the dword at `0x12131398` as `0x120b2fb8` and, within a rolled-back transaction, recovered `FUN_120b2fb8` body `0x120b2fb8–0x120b315e` (423 bytes). Its generic boolean predicate indexes the `DAT_12110edc` item table and checks seven requirement dwords at `+0x38,+0x3c,+0x40,+0x4c,+0x48,+0x44,+0x50`; each threshold below2 bypasses its check, otherwise the corresponding actor-stat getter must meet it. `FUN_1205e390` reaches a `+0x58` eligibility call for selected item categories. This recovers predicate structure, not candidate548's table index/fields, current actor values, or actual result. The base Ghidra project had no defined function at the target; `CallersOf` found one DATA reference from `0x12131398`. The pointer-target query created a temporary boundary and rolled it back. Read-only query logs: `runs/iteration1370-c082-native-contract/query-console.log` and `runs/iteration1370-c082-native-contract-vtable/query-console.log`.

The reused event0x49 trace (`FUN_120697ec`) reaches `FUN_120a38e8` modes7/8 with selected item index, UI field `this+0x188`, and `this+0x18c`; `this+0x1d4` selects mode7 versus8. The builder rejects unless its `param_2` equals the selected record's `+0xac`, then stores default-mode entries at `this+0x24` with stride `0x18`: `[param_1,param_4,0,param_2,param_3,0xffffffff]`. This establishes the item-record match on `param_2`; it does not prove `param_3`'s destination semantics or a completed transition. The event0x49 physical producer and the downstream queued-request consumer remain unresolved. The prior 86 direct callers to the builder are not consumer evidence. The positive-controlled `.text` lead scan found 392 direct absolute references to `DAT_12110edc`, including the retained `0x1205debe` control; linear decoding does not exclude embedded data or computed aliases.

Both read-only Ghidra project-copy queries passed their marker/positive-control checks, kept project hashes unchanged, and verified cleanup. No runtime input, item activation, save write, or production mutation occurred. The product still lacks an ordinary RL_5 Equip/Unequip action and a supported source path for this candidate; this is an unmet planned capability, not a reproduced regression.

## C082 acceptance-to-evidence map

| Unchanged requirement | Evidence and status |
|---|---|
| Same-owner, eligible non-quest item carried↔equipped by an ordinary action in RL_5 | **Not accepted.** Candidate548 membership and a generic static predicate are known; non-quest classification, candidate-specific gate result, source/destination consumer semantics, and RL_5 action/source are not. |
| Preserve through supported movement and current-camera Zemfira dialogue/close | **Not exercised for C082.** No forward item transition was proven. |
| Reverse action and conserve identity/quantity | **Not exercised.** No forward transition exists to reverse. |
| Relevant refusals and one connection-only transfer-edge fault/retry | **Not exercised for C082.** C081 fault evidence is not a substitute for this item-action edge. |

C082 acceptance is unchanged. No new requirement, assertion floor, permanent test, or implementation was added.

## Classification, tooling, and accounting

- **C081:** no remaining original gates; no demonstrated product defect. The crosswalk classifies earlier independence/process-boundary/projection problems as evidence/checker failures corrected by attempt4.
- **C082 product regression:** none reproduced. The absent RL_5 item action/source is a planned capability gap. Remaining work is evidence and native-contract closure, followed by unchanged actual-consumer acceptance.
- **Tool/checker failures:** `find` returned OpenRouter HTTP 402; direct literal searches and retained artifacts were used instead. The first probe run stopped because `fn_bounds` could not validate the known Ghidra Client function `0x120a38e8`; it snapped to `0x120a0b84` (11,620 bytes) and reported the target mid-instruction/UNVALIDATED. This heuristic mismatch is not product evidence. The probe now records that limitation; section-mapped decode and the pointer-target Ghidra query supplied the bounded follow-up.
- Iteration1370 is the eighth counted C082 r2 start (8/10), completing the N=3 interval (3/3) after review1367. Finish PARTIAL; the scheduled re-strategist review is due before start1371. Require review of unchanged-acceptance evidence completeness, verification proportionality, repeated fragmentation, and gameplay value of the next direction. Keep C082 r2 and every start; no reporting/cycle closure is due. The whole project remains incomplete.

See `evidence/product-iteration-1370.json`; C081 crosswalk above remains the only consolidated C081 list.
