<!-- re-reports {"cycle_id":"RE-C660","revision":1,"review_baseline":2976,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2977, "iteration_id": "Iteration2977", "cycle_id": "RE-C660", "started_utc": "2026-12-22T17:42:29.460959+00:00"} -->

<!-- re-report {"iteration": 2977, "iteration_id": "Iteration2977", "cycle_id": "RE-C660", "outcome": "completed", "body_sha256": "6c3204adf7f45673646d8b33b25326261d72f5bb4e2abb87940e9b3a664c9a4d"} -->
# RE-C660 r1 start 2977 — census-selected tg_exit_L1_2_4 (asset39) feet entry: COMPLETED candidate

Outcome: completed (pending r1 review). Port fix landed edge-flagged.

## Selection (census leg, LoadArea catalog)
First candidate `tg_exit_L1_2_2.scr` (asset33) shows no divergence: pre-fix port endpoint (1098,1732) already holds 90 active px. Next unbound candidates screened in catalog order: tg_exit_L1_3 asset57 (bound C658, control), tg_exit_L1_2_10 asset45 endpoint 41 px (no divergence), then **tg_exit_L1_2_4 asset39**: endpoint (2790,1624) 0 active px, feet_entry false, reachable active mask points closed=0 / door-open=4 → selected by the frozen rule. Later divergences (L1_1 asset51, L1_2_5 asset49, L1_2_3 asset30) recorded in the screening table, not selected.

## Decode
Mask bbox px [2798,1600,2832,1634], rep (2832,1600). CG_market (14 cells, bbox [234,177,239,181]) overlaps 7 mask cells; door_market SEF-closed. Feet-goal cell (235,180) blocked closed / free open; census stand (2814,1642) cell (234,182) free closed, 45.7px from rep. Door point decoded (open trigger T38 at (2762,1522); static_8) — door branch priced but not needed (see below).

## Native legs (one driver, sampler owned through every leg: 1193 rows, 300.8s, no gap >1s, 40 arrival rows)
Gate+hit exact; T11 arrival (309,51); stand reached at assert d=2. Hover rep ≥6s: no fire. Rep click: hero walked to (2792,1650), no transition; feet-leg assert d=22 ok without re-approach. Feet click onto (2826,1624): **transition to L1_2_4 (32,56) pos (390,508)** == packaged entry anchor. No skipped legs.

Door-state disclosure: retained leg frames show empty message bar (messages expired before frames) and the south-door crop change is confounded by the hero sprite; whether the rep-click leg opened door_market (C659 pattern) or native feet-walking ignored the closed CG is **not separated**. The port's opened-door planning state is therefore PORT_ONLY either way, exactly as in C659.

## Port consumer
RED retained from census: endpoint (2790,1624) cell (232,180) 0 active px, feet_entry false (closed-door walker blocks every mask cell). Fix: edge-flagged `l12_l124_feet_edge`, `_feet_asset` generalized to 39, `_feet_door` mapping generalized (door_market here). GREEN: endpoint (2814,1615) cell (234,179) 108 active px, feet_entry true. New pin `test_exact_l1_2_trigger39_feet_goal_through_open_door`; controls exit_goal / exit_point / ground_movement / kotar_terminal_checkpoint all OK.

Evidence: `evidence/rl5-c660-trigger39-2977-20261222.json`. Cleanup: PID 15568 terminated and verified gone; runner exit 0, reset verified; pre-begin reset recorded non-empty.
<!-- /re-report -->
