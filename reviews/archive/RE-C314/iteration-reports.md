<!-- re-reports {"cycle_id":"RE-C314","revision":2,"review_baseline":2183,"N":2} -->

# Active autonomous RE iteration reports

RE-C314 r2/G4/N2 — Calculated Journey bounded exit-approach planning.
Cycle baseline 2182; review baseline 2183, next start 2184, review by 2185
before 2186. Iteration2183 is preserved; r1 archive in `reviews/archive/RE-C314/`.

<!-- re-start {"iteration": 2183, "iteration_id": "Iteration2183", "cycle_id": "RE-C314", "started_utc": "2026-11-20T07:40:30.470126+00:00"} -->

<!-- re-report {"iteration": 2183, "iteration_id": "Iteration2183", "cycle_id": "RE-C314", "outcome": "completed", "body_sha256": "3f7b2a5f71d852f0472d92db59a4df849df7fad8a2183c3d697ac4c3f0453325"} -->
# Iteration2183 — Exit planning uses one bounded traversal

`PlacedTerminalSession._walk_plan_candidates` now performs one BFS over the existing ranked candidate anchors with the existing 65536-anchor budget. It records every reached candidate, selects `min(rank, x, y)`, stops immediately on rank0, reconstructs the same cardinal runs and returns search metadata. Read/geometry exceptions propagate. `journey_exit_plan` builds the unchanged ±40 lattice region and ranking then calls this once; actor/ground planning, row binding, motion, Take and arrival code are unchanged.

A pure contract test chose rank0 at depth4 over rank1 at depth1 (reached order `[1,0]`), distinguished a checked no-route from a 65536 limit on a small versus unbounded footprint, and propagated a `blocked()` read failure. On the real `l1_3` `tg_exit_L1_2` row, legacy per-candidate planning made **1534** calls and took **17.396 s** cold / **17.562 s** warm; the bounded traversal made **1** call in **0.0120 s** cold and warm and returned `no cardinal route`. The actual Approach refused with that exact message, retaining choice/XY/motion and not travelling. On `l1_2` the new traversal preserved endpoint `[3954,2647]` and runs exactly, but with the 65536 cap reached it took **0.274 s** versus legacy's one call **0.095 s**, so this easy case shows no latency gain. Actual rendered exit click still advanced positively, made one handoff to `l1_1`, and played guardian2237/2238 with povtor3.0, bracelet1019/1 and diary482, progress preserved.

Artifact `c314-bounded-plan.json` SHA `73398cbd…`; UI run OK66.403s; planner contract OK5.266s. PORT_ONLY, one route/fixture; timings are single-host cold/warm observations, not a benchmark, and full optimization remains UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2184, "iteration_id": "Iteration2184", "cycle_id": "RE-C314", "started_utc": "2026-11-20T07:51:09.094341+00:00"} -->

<!-- re-report {"iteration": 2184, "iteration_id": "Iteration2184", "cycle_id": "RE-C314", "outcome": "completed", "body_sha256": "9878b6c073560b96a8da2b866c7c618726a8109fe59cbefc9c889aece4b48140"} -->
# Iteration2184 — Stop once the best footprint-eligible exit rank is reached

The bounded candidate planner now determines the best possible rank by scanning the ranked unique anchors until the first unblocked footprint anchor, then stops the BFS the moment that rank is reached. Blocked or otherwise inferior candidates can no longer force a full traversal, while ranking, candidate region, 65536 budget, route reconstruction, row binding and handoff remain unchanged.

The contract test keeps the rank0-over-nearer witness, adds a blocked-rank0/rank1 witness whose traversal stops at rank1 with only rank1 reached, and still distinguishes checked no-route, the 65536 limit and a propagated `blocked()` read failure. On `l1_2` the prior cap is gone: 23,321 expansions, no limit, 0.1147 s cold/0.1125 s warm versus legacy one-call 0.1017 s — near parity, no meaningful speedup, with identical endpoint and runs. The actual rendered exit still advanced, made one `l1_1` handoff and played guardian2237/2238 with povtor3.0, bracelet1019/1 and diary482. On `l1_3` legacy remained 1,534 calls at 19.346 s cold/19.915 s warm while the bounded traversal made one call in 0.0136 s and returned `no cardinal route`; the actual Approach showed that exact refusal with choice/XY/motion retained and no travel.

Artifact `c314-bounded-plan.json` SHA `fcf35391…`; idle-gated UI attempt1 passed (wall73.8 s); planner contract OK6.553 s. PORT_ONLY; timings single-host cold/warm. Optimization remains UNMEASURED beyond these cases.
<!-- /re-report -->
