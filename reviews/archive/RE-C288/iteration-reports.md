<!-- re-reports {"cycle_id":"RE-C288","revision":2,"review_baseline":2121,"N":3,"latest_review":"reviews/review-RE-C288-r1.md"} -->

# Active autonomous RE iteration reports

RE-C288 r2/G2/N3 — zero-distance ground interruption; baseline2120;
one start2121 preserved; next2122; review by2124 before2125.

<!-- re-start {"iteration": 2121, "iteration_id": "Iteration2121", "cycle_id": "RE-C288", "started_utc": "2026-11-17T22:50:02.298003+00:00"} -->

<!-- re-report {"iteration": 2121, "iteration_id": "Iteration2121", "cycle_id": "RE-C288", "outcome": "completed", "body_sha256": "243deb6ff5323d484ec391b7dd0506fe5c79ab355246c6a8ccd6ebd2fcece6be"} -->
# Iteration2121 — Current-cell interruption and stale timer retirement

A real, unmarked current-cell ground click during active ground motion published a zero-step ground token in `REACHED`. The empty-step ground branch now retires the previous moving token, matching the actor/exit zero-step branches; previously that token kept its scheduled callback, which could read and step a later route. The old ground became `STOPPED`/`retargeted` with `after_id=None`; the live position and l1_2 level stayed unchanged and, after1.4s past the old due interval, the old token had no additional events.

A subsequent ordinary ground route was still at index0 after0.3s, before its own 1200ms timer, then reached3594,583 with exactly three step events for three steps and one reached event. An actual priest page5224 reply was consumed afterward.

The same scenario retained C287 moving-exit→ground, C286 ground→exit fault/one handoff, C285 moving-exit Save/Load, C279 planning fault, C283/C284/C278 snapshots, open-page/unsupported refusals, Stop, Restart and fresh play.

Stages: `runs/c255-acq-20261117T224119Z-22072-639200/exit-marker-shots/stages.json` SHA256 `682b2be44d6b491e57fb417c4c0f6425ac0dad6490f4a4d0b526b6a6aaf89cdf`. One held journey OK501.891s. PORT_ONLY zero-distance interruption; no native movement/landing/timing parity. UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2122, "iteration_id": "Iteration2122", "cycle_id": "RE-C288", "started_utc": "2026-11-17T23:02:46.125226+00:00"} -->

<!-- re-report {"iteration": 2122, "iteration_id": "Iteration2122", "cycle_id": "RE-C288", "outcome": "completed", "body_sha256": "e21cfc7e5e39a67fe241e4d2e15014cd2d88a6ceac1d0b258861e5f5ff30b4a2"} -->
# Iteration2122 — New route observed across the retired timer deadline

After the real current-cell click produced a zero-step `REACHED` token and retired the old ground token, the next ordinary ground route was started immediately rather than after a full due interval. The new route remained at index0 while time passed through the old timer's upper deadline plus0.1s, proving the retired schedule could not step it early.

The new route then reached3594,583 with exactly five events (one plan, three steps, one reached) and no duplicate/early progress, while the old token gained no events and the level stayed l1_2. An actual priest page5224 reply was consumed. The retained C287/C286/C285/C279 and surrounding paths remained in the same scenario.

Stages: `runs/c255-acq-20261117T225408Z-6700-460500/exit-marker-shots/stages.json` SHA256 `78a6e7620359aeb5bcdf1ffc7a5307255f154282d64c6f181ceafbb42f8df3c8`. One held journey OK502.115s. PORT_ONLY; the pre-fix double-progress defect remains source-inferred rather than observed. No native timing parity. UNMEASURED.
<!-- /re-report -->
