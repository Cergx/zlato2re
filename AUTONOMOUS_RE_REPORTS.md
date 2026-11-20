<!-- re-reports {"cycle_id":"RE-C317","revision":1,"review_baseline":2190,"N":3} -->

# Active autonomous RE iteration reports

RE-C317 r1/G2/N3 — Calculated Journey scheduled actor movement chunk recovery.
Baseline and review baseline 2190; first start 2191, review by 2193 before 2194.
C316 final r5 and all five starts/reports are preserved in `reviews/archive/RE-C316/`.

<!-- re-start {"iteration": 2191, "iteration_id": "Iteration2191", "cycle_id": "RE-C317", "started_utc": "2026-11-20T10:00:04.827220+00:00"} -->

<!-- re-report {"iteration": 2191, "iteration_id": "Iteration2191", "cycle_id": "RE-C317", "outcome": "completed", "body_sha256": "bdbf149f66880fdfeb5ec860f9e1902f0fa5a000589fba7b88e61c4e9fac9c80"} -->
# Iteration2191 — Refused actor-chunk presentation keeps the last presented frame

The motion tick now snapshots the event count before a chunk. On any chunk exception it rolls back XY/index and trims the attempted step events; a presentation failure adds one `presentation_refused` event with the attempted range/XY, stops the token with no second preparation and no actor open, and keeps the already presented photo. Walk failures retain their prior diagnostic/redraw. The C309 next-timer refusal remains outside this boundary.

Before the repair, the reached nonfinal Priest chunk walked index5→10/`[3726,583]`, failed preparation, rolled back to index5/`[3786,583]` but left step events6–10, added a failure event, repainted through a second preparation (new photo identity) and reported a generic ground failure (`c317-prefix.json` SHA `aeaa22e4…`). After the repair the same fault left the same token STOPPED with `after_id=None`, index5/XY `[3786,583]`, the exact presented PhotoImage identity/RGBA, only the committed steps, one `presentation_refused` event for attempted `[6,10]`, one composition attempt, no `actor_opened` and no callback. The same Go and selection resumed from `[3786,583]`, walked20 steps, opened one page5224 and consumed offered568 with earned owner/overrides/requests/diary/rows and bracelet1019/1 preserved. The unfaulted control walked25 steps to one actor open/page5224; the C309 re-arm control still passed.

Artifacts `c317-chunk.json` SHA `fca9bbb9…`, `c317-normal.json` SHA `460654bf…`; runs28.2 s/23.2 s, C309 28.3 s. PORT_ONLY; generated gated Tk events, one fixture/route. Optimization UNMEASURED.
<!-- /re-report -->
