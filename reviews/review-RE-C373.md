# RE-C373 final r2 review — CLOSED PARTIAL (PORT_ONLY)

**Decision: `close_partial` → RE-C374 r1/G2/N3.** Cycle baseline2319; review baseline2322. All five canonical starts/reports2320–2324 remain `partial` and count (final interval2323–2324, 2/2; cycle5/10). None failed, interrupted or remains unfinished. No r3, renamed C373 continuation or accounting reset is permitted. G5 remains PARTIAL; `project_complete:false`.

## Actual behavior and limits

- C373 added source-level rollback around post-install Journey publication. `journey_load` now saves/restores a wider session/panel/window/label projection (`replay/input_play.py:7896–8021`); `prepare_journey_panel` snapshots markers, selector values, audio, label and status and destroys an unpublished replacement choice frame on callback refusal (`5436–5521`). This is a product change, not consumer acceptance.
- Complete transactional preservation is not established. The snapshots are shallow references rather than a declared alias-free projection. `prepare_journey_panel` still destroys the old choice frame before later Journal/Inventory/Party/Trade callbacks (`5498–5516`), while its local snapshot has no choice/owned-child-view state; the outer Load rollback restores the old panel dictionary entry but does not rebuild that destroyed frame. This is a source-backed remaining risk, not an observed runtime failure.
- No distinct child invoked the production `Load journey` widget, no post-install publication refusal was injected, and no pre/refused state comparison, identical same-button retry or authored continuation was produced. `py_compile` and the broad Tk file's 8 harness errors/53 skips do not exercise this boundary.
- Evidence2324 records `FINAL_INTERVAL_COMPLETE_CONSUMER_PROOF_ABSENT`. The assignment records HEAD `0353692a52`, validator failures0 over2653 files and canonical finish-body SHA `29f1cc2d9794d594c14fd3f55ab3e3d8a01e066b8c451355cd4553880408da0e`; the retained finish file SHA is `d22428d202533725eec89f35e269e1ca4163b1985a801a2d7b6282a657eb3637`. This review ran no test, build, game, debugger, input or capture.

## Operational finding

R1 spent2321–2322 restating the acceptance requirement and running the broad legacy Tk file. R2 explicitly required the retained C365 child first, yet2323–2324 again expanded static snapshot lists without invoking it. Five starts produced no intended-consumer observation. The bottleneck is execution sequencing, not another schema, foreground probe, source census or renamed rollback cycle. Close C373 honestly and do not transfer its unused five ceiling starts.

## Successor — production moving-actor retarget

Select **RE-C374 r1/G2/N3**, baseline/review baseline2324, next2325, review by2327. This is a different playable outcome: complete C366's implemented moving-actor marker retarget through an actual production Tk callback, not another Journey Load rollback.

1. Reuse C331/C332's earned walking `l10_5` state and C365's real-widget, mocked-mainloop child pattern. Deliver a Tk `<Button-1>` event to the actual bound image-label callback for a source-backed multi-step actor A (`L0.P756_killer2` if reachable) and B (`L10.P551_Debted_Woman`). This is widget-consumer evidence only: no OS pointer, foreground, screenshot or native-input claim.
2. Observe A advance, then retarget to B without Stop or Go. Inject one one-shot B timer-registration refusal; immediately compare A's token/timer, presented XY, selection, owner/progress and frame, restore the exact binding, and retry the same B event. A must retire once; a stale A callback must not move B or open A.
3. Drive B to the ordinary P551 offer5077/568 and consume568. Require `L13_female1_povtor=1.0`, retained `L12_Colonel_povtor=1.0`, `532×1 + 812×1000`, ordered requests and no duplicate effect. Preserve named same-actor, stale/ambiguous-row, open-page and exit-motion refusals. Repair only defects reached through the production callback.

Acceptance is a retained distinct-child result plus focused directly affected actor/ground/exit tests. A shared callback seam is permissible only when the real widget event still traverses it; no cloned handler or replaced planner/VM. Calculated PORT_ONLY only. No new schema, native/captured parity, installed quest/Diary, commerce, P55 restart, C362 reopen, generic persistence or optimization claim. User assistance is not required.

## Default handoff and reporting

Keep `Iteration: 2324`, mode, STOP, ownership, role mappings, all five C373 starts/reports and searchable STATE history. Record **RE-C373 final r2 CLOSED PARTIAL at 5/10**: panel/session rollback was expanded, but complete preservation and the production button/refusal/retry/continuation remain unproven; existing accepted schema24 behavior is unchanged. Sole NEXT after verified transition and acknowledged C373 reporting: **RE-C374 r1/G2/N3 — next2325, review by2327: exercise the actual production moving-actor marker callback in a distinct window-free Tk child, prove A→B retarget with one-shot registration refusal/same-event retry, then play P5515077/568 with exact progress retention (PORT_ONLY).**

Verify the strategist bridge and bind its run ID; run `verify-transition` with `reviews/transitions/RE-C373-to-RE-C374.json`, align STATE, then `activate`. Dispatch and acknowledge one C373 reporter using `reviews/archive/RE-C373/reporter-inputs.json` and a fresh parent-clock `recorded_utc` before beginning2325. Recheck live STOP/owner/workflow gates.
