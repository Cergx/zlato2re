<!-- re-reports {"cycle_id":"RE-C326","revision":2,"review_baseline":2204,"N":1} -->

# Active autonomous RE iteration reports

RE-C326 r2/G2/N1 — Keep the active walk when a Priest redirect refuses.
Cycle baseline 2203; review baseline 2204; next and review by 2205 before 2206.
The completed 2204 start/report remains below; r1 is archived verbatim in `reviews/archive/RE-C326/iteration-reports-r1.md`.

<!-- re-start {"iteration": 2204, "iteration_id": "Iteration2204", "cycle_id": "RE-C326", "started_utc": "2026-11-20T18:37:29.826431+00:00"} -->

<!-- re-report {"iteration": 2204, "iteration_id": "Iteration2204", "cycle_id": "RE-C326", "outcome": "completed", "body_sha256": "4c4f83a3b04b84bfe79132f4ebab40cda99c91e29371d5e80854c26a7af7d4aa"} -->
C326 moving-ground actor-marker redirect. While ground MOVING, a left-click inside the current Priest marker now retires the ground token once, clears the stale ground goal, plans from the presented XY and opens page5224; offered 568 closed with progress unchanged. An injected initial actor-timer refusal left the same moving ground token, visible goal and actor selection intact; ground advanced and the same marker retry succeeded without Stop. Exit-marker clicks still refuse while MOVING and preserve token/level/choice.

C326 test OK36.8s; artifact 990fec4a… with four frames. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2205, "iteration_id": "Iteration2205", "cycle_id": "RE-C326", "started_utc": "2026-11-20T18:54:45.443576+00:00"} -->

<!-- re-report {"iteration": 2205, "iteration_id": "Iteration2205", "cycle_id": "RE-C326", "outcome": "completed", "body_sha256": "876972f3846364ca2215e7ea6771869691ccc67f7957e3060ce0a68409abbcad"} -->
C326 r2. Redirect is now ground-motion-only: actor markers cannot replace a moving actor or exit route, and exit markers during ground keep the ground refusal. Non-ground scheduling refusal recomposes the restored ground goal immediately; direct PhotoImage check found 95 exact goal-colour pixels before any tick, and 03b-refusal-frame.png records it. Same-marker retry reached5224/568 after the moving ground advanced.

Test OK45.2s; artifact 8eafff0e…; frame c25615e7… PORT_ONLY.
<!-- /re-report -->
