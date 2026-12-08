<!-- re-reports {"cycle_id":"RE-C304","revision":1,"review_baseline":2170,"N":3} -->

# Active autonomous RE iteration reports

RE-C304 r1/G3/N3 — Live carried inventory row/weight recovery;
cycle and review baseline 2170, first 2171, review by 2173 before 2174.


<!-- re-start {"iteration": 2171, "iteration_id": "Iteration2171", "cycle_id": "RE-C304", "started_utc": "2026-11-19T15:44:39.668893+00:00"} -->

<!-- re-report {"iteration": 2171, "iteration_id": "Iteration2171", "cycle_id": "RE-C304", "outcome": "completed", "body_sha256": "a44382882c0fbd3844afa6ff290f86f24c7af479ba4c796baa8672d1c58602d2"} -->
# Iteration2171 — Inventory recovery after a packaged source refusal

The open journey Inventory now caches the attempted owner signature but marks a failed read; a publication refresh of that same failed signature does no background retry, while ordinary Inventory activation on the same window forces one retry. Only a complete rows-plus-carried-total success clears the error and publishes content; a failure keeps the diagnostic, empty list/detail and unavailable total, so no old-owner or partial readout is shown.

Pre-fix, faulting the actual `packaged_item_name` read for owner812 during a C285 Load left `Inventory refused: injected C304 packaged name refusal`; after restoring the reader, ordinary Inventory merely raised the same refusal (`c304-prefix.json` SHA `8b1ec12c…`). Post-fix, the same Load succeeded, the view showed the diagnostic with no selectable/partial content, and ordinary Inventory on the same open window recovered exactly the unfaulted control listing, total and rows; selecting a recovered row showed its detail. Owner and checkpoint bytes were unchanged. A further Inventory activation with the successful unchanged owner made zero packaged-name calls, and the next Restart switched the same view to the unavailable state.

Artifact `c304-inventory-recovery.json` SHA `be8c5747…`; run OK13.787s. PORT_ONLY; one name-read fault at reference812, no separate weight-read fault. Optimization UNMEASURED.
<!-- /re-report -->
