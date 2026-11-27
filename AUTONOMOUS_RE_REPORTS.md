<!-- re-reports {"cycle_id":"RE-C366","revision":2,"review_baseline":2277,"N":1} -->

# Active autonomous RE iteration reports

RE-C366 r2/G2/N1 — Redirect a moving actor approach from the current Journey map.
Cycle baseline 2275; review baseline 2277; both r1 starts/reports preserved.
Next 2278; review before 2279. No cycle close or report reset.
Pre-revision reports: `reviews/archive/RE-C366/iteration-reports-r1.md`.

<!-- re-start {"iteration": 2276, "iteration_id": "Iteration2276", "cycle_id": "RE-C366", "started_utc": "2026-11-27T14:01:46.595048+00:00"} -->

<!-- re-report {"iteration": 2276, "iteration_id": "Iteration2276", "cycle_id": "RE-C366", "outcome": "partial", "body_sha256": "b764cb8ca2396519c7520cf686adce8a84fbdc9dfb8124665f95bad71edbed4c"} -->
RE-C366 r1 opened the narrow map-retarget gate: a MOVING actor marker click may replace the active route only when it targets a different current actor; same actor, exit, ground, open-page and ambiguous-row cases still refuse. The existing token-bound publisher retires A and stages B from the presented walker state.

Verification: py_compile OK; focused tests.test_journey_walk 2 tests OK in 20.712s. The live-desktop c326 marker test skipped under the measured gate with and without the opt-in flag. No production l10_5 P756→P551 acceptance, B scheduling refusal/retry, or P551 reply 568 was proved in this start. PORT_ONLY; no native parity or real pointer input.
<!-- /re-report -->

<!-- re-start {"iteration": 2277, "iteration_id": "Iteration2277", "cycle_id": "RE-C366", "started_utc": "2026-11-27T14:52:43.458495+00:00"} -->

<!-- re-report {"iteration": 2277, "iteration_id": "Iteration2277", "cycle_id": "RE-C366", "outcome": "partial", "body_sha256": "bd11e3d58988c4f756a1debf28e4de1f52b0fa4a8ef5f474470fbc2af7f5ae57"} -->
RE-C366 r2 re-measured the live-desktop gate and refused: last input idle was 85891 ms, below the required 120000 ms, and the foreground window was the operator's Orca client. No focus change, map click, key or capture was performed. The c326 live marker test also skips under the same gate with and without the opt-in flag.

The narrow actor-to-actor retarget gate implemented at 2276 remains source-complete and checker-clean, but exact l10_5 P756→P551 production acceptance, B scheduling refusal/retry and reply 568 remain unverified. Generated Tk callbacks would not substitute for real pointer proof. PORT_ONLY; no native parity or whole-game completion.
<!-- /re-report -->

<!-- re-start {"iteration": 2278, "iteration_id": "Iteration2278", "cycle_id": "RE-C366", "started_utc": "2026-11-27T15:00:18.629869+00:00"} -->

<!-- re-report {"iteration": 2278, "iteration_id": "Iteration2278", "cycle_id": "RE-C366", "outcome": "partial", "body_sha256": "1c1fd7fb304215c8caf0b8f579c4c0cef5cdb7968a5a15315b979655f5358fbf"} -->
RE-C366 r2 searched for the authorized window-free callback route and found none: `journey_marker_click` is a Tk-panel closure depending on event coordinates, image label, marker rows and panel state, with no exported seam in replay/tools/tests. The live desktop gate still refuses input. No cloned handler, generated input or new display infrastructure was substituted.

Source-complete from r1: the narrow actor-to-actor retarget guard and token-bound publisher. Exact l10_5 P756→P551 retarget, B registration refusal/retry and P551 reply 568 remain unverified. PORT_ONLY; no native parity or whole-game completion.
<!-- /re-report -->
