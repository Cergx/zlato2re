<!-- re-reports {"cycle_id":"RE-C292","revision":2,"review_baseline":2132,"N":1,"latest_review":"reviews/review-RE-C292-r1.md"} -->

# Active autonomous RE iteration reports

RE-C292 r2/G2/N1 — responsive selected-actor Go;
baseline 2131; review baseline 2132; next/review 2133 before 2134.

<!-- re-start {"iteration": 2132, "iteration_id": "Iteration2132", "cycle_id": "RE-C292", "started_utc": "2026-11-18T07:56:19.217043+00:00"} -->

<!-- re-report {"iteration": 2132, "iteration_id": "Iteration2132", "cycle_id": "RE-C292", "outcome": "completed", "body_sha256": "67a38dd7acea740546875b4b8b140c29f0d908bb0040e64ce4ef70e4e0e7b8d3"} -->
# Iteration2132 — Selected-actor Go responsiveness

Profiling the real Go handler showed `walk_plan` spending most of its time in the BFS goal: `nearest_placed_person` was called56,297 times per route and consumed1.416s profiled. `walk_plan` now precomputes only the 13x13 cells around the selected speaker (position±6) for which that speaker is the nearest placed person, then the BFS goal is an O(1) set-membership test. The semantics are unchanged: a qualifying cell must be within radius6 of the speaker.

Profiled handler time fell from3.734s to2.396s; `walk_plan` fell from1.786s to0.425s and the per-cell nearest scan disappeared. Unprofiled actual Go invoke-to-return samples fell from baseline1.742/1.770/1.793s (spread0.051) to1.531/1.508s, a median improvement of about0.22s, exceeding baseline spread. The matched route still reaches the same P386 actor page2159 with the same endpoint/steps; the replacement route's first visible step remains2.482/2.507s versus baseline2.486/2.520s. Old-token retirement, preparation refusal/retry, Stop and Restart/fresh behavior passed in the same held viewer scenarios.

Artifacts: baseline profile `c292-go-profile.txt` SHA `beb69eb9…`, optimized profile SHA `306ea6fe…`; optimized timing SHA `99fe9b61…` and `18185dec…`; stages SHA `5a0fbf96…`. Two unprofiled runs OK525.143s and523.244s. PORT_ONLY measured optimization for this held workload; no native fidelity claim. UNMEASURED broadly.
<!-- /re-report -->

<!-- re-start {"iteration": 2133, "iteration_id": "Iteration2133", "cycle_id": "RE-C292", "started_utc": "2026-11-18T08:53:46.578574+00:00"} -->

<!-- re-report {"iteration": 2133, "iteration_id": "Iteration2133", "cycle_id": "RE-C292", "outcome": "completed", "body_sha256": "2b475de398e6fdaab3a3d4084ead9fc55283559be9fdea9c83f2fd752805a717"} -->
# Iteration2133 — Matched unprofiled Go comparison

With the committed optimization patch temporarily applied in reverse and restored by a shell trap after the run, the same current viewer test and P386 Go workload produced two matched unprofiled baseline samples:1.741s and1.742s (spread0.001s). The earlier optimized samples are1.508s and1.531s (spread0.023s). Median invoke-to-return fell from1.7415s to1.5195s, an improvement of0.222s, exceeding both spreads. First visible progress was2.562s in baseline versus2.482/2.507s optimized, so it did not regress.

The baseline and optimized runs both retain the same endpoint/ordered route, old-token retirement, page2159, preparation refusal/retry, Stop and Restart behavior. The reverse patch was restored (`goal_cells` present, no product diff); no product change was made in r2. Baseline timing SHA `428404cd24fa252bae52fc8865a853d2740ea1f5f4112bd93a94d38a8ca3d68e`, stages SHA `8251e4b0c5e7d21296cf9f1a95ae84172f885bb00d37fb78a3068399514ffcf9`, patch SHA `5bd5c32c10fa3a22e4f5a13d8b1c8348d51ed149fb7d28cac400532e29d05f92`. Baseline run OK525.790s; optimized runs OK525.143s and523.244s. PORT_ONLY measured comparison; no native claim. UNMEASURED broadly.
<!-- /re-report -->
