<!-- re-plan {"cycle_id":"RE-C112","revision":1,"status":"active","type":"Static downstream-chain input join","global_milestone":"G2","baseline_iteration":1491,"review_baseline":1491,"N":3,"latest_review":"reviews/review-RE-C111-r1.md"} -->

# RE-C112 — Static downstream-chain input join

## Coherent outcome and accounting

After C111's PARTIAL (1490: bounded INT3 watch `runs/iteration1490-c111-watch/watch_probe.py` exposed a silent patch failure — `PAGE_EXECUTE_READ`, `patch_landed:false`, readback `0xE8/0x57/0x55` — plus a menu-only drive; 1491: `VirtualProtectEx` to RWX plus `create_string_buffer` fixed the patch — `patch_landed:true`, `0xCC` at all three sites, old protect `0x20` — but the driven run froze with a near-black frame and 0 hits because WOW64 breakpoint handling — re-arm, single-step, event drain — is not implemented, so both zeros are harness non-evidence; zero product change; zero defects), take ONE bounded step with a DIFFERENT method in the DISTINCT outcome: join the modifier inputs statically, without any debugger or memory patching.

C112 r1/G2/N3, original baseline 1491, review baseline 1491, ZERO starts/reports (0/10), new interval 0/3, next 1492, review by 1494 (then 3/10), hard ceiling 10 unique substantive starts; all failed/interrupted/research-only starts count.

C111 CLOSED PARTIAL finalr1 at 2/10, acceptance false; both canonical COMPLETED starts 1490-1491 preserved verbatim, eight ceiling starts unused at that close. No r2. C110 CLOSED PARTIAL finalr2 at 5/10 preserved; C109/C108/C107/C106/C105 PARTIAL, C104 COMPLETED, C103 PARTIAL, C102 COMPLETED, C101 PARTIAL, C100/C099/C098 COMPLETED preserved; C097/C096 PARTIAL, C095/C094/C093 COMPLETED unchanged. G2/G5/G6 and the whole project remain incomplete.

## Required-input producers and dependent work

1. PRODUCERS REUSED. C110's static map stands (reader `0x1209D794` writes only the base sheet; coherent caller `0x1209C29B`; callee `0x1203F6C8` is an id-keyed registry lookup over `+0xbc`/`+0xc4`, entry key `+0x98`, special id `0x2c`; label row `sdb\\user_interface.sdb` 0x10c — do not re-map the reader, caller census, callee decode or label anchor here). C111's harness negatives stand (INT3 zeros are harness non-evidence under the freeze; patch mechanics and cleanup verified — do not relaunch the debugger here). C109's memory negatives stand (derived sheet not materialized at rest, base never mutated in place, no neighbourhood cache — the formatter is transient at draw time). C108's stability/source join stands (47 stable, present at load, no serialized counterpart). C107's screen join stands (5 MATCH, attributes base-vs-derived). Do not re-prove any of these here.
2. With NO game launch, NO input, NO debugger attach and NO memory writes, statically join the `0x1209C29B` post-reader path and the `0x12040CF4`/`0x12047C4C` downstream chain: decode each site's read set (function VA, instruction window, base-51 plus candidate-modifier input offsets each site reads) with section-mapped queries and an exact positive control for every zero claim; an unobserved site is a query limit, not evidence. Honestly unbound remainder stays unbound; no guessed modifiers or formatter VA.
3. Join the observed static read set against the modifier hypothesis over the observable subset: base input, modifier inputs or honestly-unobservable remainder. Label captured, admitted, PORT_ONLY and native claims separately.
4. Only on a bounded defect (one named formatter site with a stated visible contract) land a minimal port correction with its observing regression; otherwise make no product change. An unbound modifier set after the bounded static join closes partial with the exact reason.

## Observable intended-consumer acceptance

1. A static join record names the read set (or the exact blocker), with function VA, instruction windows, input offsets and query provenance (section-mapped queries, positive controls); no guessed addresses.
2. The read-set join covers the port expectation across named reads: each read (base input, modifier inputs) is matched, honestly unobservable, or mismatched with exact evidence. No silent narrowing of the comparison set.
3. Existing port behavior is unchanged unless a bounded defect with a stated visible contract is corrected; any correction carries an observing regression that fails before and passes after (or a stated reason it cannot), and the 1454 route, the C100 vicinity, the C102 onward/screen-map/HUD contracts, the C103 HUD map and the C104/C105/C106/C107/C108/C109/C110/C111 joins are not recertified here.
4. No runtime: no game process, no input, no debugger, no memory writes; run outputs under `project_root/runs/`. Only operator clears STOP.
5. Full finite pins for any product change (changed product, PAKs, scenarios, host config, configured save); otherwise the standing 1454 pins are referenced, not recomputed. No new observer framework or permanent checker floor.

## Verification, boundaries and checkpoint

Use existing behavioral tests only for a plausible bug in a bounded defect correction; remove obsolete wording/incidental-behavior pins rather than repin. Do not rerun the unchanged-product suite here. No game launch, no input, no debugger, no memory writes; no writes to authoritative/legacy roots; no global policy change, no persistence, no unrelated process termination. Optimization UNMEASURED unless matched baseline. Do not repeat C111's INT3 watch shape or C110's static reader/caller/census shapes as the method: those are archived producers, and repeating them is equivalent failure.

No all-saves rescans, no display-vs-save retries, no route-cause retries, no panel position-mapping retries, no screen-join retries, no save-menu hunt, no keyboard delivery retries, no whole VM, no debugger re-arm/single-step implementation, no live patching, native actor activation/AI/follow/combat, live pose/proximity, native close/audio/world parity beyond the recorded join, new slot/schema, trade/door/equipment/travel, parked campaign or C100–C111 recertification beyond reuse. If the join needs a small new bounded producer (one query descriptor or read-set table), record it as a producer, not as consumer acceptance; never widen gates or fake a fallback merely to close the record.

Review by N3/1494 (intervals 1492..1494), or early ONLY on achieved outcome, materially invalidated route/scope, necessary protected-file change, repeated equivalent failures with no useful in-plan alternative, or immediate safety stop. At 10 close honestly; no renamed extension.

Resolve `automation.host_paths`; guard every mutation inside project_root. Protected authoritative/legacy roots immutable; runtime changes only under `runtime/disposable/work`. No new primary/driver/role mapping or user approval gate. Common mode/STOP/pause/mode/owner/input/intervention rules remain; only operator clears STOP, C089 clearance is not perpetual.

## Transition handoff

Review: `reviews/review-RE-C111-r1.md`; close_partial, cycle closed, project incomplete. Verbatim superseded final r1 plan/BOTH reports/closure: `reviews/archive/RE-C111/{task-plan-r1.md,iteration-reports.md,closure.json}`. Recovery: `reviews/transitions/RE-C111-to-RE-C112.pre-transition.json`. Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C111-to-RE-C112.json`. Closed-cycle reporter input: `reviews/archive/RE-C111/reporter-inputs.json`. No reporter for in-cycle revision closures (no prior revision closure exists for C111).

Default verifies authentic completed bridge/actual agent_id, verify-transition; preserves 1490-1491 canonical COMPLETED bodies, Iteration1411/history/136 lessons/all accounting; aligns sole STATE/NEXT at 1491; then activate. After verified transition activation and one verified closed-C111 reporter acknowledgement, next 1492. No new user gate. C110 CLOSED PARTIAL finalr2 and C109/C108/C107/C106/C105/C104/C103/C102/C101 closures stay historical. Reviewer does not edit STATE/status/RESULTS_RU/product/evidence, dispatch, activate, stage or commit.
