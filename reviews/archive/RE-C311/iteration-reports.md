<!-- re-reports {"cycle_id":"RE-C311","revision":1,"review_baseline":2179,"N":3} -->

# Active autonomous RE iteration reports

RE-C311 r1/G4/N3 — Calculated Journey scheduled-exit arrival recovery;
cycle/review baseline 2179, first start 2180, review by 2182 before 2183.
C310 starts/reports preserved under `reviews/archive/RE-C310/`.

<!-- re-start {"iteration": 2180, "iteration_id": "Iteration2180", "cycle_id": "RE-C311", "started_utc": "2026-11-19T21:31:57.955845+00:00"} -->

<!-- re-report {"iteration": 2180, "iteration_id": "Iteration2180", "cycle_id": "RE-C311", "outcome": "completed", "body_sha256": "a7a406f34ded3d50c50c2935d8f2fb83eff357bedcf85d1377afe2caf006260c"} -->
# Iteration2180 — Arrival exit read refusal retains the source endpoint

`journey_finish_exit` now catches a refusing arrival-time `exit_rows()` read after the final presented source frame. It retires the finished timer, sets the token STOPPED with `after_id=None`, records `arrival_read_refused` with the presented index/level/XY, and shows a visible source-endpoint refusal. It does not retry the reader inside the callback, change geometry, fall back to Take, or alter stale-row/destination-preparation behavior.

Unmodified code, faulted only in the `journey_finish_exit` caller, left the token MOVING at index181 `[3954,2647]` with expired `after#6` and a Tk callback error (`c311-prefix.json` SHA `f6c6910d…`). Repaired, the same fault left STOPPED at that presented position, `after_id=None`, the exact frame digest retained, visible `arrival exit read refused`, selected exit and checked progress unchanged, no view/error, and the expired ID unpending. The same Approach in the held panel then published exactly one handoff to `l1_1`; guardian page2237/offered2238 closed with `CryindgGuard_povtor=3.0`, bracelet1019/1 and diary482, preserving progress from refusal to arrival. An unfaulted run advanced positively (181 steps) to one handoff. Artifacts `c311-arrival.json` SHA `532bf204…` and `c311-normal.json` SHA `e969e515…`; runs OK32.233s and25.786s.

PORT_ONLY; generated gated Tk events, one fixture/route. Optimization UNMEASURED.
<!-- /re-report -->
