<!-- re-reports {"cycle_id":"RE-C291","revision":4,"review_baseline":2130,"N":3,"latest_review":"reviews/review-RE-C291-r3.md"} -->

# Active autonomous RE iteration reports

RE-C291 r4/G2/N3 — scheduled actor replacement safety;
baseline2127; review baseline2130; next2131; review by2133 before2134.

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

<!-- re-start {"iteration": 2130, "iteration_id": "Iteration2130", "cycle_id": "RE-C291", "started_utc": "2026-11-18T06:54:09.193874+00:00"} -->

<!-- re-report {"iteration": 2130, "iteration_id": "Iteration2130", "cycle_id": "RE-C291", "outcome": "completed", "body_sha256": "0e5c6a8b139beee5c3ca9b169eab8061bff3b26f289398a91a7e98d2ed4efa57"} -->
# Iteration2130 — Tk scheduling and replacement callback join

The viewer test wrapped the actual `window.after`/`after_cancel` calls and recorded the old route's `after#78` schedule: 1200ms, due1.196s after the index1 sample. The Go control was invoked at the index1 sample (before that due bound) and synchronous planning/publication returned at1.792s. The old callback could not execute while the Tk event loop was blocked; cancellation was recorded at1.788s and the wrapper never observed the old callback run. The old token was `STOPPED`/`retargeted` with `after_id=None`, three events unchanged, and the replacement token index was0 at the old deadline.

The replacement route scheduled its own 1200ms callback, due1.196s after its start; that callback ran at1.199s and its first step appeared at2.52s, with index53 in the sampled timeline. This joins actual scheduling, Go invocation/publication, cancellation, and callback/step execution across the old due boundary. No stale callback advanced the replacement and no double progression was observed; the C277 risk is refuted at the exercised viewer scope. No product change was made, and actor arrival/offered page, Stop, failed replacement and fresh Restart remained intact.

Timing: `c291-timing.json` SHA256 `4132873200a29463d66cdf000a5ff985d505ed9e7b01eb92a62380c608e380c0`; stages SHA256 `20d11b5d268d597f6a0b520f04f9cf1ad50fca0d373a8649910c00c7d793b6d6`. One held journey OK529.050s. PORT_ONLY viewer; the synchronous planning delay is recorded, and no native timing claim is made. UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2131, "iteration_id": "Iteration2131", "cycle_id": "RE-C291", "started_utc": "2026-11-18T07:45:32.234102+00:00"} -->

<!-- re-report {"iteration": 2131, "iteration_id": "Iteration2131", "cycle_id": "RE-C291", "outcome": "completed", "body_sha256": "5b2a3ac63a3c5168323f5528bf4b33a38207eeff1de4365929fd1cfaa1fb568e"} -->
# Iteration2131 — Exact Go/callback/step timing join

The Tk `after`/`after_cancel` wrapper recorded the old ground callback `after#78`: 1200ms scheduled, due1.197s after the index1 sample. The Go button handler entry was recorded at0.005s after index1, before that due, and its synchronous publication returned at1.747s. Cancellation of `after#78` was recorded at1.747s; the old callback never ran, the old token was `STOPPED`/`retargeted` with `after_id=None`, and its three events remained unchanged. The old replacement index at the deadline was0.

The replacement route scheduled its own 1200ms callback due1.196s after its start; the callback ran at1.211s and completed its first 53-step chunk at2.488s. The sampled timeline showed index53 at2.491s and106 at5.002s. This exactly joins Go handler entry, old due/cancellation, callback execution and replacement step completion. No stale callback advanced the replacement and no double progression was observed; the C277 risk is refuted at the exercised viewer scope. No product change was made.

Timing: `c291-timing.json` SHA256 `003f60e093dd81970aa0d36d554169a89c041954612a60723c4aee67770ca238`; stages SHA256 `aa18ab92a2c2cf5494be50d9837cdf662106e7bc15203a2496e0a55463b928d3`. One held journey OK524.617s. PORT_ONLY viewer; handler return after the wall-clock due is recorded, not hidden; no native timing claim. UNMEASURED.
<!-- /re-report -->
