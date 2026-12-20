<!-- re-reports {"cycle_id":"RE-C603","revision":1,"baseline_iteration":2760,"review_baseline":2760,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2761, "iteration_id": "Iteration2761", "cycle_id": "RE-C603", "started_utc": "2026-12-20T17:20:23.059747+00:00"} -->

<!-- re-report {"iteration": 2761, "iteration_id": "Iteration2761", "cycle_id": "RE-C603", "outcome": "completed", "body_sha256": "c2d31c7c452a5988a2750fb22a5fb0613b85c0de7a021d617b766007a001ae4e"} -->
## Iteration2761 (RE-C603 r1/G4): the cast's declared effect reaches the consumer

- RED first at 1280x720: selecting `elem_brick_wall` through the selector event and casting moved the pools, but the consumer held no effect record (`applied == []`).
- Fix: `spell_cast_projection` passes `effect_row`/`side_row`/`result_flags` through; `run_demo_cast` appends a copy-on-write ledger record (entry, idspec, amount, flags, packed duration, source, side row when present) to `state['demo_cast_effects']`; the Training snapshot captures/restores it, and a save load, a discard or a Training end without snapshot clears it.
- Both sizes: `elem_brick_wall` appends exactly one record - idspec 19, amount 16, flags 1104 (declared 0x50 | 0x400), packed 0x200 (0 h, 2 min), source `demo-cast` - matched against the entry's independently loaded declaration (idspec_id 19, flags 0x50). `dark_boiling_blood`/`dark_control_last` append nothing; a busy attempt after the effect keeps the record and the selection and the NPC turn completes; Training off restores None and on starts empty.
- Limit: PORT_ONLY wiring proof sharing `resolve_entry_cast`; the packed duration is stored but no expiry/consumption exists in the demo consumer (boundary recorded).
- per_entry_cast_chain 1 OK (12 s), magic_entries 26, magic_cost 49, 6 cast tests, isolation 1, test_skirmish_ui 18, test_training_walk 94. evidence/rl5-cast-effect-ledger-20261220.json.
<!-- /re-report -->
