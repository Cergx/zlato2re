<!-- re-reports {"cycle_id":"RE-C629","revision":1,"review_baseline":2854,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2855, "iteration_id": "Iteration2855", "cycle_id": "RE-C629", "started_utc": "2026-12-21T12:39:01.507936+00:00"} -->

<!-- re-report {"iteration": 2855, "iteration_id": "Iteration2855", "cycle_id": "RE-C629", "outcome": "completed", "body_sha256": "0ec0b6e8242658cb12876adc0efb061bc84ba94503e1f1bd08aa869046e90f2d"} -->
Coverage reconciliation and pre-registration (offline): the two-record tick walk IS pinned at model level (test_effect_rows mixed-walk hand computation, including the 0x10-removal re-applying 0x20 to the previous record) but NOT at product level - no consumer test asserts a two-record status list, the same-tick removal+repack, or a consumer-vs-direct combined total. The tail is genuinely open. Pre-registered pair: newer (cast append, round r2) [0x13,16,0x20,210 s], older (Training snapshot restore, round r1) [0x14,5,0x10,60 s], newer first; at elapsed 60 the hand-computed walk gives the older removed and the newer repacked to 90 s (7681), the model returning exactly that, with E=59/E=30 as negative controls. Next: write the consumer acceptance test at both sizes. evidence/rl5-c629-reconciliation-prereg-20261221.json.
<!-- /re-report -->
