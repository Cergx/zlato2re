<!-- re-reports {"cycle_id":"RE-C292","revision":1,"review_baseline":2131,"N":2,"latest_review":"reviews/review-RE-C291-r4-close.md"} -->

# Active autonomous RE iteration reports

RE-C292 r1/G2/N2 — responsive selected-actor Go;
baseline/review baseline 2131; next 2132; review by 2133 before 2134.

<!-- re-start {"iteration": 2132, "iteration_id": "Iteration2132", "cycle_id": "RE-C292", "started_utc": "2026-11-18T07:56:19.217043+00:00"} -->

<!-- re-report {"iteration": 2132, "iteration_id": "Iteration2132", "cycle_id": "RE-C292", "outcome": "completed", "body_sha256": "67a38dd7acea740546875b4b8b140c29f0d908bb0040e64ce4ef70e4e0e7b8d3"} -->
# Iteration2132 — Selected-actor Go responsiveness

Profiling the real Go handler showed `walk_plan` spending most of its time in the BFS goal: `nearest_placed_person` was called56,297 times per route and consumed1.416s profiled. `walk_plan` now precomputes only the 13x13 cells around the selected speaker (position±6) for which that speaker is the nearest placed person, then the BFS goal is an O(1) set-membership test. The semantics are unchanged: a qualifying cell must be within radius6 of the speaker.

Profiled handler time fell from3.734s to2.396s; `walk_plan` fell from1.786s to0.425s and the per-cell nearest scan disappeared. Unprofiled actual Go invoke-to-return samples fell from baseline1.742/1.770/1.793s (spread0.051) to1.531/1.508s, a median improvement of about0.22s, exceeding baseline spread. The matched route still reaches the same P386 actor page2159 with the same endpoint/steps; the replacement route's first visible step remains2.482/2.507s versus baseline2.486/2.520s. Old-token retirement, preparation refusal/retry, Stop and Restart/fresh behavior passed in the same held viewer scenarios.

Artifacts: baseline profile `c292-go-profile.txt` SHA `beb69eb9…`, optimized profile SHA `306ea6fe…`; optimized timing SHA `99fe9b61…` and `18185dec…`; stages SHA `5a0fbf96…`. Two unprofiled runs OK525.143s and523.244s. PORT_ONLY measured optimization for this held workload; no native fidelity claim. UNMEASURED broadly.
<!-- /re-report -->
