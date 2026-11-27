<!-- re-reports {"cycle_id":"RE-C367","revision":1,"review_baseline":2278,"N":3} -->

# Active autonomous RE iteration reports

RE-C367 r1/G4/N3 — Walk the earned palace visit to a live cave-exit mask hit.
Cycle/review baseline 2278; first 2279; review by 2281, before 2282.
Closed C366 reports: `reviews/archive/RE-C366/iteration-reports.md`.
No C367 start or report yet.

<!-- re-start {"iteration": 2279, "iteration_id": "Iteration2279", "cycle_id": "RE-C367", "started_utc": "2026-11-27T15:09:04.249567+00:00"} -->

<!-- re-report {"iteration": 2279, "iteration_id": "Iteration2279", "cycle_id": "RE-C367", "outcome": "partial", "body_sha256": "e4bd99336f5cee53527c5252f4b712ae60a2d9abb3fb5579eac115dccbb500c0"} -->
RE-C367 r1 applied the existing C353 active-mask planner and arrival gate to the exact earned palace edge l10_2_1/tg_exit_L21_2.scr→L21_2. The ordinary walking session takes 158 real steps to anchor 414,1648, reads mask=hit, and installs exactly one L21_2_e_L10_2_1 (325,322,0) handoff. A reached one-shot arrival mask-read refusal retains the stopped XY, owner and requests; repeating the same command adds zero steps and produces the single handoff. The maintained cave→road→capital→palace return reopens P251 13510 with 532x1+812x995, L06=41 and ordered requests unchanged.

Four focused tests OK in 27.091s. PORT_ONLY terminal; no native trigger/landing parity or desktop input.
<!-- /re-report -->
