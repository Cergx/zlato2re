<!-- re-reports {"cycle_id":"RE-C309","revision":1,"review_baseline":2176,"N":3} -->

# Active autonomous RE iteration reports

RE-C309 r1/G2/N3 — Calculated journey mid-route timer recovery;
cycle and review baseline 2176, first 2177, review by 2179 before 2180.

<!-- re-start {"iteration": 2177, "iteration_id": "Iteration2177", "cycle_id": "RE-C309", "started_utc": "2026-11-19T20:45:03.414044+00:00"} -->

<!-- re-report {"iteration": 2177, "iteration_id": "Iteration2177", "cycle_id": "RE-C309", "outcome": "completed", "body_sha256": "412555306d7dfe0c61be5a812d9dc2e04542506f84c2f2708f2cda9ad5d5e6dd"} -->
# Iteration2177 — Interrupted scheduled travel stops at the presented chunk

`journey_motion_tick` now catches a refusal while registering the next movement callback after a nonfinal presented chunk. It keeps the presented walker/index and image, sets the existing motion to STOPPED with `after_id=None`, records `scheduling_refused`, and shows a visible stopped refusal; initial timer registration and final handoffs are unchanged.

Pre-fix, the second1200ms registration fault left the token MOVING at index5/25, xy3786,583 with an expired `after#1` and a stale moving status (`c309-prefix.json` SHA `7d905a41…`). Post-fix, the same fault left STOPPED at that presented position/index, no callback identity, no `actor_opened`, no advance over1.6s, and visible `stopped after5/25 … refused scheduling`. The same Go on the held panel replanned, published priest page5224 and consumed offered568; earned owner/requests/diary/overrides were unchanged. Artifact `c309-midroute.json` SHA `27b612d2…`; run OK29.610s.

PORT_ONLY; one exercised actor route; no native timer parity. Optimization UNMEASURED.
<!-- /re-report -->
