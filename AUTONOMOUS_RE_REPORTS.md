<!-- re-reports {"cycle_id":"RE-C665","revision":2,"review_baseline":2983,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2984, "iteration_id": "Iteration2984", "cycle_id": "RE-C665", "started_utc": "2026-12-22T19:58:10.507798+00:00"} -->

<!-- re-report {"iteration": 2984, "iteration_id": "Iteration2984", "cycle_id": "RE-C665", "outcome": "completed", "body_sha256": "05c04dffae18304ffcf2dfeccd125d4e5917a5650e51a74f848f092ee8565fc0"} -->
# RE-C665 r2 start 2984 — PK4 corrective: run CONFIRMED (2982 refutation withdrawn)

Outcome: completed. The independent review was right on all three counts: the 2982 double-click probe used the 0.35 s settled hold plus a 0.3 s pause (DOWN→DOWN ≥650 ms > the machine's DoubleClickSpeed 500 ms, verified in HKCU), ran the double leg in reverse, and averaged in an arrival-deceleration sample. Historical 2982 evidence is not rewritten; this is the corrective record.

**Discriminating redo** (locked gate→west_end segment, hero settled at rest each trial, fixed interleaved sequence S×3 + doubles @100/150/200/250 ms ×2, 40 ms holds, continuous 0.1 s sampler): actual DOWN→DOWN intervals recorded 101.5–251.9 ms (in band). Single-click middle-segment speeds: 104.1–105.3 px/s (leave→arrive 8.21 s). Every double interval, both repeats: **205.3–210.2 px/s** (leave→arrive 4.15 s) — run confirmed at all four intervals by the pre-registered criterion (≈2× gain). Entity flags stayed 66 in all trials (no animation discriminator available).

**Mechanism fixes** (`automation/native_delivery.py`, offline unit-pinned): `double_click_screen` now schedules the second DOWN from the first DOWN's actual timestamp with short holds and emits actual down/up + DOWN→DOWN/UP→DOWN; `goto(run_interval_ms=…)` wires run for **prep routes only** (priced legs stay single-click); `watch_arrival` settles after midload inside its existing budget (`arrived` only on grid match, reappear-elsewhere `no_transition`, unresolved absence `midload`).

**Claims corrected:** the AGENTS.md double-click prohibition and the skill's PK4 "REFUTED" entry now state the confirmed run (with the 2982 flaw named). Limitations: one locked open segment from rest; long-order/combat persistence untested; game-side double-click receipt unobserved (confirmed scope = emitted 100–250 ms intervals at 40 ms holds); PK3 still not observed.

Evidence: `evidence/rl5-c665-pk4corrective-2984-20261222.json`. Cleanup: game+runner terminated, disposable reset verified.
<!-- /re-report -->

<!-- re-start {"iteration": 2985, "iteration_id": "Iteration2985", "cycle_id": "RE-C665", "started_utc": "2026-12-23T15:24:57.233838+00:00"} -->

<!-- re-report {"iteration": 2985, "iteration_id": "Iteration2985", "cycle_id": "RE-C665", "outcome": "completed", "body_sha256": "70a122bb7899ec03da7cc9d08b185286284fa0481eb1e0fd1ab695afd2e1ba09"} -->
# RE-C665 r2 start 2985 — asset36: carrier confirmed, door-cell attained, transition not observed (boundary)

Outcome: completed with named boundary; the L1_2→L1_2_6 trip is **not** confirmed this start, and no port admission was made.

**Carrier leg confirmed.** From the L1_3 gate the hero reached the west door but stood at (34,3016) — an *inactive* mask pixel (offline-verified), so no activation. Deep clicks on active pixels ((40,2980) etc.) never moved the hero (blocked decor). The working aim was an **anchor-offset click** (23,3014): the hero anchor lands ~(+7,0) px east of the click, so aiming west of the active pixel (28,3016) landed the anchor on active mask and the transition fired → L1_2 grid (309,51), pos (3714,463).

**Correction recorded:** `EntryPoint` x/y are **cell** coordinates, not pixels — L1_2_6 entry is cell (83,77), not (6,8). The first carrier watch targeted the wrong cell and reported a false no-transition; corrected in-session.

**Door leg.** Feet control passed: hero reached stand (1458,2667) (dist ~5 px) before the CG_supracseno door (decoded: 13 cells, SEF opened=1, SDSC sprite px (1422,2513), open_at (1408,2532)). A rep click walked the hero to the door stand (1470,2650); subsequent beyond-door clicks did not move him. Sprite click (1422,2513) + feet click (1454,2630) then moved the anchor to **(1459,2633), grid (121,292) — inside the active door cell** — but no transition fired within ~55 s before the runner's interactive window expired and terminated the game mid-watch. Disposable reset verified afterwards.

**Residuals:** door toggle attribution unresolved (no message-bar frame captured; SEF starts open); transition from inside the active cell may need longer dwell or a deeper anchor. Resume recipe (longer runner, corrected cells, sprite→feet sequence, message frame) is in the evidence file.

Evidence: `evidence/rl5-c665-asset36-2985-20261223.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 2986, "iteration_id": "Iteration2986", "cycle_id": "RE-C665", "started_utc": "2026-12-23T15:59:15.639714+00:00"} -->

<!-- re-report {"iteration": 2986, "iteration_id": "Iteration2986", "cycle_id": "RE-C665", "outcome": "completed", "body_sha256": "0288b275f558ae54bfa35c0b7b6f2909540f9728dc0f4a3c864f88acadbb6be0"} -->
# RE-C665 r2 start 2986 — asset36 trip confirmed + port admission

Outcome: completed. The 2985 boundary is closed: the native trip through the `door_supracseno` door into L1_2_6 fired, and the edge is admitted to the port with a green arrival pin.

**Native leg** (sampler owned throughout): carrier anchored at (29,3020), anchor click (23,3014) → L1_2 (309,51); feet control passed (dist 16.6 px); sprite click (1422,2513) shifted the hero to (1459,2668); feet click (1454,2630) failed for 60 s (hero unmoved); deeper feet click **(1448,2620) arrived at grid (83,77), pos (1002,697) on L1_2_6**. Opener attribution stays unseparated (sprite vs feet pixels vs door timing) — recorded as-is; the after-sprite frame shows the door slab with no readable message text.

**Port:** exact tuple `('l1_2', 'tg_exit_L1_2_6.scr', 'l1_2_6')` admitted; geometry parent resolves to `tl2` via SEF pack (no own .lvl, no SEF-only contract). CLI probe through the l1_1 anchor lands at x=83 y=77, walker (1002,697) cell (83,77) — identical to the native arrival. Arrival-only pin `test_walk_asset36_arrival_l1_2_6` added (no merchant on L1_2_6; this walk context refuses save with "no earned calculated Hero owner", so no save/resume pin — noted in the test). Floor bumped 195→196; targeted file run: **196 tests OK**.

Evidence: `evidence/rl5-c665-asset36trip-2986-20261223.json`. Cleanup: service stopped, disposable reset verified.
<!-- /re-report -->

<!-- re-start {"iteration": 2987, "iteration_id": "Iteration2987", "cycle_id": "RE-C665", "started_utc": "2026-12-23T16:20:47.629234+00:00"} -->

<!-- re-report {"iteration": 2987, "iteration_id": "Iteration2987", "cycle_id": "RE-C665", "outcome": "completed", "body_sha256": "0a1808e4f914a14d52fff931dc28a1a59b4461daf913fd801f61ff349b3c8618"} -->
# RE-C665 r2 start 2987 — asset45 trip confirmed + admission + pin

Outcome: completed. Second census edge bound end-to-end in one start.

**Native leg:** carrier via the proven anchor click to L1_2 (309,51); feet control passed at dist 5.0 px below the reshetka door rect; sprite click (2374,2682) left the hero standing at (2408,2847); the first feet click (2397,2796) **arrived at grid (59,69), pos (714,625) on L1_2_10** within seconds. Door decoded offline: CG_reshetka (12 cells, all door-rect cells), SEF opened=1, geometry parent `tl29` via SEF pack. Opener attribution caveat same as 2986 (sprite+feet pair; SEF starts open).

**Port:** tuple `('l1_2', 'tg_exit_L1_2_10.scr', 'l1_2_10')` admitted. CLI probe: exit-select (2397,2796) → trigger_45.csx, handoff x=59 y=69, walker (714,625) cell (59,69) — identical to native. Arrival pin `test_walk_asset45_arrival_l1_2_10` green (floor 196→197); asset36 pin re-verified green.

Evidence: `evidence/rl5-c665-asset45trip-2987-20261223.json`. Cleanup: service stopped, reset verified.
<!-- /re-report -->

<!-- re-start {"iteration": 2988, "iteration_id": "Iteration2988", "cycle_id": "RE-C665", "started_utc": "2026-12-23T16:24:30.175570+00:00"} -->

<!-- re-report {"iteration": 2988, "iteration_id": "Iteration2988", "cycle_id": "RE-C665", "outcome": "completed", "body_sha256": "e12b688cfc8df000eb82038503640836371422a3bc01060752e87f6245a17af5"} -->
# RE-C665 r2 start 2988 — asset26 trip confirmed + admission + pin

Outcome: completed. Third census edge bound end-to-end.

**Native leg:** carrier to L1_2 (309,51); feet control passed (dist 7.0 px at (1192,660)); sprite click (1172,495) left the hero standing; feet1 (1192,600) and feet2 (1190,592) produced no movement in 60/90 s; **feet3 (1188,586) arrived at grid (64,76), pos (774,688) on L1_2_1**. Door decoded: CG_high (9 cells), SEF opened=1, geometry parent `tl19`. Depth pattern repeats 2986: the deepest/northmost feet pixel is the one that fires; opener still unseparated (sprite+feet pair, SEF starts open).

**Port:** tuple `('l1_2', 'tg_exit_L1_2_1.scr', 'l1_2_1')` admitted. CLI probe: trigger_26.csx, handoff x=64 y=76, walker (774,688) — identical to native. Pin `test_walk_asset26_arrival_l1_2_1` green, FLOORS 197→198.

Evidence: `evidence/rl5-c665-asset26trip-2988-20261223.json`. Cleanup: service stopped, reset verified.
<!-- /re-report -->

<!-- re-start {"iteration": 2989, "iteration_id": "Iteration2989", "cycle_id": "RE-C665", "started_utc": "2026-12-23T16:30:28.069396+00:00"} -->

<!-- re-report {"iteration": 2989, "iteration_id": "Iteration2989", "cycle_id": "RE-C665", "outcome": "completed", "body_sha256": "acf812871e2b90a7dd919aa914b3d9ef80c6cac5ec6acc3bb0b64b1ec7f3271e"} -->
# RE-C665 r2 start 2989 — asset33 native trip corroborated; census order closed

Outcome: completed. The last frozen-order candidate is bound on both sides.

**Native leg:** feet control passed (dist 2.0 px); sprite click (1070,1650) left the hero standing; feet1/feet2 moved the anchor into door cells (90,194)/(90,193) but both anchors sat on **inactive mask pixels** ((1086,1748), (1086,1743); column x1086 is active only at y1734–1741) and never fired in 240 s of watches; feet3 and aim1 also failed unmoved; **aim2 click (1096,1737) fired — arrival grid (29,71), pos (354,643) on L1_2_2**. Across 2985–2989 the rule is consistent: activation needs the hero *point* on an active mask pixel; in-cell stands on inactive pixels are inert.

**Port:** tuple and P570 merchant pin pre-existed; re-verified green, and the arrival probe reproduces the native landing exactly (handoff x=29 y=71 dir=7, walker (354,643)). No code change this start. Continuity disclosure: the follow-up driver attached to the live session without restarting the sampler (first driver had stopped it); aim legs rest on delivery snap polls.

**Census close:** frozen order asset36 → asset45 → asset26 → asset33 all bound (three new admissions, one corroborated). Six starts since review — cycle review is due next per workflow.

Evidence: `evidence/rl5-c665-asset33trip-2989-20261223.json`. Cleanup: service stopped, reset verified.
<!-- /re-report -->
