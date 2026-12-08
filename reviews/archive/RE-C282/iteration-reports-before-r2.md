<!-- re-reports {"cycle_id":"RE-C282","revision":1,"review_baseline":2110,"N":3,"latest_review":"reviews/review-RE-C281-r2-close.md"} -->

# Active autonomous RE iteration reports

RE-C282 r1/G2/N3 — selected-actor movement replacement; baseline2110;
next2111; review by2113 before2114. No starts yet.

<!-- re-start {"iteration": 2111, "iteration_id": "Iteration2111", "cycle_id": "RE-C282", "started_utc": "2026-11-17T18:46:53.812938+00:00"} -->

<!-- re-report {"iteration": 2111, "iteration_id": "Iteration2111", "cycle_id": "RE-C282", "outcome": "completed", "body_sha256": "3c3c2c2bc8f3a73d34f7b70b439904dce67637d32ebd47d3a046ab432510d9ba"} -->
# Iteration2111 — Selected-actor replacement of active motion

`journey_actor_approach` now passes the computed `previous_motion` into `journey_publish_motion`, matching the ground retarget path. The selected actor's new token is staged, prepared and scheduled before the old ground token is retired; a replacement preparation failure leaves the old route and selector intact.

In the held journey a ground route was moving at3654,487/index2 with `after#37`. Selecting another l1_2 actor and invoking `Go to selected actor` under a one-shot initial compose failure preserved that exact ground token, callback and selected actor, with no page or additional step. The immediate identical Go then retired the old token (`STOPPED`) and reached actor `L1_2.P386_Snake_Thief` at558,1195 after317 steps, opening the genuinely offered page2159 exactly once. No old-actor page or stale step was observed. The same held panel retained Stop, the priest/guardian transitions, both exits, Inventory/Journal and Restart/fresh play.

Stages: `runs/c255-acq-20261117T184036Z-19100-311100/exit-marker-shots/stages.json` SHA256 `7989620ccb4be883ced218fbd8c8345f1640a4a742f8c0b03c273f6d0498c120`. Changed held journey OK180.467s; affected C273/C271/C272 OK163.667s. PORT_ONLY finite actor replacement; no native timing/occupancy/path admission parity. Full suite not rerun. UNMEASURED.
<!-- /re-report -->
