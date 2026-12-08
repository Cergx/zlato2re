<!-- re-reports {"cycle_id":"RE-C407","revision":1,"review_baseline":2443,"N":3} -->

# Active autonomous RE iteration reports

RE-C407 r1/G2/N3 — default immutable configured-source admission.
Baseline/review baseline2443; next2444, review by2446. No C407 starts yet.

RE-C406 final r1 CLOSED PARTIAL at2/10 (PORT_ONLY). Its canonical starts and
reports2442–2443, final plan, closure and reporter inputs are in
`reviews/archive/RE-C406/`. Verify and activate RE-C407, then complete one
C406 reporter before begin2444. The eight unused C406 ceiling starts do not
transfer; its opt-in snapshot milestone is retained, while default one-read
admission and fail-closed/source-isolation acceptance remain open.

<!-- re-start {"iteration": 2444, "iteration_id": "Iteration2444", "cycle_id": "RE-C407", "started_utc": "2026-11-29T02:28:16.995318+00:00"} -->

<!-- re-report {"iteration": 2444, "iteration_id": "Iteration2444", "cycle_id": "RE-C407", "outcome": "partial", "body_sha256": "712c5d437b8b9d066db3c62fd994e3d82bc5a1fb07efc28645963b79150807e5"} -->
RE-C407 start 2444: default immutable snapshot contract.

- L3_3/L3_1 PlacedSession builds one configured snapshot by default.
- Source failure named refusal; patched later reads cannot alter active chain.
- Placed terminal succeeds without --configured-source-snapshot.
- Tests: 3 OK4.685s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2445, "iteration_id": "Iteration2445", "cycle_id": "RE-C407", "started_utc": "2026-11-29T02:30:12.845790+00:00"} -->

<!-- re-report {"iteration": 2445, "iteration_id": "Iteration2445", "cycle_id": "RE-C407", "outcome": "partial", "body_sha256": "af3a13c925db4b21aeb697787ff23eeee347c18e3795fde309e2370926b7d933"} -->
RE-C407 start 2445: joined default-snapshot artifact.

- Manifest joins identity, actions, committed state, last_reply 4649 and hashes.
- Default PlacedSession chain and named source failure pass.
- Test: c407 1 OK1.566s. PORT_ONLY.
<!-- /re-report -->
