<!-- re-reports {"cycle_id":"RE-C287","revision":2,"review_baseline":2119,"N":2,"latest_review":"reviews/review-RE-C287-r1.md"} -->

# Active autonomous RE iteration reports

RE-C287 r1/G4/N3 — moving exit to ground redirect; baseline2118;
next2119; review by2121 before2122.

<!-- re-start {"iteration": 2119, "iteration_id": "Iteration2119", "cycle_id": "RE-C287", "started_utc": "2026-11-17T22:15:03.886471+00:00"} -->

<!-- re-report {"iteration": 2119, "iteration_id": "Iteration2119", "cycle_id": "RE-C287", "outcome": "completed", "body_sha256": "c7d855744eb8b2fd63b2128b1849c7248caf01988ca8d6eaf3749a200a871635"} -->
# Iteration2119 — Redirect a moving exit approach to ground

The existing `journey_ground_move` already plans against the live session and publishes with the active token, so this cycle demonstrated the desired reverse-direction consumer behavior without a product change. From an exit approach moving at3954,1219 with `after#118`, a one-shot compose publication failure preserved the same exit token, callback, state and semantic receiver. The identical ground click then published a ground token with `after#119`; the old exit became `STOPPED` with reason `retargeted` and `after_id=None`.

The ground route reached3918,847 while the session stayed on l1_2. Its 63 retained old-exit events were captured after retirement; waiting1.4s past the due interval produced no new event and no `exit_handoff`, and the level stayed l1_2. An actual priest approach then opened page5224 and consumed an offered reply.

The same scenario retained C286's ground-to-exit retarget/fault/one handoff, C285's moving-exit Save/Load, C279's planning fault, C283/C284 snapshots, C278 ground Save, open-page/unsupported refusals, Stop, Restart and fresh play.

Stages: `runs/c255-acq-20261117T220640Z-11112-577100/exit-marker-shots/stages.json` SHA256 `6b6a2aaf92bb1da7ecdbfe402bc806921227e96c59562555bdf2a2c00d15e58b`. One held journey OK487.629s. PORT_ONLY test-only retarget; the fault is publication preparation, not general atomicity; no native route/trigger/landing/timing parity. UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2120, "iteration_id": "Iteration2120", "cycle_id": "RE-C287", "started_utc": "2026-11-17T22:27:30.777843+00:00"} -->

<!-- re-report {"iteration": 2120, "iteration_id": "Iteration2120", "cycle_id": "RE-C287", "outcome": "completed", "body_sha256": "f07f3a01135a8b16e68b2040b5e1c31455300a47d9065b4812e3a3c1f8c9c697"} -->
# Iteration2120 — Callback preservation and moving-exit refusal

While the selected-exit route was moving at3954,1207 with `after#118`, invoking the same `Approach selected exit` was refused with `stop the active route first`; the same exit token remained MOVING with the same callback and was not cancelled. This exercises the ordinary refusal during moving exit rather than a stopped route.

The ground-fault click was generated directly without an intervening Tk update, so no due timer could reschedule between comparison points. Under the one-shot compose publication failure, the same exit token remained MOVING and the exact pre/post callback ID matched; the semantic receiver was unchanged. The immediate retry published a ground token with `after#120`; the old exit became `STOPPED`/`retargeted` with `after_id=None`. Its events were captured after retirement, and the route reached3918,1207 on l1_2 with no new old-event or handoff after1.4s; an actual priest page5224 reply was consumed.

The same held journey retained C286 ground→exit retarget/fault/one handoff, C285 moving-exit Save/Load, C279 planning fault, C283/C284 snapshots, C278 ground Save, open-page/unsupported refusals, Stop, Restart and fresh play.

Stages: `runs/c255-acq-20261117T221911Z-14964-450700/exit-marker-shots/stages.json` SHA256 `a98bd65f0c9029a404f640248e9b9810e49332b4c21753038ca17c025078dffd`. One held journey OK474.680s. PORT_ONLY test-only retarget; the fault is publication preparation, not general atomicity; no native route/trigger/landing/timing parity. UNMEASURED.
<!-- /re-report -->
