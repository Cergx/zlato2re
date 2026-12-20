<!-- re-reports {"cycle_id":"RE-C612","revision":2,"review_baseline":2778,"N":3} -->

# Active autonomous RE iteration reports


<!-- re-start {"iteration": 2778, "iteration_id": "Iteration2778", "cycle_id": "RE-C612", "started_utc": "2026-12-20T22:23:19.826629+00:00"} -->

<!-- re-report {"iteration": 2778, "iteration_id": "Iteration2778", "cycle_id": "RE-C612", "outcome": "completed", "body_sha256": "9fdff7ae52e9b606d9fef91b54d2a2ebd8fe9182b8e0713a183740b744069da7"} -->
## Iteration2778 (RE-C612 r1/G3): the gated-record exclusion observed end to end

- A crafted working copy under `runs/` is derived from the admitted save with `NativeSave.set_sheet_dword(1, value)` at the largest constitution value that still drops a non-empty clothing set (two identical rebuilds, verified with `_gated_worn_mods`).
- At 1280x720 and 1440x1040 in the withdrawn viewer: the gated record's detail reads `not worn at load: constitution gate` with no rows, the worn-totals line names the exclusion count, the worn totals equal the gated aggregation and differ from the raw aggregation, the sheet summary equals an independent `hero_card(world)` call on the modified world field by field, and the priority input `saved_effect_totals` now aggregates the same gated set (it used the raw set before). The crafted copy's sha256 is unchanged by opening the view and selecting the record.
- The unit check pins `effect_totals(kept) ==` the filtered aggregation `!=` the raw one, with no dropped reference in the kept set and non-empty dropped rows - the consequence RE-C611 promised.
- saved_gate 1 OK (16 s), saved_sheet 1 OK, worn_effect_detail 1 OK, pair_swap 1 OK, transfer_persists 1 OK, test_hero_card 17 OK, test_effect_rows 35 OK. evidence/rl5-gated-exclusion-observed-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2779, "iteration_id": "Iteration2779", "cycle_id": "RE-C612", "started_utc": "2026-12-20T22:39:05.040221+00:00"} -->

<!-- re-report {"iteration": 2779, "iteration_id": "Iteration2779", "cycle_id": "RE-C612", "outcome": "completed", "body_sha256": "296d98ceaef9fd9e6a84bb9065d937d10178dfb6dbfabb837c9649f701b4d171"} -->
## Iteration2779 (RE-C612 r2/G3): the gated acceptance completed

- The modified-world sheet summary is now asserted exact in BOTH directions: every `hero_card(crafted_world)` derived value present (LIFE 67, ENERGY, AP 30, AC 12, capacity 42, every immunity and named bonus) and every stale raw value that differs asserted absent.
- The worn-totals line is asserted against the card's `effect_totals`; `skirmish_priorities(read_save_state(crafted))['hero']` equals an independent `block_attributes` + `native_priority` computation over the root block plus the card totals input (observed 62), and the admitted control is pinned in the same pass (nothing dropped, totals equal the clocked raw aggregation, priority 63).
- The silent fallback in `read_save_state` is removed: the priority input is computed once from the gated set with the save clock, and a failure leaves it explicitly None instead of substituting raw or clockless totals (the failure path is unreachable by construction - recorded).
- saved_gate 1 OK (20 s), saved_sheet 1 OK, worn_effect_detail 1 OK, pair_swap 1 OK, transfer_persists 1 OK, test_hero_card 17 OK, test_effect_rows 35 OK, test_combat_sim 136 OK. evidence/rl5-gated-acceptance-complete-20261220.json.
<!-- /re-report -->
