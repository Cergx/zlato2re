<!-- re-reports {"cycle_id":"RE-C395","revision":2,"review_baseline":2407,"N":1} -->

# Active autonomous RE iteration reports

RE-C395 r2/G2/N1 — final post-T38 L3_2 destination control acceptance.
Baseline2406; review baseline2407; next2408; review by2408; cycle1/10.
RE-C394 final r2 is CLOSED PARTIAL at3/10; canonical starts/reports2404–2406
are preserved in `reviews/archive/RE-C394/iteration-reports-r2.md`.
The final plan, closure, review and reporter inputs are
`reviews/archive/RE-C394/task-plan-r2.md`,
`reviews/archive/RE-C394/closure.json`, `reviews/review-RE-C394-r2.md` and
`reviews/archive/RE-C394/reporter-inputs.json`.
One C394 reporter is required after verified successor activation and before2407.
RE-C393 final r1 remains CLOSED PARTIAL at2/10; reporter acknowledged.
RE-C392 final r2 remains CLOSED PARTIAL at2/10; reporter acknowledged.
RE-C391 final r1 remains CLOSED PARTIAL at1/10; reporter acknowledged.
RE-C390 final r2 remains CLOSED PARTIAL at3/10; reporter acknowledged.
RE-C389 final r5 remains CLOSED PARTIAL at7/10; reporter acknowledged.
RE-C388 final r1 remains CLOSED COMPLETED at3/10; reporter acknowledged.
RE-C387 final r4 remains CLOSED PARTIAL at8/10; reporter acknowledged.
RE-C386 final r2 remains CLOSED PARTIAL at2/10; reporter acknowledged.
RE-C385 final r1 remains CLOSED PARTIAL at2/10; reporter acknowledged.
C383 final r1 remains CLOSED PARTIAL at3/10; reporter acknowledged.
C384 final r6 remains CLOSED PARTIAL at8/10; reporter acknowledged.

<!-- re-start {"iteration": 2407, "iteration_id": "Iteration2407", "cycle_id": "RE-C395", "started_utc": "2026-11-28T18:25:46.235274+00:00"} -->

<!-- re-report {"iteration": 2407, "iteration_id": "Iteration2407", "cycle_id": "RE-C395", "outcome": "partial", "body_sha256": "20cdad5fee5c6bfce2d05bb663a9cec2d86d110f2a4b88f884df32bfbd6bc552"} -->
RE-C395 r1 rebound stale port context to installed L3_2 packaged state and added a production install observer. Gated real-callback test observed destination scene, exact entry, non-null Player, actor position and preserved population. Approach now refuses before mutation when no current-area context exists. 14 tests OK8.844s. PORT_ONLY; movement/pan consumer proof unfinished.
<!-- /re-report -->

<!-- re-start {"iteration": 2408, "iteration_id": "Iteration2408", "cycle_id": "RE-C395", "started_utc": "2026-11-28T18:35:33.446675+00:00"} -->

<!-- re-report {"iteration": 2408, "iteration_id": "Iteration2408", "cycle_id": "RE-C395", "outcome": "partial", "body_sha256": "67ced2b4fd68e81914865cbd37e82437f6378ae065a1dcf0b0b466955dd16df1"} -->
RE-C395 r2 production widget consumer stepped the installed Player, panned without moving it, and refused RL_5-pinned placed dialogue before mutation. Installed context rebind, stale T38 refusal and same-button retry retained. 14 focused tests OK10.154s. PORT_ONLY; native parity parked.
<!-- /re-report -->
