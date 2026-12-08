<!-- re-reports {"cycle_id":"RE-C402","revision":3,"review_baseline":2430,"N":1} -->

# Active autonomous RE iteration reports

RE-C402 r3/G4/N1 — isolate the required L3_3 entry read and prove widget recovery.
Baseline2428; review baseline2430; next/review2431. Preserve both starts2429–2430.

RE-C401 final r6 CLOSED PARTIAL at7/10 (PORT_ONLY). Its canonical starts and
reports2422–2428, final plan, closure and reporter inputs are in
`reviews/archive/RE-C401/`. One C401 reporter is required after verified
RE-C402 activation and before begin2429. No starts transfer.

<!-- re-start {"iteration": 2429, "iteration_id": "Iteration2429", "cycle_id": "RE-C402", "started_utc": "2026-11-28T23:10:56.487938+00:00"} -->

<!-- re-report {"iteration": 2429, "iteration_id": "Iteration2429", "cycle_id": "RE-C402", "outcome": "partial", "body_sha256": "546e766f861eb63b73bd1f7bf049e4abe35d84ef8dc3c5dd87e322fc99389084"} -->
RE-C402 start 2429: exact L3_1 to L3_3 passage.

- Bound TDSC asset33, entry (157,38,5), nonblocked Player and l3_3 read digest.
- Same widget re-armed after C401 return; production reached L3_3 with movable Player and retained 3.0.
- Tests: c395 1 OK17.754s; OS child 1 OK27.951s; validator 0. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2430, "iteration_id": "Iteration2430", "cycle_id": "RE-C402", "started_utc": "2026-11-28T23:17:47.514396+00:00"} -->

<!-- re-report {"iteration": 2430, "iteration_id": "Iteration2430", "cycle_id": "RE-C402", "outcome": "partial", "body_sha256": "6cb30a726eed3f62ba21a3a731bec41e0972b655e3c7a60209ca32e26021f5a6"} -->
RE-C402 r2 start 2430: L3_3 entry-SEF refusal and retry.

- OSError on exact l3_3 .sef read refused pre-mutation.
- Preserved L3_1 scene, Player object/position, observer count and 3.0.
- Same widget retry reached L3_3 (157,38,5) with movable Player.
- Tests: c395 1 OK19.130s; OS child 1 OK29.070s; validator 0. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2431, "iteration_id": "Iteration2431", "cycle_id": "RE-C402", "started_utc": "2026-11-29T00:33:15.790645+00:00"} -->

<!-- re-report {"iteration": 2431, "iteration_id": "Iteration2431", "cycle_id": "RE-C402", "outcome": "partial", "body_sha256": "fd6a98a2ba298779854fafa975aa9aae2e376948e75a2949740818bccdcafb52"} -->
RE-C402 r3 start 2431: isolated exact entry-SEF refusal.

- Fault key narrowed to levels/single/l3_3/l3_3.sef used by destination_entry_point.
- Live L3_1 scene, Player/position, observer count and 3.0 preserved.
- Same-widget retry reached movable L3_3 (157,38,5).
- Tests: c395 1 OK20.587s; OS child 1 OK30.182s; validator 0. PORT_ONLY.
<!-- /re-report -->
