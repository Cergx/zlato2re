<!-- re-reports {"cycle_id":"RE-C636","revision":1,"review_baseline":2882,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2883, "iteration_id": "Iteration2883", "cycle_id": "RE-C636", "started_utc": "2026-12-21T14:26:48.845736+00:00"} -->

<!-- re-report {"iteration": 2883, "iteration_id": "Iteration2883", "cycle_id": "RE-C636", "outcome": "partial", "body_sha256": "0301c426164af1dac147e1fc8a1ac4d5c54e72797accb00759c113934edf9d36"} -->
Retained-dump check (r1 leg 1, first half): the C622 hit log runs/re-2821/observer/hits.jsonl (4832 PUMP records) carries ecx (the sheet object), fields +0x2c/+0x30/+0x3c, count, array, mask and r0-r19 record entries - but NOT [this] or [this+0x40]. The sub-object vtable therefore cannot be read from retained data; the plan's fallback, one bounded disposable session extending the C622 observer, is required (positive control available: count 30 at L20 vs 20 at L19). Limits: no live session run in this iteration; vtable address, slot targets and the 30->20 drop remain open. No port change. evidence/rl5-c636-retained-dump-check-20261221.json.
<!-- /re-report -->
