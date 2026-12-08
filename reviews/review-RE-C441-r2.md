# RE-C441 r2 early review — revise to package-wide producer reachability

**Decision: `revise_approach`; same open RE-C441 r3/G3/N3.**
`acceptance_met:false`, `gameplay_target_met:false`, `cycle_closed:false`,
`project_complete:false`. Baseline2544; r2 review baseline2545; final interval
2546–2547,2/3; cycle3/10. Canonical starts/reports2545–2547 all remain
`partial`; no failed, interrupted or unfinished ID exists. R3 review
baseline2547, next2548, review by2550. Seven ceiling starts remain. No reporter,
activation, REPORTS reset or cycle rename.

## Actual behavior and limits

No product behavior was added in2545–2547. Iteration2545 bound the P382
page274 prerequisite to Hero `QST_1_0_1` count and
`L1_Svetlograd_n1_GetWeapon==2`. Iteration2546 reports seven Kotar->Hero
`QST_1_0_1` `0x05000001` call sites and predecessor guards on
`LastPhrase`16546/13600/13612/10443. Its ordinary configured Kotar probes
reached page16546->12711 and then either the known `QST_1_0_51`/MainQuest1
farewell or a refusal after that state. No ordinary displayed path reached a
paper transfer. Iteration2547 only requested this review. All claims remain
PORT_ONLY; no native/captured/admitted parity is inferred.

The retained `kotar-after-farewell.journey` is a closed calculated checkpoint
with Kotar repeat/MainQuest state and the known bracelet owner row. It is not a
paper producer, raw graph census or ordinary transfer artifact.

## Artifact audit and first missing predicate

`evidence/product-iteration-2546.json` and its finish body are summary-only.
They retain neither the seven node indices nor ordered operands, command shape
(bare tag-50 move versus call-result assignment), enclosing replies, complete
predecessor guards, source-owner writer, raw scan output or source/resource
hashes. The saved checkpoint does not fill those gaps. Therefore the seven-call
count and guard list are useful leads, not a complete producer contract; the
initial/farewell non-observation also does not prove package-wide absence.

Current source confirms the implementation gap. The bare transfer arm in
`replay/cs_dialogue.py:534-566` uses argument1 as destination but omits the
source debit. `PlacedSession._owners_after_item_commands` already conserves a
named non-Hero source when the command carries `source`. The separate P382
call-result arm at lines624-644 still reverses the measured
`(source,destination,item,amount)` contract and remains parked.

The first missing predicate is still **an authored writer that makes
`QST_1_0_1` available at the exact Kotar transfer source, plus an ordinary
displayed-choice path from an authored dialogue entry to one transfer into the
live Hero**. A static transfer node alone is insufficient.

## R3 executable interval — 2548–2550

1. **2548 — package-wide source-writer and entry-reachability binding.** Do not
   repeat the initial/farewell CLI probe. Use the existing PAK resolver,
   CScript parser and ownership census for one exact-item/owner question:
   enumerate every packaged item command that can write or deplete
   `(L1_3.P1_Kotar,QST_1_0_1)`, every authored writer of the relevant
   `LastPhrase`/`LastAnswer` state, and every packaged dialogue entry that can
   reach the seven transfer nodes. Retain each call's node index, command shape,
   ordered operands, amount, enclosing phrase/reply, predecessor guards and
   source-writer path with exact resource/source hashes and raw output. Use the
   known `QST_1_0_51` farewell and the P382 `QST_1_0_1` calls as positive scan
   controls. Select at most one complete ordinary displayed path. If the exact
   census proves no source writer and no authored-entry route to any transfer,
   retain that bounded negative and request early review to close; do not
   implement. If the only candidate is C440's parked call-result direction,
   stop for review rather than changing it here.
2. **2549 — implement only the proven paper move.** Reuse `cs_dialogue`,
   `PlacedSession._owners_after_item_commands`, `script_owners`, the live Hero
   owner and existing item-command validation. For the exact proven bare
   transfer, preserve `(from,to,item,count)`, publish the source and stage source
   debit/Hero credit atomically. Missing or insufficient source, wrong item or
   amount, and unsupported mixed effects must preserve owner, ledger, session,
   page/status and requests. Restore the exact source and retry the same control
   once. No second owner model, manual reward API, save schema or generalized VM.
3. **2550 — actual intended-consumer acceptance.** Run one distinct OS child
   through the real ordinary terminal from the proven authored entry, using
   only displayed choices. Print the exact Hero `QST_1_0_1` row/reference971/
   amount1, close/reopen without duplication and continue one ordinary supported
   action. Retain parent/child PID, argv, return code, raw stdout/stderr bytes,
   exact before/after Hero and script-owner rows, committed values, ordered
   requests, page/`last_reply`, walker state and current source/resource hashes.
   Wrong-choice, reached source refusal and identical retry controls need
   complete non-vacuous state joins. After the last edit run only directly
   affected evaluator/session/owner/dialogue tests, then the ordinary child once.

N is a maximum, not a quota. Review early on achieved acceptance, a decisive
package-wide absence, material route invalidation, necessary protected-file
change, repeated equivalent failure or immediate safety stop.

## Boundaries and operational assessment

This remains the same standalone owned-item producer outcome. No P382-to-P618
transfer correction, P618 local query/grant, bow/arrows, equip/unequip,
commerce, combat, new save schema, manual dialogue state, synthetic checkpoint,
native/captured/physical parity or optimization claim is authorized. Existing
native evidence is sufficient for initial binding; no user launch is required.
C439 graphical proof, C426/P333, full P251 child55/Diary and native absent-root
allocation remain parked. G3 and `project_complete:false` remain PARTIAL.

The operational bottleneck is missing retained graph provenance, not budget.
R3 changes the producer method from another initial/farewell probe to a bounded
cross-graph writer/entry census. Optimization is UNMEASURED; no user-only action
is required.

## Archives and default handoff

Verbatim r2 plan and pre-revision reports are archived as
`reviews/archive/RE-C441/task-plan-r2.md` and
`reviews/archive/RE-C441/iteration-reports-before-r3.md`. The revision
disposition is `reviews/archive/RE-C441/revision-r2-to-r3.json` with
`cycle_closed:false`. Recovery preimage:
`reviews/transitions/RE-C441-r2-to-r3.pre-revision.json`. Ready revision receipt,
written last: `reviews/transitions/RE-C441-r2-to-r3.json`.

Default independently verifies the specialist bridge receipt/result and exact
`@slow` invocation, records the completed RE-C441 r2 review/pending state, runs
`verify-revision`, aligns factual STATE/NEXT, then runs `revise`. Do not run
closed-cycle `verify-transition`/`activate`, reset REPORTS or dispatch a reporter.
Preserve starts/reports2545–2547, their partial outcomes, all immutable finish
bodies and prior archives. Latest review: `reviews/review-RE-C441-r2.md`.

Recommended sole Current NEXT: **RE-C441 r3/G3/N3 (baseline2544; review
baseline2547; cycle3/10; next2548; review by2550): bind one exact package-wide
Kotar source-writer/authored-entry route to QST_1_0_1, implement only that atomic
paper move if proven, and verify one ordinary terminal grant/close/re-entry
without duplication. PORT_ONLY; RE-C441 remains open.**

Unresolved blocker: no user-only action. The exact source writer, command shape
and ordinary authored-entry path remain technical dependencies.
