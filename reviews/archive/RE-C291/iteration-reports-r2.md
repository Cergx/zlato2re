<!-- re-reports {"cycle_id":"RE-C291","revision":2,"review_baseline":2128,"N":3,"latest_review":"reviews/review-RE-C291-r1.md"} -->

# Active autonomous RE iteration reports

RE-C291 r2/G2/N3 — scheduled actor replacement safety;
baseline2127; review baseline2128; next2129; review by2131 before2132.

<!-- re-start {"iteration": 2128, "iteration_id": "Iteration2128", "cycle_id": "RE-C291", "started_utc": "2026-11-18T00:28:43.096465+00:00"} -->

<!-- re-report {"iteration": 2128, "iteration_id": "Iteration2128", "cycle_id": "RE-C291", "outcome": "completed", "body_sha256": "7b7ee1ed323d2e30854e89359aad00d7b6feae57f8bde812cc9de6950d4d6341"} -->
# Iteration2128 — Scheduled actor replacement safety

The actual viewer started a multi-step ground route, then selected-actor Go replaced it before the ground callback was due. The old ground token became `STOPPED`/`retargeted` with `after_id=None`; over the next1.4s its event list stayed unchanged, while the new actor route remained active (`after#80`,54 events) and reached offered page2159. A second actor-A→actor-B replacement with a prep fault/retry likewise left the old actor `STOPPED` with `after_id=None` and no new old-token events through the due interval.

Current `journey_actor_approach` already passes `previous_motion` to `journey_publish_motion`, so the C277 source-level stale callback risk is refuted at the exercised consumer; no double progression or premature new-route advance was observed. No product change was made. Actor arrival/offered page, Stop, failed replacement and fresh Restart remained in the same scenario.

Stages: `runs/c255-acq-20261118T001941Z-9584-890600/exit-marker-shots/stages.json` SHA256 `45f1186aa198bfb3656294c1611525e906c5f76ef5b3dff7d03a9c16ee0b4a3c`. One held journey OK523.427s. PORT_ONLY viewer; no native timing/input parity. UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2129, "iteration_id": "Iteration2129", "cycle_id": "RE-C291", "started_utc": "2026-11-18T00:51:44.644819+00:00"} -->

<!-- re-report {"iteration": 2129, "iteration_id": "Iteration2129", "cycle_id": "RE-C291", "outcome": "completed", "body_sha256": "3bd1895c609d7099c766985c59cdd23fa656f0cc78342fe54f95dd291bbff769"} -->
# Iteration2129 — Replacement deadline timing join

The actual viewer recorded the multi-step ground route's old callback `after#78`, the index1 time and its 1.2s deadline. `Go` was invoked immediately (`0.0s` after index1, before the deadline), but synchronous planning/publication blocked the Tk event loop and completed at1.782s. During that block the pending old callback could not run; the old replacement target still reported index0 at the deadline. After publication the old token was `STOPPED`/`retargeted` with `after_id=None` and its three events remained unchanged.

The replacement actor route began at1.782s and its first step occurred at2.485s after start, consistent with its own timer; the new index was53 after the sampling window. No stale callback advanced the replacement and no double progression was observed. This refutes the C277 source-level stale-callback risk at the exercised consumer; no product change was made. Actor arrival/offered page, Stop, failed replacement and fresh Restart remained in the same scenario.

Timing: `c291-timing.json` SHA256 `40b0d40dba0dd3e77b6d52ad93cc0b55318ca4588b994f51fa9e1dee3c4692fc`; stages SHA256 `2d4bde840257ebfed9415039a86e45a5fbf6cd393bbd7321a383ef271d5fabdf`. One held journey OK522.801s. PORT_ONLY viewer; Go completion after the wall-clock deadline is recorded, not hidden; no native timing claim. UNMEASURED.
<!-- /re-report -->
