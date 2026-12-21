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

<!-- re-start {"iteration": 2781, "iteration_id": "Iteration2781", "cycle_id": "RE-C613", "started_utc": "2026-12-21T00:56:37.124229+00:00"} -->

<!-- re-report {"iteration": 2781, "iteration_id": "Iteration2781", "cycle_id": "RE-C613", "outcome": "completed", "body_sha256": "54599e665457d68d8d6278abfd7d1fd3d7537cbce6355761df05cf6cada06639"} -->
## Iteration2780 (RE-C613 r1/G3): the load-time wear gate relocates in memory

- `load_hero_inventory` now applies the load-time wear gate: records failing the measured constitution gate leave the worn group and are appended to the backpack group in worn order; `load_hero_wallet`/`load_hero_worn` delegate to it, so every consumer reads the relocated state, and the save file is never rewritten. The admitted fixture is unchanged (control 10 worn / 124 backpack).
- Crafted frames at sheet dword 1 = 7/8/9 give worn/backpack 8/126, 9/125, 10/124 with appended references `[297,381]`, `[381]`, `[]`. The first and third match the three retained native re-saves (`[297,381]`, `[297]`, `[]`); at dword 8 the ported gate moves 381 while the native moved 297 - an OPEN contradiction recorded, not re-pinned.
- Evaluation order: one-pass and sequential re-evaluation reproduce the same sets on this save, so the observations do not discriminate; the ported one-pass `_gated_worn_mods` is used.
- The saved view's gated test is updated to the native outcome (the relocated record is a backpack line, not a worn `not worn at load` mark) and keeps the sheet, totals and priority assertions.
- test_save_corpus 24 OK (incl. the new relocation test), saved_gate 1 OK (24 s), saved_sheet/worn_effect_detail/pair_swap/transfer_persists 1 each OK, test_hero_card 17 OK, test_effect_rows 35 OK, test_combat_sim 136 OK. evidence/rl5-load-time-wear-relocation-20261220.json.

<!-- correction 2026-12-21: the body above was recorded by the finish command from the wrong file (runs/re-2780/iteration-report.md) and is retained verbatim because a final report cannot be replaced. The correct 2781 report follows; the body_sha256 marker refers to the retained original. -->

## Iteration2781 (RE-C613 r2/G3): the dword-8 wear-gate contradiction is pinned and bounded

- The contradiction is first-class in the tests: the relocation test now names both sides at sheet dword 1 = 8 - the port appends `[381]` and the retained native re-save appended `[297]` - so either value moving fails loudly (no skip, xfail or loosened comparison). Dword 7 (`[297, 381]`) and 9 (`[]`) stay exact.
- The attribution is bounded from retained data only: on the retained dword-8 save the port sees level 20 (xp_to_level), 10 worn records, displayed constitution 12 for both candidates, requirement words (True, 7)/(True, 8) and offset level//4 = 5, so its drop set is `[381]`.
- Against that: the ac_con_remeasure con-12 point records 297 worn/381 dropped (the three threshold frames exist and hash-match the fixture; the identification is visual), while the direct native re-save is a file read with the opposite split (297 appended, 381 worn, counts 9/125 at constitution 12).
- The retained data cannot discriminate which experiment is wrong. The swapped-words attribution (297>=13, 381>=12) fits the three destination frames but stays a hypothesis; the gate, template words and relocation behavior are unchanged.
- The deciding measurement is a new native load/save at displayed 12 with the pair distinguishable, or a native read of both requirement words - not runnable in this offline cycle.
- test_save_corpus 25 OK (both new assertions), test_hero_card OK, saved_gate 1 OK (26 s). evidence/rl5-dword8-gate-contradiction-bound-20261221.json.
<!-- /re-report -->
