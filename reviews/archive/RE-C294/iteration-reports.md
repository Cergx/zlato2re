<!-- re-reports {"cycle_id":"RE-C294","revision":2,"review_baseline":2136,"N":1,"latest_review":"reviews/review-RE-C294-r1.md"} -->

# Active autonomous RE iteration reports

RE-C294 r2/G2/N1 — verify normal scheduled arrival on the repaired build;
baseline 2135; review baseline 2136; next and review 2137 before 2138.

<!-- re-start {"iteration": 2136, "iteration_id": "Iteration2136", "cycle_id": "RE-C294", "started_utc": "2026-11-18T10:09:27.465898+00:00"} -->

<!-- re-report {"iteration": 2136, "iteration_id": "Iteration2136", "cycle_id": "RE-C294", "outcome": "completed", "body_sha256": "d714a7f2d0ec856fe561ddde29be3c706fb93b3c6725017c41175f185241c044"} -->
# Iteration2136 — Scheduled arrival survives first-page preparation failure

The held l1_2 priest approach was joined end to end: selected authored row, a16-step Go route, final movement-frame presentation at3546,487, nearest identity, `walk_open`, then first-page composition. With the product unchanged, a one-shot `compose` failure conditioned on an open page (so not the movement frame) produced a callback exception, hidden page5224, a false `actor_opened` event, motion `REACHED`, no reply controls, and a retry refused with `dismiss the open page first`.

`journey_finish_actor` now prepares the opened page before publishing `actor_opened`. On failure it dismisses the hidden page, leaves motion `REACHED` with no timer, appends `arrival_refused`, and shows a visible refusal at the arrived endpoint without redrawing over the retained arrival photo. The reached fault now leaves `session.view=None`, the byte-identical photo, an inactive delivery, walker3546,487 at l1_2, the selected priest, one bracelet and `Kotar_povtor=1.0`/root482, no callback exception and no `actor_opened`. Retrying the same Go without moving opens offered page5224 exactly once, records one `actor_opened`, and consumes a reply with the bracelet still once.

Artifacts: defect `c294-defect.json` SHA `98af40e5…`, repaired `c294-repaired.json` SHA `2f9ea0fe…`. Focused repaired OK30.903s; defect diagnostic OK26.866s. The normal scheduled path is retained by source and prior2135 normal arrival; no new normal rerun after the change. PORT_ONLY; no native/timing/general-recovery claim. UNMEASURED broadly.
<!-- /re-report -->

<!-- re-start {"iteration": 2137, "iteration_id": "Iteration2137", "cycle_id": "RE-C294", "started_utc": "2026-11-18T10:31:44.744934+00:00"} -->

<!-- re-report {"iteration": 2137, "iteration_id": "Iteration2137", "cycle_id": "RE-C294", "outcome": "completed", "body_sha256": "130065657f1ab698b0b1ca053f9ed2a474cc56d6f23f69935665b57bb7179406"} -->
# Iteration2137 — Unfaulted positive-step priest arrival on the repaired build

With `C294_NORMAL=1`, the held path starts from the C293 earned l1_2 handoff, selects `P741_priest1`, and runs an unfaulted Go. The observed motion has16 positive steps, index16, endpoint3546,487 and state `REACHED`; page5224 is visibly offered and offered reply568 is consumed. The Hero still has exactly one kind25 reference1019 amount1, `Kotar_povtor=1.0`, and diary root482 after the reply.

Artifact `c294-normal.json` SHA `119061366e7f7220235ae9e3e6a45cf5fe6dfaa89711bd70a7ec26436f9568a3`; run OK29.364s. No product change in r2; the2136 fault/retry boundary remains unchanged. PORT_ONLY; no native/timing/general-recovery claim. UNMEASURED broadly.
<!-- /re-report -->
