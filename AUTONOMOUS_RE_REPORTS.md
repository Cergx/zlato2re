<!-- re-reports {"cycle_id":"RE-C605","revision":2,"review_baseline":2764,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2764, "iteration_id": "Iteration2764", "cycle_id": "RE-C605", "started_utc": "2026-12-20T18:31:26.245039+00:00"} -->

<!-- re-report {"iteration": 2764, "iteration_id": "Iteration2764", "cycle_id": "RE-C605", "outcome": "completed", "body_sha256": "a8b6c6af24f080e6f191cb266add45d7c07c30e268d82de44b3ffd9a8675c9b9"} -->
## Iteration2764 (RE-C605 r1/G4): one native aggregation of worn rows and live records

- RED first: with the real worn rows and the live record the consumer exposed no combined total (None). The retained divergence: for a replace status row on a worn id the split partials give 10 + 25 = 35 while the native combined call gives 25 - replace discards the additive worn sum.
- Fix: `read_save_state` retains the read-only worn modifier rows; `effect_rows.combined_totals` performs the single `hero_card.effect_totals(worn_mods, status_records=records)` call; the consumer exposes it at append and after every round tick; the Training snapshot captures/restores it and save load, discard or a snapshot-less end clears it.
- Both sizes: the consumer value equals the direct single call with the real worn rows and the live record. Model pins: replace 25, relative 15 from base 10, no-mode unchanged 10, two replace rows keep max-absolute 9, split sum 35 vs combined 25.
- per_entry_cast_chain 1 OK (13 s), test_hero_card 16, test_effect_rows 33, test_skirmish_ui 18, 6 cast tests. evidence/rl5-combined-effect-totals-20261220.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2765, "iteration_id": "Iteration2765", "cycle_id": "RE-C605", "started_utc": "2026-12-20T18:47:55.552451+00:00"} -->

<!-- re-report {"iteration": 2765, "iteration_id": "Iteration2765", "cycle_id": "RE-C605", "outcome": "completed", "body_sha256": "058fd1133de9cc09845b2424988dd339bd8bcc86493158f4188907962e76aa56"} -->
## Iteration2765 (RE-C605 r2/G4): mixed records through the native walk, the combined total through its entry point

- New model test `test_tick_timed_durations_mixed_walk` pins hand-computed expectations of the documented native walk (derived from the docstring, never from the port's output). Correction: the r2 sketch `[A(0x20,2min), B(0x10,1min)] @1 -> [A(1min)]` is wrong - the 0x20 branch re-applies to the predecessor after the deletion and clears its low word, so the expected list is `[A(0)]`. Cases pinned: index-0 deletion with a successor, the zero-low-word minute/hour branch, two independent 0x20 records, and combinations where the cleared low word later engages the high branch. All hand-derived lists matched the port.
- The combined total is asserted through the real consumer at each recorded stage against the direct `hero_card.effect_totals(worn, status_records=kept)` call, including the busy branch after the refused cast. Replace/no-mode/max-absolute are now also pinned through `effect_totals` itself; the base-10 relative pin is captioned as `modifier_value`-only (the combined call uses base 0).
- Boundary: a second live record is unreachable without seeding product state, so multi-record aging stays model-level; clock-gated rows stay outside the combined call (recorded narrow gap); the live round-3 removal remains a boundary.
- test_effect_rows 34 OK, test_hero_card 16 OK, per_entry_cast_chain 1 OK (13 s). evidence/rl5-native-walk-and-entry-pins-20261220.json.
<!-- /re-report -->
