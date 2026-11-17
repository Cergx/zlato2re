<!-- re-reports {"cycle_id":"RE-C288","revision":1,"review_baseline":2120,"N":3,"latest_review":"reviews/review-RE-C287-r2-close.md"} -->

# Active autonomous RE iteration reports

RE-C288 r1/G2/N3 — zero-distance ground interruption; baseline2120;
next2121; review by2123 before2124.

<!-- re-start {"iteration": 2121, "iteration_id": "Iteration2121", "cycle_id": "RE-C288", "started_utc": "2026-11-17T22:50:02.298003+00:00"} -->

<!-- re-report {"iteration": 2121, "iteration_id": "Iteration2121", "cycle_id": "RE-C288", "outcome": "completed", "body_sha256": "243deb6ff5323d484ec391b7dd0506fe5c79ab355246c6a8ccd6ebd2fcece6be"} -->
# Iteration2121 — Current-cell interruption and stale timer retirement

A real, unmarked current-cell ground click during active ground motion published a zero-step ground token in `REACHED`. The empty-step ground branch now retires the previous moving token, matching the actor/exit zero-step branches; previously that token kept its scheduled callback, which could read and step a later route. The old ground became `STOPPED`/`retargeted` with `after_id=None`; the live position and l1_2 level stayed unchanged and, after1.4s past the old due interval, the old token had no additional events.

A subsequent ordinary ground route was still at index0 after0.3s, before its own 1200ms timer, then reached3594,583 with exactly three step events for three steps and one reached event. An actual priest page5224 reply was consumed afterward.

The same scenario retained C287 moving-exit→ground, C286 ground→exit fault/one handoff, C285 moving-exit Save/Load, C279 planning fault, C283/C284/C278 snapshots, open-page/unsupported refusals, Stop, Restart and fresh play.

Stages: `runs/c255-acq-20261117T224119Z-22072-639200/exit-marker-shots/stages.json` SHA256 `682b2be44d6b491e57fb417c4c0f6425ac0dad6490f4a4d0b526b6a6aaf89cdf`. One held journey OK501.891s. PORT_ONLY zero-distance interruption; no native movement/landing/timing parity. UNMEASURED.
<!-- /re-report -->
