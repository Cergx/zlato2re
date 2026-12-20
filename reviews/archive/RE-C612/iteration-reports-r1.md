<!-- re-reports {"cycle_id":"RE-C612","revision":1,"review_baseline":2777,"N":6} -->

# Active autonomous RE iteration reports


<!-- re-start {"iteration": 2778, "iteration_id": "Iteration2778", "cycle_id": "RE-C612", "started_utc": "2026-12-20T22:23:19.826629+00:00"} -->

<!-- re-report {"iteration": 2778, "iteration_id": "Iteration2778", "cycle_id": "RE-C612", "outcome": "completed", "body_sha256": "9fdff7ae52e9b606d9fef91b54d2a2ebd8fe9182b8e0713a183740b744069da7"} -->
## Iteration2778 (RE-C612 r1/G3): the gated-record exclusion observed end to end

- A crafted working copy under `runs/` is derived from the admitted save with `NativeSave.set_sheet_dword(1, value)` at the largest constitution value that still drops a non-empty clothing set (two identical rebuilds, verified with `_gated_worn_mods`).
- At 1280x720 and 1440x1040 in the withdrawn viewer: the gated record's detail reads `not worn at load: constitution gate` with no rows, the worn-totals line names the exclusion count, the worn totals equal the gated aggregation and differ from the raw aggregation, the sheet summary equals an independent `hero_card(world)` call on the modified world field by field, and the priority input `saved_effect_totals` now aggregates the same gated set (it used the raw set before). The crafted copy's sha256 is unchanged by opening the view and selecting the record.
- The unit check pins `effect_totals(kept) ==` the filtered aggregation `!=` the raw one, with no dropped reference in the kept set and non-empty dropped rows - the consequence RE-C611 promised.
- saved_gate 1 OK (16 s), saved_sheet 1 OK, worn_effect_detail 1 OK, pair_swap 1 OK, transfer_persists 1 OK, test_hero_card 17 OK, test_effect_rows 35 OK. evidence/rl5-gated-exclusion-observed-20261220.json.
<!-- /re-report -->
