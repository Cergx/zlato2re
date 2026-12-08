<!-- re-reports {"cycle_id":"RE-C436","revision":1,"review_baseline":2519,"N":3} -->

# Active autonomous RE iteration reports

RE-C436 r1/G3/N3 — graphical inventory acceptance, lifecycle identity and joined consumer artifact.
Baseline2519; review baseline2519; next2520, review by2522. No starts recorded yet.
No C435 accounting transfers. Activation and one RE-C435 reporter are required before begin2520.

RE-C435 final r5 CLOSED PARTIAL at10/10 (PORT_ONLY). Canonical starts/reports
2510–2519, final plan r5, closure and reporter inputs are under
`reviews/archive/RE-C435/`; review:`reviews/review-RE-C435-r5.md`. R5 corrected
visible-panel expectations, but the final rerun was skipped by the idle gate
(53.2s); no green final run is claimed. Focused exact-selector proof is absent.
The single inventory Toplevel, in-window selector, retired main-panel controls
and preview twin, migrated callers, C301 post-cutover result and dead-code
removal remain retained.

Default verifies `reviews/transitions/RE-C435-to-RE-C436.json`, records the
pending review, aligns STATE/NEXT, activates RE-C436, then dispatches and
acknowledges one RE-C435 reporter before begin2520.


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
