<!-- re-reports {"cycle_id":"RE-C452","revision":1,"review_baseline":2574,"N":2} -->

# Active autonomous RE iteration reports

RE-C452 r1/G3/N2 — earned schema26 inventory Restart and Load lifecycle.
Baseline/review baseline2574; next2575; review by2576.
Cycle0/10. No start or report exists for RE-C452 yet.

RE-C451 final r1 is CLOSED COMPLETED at3/10 only for the narrow PORT_ONLY
inventory open/selector/held-Load/fresh-reader outcome. Canonical
starts/reports2572–2574 all remain completed and are archived under
`reviews/archive/RE-C451/`; seven unused ceiling starts do not transfer.
Review:`reviews/review-RE-C451-r1.md`.

Default verifies and applies`reviews/transitions/RE-C451-to-RE-C452.json` with
`verify-transition`/`activate`, aligns STATE/NEXT, then dispatches and
acknowledges one C451 reporter before begin2575. Do not transfer C451 budget
or rewrite its immutable finish/evidence bytes.

<!-- re-start {"iteration": 2575, "iteration_id": "Iteration2575", "cycle_id": "RE-C452", "started_utc": "2026-11-30T06:32:08.997166+00:00"} -->

<!-- re-report {"iteration": 2575, "iteration_id": "Iteration2575", "cycle_id": "RE-C452", "outcome": "completed", "body_sha256": "641ad8c3dc7ccf23a78db1e9e07ffa5d11d35fa970e66c9580c426197c37c2a7"} -->
RE-C452 iteration2575: inventory Restart.

- Same Toplevel identity across Restart.
- No stale earned rows/detail/total.
- Focused OK6.448s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2576, "iteration_id": "Iteration2576", "cycle_id": "RE-C452", "started_utc": "2026-11-30T06:34:53.452641+00:00"} -->

<!-- re-report {"iteration": 2576, "iteration_id": "Iteration2576", "cycle_id": "RE-C452", "outcome": "partial", "body_sha256": "b775d9d0381ffef3641e5eb3a996fc0fd6486cbcce25288be1d082652fd8455b"} -->
RE-C452 iteration2576: joined but partial.

- Restart cleared stale earned state.
- Valid post-Restart Load refused by capital provenance.
- Fresh continuity exact; focused OK12.135s. PORT_ONLY.
<!-- /re-report -->
