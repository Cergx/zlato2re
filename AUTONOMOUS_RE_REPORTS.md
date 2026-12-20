<!-- re-reports {"cycle_id":"RE-C605","revision":1,"review_baseline":2763,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2764, "iteration_id": "Iteration2764", "cycle_id": "RE-C605", "started_utc": "2026-12-20T18:31:26.245039+00:00"} -->

<!-- re-report {"iteration": 2764, "iteration_id": "Iteration2764", "cycle_id": "RE-C605", "outcome": "completed", "body_sha256": "a8b6c6af24f080e6f191cb266add45d7c07c30e268d82de44b3ffd9a8675c9b9"} -->
## Iteration2764 (RE-C605 r1/G4): one native aggregation of worn rows and live records

- RED first: with the real worn rows and the live record the consumer exposed no combined total (None). The retained divergence: for a replace status row on a worn id the split partials give 10 + 25 = 35 while the native combined call gives 25 - replace discards the additive worn sum.
- Fix: `read_save_state` retains the read-only worn modifier rows; `effect_rows.combined_totals` performs the single `hero_card.effect_totals(worn_mods, status_records=records)` call; the consumer exposes it at append and after every round tick; the Training snapshot captures/restores it and save load, discard or a snapshot-less end clears it.
- Both sizes: the consumer value equals the direct single call with the real worn rows and the live record. Model pins: replace 25, relative 15 from base 10, no-mode unchanged 10, two replace rows keep max-absolute 9, split sum 35 vs combined 25.
- per_entry_cast_chain 1 OK (13 s), test_hero_card 16, test_effect_rows 33, test_skirmish_ui 18, 6 cast tests. evidence/rl5-combined-effect-totals-20261220.json.
<!-- /re-report -->
