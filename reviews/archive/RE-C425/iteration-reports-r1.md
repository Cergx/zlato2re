<!-- re-reports {"cycle_id":"RE-C425","revision":1,"review_baseline":2485,"N":2} -->

# Active autonomous RE iteration reports

RE-C425 r1/G2/N2 — primary ordinary P333 checkpoint resume and atomic reply acceptance.
Baseline/review baseline2485; next2486, review by2487.
No RE-C425 start exists yet.

RE-C424 final r1 CLOSED PARTIAL at3/10 (PORT_ONLY). Its canonical partial
starts/reports2483–2485, final plan r1, closure and reporter inputs are in
`reviews/archive/RE-C424/`. Session-backed ordinary staging and named-fault
snapshot rollback are retained; no test entered the primary ordinary
`placed_session` branch, the fault was synthetic and complete joined
provenance remains open. That proof tail stays parked.

Default verifies `reviews/transitions/RE-C424-to-RE-C425.json`, aligns
STATE/NEXT, activates RE-C425, then dispatches and acknowledges one RE-C424
reporter before begin2486.

<!-- re-start {"iteration": 2486, "iteration_id": "Iteration2486", "cycle_id": "RE-C425", "started_utc": "2026-11-29T08:29:51.073670+00:00"} -->

<!-- re-report {"iteration": 2486, "iteration_id": "Iteration2486", "cycle_id": "RE-C425", "outcome": "partial", "body_sha256": "c20283e76597b555bcf38cd01e57bb05c699771882f8d096a2e2b5b3de2a1fa7"} -->
RE-C425 iteration2486: session refusal restore.

- Generic exception restores session/state/status snapshot.
- c395/c415 green. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2487, "iteration_id": "Iteration2487", "cycle_id": "RE-C425", "started_utc": "2026-11-29T08:32:01.312203+00:00"} -->

<!-- re-report {"iteration": 2487, "iteration_id": "Iteration2487", "cycle_id": "RE-C425", "outcome": "partial", "body_sha256": "592510a69ba63481104b635706d1a5f05a3ed4123b37ffa4921533ac481bf334"} -->
RE-C425 iteration2487: fresh joined acceptance.

- Three consumers in fresh C425 dirs.
- Nested hashes and CLI choose log verified.
- Harness 1 OK61.458s. PORT_ONLY.
<!-- /re-report -->
