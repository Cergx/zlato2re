<!-- re-reports {"cycle_id":"RE-C394","revision":1,"review_baseline":2403,"N":3} -->

# Active autonomous RE iteration reports

RE-C394 r1/G4/N3 — one native-backed L3_1 T38→L3_2 handoff and exact-edge port differential.
Baseline/review baseline2403; next2404; review by2406; cycle0/10.
RE-C393 final r1 is CLOSED PARTIAL at2/10; canonical starts/reports2402–2403
are preserved in `reviews/archive/RE-C393/iteration-reports-r1.md`.
The final plan, closure, review and reporter inputs are
`reviews/archive/RE-C393/task-plan-r1.md`,
`reviews/archive/RE-C393/closure.json`, `reviews/review-RE-C393-r1.md` and
`reviews/archive/RE-C393/reporter-inputs.json`.
RE-C392 final r2 remains CLOSED PARTIAL at2/10; reporter acknowledged.
RE-C391 final r1 remains CLOSED PARTIAL at1/10; reporter acknowledged.
RE-C390 final r2 remains CLOSED PARTIAL at3/10; starts/reports2396–2398 are
preserved in `reviews/archive/RE-C390/iteration-reports-r2.md`.
RE-C389 final r5 remains CLOSED PARTIAL at7/10; starts/reports2389–2395 are
preserved in `reviews/archive/RE-C389/iteration-reports-r5.md`.
RE-C388 final r1 remains CLOSED COMPLETED at3/10; reporter acknowledged.
RE-C387 final r4 remains CLOSED PARTIAL at8/10; reporter acknowledged.
RE-C386 final r2 remains CLOSED PARTIAL at2/10; reporter acknowledged.
RE-C385 final r1 remains CLOSED PARTIAL at2/10; reporter acknowledged.
C383 final r1 remains CLOSED PARTIAL at3/10; reporter acknowledged.
C384 final r6 remains CLOSED PARTIAL at8/10; reporter acknowledged.

<!-- re-start {"iteration": 2404, "iteration_id": "Iteration2404", "cycle_id": "RE-C394", "started_utc": "2026-11-28T18:05:23.206295+00:00"} -->

<!-- re-report {"iteration": 2404, "iteration_id": "Iteration2404", "cycle_id": "RE-C394", "outcome": "partial", "body_sha256": "1d25ae43864278fb191789cf9e44cedb7141dfb2844197b01d2ebe3bc4f0b7d3"} -->
RE-C394 r1 corrected native preflight order: control/idle/slot3 checked before launch; foreground deferred until after an authenticated owned launch. No capture_verified Procmon manifest exists, so launch and all input were withheld with zero process effect. Invalid pre-launch foreground assertion removed from C392 receiver test. 2 tests OK6.318s. PORT_ONLY.
<!-- /re-report -->
