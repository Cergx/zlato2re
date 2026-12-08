<!-- re-reports {"cycle_id":"RE-C306","revision":1,"review_baseline":2173,"N":3} -->

# Active autonomous RE iteration reports

RE-C306 r1/G1/N3 — Calculated journey Dismiss recovery;
cycle and review baseline 2173, first 2174, review by 2176 before 2177.

<!-- re-start {"iteration": 2174, "iteration_id": "Iteration2174", "cycle_id": "RE-C306", "started_utc": "2026-11-19T17:28:28.724233+00:00"} -->

<!-- re-report {"iteration": 2174, "iteration_id": "Iteration2174", "cycle_id": "RE-C306", "outcome": "completed", "body_sha256": "83f57259406845dea1cf692b62bffacea22e0a29616bd197f1e14a2c6e4087d6"} -->
# Iteration2174 — Dismiss retains the live offer on compose refusal

`journey_dismiss` now snapshots the publication fields, calls `session.dismiss`, clears the stale `last_reply` reentry value, and prepares the cleared frame inside the guarded block. If preparation refuses, it restores the offer fields, redraws the same page and reports `Journey dismiss refused: …; the same offer is retained`; a successful dismissal reports completion.

Pre-fix, a one-shot compose refusal during Dismiss on farewell page15151 left `session.view=None` while the old page, buttons and pixels remained and the status still claimed page15151; progress changed. The prefix artifact (SHA `9b13d888…`) records that unusable retained offer. Post-fix, the same fault kept page15151, the same button labels and pixels with progress unchanged and the visible retention diagnostic. Retrying Dismiss cleared once, left committed values unchanged, and a second Dismiss refused with no page without changing the frame. Fresh Kotar play page16546→reply12711 was then reached after Restart: direct post-Dismiss Kotar reopening returns the authored `path produced neither D_Say nor close request` because the dismissed terminal Kotar state has no page.

Artifact `c306-dismiss.json` SHA `867bcad0…`; run OK11.835s. PORT_ONLY; no authored farewell or effects on Dismiss. Optimization UNMEASURED.
<!-- /re-report -->
