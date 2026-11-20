<!-- re-reports {"cycle_id":"RE-C326","revision":1,"review_baseline":2203,"N":3} -->

# Active autonomous RE iteration reports

RE-C326 r1/G2/N3 — Map actor click redirects a ground route.
Cycle baseline and review baseline 2203; next 2204, review by 2206 before 2207.
No starts or reports yet. C325 accounting is preserved in `reviews/archive/RE-C325/iteration-reports.md`.

<!-- re-start {"iteration": 2204, "iteration_id": "Iteration2204", "cycle_id": "RE-C326", "started_utc": "2026-11-20T18:37:29.826431+00:00"} -->

<!-- re-report {"iteration": 2204, "iteration_id": "Iteration2204", "cycle_id": "RE-C326", "outcome": "completed", "body_sha256": "4c4f83a3b04b84bfe79132f4ebab40cda99c91e29371d5e80854c26a7af7d4aa"} -->
C326 moving-ground actor-marker redirect. While ground MOVING, a left-click inside the current Priest marker now retires the ground token once, clears the stale ground goal, plans from the presented XY and opens page5224; offered 568 closed with progress unchanged. An injected initial actor-timer refusal left the same moving ground token, visible goal and actor selection intact; ground advanced and the same marker retry succeeded without Stop. Exit-marker clicks still refuse while MOVING and preserve token/level/choice.

C326 test OK36.8s; artifact 990fec4a… with four frames. PORT_ONLY.
<!-- /re-report -->
