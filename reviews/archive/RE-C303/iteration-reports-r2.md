<!-- re-reports {"cycle_id":"RE-C303","revision":2,"review_baseline":2168,"N":2} -->

# Active autonomous RE iteration reports

RE-C303 r2/G4/N2 — Scene exit-marker approach and travel;
cycle baseline 2167, review baseline 2168, next 2169, review by 2170 before 2171.

<!-- re-start {"iteration": 2168, "iteration_id": "Iteration2168", "cycle_id": "RE-C303", "started_utc": "2026-11-19T14:27:55.354156+00:00"} -->

<!-- re-report {"iteration": 2168, "iteration_id": "Iteration2168", "cycle_id": "RE-C303", "outcome": "completed", "body_sha256": "8e0280c7272552f7e224932220d51455c211df9ae6415b82493cdf39d2125fea"} -->
# Iteration2168 — Exit markers walk before traveling

A scene exit-marker click now stages the exact matched exit row and invokes the shared scheduled `journey_exit_approach`; it no longer calls immediate Take. On refusal the prior selector is restored and no motion is published. Explicit Approach and Take remain separate, and the C279 destination-preparation fault steps now use the explicit Take control.

From the held C285 `l1_2` source at3846,583, clicking the rendered `tg_exit_L1_1.scr` marker with every candidate endpoint blocked produced `Journey exit approach refused: no reachable supported exit approach endpoint` while level, XY, selector and motion stayed unchanged. Retrying the same marker started exit MOVING at positive index31; Stop stayed in `l1_2`, and the same current marker completed exactly one handoff to `l1_1`. Guardian page2237/reply2238 retained result3.0, bracelet1019/1 and diary root482.

The `l1_3` `tg_exit_L1_2.scr` row is a diagnostic `travel` command with `point=None`, so the new marker path honestly refuses with no motion rather than falling back to instant travel; the explicit Take control preserved `l1_3 → l1_2` and the priest page5224. That missing walk point is a named source limitation for the marker-walk portion of acceptance3, not silently substituted.

Artifact `c303-exit-marker.json` SHA `5a866940…`; run OK72.646s. PORT_ONLY; no audio; no native trigger/landing claim. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2169, "iteration_id": "Iteration2169", "cycle_id": "RE-C303", "started_utc": "2026-11-19T15:12:45.679463+00:00"} -->

<!-- re-report {"iteration": 2169, "iteration_id": "Iteration2169", "cycle_id": "RE-C303", "outcome": "completed", "body_sha256": "836a867e2862c7599f68bc24f30d0f1f31bf620c58137664e1a87b21ba4da3c1"} -->
# Iteration2169 — Selector rollback and actual l1_3 marker refusal

A refused marker approach now restores the visible exit selector's values, current index and displayed value together with the backing choice, including a late scheduling refusal after the plan built. The blocked-endpoint case verified level, XY, motion, backing choice and the visible selector all unchanged.

The `l1_3` phase now records the actual rendered marker and current row after a real refresh: `tg_exit_L1_2.scr`, command `exit-select`, point `[28,2935]`, entry `L1_2_e_L1_3`, support `walk-exit`. The shared approach planner returns `Journey exit approach refused: no reachable supported exit approach endpoint`; no motion is published, the choice rolls back to null and the selector remains prior. Explicit Take still reaches `l1_2` and priest page5224. The primary `l1_2` marker route retained stop/retry with exactly one handoff to `l1_1`, guardian2238 result3.0, bracelet1019/1 and diary482.

Artifact `c303-exit-marker.json` SHA `d2ba937b…`; run OK77.797s. PORT_ONLY; the actual l1_3 walk-exit point has no reachable approach endpoint, so marker walk is honestly refused rather than substituted; explicit Take preserves the route. No audio. Optimization UNMEASURED.
<!-- /re-report -->
