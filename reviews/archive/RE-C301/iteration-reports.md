<!-- re-reports {"cycle_id":"RE-C301","revision":2,"review_baseline":2164,"N":1,"latest_review":"reviews/review-RE-C301-r1.md"} -->

# Active autonomous RE iteration reports

RE-C301 r2/G3/N1 — Live carried-item browsing in the calculated journey;
baseline 2163, review baseline 2164, first and review by 2165 before 2166.

<!-- re-start {"iteration": 2164, "iteration_id": "Iteration2164", "cycle_id": "RE-C301", "started_utc": "2026-11-19T10:51:51.934759+00:00"} -->

<!-- re-report {"iteration": 2164, "iteration_id": "Iteration2164", "cycle_id": "RE-C301", "outcome": "completed", "body_sha256": "e9aa3c2171e2257bc503d38ef4d86120e032ab99fca0e76f50ac23b24ba60905"} -->
# Iteration2164 — Live carried-item browsing in the journey

The journey's Inventory action now opens one owned non-modal read-only view: a list of the installed Hero owner's exact `_inventory_rows` with packaged names and amounts, the shared carried total, and exact-row packaged detail prepared through `print_item_detail`. The view refreshes only when the owner/items signature changes at a publication boundary, clears stale selection/detail on owner change, and closes with the journey. Terminal list/detail readers are unchanged; the graphical action no longer writes inventory into the shared status.

The C285 case showed unavailable fresh ownership without zero-filled rows, then two loaded rows and `1 native units (0.1 kg)`; the selected first row showed its packaged detail. With the view open, the actual exit Approach advanced the status to MOVING while listing and detail stayed identical; Stop left checkpoint bytes unchanged. An injected detail-source refusal displayed only `Item detail refused: injected C301 detail refusal`, left the owner unchanged, and the same row retried successfully. Restart showed unavailable ownership with empty detail and no stale selection. The fresh Kotar farewell earned exactly `kind25/ref1019/amount1` (`Браслет Алдана`); the already-open view updated and allowed inspection, while Journal remained root482/child483/11.05.1124. Checkpoint bytes stayed identical; no real audio backend was attached.

Artifact `c301-inventory.json` SHA `87956398…`; run OK17.397s. PORT_ONLY; no equipment, transfer or native layout. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2165, "iteration_id": "Iteration2165", "cycle_id": "RE-C301", "started_utc": "2026-11-19T10:59:58.594947+00:00"} -->

<!-- re-report {"iteration": 2165, "iteration_id": "Iteration2165", "cycle_id": "RE-C301", "outcome": "completed", "body_sha256": "e3059de5a94da1bd7996c674e6039668f7fbfbc02498a123c5422aa848c8060a"} -->
# Iteration2165 — Inventory readout cutover

`List items` and `Item detail` now reuse/raise the owned carried-inventory view. A typed or ordinal selector resolves exactly one current owned row and selects it; the detail is rendered in the view, never in the journey status. Re-raising an existing view preserves its selection/detail, and publication-boundary refresh keeps rows/total in sync with owner changes.

The C285 route verified that `List items` and `Item detail` with an existing selection left the journey status byte-identical and the detail unchanged. The view stayed readable through actual exit movement; the injected detail-source refusal appeared only in the view, left the owner unchanged, and the same row retried. Restart showed unavailable ownership/empty detail. The Kotar farewell listed and inspected bracelet kind25/ref1019/amount1, while Journal remained root482/child483 and checkpoint bytes unchanged. No real audio backend was attached.

Artifact `c301-inventory.json` SHA `c07b1655…`; run OK17.135s. PORT_ONLY; selector widgets remain but route exclusively to the view; no equipment or transfer. Optimization UNMEASURED.
<!-- /re-report -->
