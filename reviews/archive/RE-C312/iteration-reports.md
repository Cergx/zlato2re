<!-- re-reports {"cycle_id":"RE-C312","revision":1,"review_baseline":2180,"N":3} -->

# Active autonomous RE iteration reports

RE-C312 r1/G4/N3 — Calculated Journey coherent destination map publication;
cycle/review baseline 2180, first start 2181, review by 2183 before 2184.
C311 start/report preserved under `reviews/archive/RE-C311/`.

<!-- re-start {"iteration": 2181, "iteration_id": "Iteration2181", "cycle_id": "RE-C312", "started_utc": "2026-11-20T06:20:17.700112+00:00", "late_start": true} -->

<!-- re-report {"iteration": 2181, "iteration_id": "Iteration2181", "cycle_id": "RE-C312", "outcome": "completed", "body_sha256": "af16019ee67285dc72801a23bcb175782b466a957e0b270cde6515952246aff3"} -->
# Iteration2181 — Destination frame, hits and selectors publish together

`prepare_journey_panel` now reads one speaker-row set and one exit-row set, draws the candidate markers from those rows, and prepares the photo and reply widgets before publishing marker hit targets, marker level, selectors and image together. `refresh_actor_selector` accepts the preset rows, so labels, backing choices and hit data come from the same read.

Before the repair, a refusal in destination `PhotoImage` construction left the session restored to `l1_3` and the source image visible while the panel hit rows were already destination `l1_2` (28 markers, exits `tg_exit_L1_3`/`L1_1`) — `c312-prefix.json` SHA `e10f6b56…`. After the repair, the same reached fault (candidate `l1_2` rows including `tg_exit_L1_1` and priest `[289,59]`) retained the source frame, marker rows, both selector contents/selections and backing choices, level/XY and checked progress, with a visible refusal and no callback error. The same Take then published the changed destination frame, `marker_level=l1_2`, current exit/actor rows and selector values. Clicking the actual published priest marker opened page5224; offered568 closed with earned owner/overrides/requests/diary/rows and bracelet1019/1 preserved. An unfaulted scheduled `l1_2→l1_1` Approach advanced positively, made one handoff, and published `marker_level=l1_1` with current selector rows.

Artifact `c312-destination.json` SHA `7d703f5a…`; run OK44.308s. PORT_ONLY; generated gated Tk events, one route/fixture. Optimization UNMEASURED.
<!-- /re-report -->
