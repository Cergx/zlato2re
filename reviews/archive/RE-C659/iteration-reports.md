<!-- re-reports {"cycle_id":"RE-C659","revision":2,"review_baseline":2975,"N":3} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2975, "iteration_id": "Iteration2975", "cycle_id": "RE-C659", "started_utc": "2026-12-22T17:01:02.422415+00:00"} -->

<!-- re-report {"iteration": 2975, "iteration_id": "Iteration2975", "cycle_id": "RE-C659", "outcome": "partial", "body_sha256": "5823377d15ae56f95998dc1f283f2ecffed9595dad383e528155cebd17e881f0"} -->
# RE-C659 r1 start 2975 — reverse trigger_42 priced-stand probe: PARTIAL boundary

Outcome: PARTIAL (boundary). No port change.

## What was proven
- Census exact: asset42 mask bbox px (3424,1302)-(3508,1383), 21 domain cells, representative (3425,1302), destination L1_3 entry (45,84); MHDR-BFS priced stand (3486,1390), feet goal (3486,1381), 126 steps (`runs/re-2975/census.json`, frozen rivals in `runs/re-2975/preregister.json`).
- Fresh slot start gate exact (3354,643) grid (279,71), hit control exact (id 22 at (512,339)).
- trigger_11 arrival reproduced to L1_2 (309,51) pos (3714,463) — drive8's 30 s poll timed out while the hero was still en route; arrival verified by follow-up snap before continuation (disclosed gap).
- South leg along native waypoints reached (3535,1435); the feet-goal leg stopped at (3460,1435) (d=54).
- Enforced stand assert refused the hover leg: hero (3460,1435) vs priced stand (3486,1390), d=45 > 24.

## Boundary (the finding)
The priced stand is inside the round tower's door/footprint occupancy, which the MHDR-only BFS does not represent. Every northward target from the south/west stops the hero at (3459–3460,1435): stand clicks from southwest and east, doorway click (460,380), NW click (200,300), 29 px north step (460,430). Northward motion works east of the footprint (click (700,430) → (3712,1408)); westward targets (600,432), (560,414), (620,432) are refused with verified click delivery. First stand click showed «Закрытая дверь»; the door is open in later frames, yet the footprint still blocks.

## Priced rivals at the substitute east stand (3712,1408)
- Hover over representative (3425,1302) for 8 s: no fire (cursor-hover rival refuted at this stand).
- Representative click: hero walked west to the footprint edge (3459,1435), no transition.
- Feet click onto (3486,1381): no move, no transition.
- Reverse arrival (45,84) never observed in any sampler/snap (`runs/re-2975/analysis.json`).

## Decision
PARTIAL boundary (d-variant). asset42 feet generalization is NOT admitted: unlike C654/C655/C657/C658, no feet entry was observed because the priced stand itself is invalid. Successor: decode the door/footprint occupancy layer of the .lvl (or probe the door-sprite click), re-price a stand outside the footprint, then re-run the hover/rep/feet rivals unchanged.

Evidence: `evidence/rl5-c659-trigger42-2975-20261222.json`. Cleanup: PID 4148 terminated and verified gone; runner exit 0; work tree reset.
<!-- /re-report -->

<!-- re-start {"iteration": 2976, "iteration_id": "Iteration2976", "cycle_id": "RE-C659", "started_utc": "2026-12-22T17:20:13.210176+00:00"} -->

<!-- re-report {"iteration": 2976, "iteration_id": "Iteration2976", "cycle_id": "RE-C659", "outcome": "completed", "body_sha256": "82e4f9d3fca77aab2cd1b91c83f1db80291dd27c3237dd6bd5ae5629ad8a6cf3"} -->
# RE-C659 r2 start 2976 — trigger_42 door/footprint decode + door-open feet entry: COMPLETED candidate

Outcome: completed (pending r2 review). Port fix landed edge-flagged.

## Occupancy decode (offline, existing consumers)
- `CG_durazky`: 62 cells, bbox x[286..292] y[144..155]; door_durazky SEF state 0 (closed). All 59 mask-rectangle CG cells block under the closed door layer.
- Door point decoded three ways converging: open trigger `L1_2_T41_to_open_durazky` at (3379,1288), close at (3408,1288), SDSC static_1 placement at (3409,1289) — door click point **(3409,1289)**.
- Positive controls pass: priced stand cell (290,154) and feet-goal cell (290,153) are CG-blocked when closed and free when open; south stop cell (288,159) and east corridor free in all layers; rep cell (285,144) static-blocked outside CG. Residual discrepancy recorded: decoded south edge row155 vs native stop row159.

## Native legs (own gate+hit, T11 arrival, owned continuous sampler 1168 rows/294.1s no gap >1s)
- Primary re-priced stand (3426,1390) **reached natively** (assert d=1). Hover over rep (3425,1302) ≥6s: no fire — cursor-only refuted at the re-priced stand.
- Rep click: hero walked southeast to the proven edge stop (3462,1435), no transition.
- In-driver feet/door legs were assert-skipped (hero off primary stand after the rep walk, d=45) — disclosed; completed manually in the same session from the proven edge stand: ONE door click (3409,1289), delivery verified, hero unchanged after 20s, door-region frame diff mean 3.885 (full frame 0.379), no transition. Then ONE feet click (3486,1381) → transition to **L1_2_8 (45,84) pos (546,760)**, exactly the packaged entry anchor. Contrast 2975: feet clicks without a door click never entered. Residual rival disclosed: no same-session door-closed feet control immediately before the door click.
- Manual completion legs were snap-sampled, not under the (already stopped) sampler — gap disclosed in `runs/re-2976/analysis.json`.

## Port consumer
`walk_exit_plan` for `tg_exit_L1_2_8.scr` was RED (approach endpoint (3426,1390), cell (285,154), 0 active px, feet_entry false — all 67 mask cells walker-blocked by the closed door layer). Fix: edge-flagged `l12_l128_feet_edge`, `_feet_asset` generalized to 42, and for this edge only the planning applies the opened-door state on the walker scene (PORT_ONLY model of the bound door click). GREEN: endpoint (3438,1309) cell (286,145), 104 active px, feet_entry true. New pin `test_exact_l1_2_trigger42_feet_goal_through_open_door`; controls green: exit_goal 9, exit_point 3, ground_movement 65, kotar_terminal_checkpoint 50 (all OK).

Evidence: `evidence/rl5-c659-trigger42-2976-20261222.json`. Cleanup: PID 5532 terminated and verified gone; runner exit 0, reset verified; pre-begin reset recorded non-empty.
<!-- /re-report -->
