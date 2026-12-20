<!-- re-reports {"cycle_id":"RE-C613","revision":2,"review_baseline":2780,"N":3} -->

# Active autonomous RE iteration reports


<!-- re-start {"iteration": 2780, "iteration_id": "Iteration2780", "cycle_id": "RE-C613", "started_utc": "2026-12-20T22:55:57.479177+00:00"} -->

<!-- re-report {"iteration": 2780, "iteration_id": "Iteration2780", "cycle_id": "RE-C613", "outcome": "completed", "body_sha256": "54599e665457d68d8d6278abfd7d1fd3d7537cbce6355761df05cf6cada06639"} -->
## Iteration2780 (RE-C613 r1/G3): the load-time wear gate relocates in memory

- `load_hero_inventory` now applies the load-time wear gate: records failing the measured constitution gate leave the worn group and are appended to the backpack group in worn order; `load_hero_wallet`/`load_hero_worn` delegate to it, so every consumer reads the relocated state, and the save file is never rewritten. The admitted fixture is unchanged (control 10 worn / 124 backpack).
- Crafted frames at sheet dword 1 = 7/8/9 give worn/backpack 8/126, 9/125, 10/124 with appended references `[297,381]`, `[381]`, `[]`. The first and third match the three retained native re-saves (`[297,381]`, `[297]`, `[]`); at dword 8 the ported gate moves 381 while the native moved 297 - an OPEN contradiction recorded, not re-pinned.
- Evaluation order: one-pass and sequential re-evaluation reproduce the same sets on this save, so the observations do not discriminate; the ported one-pass `_gated_worn_mods` is used.
- The saved view's gated test is updated to the native outcome (the relocated record is a backpack line, not a worn `not worn at load` mark) and keeps the sheet, totals and priority assertions.
- test_save_corpus 24 OK (incl. the new relocation test), saved_gate 1 OK (24 s), saved_sheet/worn_effect_detail/pair_swap/transfer_persists 1 each OK, test_hero_card 17 OK, test_effect_rows 35 OK, test_combat_sim 136 OK. evidence/rl5-load-time-wear-relocation-20261220.json.
<!-- /re-report -->
