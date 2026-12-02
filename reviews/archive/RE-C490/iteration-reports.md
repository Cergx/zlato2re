<!-- re-reports {"cycle_id":"RE-C490","revision":1,"review_baseline":2630,"N":1,"execution_status":"bounded","authorized_starts":1} -->

# Active autonomous RE iteration reports

RE-C490 r1/G3: one same-invocation calculator observation, pending
verified activation. Both plan baselines are 2630; 2631 is the only
authorized start and review deadline. No starts or reports yet and
none carried over. The zero-start C489 plan and reports are archived
verbatim; no C489 reporter.

<!-- re-start {"iteration": 2631, "iteration_id": "Iteration2631", "cycle_id": "RE-C490", "started_utc": "2026-12-02T00:04:51.243439+00:00"} -->

<!-- re-report {"iteration": 2631, "iteration_id": "Iteration2631", "cycle_id": "RE-C490", "outcome": "partial", "body_sha256": "c59a3c9be8d87cc3a633695ea820fbf9c8ba43562c1af8f620418254887e4910"} -->
C490 r1 / Iteration2631 — **partial**. The shared x86 observer passed a four-slot test-process preflight: ordered 14-point full path, `DR3 0x1406c0a4→0x14006200`, L3 set and both hits delivered; a cleared-L3 readback mutation was rejected. Full/flat arithmetic forecasts matched fixture events (9/1); the early fixture correctly reported missing factor and no forecast. Pinned Server decode binds RNG to `TlsGetValue([0x1407cd00])+0x14` per thread and the range scale to the binary64 constant for `1/32767`, not `1/32768`.

One disposable slot0 launch: attached to owned PID 10048, checked instruction bytes and armed entry. The 160-second readiness gate did not pass; no `READY`, `CALL_CALC` or event. The log lacks per-condition readiness values, so it cannot tell whether the requested save was loaded or which check failed. This is not a recorded miss. No native arithmetic stage could be tested; the first missing link is calculator entry, followed by every required operand and output. No second launch. Restored debug registers, detached while the game was alive, closed owned runtime, and verified the save SHA-256 unchanged. No injected input, INT3, game memory writes, product change, native parity or optimization. Remain paused; review the diagnostic gap only.
<!-- /re-report -->
