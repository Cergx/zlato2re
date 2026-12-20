<!-- re-reports {"cycle_id":"RE-C611","revision":1,"review_baseline":2776,"N":6} -->

# Active autonomous RE iteration reports


<!-- re-start {"iteration": 2777, "iteration_id": "Iteration2777", "cycle_id": "RE-C611", "started_utc": "2026-12-20T22:03:58.113928+00:00"} -->

<!-- re-report {"iteration": 2777, "iteration_id": "Iteration2777", "cycle_id": "RE-C611", "outcome": "completed", "body_sha256": "0026f0e979e8064d20608bfd62528bf777bd359d2af8d234f5d02cdfd80c02c6"} -->
## Iteration2777 (RE-C611 r1/G3): the loaded hero sheet in the saved view

- `read_save_state` now also carries the loaded hero sheet from ONE `hero_card(world)` read: level, maximum LIFE/ENERGY/AP, AC, capacity, immunities, named worn bonuses, effect totals, and the dropped references recomputed with the same `_gated_worn_mods` helper from the parsed core stats and level. `saved_worn_mods` keeps raw container order, so the transfer/swap ordinals are unchanged.
- The view excludes gated records from the worn totals (a selected gated record would read `not worn at load: constitution gate` instead of rows) and adds one compact sheet summary.
- Both sizes on a working copy under `runs/`: the summary equals an independent `hero_card(world)` call field by field, the worn totals equal the gated aggregation, the admitted fixture drops nothing (recorded), and the working copy's sha256 is unchanged. The synthetic gate unit check with a low constitution drops clothing references 297 and 381 while the normal stats keep every record.
- saved_sheet 1 OK (10 s), worn_effect_detail 1 OK, pair_swap 1 OK, transfer_persists 1 OK, test_effect_rows 35 OK, test_hero_card 17 OK. evidence/rl5-loaded-sheet-view-20261220.json.
<!-- /re-report -->
