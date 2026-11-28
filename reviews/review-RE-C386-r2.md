# RE-C386 r2 final review — CLOSED PARTIAL (PORT_ONLY)

**Decision: `close_partial` → RE-C387 r1/G2/N3.** Cycle baseline2375; final review baseline2376. Canonical partial starts/reports2376–2377 remain preserved (final interval2377, 1/1; cycle2/10). No failed, interrupted or unfinished start remains. The eight unused ceiling starts do not transfer. `gameplay_target_met:true`, `acceptance_met:false`; G5 and `project_complete:false`.

## Actual behavior and retained proof

- Distinct OS children ran the production Journey widgets with mocked mainloop: producer PID16212 and fresh reader PID3824. The producer resumed pinned paid2, earned both P251 audiences and reply12873 close, took `tg_exit_L21_2.scr`, stepped twice and visibly wrote 3242-byte schema27 SHA `57395aa828bd6d0662812cb5eb9f323b60bf88b2eacf5d2039458329060b7535`.
- The altered-L11 document SHA `e78b22d4941b4c062f6c013f8e73a3cd43a33417a08d1dfe7e18bd2576e9b5d2` received the named refusal. The emitted `print_inspect` row, two direct-child combobox values and both document hashes were equal across that refusal. The same Load control then accepted the unchanged valid document and restored its walker plus the checked owner/request/script/party/Diary fields.
- The held reader reached Commander7649 and consumed7651 with only `L12_Colonel_povtor` 2→1. The distinct fresh reader reached7649 `[7650,7651]` without choosing. Hero `812×995+532×1`, sole P543 MON5, ordered P251 requests, script owners, party and Diary were retained in the checked projections.
- Current test, `input_play.py`, `placed_terminal.py`, `placed_checkpoint.py`, paid2, valid and invalid document hashes match the manifest. Recorded verification is two tests OK in61.645s; this review did not rerun tests, builds, game, debugger, input or capture. Optimization is UNMEASURED.

## Why r2 does not meet its declared acceptance

1. **The root and every pump/wait are not gated.** `run_viewer` patches `Toplevel` and `mainloop`, but `input_play.main` creates `tkinter.Tk()` directly at `replay/input_play.py:1191`. `wait_page`/`wait_level` gate only before their loops; inner `panel.update()` calls are ungated. This is narrower than the required gate before root creation and every pump/wait, although `panel_tools` no longer calls the foreground-activation APIs.
2. **Panel/path preservation is incomplete.** The snapshot is `PlacedTerminalSession.print_inspect`, which omits adopted `checkpoint_path`, selector values/current selections, choices, markers, ground goal, visible controls and path-entry text. The test adds only two direct-child `TCombobox` display values. It does not compare the complete declared panel hierarchy or adopted path.
3. **The valid retry is not a declared document-derived row equality.** Only walker X/Y are compared to the saved document; eight other fields are compared to the held observed row. Identity/checkpoint identity, resumed, origin/step, publication/closed/delivery state and the complete emitted-key expectation are not asserted. The held pre-reply7649 row is computed but not appended to the manifest; only saved/refused/retried/post7651 and fresh7649 are retained.
4. **Provenance is still partial.** The manifest retains PIDs, stream hashes, state events and five source/input hashes, but no argv, exact widget-action log, `placed_session.py` hash, P251/Commander or packaged-resource pins, or pre/post source capture. Stream files are present and empty. This is a material improvement over r1, not the complete provenance required by the plan.

No schema27 product defect was reached. Canonical reports, evidence and finish bodies remain verbatim; this review narrows “complete preservation” and “all snapshots” to the actually retained projections/events. R2 was the final authorized same-tail repair, so no r3 is permitted.

## Operational finding and successor

The r1 foreground-activation defect is fixed and the distinct-child route is useful. The remaining bottleneck is not another schema27 proof-tail revision: r2 again stopped at incomplete root/pump gating, panel projection and provenance. Park those C386 limits and use the working mocked-mainloop child pattern for a different intended consumer.

Select **RE-C387 r1/G2/N3**, baseline/review baseline2377, next2378, review by2380. Exercise C366's already-implemented moving actor-to-different-actor marker gate through the real production Tk callback in a distinct background-safe OS child. This is materially different from C374's static callback census and C366's unavailable window-free seam.

1. Bind the exact l10_5 P756→P551 marker rows and reuse C331/C332's earned l10_5 route plus C326's generated marker-event pattern. Gate before root/Toplevel creation, each event and every pump/wait; no foreground activation or physical pointer.
2. Start P756 motion, retarget to the current P551 marker, and retain old/new tokens, selector/choice, XY, frame and full session state. Inject one reached P551 scheduling refusal; require exact preservation and same-event valid retry.
3. Reject a stale P756 marker/event after replacement, then play P551 page5077/reply568. Require only `L13_female1_povtor` 0→1 with owner/ledger/requests/party/Diary retained and no duplicate effect. Run only the directly affected Tk/Journey tests.

Acceptance is production-callback PORT_ONLY behavior, not physical pointer, screenshot/visual, native/captured parity, a new save schema, P55/Vega/Diary installation, commerce or optimization. User assistance is not required.

## Default handoff and reporting

Keep `Iteration: 2377`, mode, STOP, ownership, role mappings, both C386 starts/reports and searchable STATE history. Record **RE-C386 final r2 CLOSED PARTIAL at2/10**: schema27 production-widget Save, altered-L11 refusal, valid retry, held7651 and fresh7649 behavior are accepted PORT_ONLY; root/every-pump gating, complete panel/path preservation, document-derived emitted-row equality, held pre-reply snapshot and complete provenance remain unproved.

Verify `reviews/transitions/RE-C386-to-RE-C387.json`, align factual STATE/NEXT without rewriting owner edits, then `activate`. Dispatch and acknowledge one C386 reporter using `reviews/archive/RE-C386/reporter-inputs.json` and a fresh parent-clock `recorded_utc` before beginning2378. Sole NEXT after verified transition and acknowledged reporting: **RE-C387 r1/G2/N3 — next2378, review by2380: exercise the production l10_5 P756→P551 moving-actor marker retarget, reached refusal/same-event retry, stale-A rejection and P5515077/568 continuation in a fail-closed background-safe child (PORT_ONLY).**
