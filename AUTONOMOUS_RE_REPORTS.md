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
