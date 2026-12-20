<!-- re-reports {"cycle_id":"RE-C606","revision":1,"review_baseline":2765,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2766, "iteration_id": "Iteration2766", "cycle_id": "RE-C606", "started_utc": "2026-12-20T19:04:29.330211+00:00"} -->

<!-- re-report {"iteration": 2766, "iteration_id": "Iteration2766", "cycle_id": "RE-C606", "outcome": "completed", "body_sha256": "7d8b890867e18f58b722104bb9b129f510102396b78ce7738be4935ca295052f"} -->
## Iteration2766 (RE-C606 r1/G4): the combined total uses the hero card's save clock

- RED first at the model level: `combined_totals(..., phase=1.0)` raised TypeError, and with the default clock the aggregation drops a day-only `0x42` row the clocked hero card includes (`{19: 0}` vs `{19: 5}`), while a night-only `0x44` row is the reverse.
- Fix: `combined_totals`/`active_totals` accept `phase/hour/minute` (defaults unchanged) and forward them to the single `effect_totals` call; `read_save_state` derives the clock ONCE from `load_info_clock` + `day_night` into `saved_effect_clock`; the cast append and the round tick pass the same triple; the combined total stays snapshot-carried and cleared with the ledger.
- Both sizes: the consumer's combined value equals the direct clocked `hero_card.effect_totals(worn, status_records, phase, hour, minute)` call and the observed clock equals the save-derived `(day_night, hour, minute)`. Model pins: day-only and night-only rows, an hour-window row inside/outside with boundary minutes, and an ungated row identical under every clock. The live `0x450` record stays `{19: 16}`.
- Boundary: no castable entry produces a clock-gated row, so the gated cases are model-level (recorded, not seeded into product state).
- test_effect_rows 35 OK, test_hero_card 16 OK, test_skirmish_ui 18 OK, 6 cast tests OK. evidence/rl5-shared-save-clock-20261220.json.
<!-- /re-report -->
