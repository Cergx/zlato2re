<!-- re-reports {"cycle_id":"RE-C294","revision":1,"review_baseline":2135,"N":3,"latest_review":"reviews/review-RE-C293-r2-close.md"} -->

# Active autonomous RE iteration reports

RE-C294 r1/G2/N3 — scheduled actor arrival recovery;
baseline/review baseline 2135; next 2136; review by 2138 before 2139.

<!-- re-start {"iteration": 2136, "iteration_id": "Iteration2136", "cycle_id": "RE-C294", "started_utc": "2026-11-18T10:09:27.465898+00:00"} -->

<!-- re-report {"iteration": 2136, "iteration_id": "Iteration2136", "cycle_id": "RE-C294", "outcome": "completed", "body_sha256": "d714a7f2d0ec856fe561ddde29be3c706fb93b3c6725017c41175f185241c044"} -->
# Iteration2136 — Scheduled arrival survives first-page preparation failure

The held l1_2 priest approach was joined end to end: selected authored row, a16-step Go route, final movement-frame presentation at3546,487, nearest identity, `walk_open`, then first-page composition. With the product unchanged, a one-shot `compose` failure conditioned on an open page (so not the movement frame) produced a callback exception, hidden page5224, a false `actor_opened` event, motion `REACHED`, no reply controls, and a retry refused with `dismiss the open page first`.

`journey_finish_actor` now prepares the opened page before publishing `actor_opened`. On failure it dismisses the hidden page, leaves motion `REACHED` with no timer, appends `arrival_refused`, and shows a visible refusal at the arrived endpoint without redrawing over the retained arrival photo. The reached fault now leaves `session.view=None`, the byte-identical photo, an inactive delivery, walker3546,487 at l1_2, the selected priest, one bracelet and `Kotar_povtor=1.0`/root482, no callback exception and no `actor_opened`. Retrying the same Go without moving opens offered page5224 exactly once, records one `actor_opened`, and consumes a reply with the bracelet still once.

Artifacts: defect `c294-defect.json` SHA `98af40e5…`, repaired `c294-repaired.json` SHA `2f9ea0fe…`. Focused repaired OK30.903s; defect diagnostic OK26.866s. The normal scheduled path is retained by source and prior2135 normal arrival; no new normal rerun after the change. PORT_ONLY; no native/timing/general-recovery claim. UNMEASURED broadly.
<!-- /re-report -->
