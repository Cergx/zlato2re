<!-- re-reports {"cycle_id":"RE-C280","revision":1,"review_baseline":2105,"N":4,"latest_review":"reviews/review-RE-C279-r2-close.md"} -->

# Active autonomous RE iteration reports

RE-C280 r1/G4/N4 — one native exit-trigger and arrival contract, with
supported ordinary journey-consumer integration. Baseline2105; next2106;
review by2109 before2110. C279 closed COMPLETED at finite PORT_ONLY scope;
its final plan and all reports are archived verbatim.

<!-- re-start {"iteration": 2106, "iteration_id": "Iteration2106", "cycle_id": "RE-C280", "started_utc": "2026-11-17T18:01:06.175605+00:00"} -->

<!-- re-report {"iteration": 2106, "iteration_id": "Iteration2106", "cycle_id": "RE-C280", "outcome": "partial", "body_sha256": "15c507912c89ad2f2776a719e64d3522e2b5d04d310184c44cc641c3d7ef68f3"} -->
# Iteration2106 — Native exit transition boundary remains unavailable

Research-only. I inspected the existing native/packaged exit evidence and the current consumer. C248's stored source contract provides `tg_exit_L1_2.scr` at[-1,2933]/cell0,326 in the4176×3132 l1_3 map, `tg_exit_L1_1.scr` at[3613,2636]/cell301,293 and `tg_exit_L1_3.scr` at[3730,261]/cell311,29 in the4032×2944 l1_2 map. C249's strict-interior `trigger_11.csx` mask is explicitly a PORT_ONLY fill/palette policy; its runtime c2 remains unread. C227's native fresh-start arrival observed the player and Kotar but did not traverse an exit.

No reproducible native route from a positioned player to a source trigger, and no native trigger/destination/landing observation, is established. Stored position, mask geometry and a port endpoint are not a native landing predicate. I therefore did not launch a bounded native drive that could only produce an unpositioned or guessed observation, and made no production change. The existing C279 approach/direct/Stop/Restart consumer remains unchanged and is not promoted to native.

What remains: recover a native positioned near-trigger route (save or bounded drive), observe trigger/non-trigger and actual destination landing with scene/player identity, then bind the supported landing predicate to the journey consumer. Until then, fail closed rather than invent a radius/landing/trigger. Research-only; no native runtime correction; optimization UNMEASURED.
<!-- /re-report -->
