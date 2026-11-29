<!-- re-reports {"cycle_id":"RE-C405","revision":2,"review_baseline":2439,"N":2} -->

# Active autonomous RE iteration reports

RE-C405 r2/G2/N2 — bind one source payload and finish P333 consumer acceptance.
Baseline2436; review baseline2439; starts2437–2439 preserved (3/10); next2440, review by2441. R1 acceptance PARTIAL; no cycle close or reporter.

RE-C404 final r1 CLOSED PARTIAL at2/10 (PORT_ONLY). Its canonical starts and
reports2435–2436, final plan, closure and reporter inputs are in
`reviews/archive/RE-C404/`. One C404 reporter is required after verified
RE-C405 activation and before begin2437. No starts transfer.

<!-- re-start {"iteration": 2437, "iteration_id": "Iteration2437", "cycle_id": "RE-C405", "started_utc": "2026-11-29T01:23:46.443183+00:00"} -->

<!-- re-report {"iteration": 2437, "iteration_id": "Iteration2437", "cycle_id": "RE-C405", "outcome": "partial", "body_sha256": "65411e843fefc05751e73aea5ca25ed4d9687bda7c0d38d3ad6902112b5f8714"} -->
RE-C405 start 2437: pinned P333 input snapshot.

- Captured one L3_1 rows/counts/session identity; open/replies reuse it.
- Test asserts same identity across page1283,544,4648 and reply4649.
- Continuity fields and both committed 3.0 values retained.
- Test: c395 1 OK27.770s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2438, "iteration_id": "Iteration2438", "cycle_id": "RE-C405", "started_utc": "2026-11-29T01:26:38.002282+00:00"} -->

<!-- re-report {"iteration": 2438, "iteration_id": "Iteration2438", "cycle_id": "RE-C405", "outcome": "partial", "body_sha256": "20a74e97ac370984b392c9077ed24a476e2a54c80e5e2309f199b90f8d9285c8"} -->
RE-C405 start 2438: bound controls and blocked retry.

- Real bound approach/Open button and digit key handlers drive the chain.
- Forced second-step failure restores full position and leaves no page.
- Same bound control retry reaches P333; snapshot identity and reply4649 retained.
- Test: c395 1 OK30.199s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2439, "iteration_id": "Iteration2439", "cycle_id": "RE-C405", "started_utc": "2026-11-29T01:31:29.984108+00:00"} -->

<!-- re-report {"iteration": 2439, "iteration_id": "Iteration2439", "cycle_id": "RE-C405", "outcome": "partial", "body_sha256": "11a47570adc75428956049235de4b6c1c2bf5435717a7e4f2e6d4e0c94556580"} -->
RE-C405 start 2439: UI/status and teardown joins.

- Root title identifies l3_3; travel status names tg_exit_L3_3.scr.
- root.destroy leaves Tk application destroyed; no callback errors.
- Full bound-control P333 chain passes in one viewer.
- Test: c395 1 OK29.679s. PORT_ONLY.
<!-- /re-report -->
