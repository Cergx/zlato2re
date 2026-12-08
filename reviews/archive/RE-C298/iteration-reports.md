<!-- re-reports {"cycle_id":"RE-C298","revision":4,"review_baseline":2159,"N":1,"latest_review":"reviews/review-RE-C298-r3.md"} -->

# Active autonomous RE iteration reports

RE-C298 r4/G2/N1 — Restart publication and route retention on refusal;
baseline2156, review baseline2159, preserved2157–2159, first/review by2160 before2161.

<!-- re-start {"iteration": 2157, "iteration_id": "Iteration2157", "cycle_id": "RE-C298", "started_utc": "2026-11-19T08:41:57.843364+00:00"} -->

<!-- re-report {"iteration": 2157, "iteration_id": "Iteration2157", "cycle_id": "RE-C298", "outcome": "completed", "body_sha256": "205aa0fb5854f61e3f876a7abcfa66adff969dfe45c5dc03339fecc966775fcf"} -->
# Iteration2157 — Restart preserves the journey on frame failure

The independent schema16 case loaded the C285 earned file through stopped Load, selected `tg_exit_L1_1.scr`, and reached MOVING at3954,847 with a live callback. On the old build, a one-shot first fresh-frame compose failure during Restart produced fresh `l1_3`/3354,643, a STOPPED token, and only a frame-failure status (`c298-prefix.json` SHA `20f1e95a…`).

`journey_restart` now snapshots the transition plus level/target/entry/scene/walker/origin, performs `walk_restart` and frame preparation **before** retiring the route, and on failure restores the complete old receiver, redraws, and reports `...; the current journey is unchanged`. The pre-pump sample retains l1_2 entry, XY, inspect snapshot, RGBA, exit choice, token and live Tcl id, and checkpoint bytes. Retry via the actual Restart button removes that live id before pumping, publishes fresh l1_3 at3354,643, stops the token once with reason `restart`, produces no further old step, and the fresh Kotar offer page16546/offered reply is consumed. Artifact `c298-restart.json` SHA `7320ff16…`.

Pre-change OK13.529s; fixed OK20.413s. PORT_ONLY; ordinary stopped Restart is exercised by the retry; open-page Restart was not independently re-run. No native claim. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2158, "iteration_id": "Iteration2158", "cycle_id": "RE-C298", "started_utc": "2026-11-19T09:05:36.076104+00:00"} -->

<!-- re-report {"iteration": 2158, "iteration_id": "Iteration2158", "cycle_id": "RE-C298", "outcome": "completed", "body_sha256": "0c57e23d2d107eccbd0914dedfabf6cebac2d617c3fd0f0ae5dfcdee0685ab71"} -->
# Iteration2158 — Retry-boundary timer, selection and open-page controls

The retry samples the live route `after_id` after gating, confirms it pending, invokes the actual Restart control, and checks that exact id absent before pumping; the token stops once with reason `restart`. The refusal also compares the visible exit choice, and the success run verifies the held checkpoint bytes are unchanged. A fresh Kotar page16546 open then Restart is refused without changing the page, after which the offered reply is consumed.

Artifact `c298-restart.json` SHA `7320ff16…`; run OK20.458s. Test-only r2; PORT_ONLY; C285 fixture reused. Ordinary stopped Restart was not separately re-run. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2159, "iteration_id": "Iteration2159", "cycle_id": "RE-C298", "started_utc": "2026-11-19T09:16:50.245715+00:00"} -->

<!-- re-report {"iteration": 2159, "iteration_id": "Iteration2159", "cycle_id": "RE-C298", "outcome": "completed", "body_sha256": "6945dcf83dc2566472114d053edbb8af006c7098486ee55fb8d12c17e64cb56b"} -->
# Iteration2159 — Stopped Restart, route advance and fresh equality

A distinct stopped Restart on the fresh panel succeeds. After the injected Restart refusal, the untouched route advances one callback while the level remains l1_2; the retry then publishes fresh l1_3, whose owner/committed/requests/diary/rows equal the stopped fresh baseline. The fresh Kotar page16546 reply is consumed and the held checkpoint bytes are still unchanged at test end; open-page Restart remains refused.

Artifact `c298-restart.json` SHA `7320ff16…`; run OK22.066s. Test-only r3; PORT_ONLY; C285 fixture reused. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2160, "iteration_id": "Iteration2160", "cycle_id": "RE-C298", "started_utc": "2026-11-19T09:25:23.036719+00:00"} -->

<!-- re-report {"iteration": 2160, "iteration_id": "Iteration2160", "cycle_id": "RE-C298", "outcome": "completed", "body_sha256": "5e853c9c65ce645fdcdad41da01f6cb5b61d752fbd1da360f8209bc2aae4eb06"} -->
# Iteration2160 — Earned stopped Restart and no-pump refusal

The earned schema16 journey now exercises a distinct stopped Restart successfully, then reloads before the exit approach. The moving Restart fault invokes the control with no intervening pumping gate; the refusal preserves the receiver and exit selection, and the retry's fresh l1_3 image exactly equals the stopped fresh baseline. Checkpoint bytes remain unchanged and the fresh Kotar reply is consumed. Artifact `c298-restart.json` SHA `9d8bb81d…` carries `earned_stopped_restart`, `fresh_image_equal`, `exit_selection_equal`; run OK25.349s.

Test-only r4; PORT_ONLY; C285 fixture reused. Optimization UNMEASURED.
<!-- /re-report -->
