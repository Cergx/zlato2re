<!-- re-reports {"cycle_id":"RE-C321","revision":1,"review_baseline":2195,"N":3} -->

# Active autonomous RE iteration reports

RE-C321 r1/G5/N3 — Consistent calculated Journey checkpoint restore.
Baseline/review baseline 2195; first 2196, review by 2198 before 2199.
No C321 iterations started.

<!-- re-start {"iteration": 2196, "iteration_id": "Iteration2196", "cycle_id": "RE-C321", "started_utc": "2026-11-20T16:37:33.116170+00:00"} -->

<!-- re-report {"iteration": 2196, "iteration_id": "Iteration2196", "cycle_id": "RE-C321", "outcome": "completed", "body_sha256": "fd767fcf1a578b1b019669e93520ec850363876ef6744e9698daea1c47bd0f64"} -->
One-snapshot calculated Journey Load/resume. Old product read the path for profile selection then again inside `walk_load_position`: with path initially A, first product read A then replacement B, it read twice and silently installed B `[3354,643]` although A `[3342,643]` was selected.

Fixed `journey_load` reads once and passes those bytes to `walk_load_position`; graphical `main`/`play`/panel carry one payload. Fixed held action read exactly once and installed A page-free with marker l1_3 while the file was B; a separate Load installed B and packaged Take/Priest5224→568 preserved bracelet1019×1. Graphical first panel read once and displayed A, fresh invocation displayed B.

Prefix SHA `1b263d50…`; held artifact `87f8c803…`; graphical `54127341…`; A/B saves `77c0223a…`/`dff25732…`. Tests46.4s + C320 regression54.8s. PORT_ONLY.
<!-- /re-report -->
