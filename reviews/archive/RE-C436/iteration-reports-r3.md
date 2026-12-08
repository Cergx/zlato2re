<!-- re-reports {"cycle_id":"RE-C436","revision":3,"review_baseline":2525,"N":2} -->

# Active autonomous RE iteration reports

RE-C436 r3/G3/N2 — background-safe finalization and one consolidated gated inventory consumer acceptance.
Baseline2519; review baseline2525; starts2520–2525 preserved (6/10); next2526, review by2527.
Same open cycle; no C435 accounting transfers, REPORTS reset, activation or reporter.
RE-C435 final r5 CLOSED PARTIAL at10/10 (PORT_ONLY). Canonical starts/reports
2510–2519, final plan r5, closure and reporter inputs are under
`reviews/archive/RE-C435/`; review:`reviews/review-RE-C435-r5.md`. R5 corrected
visible-panel expectations, but the final rerun was skipped by the idle gate
(53.2s); no green final run is claimed. Focused exact-selector proof is absent.
The single inventory Toplevel, in-window selector, retired main-panel controls
and preview twin, migrated callers, C301 post-cutover result and dead-code
removal remain retained.

Default verifies `reviews/transitions/RE-C436-r2-to-r3.json`, records the
pending review, aligns STATE/NEXT, runs `verify-revision`, then `revise`.
Preserve every start/report and immutable finish body; no reporter.


<!-- re-start {"iteration": 2520, "iteration_id": "Iteration2520", "cycle_id": "RE-C436", "started_utc": "2026-11-29T14:12:23.504859+00:00"} -->

<!-- re-report {"iteration": 2520, "iteration_id": "Iteration2520", "cycle_id": "RE-C436", "outcome": "partial", "body_sha256": "7662e6fbf75aecf1efa0febf83d8e46160284f473fe6b2984e22ccab7eb7091c"} -->
RE-C436 iteration2520: gated visible-panel progress.

- Stale photo/control identity assertions migrated.
- Final rerun skipped by idle gate.
- Paid/C301 green. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2521, "iteration_id": "Iteration2521", "cycle_id": "RE-C436", "started_utc": "2026-11-29T14:17:54.745410+00:00"} -->

<!-- re-report {"iteration": 2521, "iteration_id": "Iteration2521", "cycle_id": "RE-C436", "outcome": "partial", "body_sha256": "80232e6b049860f34a16250c1a76343d86fc283bc137d03c5d20d5e3ddf9a4f7"} -->
RE-C436 iteration2521: exact selector proof.

- Real in-window Entry/button selects exact Hero row.
- Invalid selector named refusal; same-row retry restores detail.
- Test 1 OK62.869s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2522, "iteration_id": "Iteration2522", "cycle_id": "RE-C436", "started_utc": "2026-11-29T14:22:12.799310+00:00"} -->

<!-- re-report {"iteration": 2522, "iteration_id": "Iteration2522", "cycle_id": "RE-C436", "outcome": "partial", "body_sha256": "eab8612d4dd0f28d4d11ceab8d5b8ea6bfb76ad7d67618706399de18335ea4ac"} -->
RE-C436 iteration2522: fresh joined artifact.

- C436-specific output; no earlier manifest overwritten.
- Parent/child PIDs, streams and current hashes.
- Harness 1 OK63.947s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2523, "iteration_id": "Iteration2523", "cycle_id": "RE-C436", "started_utc": "2026-11-29T14:31:52.686006+00:00"} -->

<!-- re-report {"iteration": 2523, "iteration_id": "Iteration2523", "cycle_id": "RE-C436", "outcome": "partial", "body_sha256": "2555e55a808b22c0f69a614093141ad7a89a38ee8b1950d6bca6894db8abcf89"} -->
RE-C436 r2 iteration2523: failed-Load assertions gated.

- Ownership window/rows/selector/detail/checkpoint assertions added.
- Run blocked by operator activity latch 88.6s.
- No green claim. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2524, "iteration_id": "Iteration2524", "cycle_id": "RE-C436", "started_utc": "2026-11-29T14:34:10.932611+00:00"} -->

<!-- re-report {"iteration": 2524, "iteration_id": "Iteration2524", "cycle_id": "RE-C436", "outcome": "partial", "body_sha256": "d99cb33013875ecfc0ca72c7e313413f6606ec459ec6d53f284886d8580db35d"} -->
RE-C436 iteration2524: live rerun blocked.

- Operator activity latch 44.3s before Tk root.
- No product execution or green claim. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2525, "iteration_id": "Iteration2525", "cycle_id": "RE-C436", "started_utc": "2026-11-29T14:35:30.697210+00:00"} -->

<!-- re-report {"iteration": 2525, "iteration_id": "Iteration2525", "cycle_id": "RE-C436", "outcome": "partial", "body_sha256": "de2a853a38a45e50ab5155799b1926d03f1a38b1c24dc9313aecef569c227adf"} -->
RE-C436 r2 iteration2525: review dispatched.

- Assignment: runs/iteration2525-c436/review-assignment.md.
- Await verified decision. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2526, "iteration_id": "Iteration2526", "cycle_id": "RE-C436", "started_utc": "2026-11-29T14:49:11.674339+00:00"} -->

<!-- re-report {"iteration": 2526, "iteration_id": "Iteration2526", "cycle_id": "RE-C436", "outcome": "partial", "body_sha256": "e45a76c4e4c2c1281198e40609299f73f64da0710bca397fc96e86cefe4aada2"} -->
RE-C436 r3 iteration2526: consolidated gated run refused.

- Idle probe 942.8s then activity latched at 1.8s.
- Failures from _probe_gate only; no green claim. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2527, "iteration_id": "Iteration2527", "cycle_id": "RE-C436", "started_utc": "2026-11-29T14:50:20.638781+00:00"} -->

<!-- re-report {"iteration": 2527, "iteration_id": "Iteration2527", "cycle_id": "RE-C436", "outcome": "partial", "body_sha256": "2dccd082b217736809f0dfdfc64a566999346550de7f3485c2047b2fd9e86a56"} -->
RE-C436 r3 iteration2527: static finalization.

- Bytecode compiles.
- Evidence validator 2855 files, failures 0.
- No live Tk green claim. PORT_ONLY.
<!-- /re-report -->
