# RE-C415 r1 final review — CLOSED PARTIAL; select production P333 continuation

**Decision: `close_partial` → RE-C416 r1/G5/N2.** C415 baseline/review baseline2456; starts2457–2459 count (3/10; final interval3/3). All three canonical reports are `partial`; no failed, interrupted or unfinished start remains. `acceptance_met:false`; G5 and `project_complete:false`. The seven unused ceiling starts do not transfer. One C415 reporter is required after verified C416 activation.

## Actual behavior and retained proof

- `replay/placed_terminal.py:4222–4229,4268–4272,4737–4808` now admits `L33_P333_PROFILE` past the generic commander precheck and dispatches the staged schema28 loader. The recorded terminal child walks from x2010 to x2022, refuses an invalid committed-delta document, retries the valid document at x2010, then Restarts page-free at x2208/y576 with unchanged checkpoint bytes. Recorded check, not rerun: `tests.test_c415_held_load_repair` 1 OK4.140s.
- `replay/input_play.py:748–790,876–923,8418–8473,8549–8601,8991–8995` classifies schema28 at argv/Journey resume, installs the exact l3_3 context, routes in-session Load and exposes the earned P333 launcher. Recorded check, not rerun: `py_compile` plus `tests.test_c415_held_load_repair` and `tests.test_c414_l33_p333_consumer` 2 OK13.014s.
- `tests/test_c415_tk_schema28_w.py:69–176` uses real Tk widgets with a mocked mainloop. The production launcher, Save and Load controls write and reload a 2008-byte schema28 document whose SHA-256 equals the earned source `a542002569916e6dfc3c6240bc88bddc9387e62777b8ff7f22a6f5c899efb220`. The held snapshot is exactly unchanged and page-free; a second `input_play.main` invocation restores `(2010,1318)` page-free. Recorded check, not rerun: gated test 1 OK13.159s.

This is calculated production-Tk PORT_ONLY behavior with programmatic widget invocation. No physical pointer, foreground/focus, screenshot, native admission/movement/timing/audio/RNG or captured/native parity was observed. Optimization UNMEASURED; no user action.

## First unmet predicate

**Production Tk held Load after deliberate live-state mutation is not exercised.** The widget test saves and immediately loads the same unchanged session; its exact snapshot equality is a same-state round trip, not restoration after mutation. The altered-state terminal proof in2457 does not establish the production Tk consumer. The next required P333 reopen/reply and no-duplicate predicates are also absent.

## Remaining acceptance gaps and corrections

- The reported “fresh argv child” is a second `input_play.main` call inside the same unittest process. `runs/iteration2459-c415/manifest.json` records one PID (9552), not a distinct OS process. It supports a second in-process argv invocation only; fresh-process acceptance remains unmet.
- The Tk test never opens P333, parses emitted `Choices`, selects4649 or compares post-reply state. No exact relation-effect cardinality or no-duplicate owner/request/progression proof exists for the graphical consumer.
- Wrong-path refusal/valid retry is absent. Open-page Save remains outside the plan boundary; no open-page Save acceptance is inferred.
- The 2459 manifest retains source/saved hashes, two argv lists, three session snapshots and statuses, but no child return codes, stderr, separate PIDs, stream hashes or complete product/test/resource hashes. The 2457 manifest likewise omits return code and product/test hashes. Complete C415 provenance is not established.
- Evidence2457–2459 and all immutable finish bodies remain unchanged. Their “fresh argv child” and broad consumer wording is narrowed here to a second in-process argv invocation. `present_identity.area_key=RL_5` remains a presentation constant; restored `checkpoint_identity.area_key=L3_1` is exact. No persistent tribe-state model is claimed.

## Operational finding and distinct successor

C415 coherently repaired the reached terminal gate, wired production Journey and exercised the actual widget Save/Load path in three starts. No repeated equivalent failure or measured bottleneck justifies optimization. Close at that integration; do not rename its missing artifact matrix as another fixture-only cycle.

**RE-C416 r1/G5/N2** adds actual post-resume P333 interaction through the production Tk consumer and completes the process-boundary contract:

1. **2460 — altered-state held Load and distinct fresh reader.** Through real background-safe Tk controls, step away from `(2010,1318)`, Load the saved schema28 and compare the complete restored session snapshot with the saved snapshot. Launch a separate OS child for the fresh argv reader; retain both PIDs, argv, return codes, streams and document hashes. Exercise one wrong-path refusal with visible panel/path/state preservation and valid retry.
2. **2461 — deliberate P333 continuation.** In the production Tk panel, open the nearest speaker, parse the actual page/selectable reply keys, choose the emitted4649 ordinal once through a Tk event, and retain exactly one relation-effect record. Compare declared committed/owner/request/party/Diary/walker/origin state before and after; reopening without a reply must publish no effect. Run only focused checkpoint, terminal and directly affected Tk/dialogue checks.

Acceptance remains production-Tk PORT_ONLY with real widgets, programmatic events and mocked mainloop; the fresh reader must be a distinct OS child. No physical pointer/native parity, generalized world save, persistent tribe-state model, new route planner, P55/Vega/Konal, quest/Diary installation, commerce, combat or optimization claim. Native parity and C414's broader matrix stay parked.

## Default handoff and reporting

Keep `Iteration:2459`, mode, STOP, owner, roles, searchable STATE, all three immutable finish bodies and C415 archives. Record **RE-C415 final r1 CLOSED PARTIAL at3/10 (PORT_ONLY)**: terminal altered-state Load/Restart/retry, production schema28 classification/launcher/Save/held Load and same-process second argv page-free restore are retained. First missing predicate: production Tk Load after live-state mutation. Distinct fresh-process restore, deliberate graphical4648→4649 continuation, exact no-duplicate state proof, wrong-path retry and complete provenance remain unmet.

Independently verify the specialist bridge receipt/result and bind its run ID. Run `python tools/re_workflow.py verify-transition --receipt reviews/transitions/RE-C415-to-RE-C416.json`, align factual STATE/NEXT without rewriting owner files, then `activate`. Dispatch and acknowledge one C415 reporter from `reviews/archive/RE-C415/reporter-inputs.json` with a fresh parent-clock `recorded_utc` before begin2460. Preserve starts/reports2457–2459; the seven unused C415 ceiling starts do not transfer. Sole Current NEXT after verified transition and acknowledged reporting: **RE-C416 r1/G5/N2 — next2460, review by2461: prove altered-state production Tk Load, distinct fresh-process restore and deliberate P333 continuation without duplicate publication. PORT_ONLY.**
