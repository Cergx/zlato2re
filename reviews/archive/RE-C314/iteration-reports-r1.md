<!-- re-reports {"cycle_id":"RE-C314","revision":1,"review_baseline":2182,"N":3} -->

# Active autonomous RE iteration reports

RE-C314 r1/G4/N3 — Calculated Journey bounded exit-approach planning;
cycle/review baseline 2182, first start 2183, review by 2185 before 2186.
C313 start/report preserved under `reviews/archive/RE-C313/`.

<!-- re-start {"iteration": 2183, "iteration_id": "Iteration2183", "cycle_id": "RE-C314", "started_utc": "2026-11-20T07:40:30.470126+00:00"} -->

<!-- re-report {"iteration": 2183, "iteration_id": "Iteration2183", "cycle_id": "RE-C314", "outcome": "completed", "body_sha256": "3f7b2a5f71d852f0472d92db59a4df849df7fad8a2183c3d697ac4c3f0453325"} -->
# Iteration2183 — Exit planning uses one bounded traversal

`PlacedTerminalSession._walk_plan_candidates` now performs one BFS over the existing ranked candidate anchors with the existing 65536-anchor budget. It records every reached candidate, selects `min(rank, x, y)`, stops immediately on rank0, reconstructs the same cardinal runs and returns search metadata. Read/geometry exceptions propagate. `journey_exit_plan` builds the unchanged ±40 lattice region and ranking then calls this once; actor/ground planning, row binding, motion, Take and arrival code are unchanged.

A pure contract test chose rank0 at depth4 over rank1 at depth1 (reached order `[1,0]`), distinguished a checked no-route from a 65536 limit on a small versus unbounded footprint, and propagated a `blocked()` read failure. On the real `l1_3` `tg_exit_L1_2` row, legacy per-candidate planning made **1534** calls and took **17.396 s** cold / **17.562 s** warm; the bounded traversal made **1** call in **0.0120 s** cold and warm and returned `no cardinal route`. The actual Approach refused with that exact message, retaining choice/XY/motion and not travelling. On `l1_2` the new traversal preserved endpoint `[3954,2647]` and runs exactly, but with the 65536 cap reached it took **0.274 s** versus legacy's one call **0.095 s**, so this easy case shows no latency gain. Actual rendered exit click still advanced positively, made one handoff to `l1_1`, and played guardian2237/2238 with povtor3.0, bracelet1019/1 and diary482, progress preserved.

Artifact `c314-bounded-plan.json` SHA `73398cbd…`; UI run OK66.403s; planner contract OK5.266s. PORT_ONLY, one route/fixture; timings are single-host cold/warm observations, not a benchmark, and full optimization remains UNMEASURED.
<!-- /re-report -->
