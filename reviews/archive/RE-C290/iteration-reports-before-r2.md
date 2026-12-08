<!-- re-reports {"cycle_id":"RE-C290","revision":1,"review_baseline":2123,"N":3,"latest_review":"reviews/review-RE-C289-r1-close.md"} -->

# Active autonomous RE iteration reports

RE-C290 r1/G2/N3 — fresh-opening dialogue admission;
baseline2123; next2124; review by2126 before2127.

<!-- re-start {"iteration": 2124, "iteration_id": "Iteration2124", "cycle_id": "RE-C290", "started_utc": "2026-11-17T23:46:37.253419+00:00"} -->

<!-- re-report {"iteration": 2124, "iteration_id": "Iteration2124", "cycle_id": "RE-C290", "outcome": "partial", "body_sha256": "95dc3e574535080598a09fe4b73f1b5c3f503149831ac38a075c70ecbc8aa367"} -->
# Iteration2124 — Fresh-opening dialogue admission research

The C289 native run shows Kotar's opening dialogue automatically displayed after the fresh-start accept; pointer answers advanced through the pages whose narrative matches port pages16546,12711 and15151. The fresh `PlacedTerminalSession` at the same l1_3 entry3354,643 instead has no view after `walk_enable()` and requires explicit `open()`, which then produces those same pages. The fresh entry/reply1/farewell tests pass 3 OK13.818s.

The native opening trigger is not bound: the accept drag at847,724 and an authored intro script are indistinguishable in the retained screenshots, and no caller evidence was acquired. The calculated journey panel is an explicitly calculated/debug surface with explicit Open, while checkpoint/resumed sessions have distinct contracts, so auto-opening a page would invent an unproven trigger and change explicit/manual entry. No product change was made.

Missing join: native fresh-opening dialogue trigger/caller and equivalence between native world UI and the calculated panel. Research-only; PORT_ONLY. Native movement/trigger parity remains unbound. UNMEASURED.
<!-- /re-report -->
