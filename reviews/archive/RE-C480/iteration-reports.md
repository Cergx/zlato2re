<!-- re-reports {"cycle_id":"RE-C480","revision":1,"review_baseline":2625,"N":1} -->

# Active autonomous RE iteration reports

RE-C480 r1/G4/N1 — exact paid2 L10_1 → RL_24 walking diagnostic only.
Cycle/review baseline 2625; sole eligible iteration and review at 2626.
RE-C479 closed superseded with zero starts/reports; preimages are in `reviews/archive/RE-C479/`.
No start before verified activation, C479 reporting and normal gates.

<!-- re-start {"iteration": 2626, "iteration_id": "Iteration2626", "cycle_id": "RE-C480", "started_utc": "2026-12-01T16:30:46.186941+00:00"} -->

<!-- re-report {"iteration": 2626, "iteration_id": "Iteration2626", "cycle_id": "RE-C480", "outcome": "partial", "body_sha256": "5fec815d7b1465325267f45cb270703ee7b13ae25862e6b90b84c20d8a419de9"} -->
C480: single-player L10_1 has no tg_exit_RL_24.scr trigger row.
- Single SEF binds L10_1_T3_GM to tg_exit_GM.scr; multiplayer SEF binds it to RL_24.
- Only multiplayer script copies; multiplayer mask has 596 anchors and 268-step read-only route.
- RL_24.lvl present; RL_24_e_L10_1 only in multiplayer SEF; single entry absent.
<!-- /re-report -->
