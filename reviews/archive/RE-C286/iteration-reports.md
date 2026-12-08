<!-- re-reports {"cycle_id":"RE-C286","revision":2,"review_baseline":2117,"N":2,"latest_review":"reviews/review-RE-C286-r1.md"} -->

# Active autonomous RE iteration reports

RE-C286 r2/G4/N2 — moving route to selected exit retarget; baseline2116;
one completed start2117; next2118; review by2119 before2120.

<!-- re-start {"iteration": 2117, "iteration_id": "Iteration2117", "cycle_id": "RE-C286", "started_utc": "2026-11-17T21:07:08.947472+00:00"} -->

<!-- re-report {"iteration": 2117, "iteration_id": "Iteration2117", "cycle_id": "RE-C286", "outcome": "completed", "body_sha256": "4f2b82359b33205692b17bc45895401fd5cef8f88401dc2d766d4031250b62d3"} -->
# Iteration2117 — Moving ground to selected-exit retarget

`journey_exit_approach` now accepts an active MOVING ground token and rejects other moving kinds. It plans from the live session and passes that ground token to `journey_publish_motion`, so the new exit is published before the old route is retired.

The held journey had ground motion at3570,583/index2 with `after#108`. A one-shot publication-preparation failure left that exact token, callback and receiver active and created no exit token. The immediate identical Approach then published a 204-step exit from the live source3570,583 to endpoint3954,2647; the old ground token became `STOPPED` with reason `retargeted`. Exactly one `exit_handoff` reached l1_1, and after waiting1.4s (past the old callback's due interval) the old token had no new events and the level remained l1_1. The guardian's page2237 was offered at the destination.

The same scenario retained Restart+Load of the C285 exit document back to l1_2, the C279 exit planning fault/retry, C285 moving-exit Save/Load, C283/C284 snapshots, C278 ground Save, open-page/unsupported refusals, direct stopped exit, Stop and fresh play.

Stages: `runs/c255-acq-20261117T210034Z-15116-685000/exit-marker-shots/stages.json` SHA256 `9ba0f62507bd7623a3abd49aed94bef04170466953ca423a8c866c9922c941c2`. One held journey OK379.345s. PORT_ONLY finite retarget; the observed fault is publication preparation, not general atomicity; no native route/trigger/landing/timing parity. UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2118, "iteration_id": "Iteration2118", "cycle_id": "RE-C286", "started_utc": "2026-11-17T21:54:39.916377+00:00"} -->

<!-- re-report {"iteration": 2118, "iteration_id": "Iteration2118", "cycle_id": "RE-C286", "outcome": "completed", "body_sha256": "b2cc946a94bee54cab68b86dc865202bc3b8001138759bbf0419715223ab680c"} -->
# Iteration2118 — Retarget fault joins and open-page refusal

The moving-ground retarget consumer now compares the pre-call semantic receiver and the old ground token/callback around the one-shot publication-preparation failure. The same ground token remained `MOVING` at3570,583 with `after#107` and three events; no exit token was installed. The immediate retry produced an exit token with `after#108` from source3570,583 to3954,2647, while the old ground became `STOPPED` with reason `retargeted`, `after_id=None`, and four total events captured after retirement. Waiting1.4s past the old callback's due interval produced no further old-token events and no level change.

With page5224 open, `Approach selected exit` was exercised through the real consumer and refused with `dismiss the open page first`; the level remained l1_2 and no exit travel or motion started. The route then produced exactly one handoff and offered the guardian page2237. Restart+Load of the C285 exit document, the C279 planning fault/retry, C285/C283/C284/C278 snapshots, Stop, Restart and fresh play remained intact.

Stages: `runs/c255-acq-20261117T214807Z-16620-862300/exit-marker-shots/stages.json` SHA256 `8cb42470131786c5d9bd65f8b1bf6d5bf311ebd0b650c7c8339c34bd0affbd20`. One held journey OK377.199s. PORT_ONLY finite retarget; the observed fault is publication preparation, not general atomicity; legitimate route reschedule/progress is distinguished from preservation. No native route/trigger/landing/timing parity. UNMEASURED.
<!-- /re-report -->
