<!-- re-reports {"cycle_id":"RE-C604","revision":1,"baseline_iteration":2761,"review_baseline":2761,"N":6} -->

# Active autonomous RE iteration reports


<!-- re-start {"iteration": 2762, "iteration_id": "Iteration2762", "cycle_id": "RE-C604", "started_utc": "2026-12-20T17:46:22.543529+00:00"} -->

<!-- re-report {"iteration": 2762, "iteration_id": "Iteration2762", "cycle_id": "RE-C604", "outcome": "completed", "body_sha256": "ad216fe1fd517a824129691757ade1690524bab26ce19d0e9592e3b6d1a29652"} -->
## Iteration2762 (RE-C604 r1/G4): the cast effect is a live native-shaped record

- The demo consumer now stores the cast effect as the native five-dword status record written through `effect_rows.status_append` (cap 50) with a parallel provenance side table (entry, source, round, ticked round); the bespoke dict ledger is gone. `SkirmishUI.finish` ages the records by the battle round clock through `tick_timed_durations`, one elapsed minute per round (the port's stated convention, not a wall clock), ticking each record with its own delta.
- Both sizes: `elem_brick_wall` stores `(19, 16, 1104, 0x200, -1)` with provenance; after one NPC turn (round 2) the same record is `(19, 16, 1104, 0x100, -1)` - the whole field3 repacked - and the provenance survives. With the real record the model keeps the repacked `0x100` at elapsed 1 and removes it at elapsed 2. The live second round is a recorded boundary: that response downs the hero and Training restores the snapshot first. No ported reader consumes the record for a stat (recorded, not invented); Training off still restores None.
- per_entry_cast_chain 1 OK (12 s), 6 cast tests, 2 feedback tests, test_skirmish_ui 18, test_training_walk 94, magic_entries 26, magic_cost 49. evidence/rl5-effect-record-duration-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2763, "iteration_id": "Iteration2763", "cycle_id": "RE-C604", "started_utc": "2026-12-20T18:11:01.319493+00:00"} -->

<!-- re-report {"iteration": 2763, "iteration_id": "Iteration2763", "cycle_id": "RE-C604", "outcome": "completed", "body_sha256": "5d2be1e68ebb8a08f38831ec3e030c2cf1410b2f0684fa5e05e0292c5bc178bf"} -->
## Iteration2763 (RE-C604 r2/G4): the live record feeds the stat reader

- RED first: with the live record present the consumer exposed no stat total (None) - the ported hero-card reader saw only worn rows.
- Fix: `effect_rows.active_totals(records)` runs `hero_card.effect_totals` over empty worn rows and the status records (lazy import, same aggregation as the save card); `run_demo_cast` computes it at append and `_tick_demo_effects` after every round tick; the Training snapshot captures/restores it and a save load, discard or snapshot-less end clears it.
- Both sizes: after `elem_brick_wall` the named bonus is `{19: 16}` (`resist_chopping` +16; flags 0x450 are additive), still `{19: 16}` after the round-2 repack to `0x100`, and `{}` once the real record is removed at elapsed 2. A retreat to the 2739/2742 cells was refused at this stage (recorded), so the live round-3 removal stays a boundary; Training off restores None.
- per_entry_cast_chain 1 OK (13 s), effect_rows 33, hero_card 15, hero_effective 23, c460_effect_gate 1, test_skirmish_ui 18, 6 cast tests, 2 feedback tests. evidence/rl5-effect-totals-reader-20261220.json.
<!-- /re-report -->
