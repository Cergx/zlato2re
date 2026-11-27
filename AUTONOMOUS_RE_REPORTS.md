<!-- re-reports {"cycle_id":"RE-C366","revision":1,"review_baseline":2275,"N":3} -->

# Active autonomous RE iteration reports

RE-C366 r1/G2/N3 — Redirect a moving actor approach from the current Journey map.
Baseline/review 2275; first 2276 after verified C365 closure, C366 activation
and acknowledged C365 reporting. Review by 2278, before 2279.
Closed C365 reports: `reviews/archive/RE-C365/iteration-reports.md`.

<!-- re-start {"iteration": 2276, "iteration_id": "Iteration2276", "cycle_id": "RE-C366", "started_utc": "2026-11-27T14:01:46.595048+00:00"} -->

<!-- re-report {"iteration": 2276, "iteration_id": "Iteration2276", "cycle_id": "RE-C366", "outcome": "partial", "body_sha256": "b764cb8ca2396519c7520cf686adce8a84fbdc9dfb8124665f95bad71edbed4c"} -->
RE-C366 r1 opened the narrow map-retarget gate: a MOVING actor marker click may replace the active route only when it targets a different current actor; same actor, exit, ground, open-page and ambiguous-row cases still refuse. The existing token-bound publisher retires A and stages B from the presented walker state.

Verification: py_compile OK; focused tests.test_journey_walk 2 tests OK in 20.712s. The live-desktop c326 marker test skipped under the measured gate with and without the opt-in flag. No production l10_5 P756→P551 acceptance, B scheduling refusal/retry, or P551 reply 568 was proved in this start. PORT_ONLY; no native parity or real pointer input.
<!-- /re-report -->
