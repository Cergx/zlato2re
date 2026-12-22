<!-- re-reports {"cycle_id":"RE-C662","revision":1,"review_baseline":2978,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2979, "iteration_id": "Iteration2979", "cycle_id": "RE-C662", "started_utc": "2026-12-22T18:26:19.607504+00:00"} -->

<!-- re-report {"iteration": 2979, "iteration_id": "Iteration2979", "cycle_id": "RE-C662", "outcome": "completed", "body_sha256": "3ba10a6a7a0ffa4400e7fd7ad431cba7f5926c3e4274393ce98e30a2b64650df"} -->
# RE-C662 r1 start 2979 — census-selected tg_exit_L1_2_5 (asset49) door-open feet entry: COMPLETED candidate

Outcome: completed (pending r1 review). Port fix landed edge-flagged.

## Selection (fresh census)
Plan order tg_exit_L1_2_5 → L1_2_3 → catalog. **tg_exit_L1_2_5 asset49 selected first**: endpoint (3114,2254) 0 active px, feet_entry false; CG_kuzna (11 cells, bbox [260,248,263,251]) overlaps 9 mask cells, reachable closed=0/open=7. Later divergence asset30 recorded; bound controls asset57/42/39/51 verified feet_entry true in the same census.

## Decode
Mask bbox px [3125,2228,3167,2270], 919 active px, rep (3166,2228). door_kuzna SEF-closed; door point triple: open trigger T48 at (3123,2158), close T47 at (3100,2141), SDSC static_10 at (3114,2137). Feet-goal cell (263,250) ∈ CG_kuzna blocked-closed/free-open; census stand (3150,2272) free closed, 46.8px from rep.

## Native legs (drive13 + same-session continuation)
Gate+hit exact, T11 arrival (309,51) under the owned sampler (1915 rows, 483.4s, no gap >1s). Route note: waypoint leg30 stalled (d=72 ×5 polls), recovered after minimap pan; initial stand assert failed (d=74), re-approach succeeded (d=2) and was re-asserted before every leg. Hover ≥6s: no fire. **Closed-door feet control: no entry** (hero walked to (3116,2289)) — precondition bound by separation. Rep click: no transition. Door click #1 at the SDSC point (3114,2137): no transition in 20s, door crop diff 0.0. Continuation in the same session (snap-sampled, sampler already stopped — gap disclosed): door click #2 at open_at (3123,2158), no transition in 18s, crops unchanged (doorway already visually open with an NPC in it; message bar empty in all immediate frames). Then feet click onto (3162,2254): **transition to L1_2_5 (49,64) pos (594,580)** == packaged entry anchor. Opener attribution between the two door clicks unseparated; feet2 in-driver was assert/proxy-skipped, the continuation feet click is the binding leg.

## Port consumer
RED retained from census: endpoint (3114,2254) cell (259,250) 0 active px (closed-door walker blocks every mask cell). Fix: edge-flagged `l12_l125_feet_edge`, `_feet_asset` generalized to 49, `_feet_door` mapping adds door_kuzna (PORT_ONLY opened-door planning). GREEN: endpoint (3138,2245) cell (261,249) 106 active px, feet_entry true. New pin `test_exact_l1_2_trigger49_feet_goal_through_open_door`; controls exit_goal 12 / exit_point / ground_movement / kotar_terminal_checkpoint all OK.

Evidence: `evidence/rl5-c662-trigger49-2979-20261222.json`. Cleanup: PID 21484 terminated and verified gone; runner exit 0, reset verified; pre-begin reset recorded non-empty.
<!-- /re-report -->
