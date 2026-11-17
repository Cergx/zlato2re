<!-- re-reports {"cycle_id":"RE-C283","revision":1,"review_baseline":2112,"N":3,"latest_review":"reviews/review-RE-C282-r2-close.md"} -->

# Active autonomous RE iteration reports

RE-C283 r1/G5/N3 — moving-actor position snapshot; baseline2112;
next2113; review by2115 before2116.

<!-- re-start {"iteration": 2113, "iteration_id": "Iteration2113", "cycle_id": "RE-C283", "started_utc": "2026-11-17T19:40:46.150597+00:00"} -->

<!-- re-report {"iteration": 2113, "iteration_id": "Iteration2113", "cycle_id": "RE-C283", "outcome": "completed", "body_sha256": "aaf6a65a3d6b70a7a666d9eb15957804366150b3d36b846f0da29a101fe40934"} -->
# Iteration2113 — Actor-moving journey snapshot

`journey_save` now admits a MOVING `actor` route alongside the existing moving ground route, while still refusing other moving route kinds. The save is the same earned journey walker document: current presented position, committed progress, owner/resources/session; no callback, target route or motion promise is serialized.

The held journey saved at3690,487 during the priest approach. A one-shot `placed_checkpoint.os.replace` fault left the target sentinel bytes unchanged and preserved the same actor token, `after#30`, index8, position and receiver; the callable was restored before raising. The immediate retry wrote the `calculated-placed-journey-walk-closed-progress-v1` document with walker3690,487, and the unchanged live token continued to offered page5224.

A separate approach was stopped and the saved document loaded. Opening that actor page had legitimately changed the session target to the selected speaker at289,59, while the document still identified the destination by its adopted packaged entry `L1_2_e_L1_3`; `walk_load_journey_position` now accepts that identical adopted entry as destination identity (mismatched entry geometry is still refused). Load restored3690,487 with no stale page or automatic motion, and a later actual approach opened page5224 and consumed an offered reply. The open-page Save refusal, ground Save, Stop and Restart/fresh behavior remained intact.

Stages: `runs/c255-acq-20261117T193548Z-16328-880600/exit-marker-shots/stages.json` SHA256 `a99caffa389fb62bfb262dbfbd8c345a2269773a77ba3dd42cbc43812167c1ac`. One held journey OK267.696s, including the C278 ground moving Save and C274 consumer. PORT_ONLY finite checkpoint; no native movement/world-save parity. Full suite not rerun. UNMEASURED.
<!-- /re-report -->
