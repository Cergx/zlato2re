<!-- re-reports {"cycle_id":"RE-C408","revision":1,"review_baseline":2445,"N":3} -->

# Active autonomous RE iteration reports

RE-C408 r1/G2/N3 — default immutable RL_5 configured-source admission.
Baseline/review baseline2445; next2446, review by2448. No C408 starts yet.

RE-C407 final r1 CLOSED PARTIAL at2/10 (PORT_ONLY). Its canonical starts and
reports2444–2445, final plan, closure and reporter inputs are in
`reviews/archive/RE-C407/`. Verify and activate RE-C408, then complete one
C407 reporter before begin2446. The eight unused C407 ceiling starts do not
transfer. C407's narrowed L3_3/L3_1 default snapshot and named session refusal
are retained; default RL_5 one-read admission and real terminal
refusal/retry/source-isolation acceptance remain open.

<!-- re-start {"iteration": 2446, "iteration_id": "Iteration2446", "cycle_id": "RE-C408", "started_utc": "2026-11-29T02:38:28.027050+00:00"} -->

<!-- re-report {"iteration": 2446, "iteration_id": "Iteration2446", "cycle_id": "RE-C408", "outcome": "partial", "body_sha256": "868f2d47e4f0adf82f25dff52b08067e1adde51fac4698e2237f06f5dfbee7f5"} -->
RE-C408 start 2446: default RL5 snapshot admission.

- Snapshot adds explicit session values, deep copies, derived SHA-256.
- Ordinary PlacedSession and no-area terminal use it by default; opt-in flag retired.
- Missing/ambiguous guarded faults refuse before page; same command retries.
- Tests: 4 OK. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2447, "iteration_id": "Iteration2447", "cycle_id": "RE-C408", "started_utc": "2026-11-29T02:41:30.927507+00:00"} -->

<!-- re-report {"iteration": 2447, "iteration_id": "Iteration2447", "cycle_id": "RE-C408", "outcome": "partial", "body_sha256": "1ac347216dfbe908e78cc48010f2c82e106fe381617e24a89cc1c5ece09acc9c"} -->
RE-C408 start 2447: subprocess consumer artifact.

- Manifest joins argv, retry PID, refusals, stdout/stderr and hashes.
- Focused tests 4 OK6.612s.
- Remaining: review decision; PORT_ONLY.
<!-- /re-report -->
