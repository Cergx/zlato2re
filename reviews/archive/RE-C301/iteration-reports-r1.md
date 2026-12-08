<!-- re-reports {"cycle_id":"RE-C301","revision":1,"review_baseline":2163,"N":3,"latest_review":"reviews/review-RE-C300-r2-close.md"} -->

# Active autonomous RE iteration reports

RE-C301 r1/G3/N3 — Live carried-item browsing in the calculated journey;
baseline and review baseline 2163, first 2164 and review by 2166 before 2167.

<!-- re-start {"iteration": 2164, "iteration_id": "Iteration2164", "cycle_id": "RE-C301", "started_utc": "2026-11-19T10:51:51.934759+00:00"} -->

<!-- re-report {"iteration": 2164, "iteration_id": "Iteration2164", "cycle_id": "RE-C301", "outcome": "completed", "body_sha256": "e9aa3c2171e2257bc503d38ef4d86120e032ab99fca0e76f50ac23b24ba60905"} -->
# Iteration2164 — Live carried-item browsing in the journey

The journey's Inventory action now opens one owned non-modal read-only view: a list of the installed Hero owner's exact `_inventory_rows` with packaged names and amounts, the shared carried total, and exact-row packaged detail prepared through `print_item_detail`. The view refreshes only when the owner/items signature changes at a publication boundary, clears stale selection/detail on owner change, and closes with the journey. Terminal list/detail readers are unchanged; the graphical action no longer writes inventory into the shared status.

The C285 case showed unavailable fresh ownership without zero-filled rows, then two loaded rows and `1 native units (0.1 kg)`; the selected first row showed its packaged detail. With the view open, the actual exit Approach advanced the status to MOVING while listing and detail stayed identical; Stop left checkpoint bytes unchanged. An injected detail-source refusal displayed only `Item detail refused: injected C301 detail refusal`, left the owner unchanged, and the same row retried successfully. Restart showed unavailable ownership with empty detail and no stale selection. The fresh Kotar farewell earned exactly `kind25/ref1019/amount1` (`Браслет Алдана`); the already-open view updated and allowed inspection, while Journal remained root482/child483/11.05.1124. Checkpoint bytes stayed identical; no real audio backend was attached.

Artifact `c301-inventory.json` SHA `87956398…`; run OK17.397s. PORT_ONLY; no equipment, transfer or native layout. Optimization UNMEASURED.
<!-- /re-report -->
