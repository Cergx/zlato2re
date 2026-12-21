<!-- re-reports {"cycle_id":"RE-C629","revision":1,"review_baseline":2854,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2855, "iteration_id": "Iteration2855", "cycle_id": "RE-C629", "started_utc": "2026-12-21T12:39:01.507936+00:00"} -->

<!-- re-report {"iteration": 2855, "iteration_id": "Iteration2855", "cycle_id": "RE-C629", "outcome": "completed", "body_sha256": "0ec0b6e8242658cb12876adc0efb061bc84ba94503e1f1bd08aa869046e90f2d"} -->
Coverage reconciliation and pre-registration (offline): the two-record tick walk IS pinned at model level (test_effect_rows mixed-walk hand computation, including the 0x10-removal re-applying 0x20 to the previous record) but NOT at product level - no consumer test asserts a two-record status list, the same-tick removal+repack, or a consumer-vs-direct combined total. The tail is genuinely open. Pre-registered pair: newer (cast append, round r2) [0x13,16,0x20,210 s], older (Training snapshot restore, round r1) [0x14,5,0x10,60 s], newer first; at elapsed 60 the hand-computed walk gives the older removed and the newer repacked to 90 s (7681), the model returning exactly that, with E=59/E=30 as negative controls. Next: write the consumer acceptance test at both sizes. evidence/rl5-c629-reconciliation-prereg-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2856, "iteration_id": "Iteration2856", "cycle_id": "RE-C629", "started_utc": "2026-12-21T12:41:26.906624+00:00"} -->

<!-- re-report {"iteration": 2856, "iteration_id": "Iteration2856", "cycle_id": "RE-C629", "outcome": "partial", "body_sha256": "e56b8f185d8ce148b21c579142da6e21a8ff0f6cc993492797a2fec8ae390823"} -->
Consumer-path scoping: the Training snapshot carries the cast effect records (demo_cast_effects, sources, totals, combined_effect_totals) among its keys, so the older record can enter through the product snapshot lifecycle and the boundary branch (records outside the snapshot) is NOT taken. The consumer tick sites are skirmish_ui.py 1395-1408 (single record) and combat_sim round end (tick_timed_durations + tick_poison), which is where the two-record removal+repack assertion will be observed. The consumer test itself (both sizes, combined == direct at every stage, lifecycle pins) is the next stage. No port change. evidence/rl5-c629-consumer-path-scope-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2857, "iteration_id": "Iteration2857", "cycle_id": "RE-C629", "started_utc": "2026-12-21T12:43:14.089727+00:00"} -->

<!-- re-report {"iteration": 2857, "iteration_id": "Iteration2857", "cycle_id": "RE-C629", "outcome": "partial", "body_sha256": "1199d795216b2ed2c72e1eb48936aad53a5920832b2ed9ee5d54f4d6af1ffb9c"} -->
Product-level tick scope: the Training/demo-cast consumer ticks each record INDIVIDUALLY (skirmish_ui._tick_demo_effects: one-element list with its own round delta, kept lists rebuilt in order), so the native cross-record index dance - the C607 tail - is structurally unobservable on that path. The whole-list tick exists only at the combat round end (combat_sim ticks records[name] as a list). No port change. The pre-registered pair stays valid at model level; a combat-path two-record assertion would need a fight carrying two timed records on one actor (separate, heavier setup), otherwise the plan's boundary branch applies with the stage and reason named. evidence/rl5-c629-per-record-tick-scope-20261221.json.
<!-- /re-report -->
