<!-- re-reports {"cycle_id":"RE-C298","revision":1,"review_baseline":2156,"N":3,"latest_review":"reviews/review-RE-C297-r8-close.md"} -->

# Active autonomous RE iteration reports

RE-C298 r1/G2/N3 — Restart publication and route retention on refusal;
baseline/review baseline2156, first2157, review by2159 before2160.

<!-- re-start {"iteration": 2157, "iteration_id": "Iteration2157", "cycle_id": "RE-C298", "started_utc": "2026-11-19T08:41:57.843364+00:00"} -->

<!-- re-report {"iteration": 2157, "iteration_id": "Iteration2157", "cycle_id": "RE-C298", "outcome": "completed", "body_sha256": "205aa0fb5854f61e3f876a7abcfa66adff969dfe45c5dc03339fecc966775fcf"} -->
# Iteration2157 — Restart preserves the journey on frame failure

The independent schema16 case loaded the C285 earned file through stopped Load, selected `tg_exit_L1_1.scr`, and reached MOVING at3954,847 with a live callback. On the old build, a one-shot first fresh-frame compose failure during Restart produced fresh `l1_3`/3354,643, a STOPPED token, and only a frame-failure status (`c298-prefix.json` SHA `20f1e95a…`).

`journey_restart` now snapshots the transition plus level/target/entry/scene/walker/origin, performs `walk_restart` and frame preparation **before** retiring the route, and on failure restores the complete old receiver, redraws, and reports `...; the current journey is unchanged`. The pre-pump sample retains l1_2 entry, XY, inspect snapshot, RGBA, exit choice, token and live Tcl id, and checkpoint bytes. Retry via the actual Restart button removes that live id before pumping, publishes fresh l1_3 at3354,643, stops the token once with reason `restart`, produces no further old step, and the fresh Kotar offer page16546/offered reply is consumed. Artifact `c298-restart.json` SHA `7320ff16…`.

Pre-change OK13.529s; fixed OK20.413s. PORT_ONLY; ordinary stopped Restart is exercised by the retry; open-page Restart was not independently re-run. No native claim. Optimization UNMEASURED.
<!-- /re-report -->
