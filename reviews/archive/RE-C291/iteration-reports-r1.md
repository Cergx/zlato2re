<!-- re-reports {"cycle_id":"RE-C291","revision":1,"review_baseline":2127,"N":3,"latest_review":"reviews/review-RE-C290-r3-close.md"} -->

# Active autonomous RE iteration reports

RE-C291 r1/G2/N3 — scheduled actor replacement safety;
baseline2127; review baseline2127; next2128; review by2130 before2131.

<!-- re-start {"iteration": 2128, "iteration_id": "Iteration2128", "cycle_id": "RE-C291", "started_utc": "2026-11-18T00:28:43.096465+00:00"} -->

<!-- re-report {"iteration": 2128, "iteration_id": "Iteration2128", "cycle_id": "RE-C291", "outcome": "completed", "body_sha256": "7b7ee1ed323d2e30854e89359aad00d7b6feae57f8bde812cc9de6950d4d6341"} -->
# Iteration2128 — Scheduled actor replacement safety

The actual viewer started a multi-step ground route, then selected-actor Go replaced it before the ground callback was due. The old ground token became `STOPPED`/`retargeted` with `after_id=None`; over the next1.4s its event list stayed unchanged, while the new actor route remained active (`after#80`,54 events) and reached offered page2159. A second actor-A→actor-B replacement with a prep fault/retry likewise left the old actor `STOPPED` with `after_id=None` and no new old-token events through the due interval.

Current `journey_actor_approach` already passes `previous_motion` to `journey_publish_motion`, so the C277 source-level stale callback risk is refuted at the exercised consumer; no double progression or premature new-route advance was observed. No product change was made. Actor arrival/offered page, Stop, failed replacement and fresh Restart remained in the same scenario.

Stages: `runs/c255-acq-20261118T001941Z-9584-890600/exit-marker-shots/stages.json` SHA256 `45f1186aa198bfb3656294c1611525e906c5f76ef5b3dff7d03a9c16ee0b4a3c`. One held journey OK523.427s. PORT_ONLY viewer; no native timing/input parity. UNMEASURED.
<!-- /re-report -->
