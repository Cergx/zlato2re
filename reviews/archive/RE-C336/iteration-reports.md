<!-- re-reports {"cycle_id":"RE-C336","revision":2,"review_baseline":2216,"N":1} -->

# Active autonomous RE iteration reports

RE-C336 r2/G4/N1 — Choose an active cave-exit endpoint before walking.
Cycle baseline 2215; review baseline 2216; next and review by 2217. Start 2216 remains counted.
The closed C335 reports are archived verbatim in `reviews/archive/RE-C335/iteration-reports.md`.

<!-- re-start {"iteration": 2216, "iteration_id": "Iteration2216", "cycle_id": "RE-C336", "started_utc": "2026-11-20T22:30:07.089181+00:00"} -->

<!-- re-report {"iteration": 2216, "iteration_id": "Iteration2216", "cycle_id": "RE-C336", "outcome": "completed", "body_sha256": "f137139187ac985b65d7ae264a2b0fb9cf3e03f4df73e981b273a78173237bad"} -->
C336 cave exit approach. Finish now validates arrived Player point and uses it for handoff, not representative. Start cave1182,3046; first Approach walked12 to active1122,3130; injected mask read failure retained endpoint/selection/progress no handoff; same Approach retried and handed off once with player_point hit. Offmask0,0 outside; representative1125,3128 differed. Arrived L10_5_e_L21_2@510,436 then onward L10_1_e_L10_5@174,1282; owner532/812 and scalars intact. Test21.5s; artifact c3405089.
<!-- /re-report -->

<!-- re-start {"iteration": 2217, "iteration_id": "Iteration2217", "cycle_id": "RE-C336", "started_utc": "2026-11-20T22:41:07.835050+00:00"} -->

<!-- re-report {"iteration": 2217, "iteration_id": "Iteration2217", "cycle_id": "RE-C336", "outcome": "completed", "body_sha256": "ecb1e00f0e3a3b17368bc3975a965fc657d7526f10d91e54a52eaed97ac7764a"} -->
C336 r2 cave-only planning/guard. Exposed active_points once; filtered exact l21_2 cave anchors before ranking: 197 all active. Arrived-point validation/handoff restricted to exact cave edge; other exits keep representative path. Walk12 to1122,3130; mask refusal retained endpoint/selection/progress no handoff; retry handed off once, then onward L10_1_e_L10_5@174,1282. Owner/scalars intact. Test18.4s; artifact2269d9a7.
<!-- /re-report -->
