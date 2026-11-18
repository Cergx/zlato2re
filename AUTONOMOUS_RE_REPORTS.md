<!-- re-reports {"cycle_id":"RE-C293","revision":1,"review_baseline":2133,"N":3,"latest_review":"reviews/review-RE-C292-r2-close.md"} -->

# Active autonomous RE iteration reports

RE-C293 r1/G1/N3 — calculated journey reply publication;
baseline/review baseline 2133; first 2134, review by 2136 before 2137.

<!-- re-start {"iteration": 2134, "iteration_id": "Iteration2134", "cycle_id": "RE-C293", "started_utc": "2026-11-18T09:50:29.636513+00:00"} -->

<!-- re-report {"iteration": 2134, "iteration_id": "Iteration2134", "cycle_id": "RE-C293", "outcome": "completed", "body_sha256": "600f05fc4f27d038f1f1238002cb265d1e7c3c13990aa69865ece87056a361dd"} -->
# Iteration2134 — Reply frame preparation failure keeps the offer

With the repair reversed, the focused held l1_3 Kotar prefix reached farewell page15151. A one-shot failure in the real `input_play.compose` call after the farewell button's `choose` left `session.view=None`, the old photo and reply buttons unchanged, and status `Journey refused: injected C293 reply frame preparation failure`; retrying the same button returned `no page is open`. That is the defect: the model had closed while the visible offer remained.

`replay/input_play.py` now routes both the reply button and numeric key through `choose_journey_reply`. It snapshots only the19 publication fields that `choose` assigns, prepares the next frame, and if that preparation fails restores those fields and redraws the same live page. It does not copy the session, rewrite delivery, or reapply the reply. The same injected failure now leaves the identical view, an equal inspect snapshot, the same photo size and reply labels, and status `...; the same offer is retained`. Retrying the same button closes visibly, removes the old choices, and leaves exactly one Hero kind25 reference1019 amount1, `Kotar_povtor=1.0`, and diary root482. The same held journey then takes `tg_exit_L1_2.scr` to l1_2, opens offered priest page5224 and consumes a reply with the bracelet still exactly once. The numeric handler advanced page12711 to15151 via a generated Tk KeyPress before the fault.

Artifacts: defect `c293-defect.json` SHA `18c960c3…`, repaired `c293-repaired.json` SHA `fc33f001…`. Focused repaired run OK29.544s; defect diagnostic OK8.504s. PORT_ONLY; numeric path uses a generated Tk event, no native/admission claim. UNMEASURED broadly.
<!-- /re-report -->
