# RE-C386 r1 review — revise to r2/N1; widget behavior earned, declared acceptance not met

**Decision: `revise_approach` → RE-C386 r2/G5/N1.** Keep cycle RE-C386 and baseline2375; review baseline2376. Preserve canonical partial start/report2376 (cycle1/10; r1 interval1/2). Start2377 is the only new start, with review by2377. The cycle remains open; no reporter, closure, reset or cycle rename. `gameplay_target_met:true`, `acceptance_met:false`; G5 and `project_complete:false`.

## Actual behavior and retained proof

- PID6684 invoked production Journey widgets with mocked mainloop, resumed pinned paid2, played both P251 audiences and reply12873 close, took `tg_exit_L21_2.scr`, made a legal step and visibly wrote a 3242-byte schema27 document. The retained saved hash is `57395aa828bd6d0662812cb5eb9f323b60bf88b2eacf5d2039458329060b7535`; the saved walker is `(3906,2914)`, origin `(2400,1125)`, step12.
- The retained rows show Hero `812×995+532×1`, sole P543 `MON_1_0_1=5`, ordered P251 requests, `L06=41/L11=2/L12=2/L13=1`, an altered-L11 named refusal, same-control valid retry, held Commander7651 with only Colonel2→1, and a fresh invocation at Commander7649 `[7650,7651]` before choice. These are accepted PORT_ONLY widget behaviors at the retained artifact's source scope.
- Recorded verification is `ZLATO2RE_TK_UI=1 python -m unittest tests.test_c386_schema27_journey: OK in 60.259s`. This review did not rerun tests, builds, game, debugger, input or capture. Optimization is UNMEASURED.

## Why r1 does not meet its declared acceptance

1. **The run was not background-safe as declared.** `tests/test_c386_schema27_journey.py:75-88` calls `panel.lift()`, `panel.focus_force()`, `AttachThreadInput`, `BringWindowToTop`, `SetForegroundWindow` and `SetFocus` before `_probe_gate`; imported `_choose_exit` also forces focus. This is the C351 focus-first driver that the C385 review explicitly said not to reuse, and it violates the active plan's “No AttachThreadInput or focus reclaim” boundary. Operator-away authorization does not turn this into background-safe evidence.
2. **Current source and retained run do not join.** The manifest pins test SHA `ad4c46d177502e4852479f42d00f56b8c5213cbc854ed437d8720ef9c9d56985`; current tracked `tests/test_c386_schema27_journey.py` is `d4651f0e3818340dc3a3d3515062ac9246119fe61efc991a14dd895071b53876` at HEAD `c116831c61a70b7406d43c166ff8d217c840933c`. The current test appends `held-7651`, but the manifest has only saved/refused/retried/fresh-page7649 events. The recorded OK therefore cannot be attributed to the current test bytes.
3. **Panel and changed-live-state proof are incomplete.** The test saves, then loads the invalid document without the planned second Step. It snapshots only `PlacedTerminalSession.print_inspect` plus direct-child `TCombobox` display values. It does not preserve choices, marker rows, ground goal, visible controls, path-entry text or the session's adopted checkpoint path.
4. **Manifest provenance is incomplete.** It records one PID, no argv/action log/stream paths or hashes, only test/input_play source hashes, no invalid-document digest or post-retry valid digest, no pre/post placed-session/terminal/checkpoint/resource pins, and no held pre-reply7649 row. Both viewer invocations share PID6684; they are fresh argv invocations, not distinct OS children.

The canonical2376 report, evidence and finish body remain verbatim. Their “background-safe” and “exact session/panel/document preservation” wording is narrowed by this review. This is a harness/source-consistency failure, not a reached schema27 product defect.

## Executable r2 outcome

1. Replace the C386 focus-first gate and all imported focus-forcing helpers with a fail-closed background-safe mocked-mainloop child pattern. Gate before root/Toplevel creation, every path/selector edit, widget invocation and pump/wait. Do not call lift/focus_force/AttachThreadInput/BringWindowToTop/SetForegroundWindow/SetFocus. If the gate refuses, record refusal without input; do not substitute foreground activation.
2. Run the producer and fresh reader as distinct OS child processes. Earn the same schema27 route through actual production controls. After visible Save, Step again to a different XY before the altered-L11 Load. Capture a declared complete session+panel+path key set before load, after refusal and after valid same-control retry; assert exact equality and all document-byte preservation.
3. Derive the expected restored row from the valid document and closed-load contract over a declared emitted-key set. Retain held pre/post7651 rows and the fresh pre-choice7649 row; assert only Colonel2→1 and no duplicate owner/ledger/request/party/Diary effect.
4. Retain child PIDs, argv, exact widget actions, stdout/stderr paths and hashes, every input/output document digest, complete snapshots, and pre/post hashes for the test/harness, `input_play.py`, `placed_session.py`, `placed_terminal.py`, `placed_checkpoint.py`, paid2/P251/Commander and packaged resources. Reconcile the final current-source hash with the run manifest before claiming success.
5. Rerun only `tests/test_c386_schema27_journey.py` once after the final edit. Change product code only if the corrected consumer reaches a concrete defect; otherwise this is harness/evidence completion.

Acceptance remains PORT_ONLY production-widget behavior. No OS pointer, foreground/capture, screenshot/visual proof, native/game/debugger launch, open-page Save, generalized save, new route planner, generic checkpoint framework, second schema26 branch, Vega/Konal, installed quest/Diary, commerce or optimization. User assistance is not required.

R2 is the final authorized repair of this proof tail. If its declared acceptance remains incomplete, the next review must close RE-C386 honestly as PARTIAL rather than create another same-tail revision. The nine unused ceiling starts do not transfer to a renamed cycle.

## Default handoff

Archive r1 plan/reports verbatim before replacement; preserve start/report2376 and its partial outcome. Verify `reviews/transitions/RE-C386-r1-to-r2.json`, align factual STATE/NEXT without rewriting owner edits, then apply `revise` (not closed-cycle `activate`). Do not dispatch a reporter. Sole NEXT after verified revision: **RE-C386 r2/G5/N1 — next2377, review by2377: rerun the earned schema27 production-widget consumer through a true fail-closed background-safe child route with complete changed-state/panel/path/file preservation and source/stream/resource provenance (PORT_ONLY).**
