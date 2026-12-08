<!-- re-reports {"cycle_id":"RE-C429","revision":1,"review_baseline":2494,"N":3} -->

# Active autonomous RE iteration reports

RE-C429 r1/G3/N3 — paid Journey ownership consumer acceptance.
Baseline/review baseline2494; next2495, review by2497.
No RE-C429 start exists yet.

RE-C428 final r1 CLOSED PARTIAL at2/10 (PORT_ONLY). Its canonical partial
starts/reports2493–2494, final plan r1, closure and reporter inputs are in
`reviews/archive/RE-C428/`. Complete recipient refresh and selectable shared
detail are retained, and C415/C395/C413 are green. The C415 artifact is
ownerless; paid Hero/recipient rows and details, three stale caller assertions,
real recipient-source refusal/retry, Load/Restart isolation and child lifetime
remain unaccepted.

Default verifies `reviews/transitions/RE-C428-to-RE-C429.json`, aligns
STATE/NEXT, activates RE-C429, then dispatches and acknowledges one RE-C428
reporter before begin2495.

<!-- re-start {"iteration": 2495, "iteration_id": "Iteration2495", "cycle_id": "RE-C429", "started_utc": "2026-11-29T09:37:43.955240+00:00"} -->

<!-- re-report {"iteration": 2495, "iteration_id": "Iteration2495", "cycle_id": "RE-C429", "outcome": "partial", "body_sha256": "ecedef474dcfd73c326ef2755a84d53b9907579de2fb634e1de71f5698912a9a"} -->
RE-C429 iteration2495: paid ownership consumer.

- Shared window asserts 995 money, sword x2 and P543 recipient x5.
- Stale-window teardown defect avoided; test 1 OK10.460s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2496, "iteration_id": "Iteration2496", "cycle_id": "RE-C429", "started_utc": "2026-11-29T09:43:06.570956+00:00"} -->

<!-- re-report {"iteration": 2496, "iteration_id": "Iteration2496", "cycle_id": "RE-C429", "outcome": "partial", "body_sha256": "4b20c1cc6c7042aa3e146aabbed7f0d16004901fad854db23e5f9242b91f04ce"} -->
RE-C429 iteration2496: recipient refusal/retry.

- Named recipient source refusal preserves status, snapshot and file bytes.
- Same control retry restores exact rows.
- Paid test 1 OK10.097s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2497, "iteration_id": "Iteration2497", "cycle_id": "RE-C429", "started_utc": "2026-11-29T09:45:01.995807+00:00"} -->

<!-- re-report {"iteration": 2497, "iteration_id": "Iteration2497", "cycle_id": "RE-C429", "outcome": "partial", "body_sha256": "2cabbe19b63677c63c6bd9707a51f832f771bfcc6313a73d1c725df53aa90c9d"} -->
RE-C429 iteration2497: held Load ownership isolation.

- Same ownership window reused after Load.
- Exact Hero/recipient rows and unchanged snapshot.
- Test 1 OK10.296s. PORT_ONLY.
<!-- /re-report -->
