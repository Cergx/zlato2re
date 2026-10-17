<!-- re-reports {"cycle_id":"RE-C025","revision":1,"review_baseline":1002,"N":3} -->

# Active autonomous RE iteration reports

RE-C025 r1, G6, baseline/review baseline1002, N=3; **0/3 starts consumed**.
Target: explicitly opt-in PORT_ONLY RL_5 follow-controlled-entity camera through
calculated movement, actual viewport and world-correct subsequent commands.
Native camera following, natural admission and expanded terrain are not claimed.

RE-C024 genuinely closed blocked, final r1,4/4 starts999–1002 research-only;
voice acceptance unmet, no production/audio/gameplay change. Final plan and
complete reports were byte-compared and closure/accounting/hashes verified
before this reset: `reviews/archive/RE-C024/task-plan-r1.md`,
`reviews/archive/RE-C024/iteration-reports.md`, `reviews/archive/RE-C024/closure.json`.
Final review: `reviews/review-RE-C024-final-after-1002.md`; earlier
`reviews/review-RE-C024.md` remains verbatim. The closure records the archived
stale3/4 prose summary and the final report's narrow successful-query-count
correction; no original report or failed attempt was rewritten.

Transition: `reviews/transitions/RE-C024.json`; no substantive C025 start before
default independently verifies/activates it and aligns factual STATE. Dispatch
one task-role C024 reporter after activation; default owns reporting/pending
status. No completed C024 Russian result is claimed by this header.

Append canonical start/report markers below through `tools/re_workflow.py`.

<!-- re-start {"iteration": 1003, "iteration_id": "Iteration1003", "cycle_id": "RE-C025", "started_utc": "2026-10-17T21:30:38.289886+00:00"} -->

<!-- re-report {"iteration": 1003, "iteration_id": "Iteration1003", "cycle_id": "RE-C025", "outcome": "completed", "body_sha256": "636c02f9d11f9a942e995f329cc93383958b2b1328e7aa428df440bc73d38e48"} -->
Iteration1003 — RE-C025 r1; intended outcome: integrate opt-in PORT_ONLY follow-camera behavior through the actual RL_5 view and click consumers. Result: achieved early. Added default-off calculated entity follow, scene clamping and real tick/compositor/current-camera click wiring; manual pan disables it and re-enable reacquires. Fixed the actual Tk toolbar order after an initial visibility gate found controls below the already-packed image. Native camera semantics were not observed or changed. Actual Tk scale1/2 sessions reached the native-sample arrival at (55,70), then correct second target (56,70) and calculated arrival; manual button/key, bounds, 71/83 movement-invariance checks, and stale-transform/producer ablation-restores passed. Unit tests:18 passed; py_compile passed; both viewer sessions cleanly quit. Evidence: `evidence/product-iteration-1003.json`, scale1 `runs/iteration1003-rl5-follow/follow-ui-scale1-attempt8/`, scale2 `.../follow-ui-scale2-attempt2/`; code `replay/ground_movement.py`, `replay/input_play.py`, `tests/test_ground_movement.py`, docs `replay/README.md`. Limit: PORT_ONLY policy, not native parity. Next: request the early slow review; do not start another RE iteration until transition verification. Usage/time unavailable.
<!-- /re-report -->
