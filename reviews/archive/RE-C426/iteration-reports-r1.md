<!-- re-reports {"cycle_id":"RE-C426","revision":1,"review_baseline":2487,"N":3} -->

# Active autonomous RE iteration reports

RE-C426 r1/G2/N3 — unify fresh ordinary P333 on one session-backed reply transaction.
Baseline/review baseline2487; next2488, review by2490.
No RE-C426 start exists yet.

RE-C425 final r1 CLOSED PARTIAL at2/10 (PORT_ONLY). Its canonical partial
starts/reports2486–2487, final plan r1, closure and reporter inputs are in
`reviews/archive/RE-C425/`. Generic session/state/status rollback and fresh
existing-consumer regressions are retained; no primary ordinary schema28
resume or session-backed reply consumer was exercised. That checkpoint proof
tail stays parked.

Default verifies `reviews/transitions/RE-C425-to-RE-C426.json`, aligns
STATE/NEXT, activates RE-C426, then dispatches and acknowledges one RE-C425
reporter before begin2488.

<!-- re-start {"iteration": 2488, "iteration_id": "Iteration2488", "cycle_id": "RE-C426", "started_utc": "2026-11-29T08:41:39.816272+00:00"} -->

<!-- re-report {"iteration": 2488, "iteration_id": "Iteration2488", "cycle_id": "RE-C426", "outcome": "partial", "body_sha256": "77ac6d3be6c8c8ed521d80662ad4e90e60b8bde934d35d1fb3a2bc51cd9112d9"} -->
RE-C426 iteration2488: incompatible session admission reverted.

- Fresh L3_3 retained session changed reopen offer 4649 -> 10723.
- Existing authored close assertions no longer held.
- Reverted; c395 1 OK32.095s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2489, "iteration_id": "Iteration2489", "cycle_id": "RE-C426", "started_utc": "2026-11-29T08:44:24.171821+00:00"} -->

<!-- re-report {"iteration": 2489, "iteration_id": "Iteration2489", "cycle_id": "RE-C426", "outcome": "partial", "body_sha256": "db27f2c45222185441ffc795f39c1392674700538a0916cc1ff8265fce218f1f"} -->
RE-C426 iteration2489: second session route attempt reverted.

- Committed overrides fixed reopen offer but handler count/fault failed.
- Reverted; c395 1 OK32.295s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2490, "iteration_id": "Iteration2490", "cycle_id": "RE-C426", "started_utc": "2026-11-29T08:47:17.159086+00:00"} -->

<!-- re-report {"iteration": 2490, "iteration_id": "Iteration2490", "cycle_id": "RE-C426", "outcome": "partial", "body_sha256": "4b7371684e30cdf3eb12e4daa72b5b6cb3ed22a4cd2c4419d44b806566c7aa50"} -->
RE-C426 iteration2490: final acceptance.

- Joined acceptance 1 OK61.706s.
- Two session-route attempts reverted; unification unmet.
- PORT_ONLY.
<!-- /re-report -->
