<!-- re-reports {"cycle_id":"RE-C303","revision":1,"review_baseline":2167,"N":3} -->

# Active autonomous RE iteration reports

RE-C303 r1/G4/N3 — Scene exit-marker approach and travel;
cycle/review baseline 2167, first 2168, review by 2170 before 2171.

<!-- re-start {"iteration": 2168, "iteration_id": "Iteration2168", "cycle_id": "RE-C303", "started_utc": "2026-11-19T14:27:55.354156+00:00"} -->

<!-- re-report {"iteration": 2168, "iteration_id": "Iteration2168", "cycle_id": "RE-C303", "outcome": "completed", "body_sha256": "8e0280c7272552f7e224932220d51455c211df9ae6415b82493cdf39d2125fea"} -->
# Iteration2168 — Exit markers walk before traveling

A scene exit-marker click now stages the exact matched exit row and invokes the shared scheduled `journey_exit_approach`; it no longer calls immediate Take. On refusal the prior selector is restored and no motion is published. Explicit Approach and Take remain separate, and the C279 destination-preparation fault steps now use the explicit Take control.

From the held C285 `l1_2` source at3846,583, clicking the rendered `tg_exit_L1_1.scr` marker with every candidate endpoint blocked produced `Journey exit approach refused: no reachable supported exit approach endpoint` while level, XY, selector and motion stayed unchanged. Retrying the same marker started exit MOVING at positive index31; Stop stayed in `l1_2`, and the same current marker completed exactly one handoff to `l1_1`. Guardian page2237/reply2238 retained result3.0, bracelet1019/1 and diary root482.

The `l1_3` `tg_exit_L1_2.scr` row is a diagnostic `travel` command with `point=None`, so the new marker path honestly refuses with no motion rather than falling back to instant travel; the explicit Take control preserved `l1_3 → l1_2` and the priest page5224. That missing walk point is a named source limitation for the marker-walk portion of acceptance3, not silently substituted.

Artifact `c303-exit-marker.json` SHA `5a866940…`; run OK72.646s. PORT_ONLY; no audio; no native trigger/landing claim. Optimization UNMEASURED.
<!-- /re-report -->
