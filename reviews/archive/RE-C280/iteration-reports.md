<!-- re-reports {"cycle_id":"RE-C280","revision":3,"review_baseline":2107,"N":1,"latest_review":"reviews/review-RE-C280-r2.md"} -->

# Active autonomous RE iteration reports

RE-C280 r2/G4/N3 — same native exit-trigger and arrival outcome; bounded
positioned-save or C227 fresh-start route acquisition first. Baseline2105;
review baseline2106; next2107; review by2109 before2110. Iteration2106
and its original report remain preserved below.

<!-- re-start {"iteration": 2106, "iteration_id": "Iteration2106", "cycle_id": "RE-C280", "started_utc": "2026-11-17T18:01:06.175605+00:00"} -->

<!-- re-report {"iteration": 2106, "iteration_id": "Iteration2106", "cycle_id": "RE-C280", "outcome": "partial", "body_sha256": "15c507912c89ad2f2776a719e64d3522e2b5d04d310184c44cc641c3d7ef68f3"} -->
# Iteration2106 — Native exit transition boundary remains unavailable

Research-only. I inspected the existing native/packaged exit evidence and the current consumer. C248's stored source contract provides `tg_exit_L1_2.scr` at[-1,2933]/cell0,326 in the4176×3132 l1_3 map, `tg_exit_L1_1.scr` at[3613,2636]/cell301,293 and `tg_exit_L1_3.scr` at[3730,261]/cell311,29 in the4032×2944 l1_2 map. C249's strict-interior `trigger_11.csx` mask is explicitly a PORT_ONLY fill/palette policy; its runtime c2 remains unread. C227's native fresh-start arrival observed the player and Kotar but did not traverse an exit.

No reproducible native route from a positioned player to a source trigger, and no native trigger/destination/landing observation, is established. Stored position, mask geometry and a port endpoint are not a native landing predicate. I therefore did not launch a bounded native drive that could only produce an unpositioned or guessed observation, and made no production change. The existing C279 approach/direct/Stop/Restart consumer remains unchanged and is not promoted to native.

What remains: recover a native positioned near-trigger route (save or bounded drive), observe trigger/non-trigger and actual destination landing with scene/player identity, then bind the supported landing predicate to the journey consumer. Until then, fail closed rather than invent a radius/landing/trigger. Research-only; no native runtime correction; optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2107, "iteration_id": "Iteration2107", "cycle_id": "RE-C280", "started_utc": "2026-11-17T18:05:16.496197+00:00"} -->

<!-- re-report {"iteration": 2107, "iteration_id": "Iteration2107", "cycle_id": "RE-C280", "outcome": "partial", "body_sha256": "7940edc3eaa68c40e36430fadfc0d814914d413d16db91c3f098209101026756"} -->
# Iteration2107 — Native exit projection remains the boundary

Background-source re-check. The existing native L1_3 TDSC hover probe moved to client429,471 and442,490 for 8s each with 13 targets armed; it recorded zero hits and no level transition. That probe's own cursor boundary states it has no world projection. C917 records the TDSC source-coordinate→screen projection, caller rectangle, live receiver and landing relation as unknown; the executable input-loop range0x40AD7C..0x40B16F only polls cursor/key state and performs no world projection. C248 still supplies stored source positions l1_3[-1,2933] and l1_2[3613,2636]/[3730,261]; C249's `trigger_11` mask remains a PORT_ONLY fill/palette policy with runtime c2 unread.

There is still no positioned native save/route to a source trigger, and no actual trigger-to-destination transition/landing observation. Client hover points or stored source positions cannot substitute. No production or consumer change was made; C279's Approach selected exit remains an explicitly PORT_ONLY footprint interaction and is not claimed as native.

Next boundary: establish a native positioned route/save at a trigger and observe trigger/non-trigger and destination landing with scene/player identity, or recover the exact cursor/TDSC world projection and landing predicate. Until then fail closed. Research-only; native parity unknown; UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2108, "iteration_id": "Iteration2108", "cycle_id": "RE-C280", "started_utc": "2026-11-17T18:15:02.669750+00:00"} -->

<!-- re-report {"iteration": 2108, "iteration_id": "Iteration2108", "cycle_id": "RE-C280", "outcome": "partial", "body_sha256": "03cbd1cc44734df40dff2a341d83ebdfe5702f4958b77f29ebc9ea74aaa3a1cb"} -->
# Iteration2108 — Native slot8 load attempt did not reach gameplay

The read-only save inventory identified L1_3 slots0/7/9 and L1_2 slot8, with area only (no player XY). A gated native run then attempted the established load-menu flow: open load menu770,235, page II350,725, select row210,232, activate618,693. The operator-away gate passed (idle11360s at the clicks), all four steps were delivered, and disposable cleanup left no game process.

The run did not enter gameplay: the final step-004 screenshot still shows the load screen (SHA256 `046234648934d5560b468a6c8b23b1bd5f16406a69fc099e1bbb4769e0abbb24`, `runs/20261117T181124.776148Z-input-acd40feb/screenshots/step-004-CLICK.png`), and all 41 post-activation samples had owner0x3ec94d8 with zero entities. No slot8 player position, scene transition or landing was observed. The load selection/activation flow is therefore not established for slot8; this does not invalidate C279's PORT_ONLY consumer but cannot support a native claim.

No production change. The next boundary remains a working native save load/position sample followed by a routed trigger/landing observation, or the exact TDSC cursor/world projection and landing predicate. Native parity unknown; UNMEASURED.
<!-- /re-report -->
