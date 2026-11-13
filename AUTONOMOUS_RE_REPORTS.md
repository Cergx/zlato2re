<!-- re-reports {"cycle_id":"RE-C225","revision":1,"review_baseline":1976,"N":2} -->

# Active autonomous RE iteration reports

RE-C225 r1/G5/N2 — resumed Save contract recovery.
Baseline/review1976;cycle0/10;next1977;review by1978/before1979.
RE-C224 CLOSED PARTIAL; both durable starts1975–1976/canonical reports
preserved verbatim in reviews/archive/RE-C224/iteration-reports.md.
No substantive work before verified activation and ONE acknowledged C224 reporter.
Restore the recorded resumed/Save contract and re-green the terminal file.
Background only; desktop paused; STOP/mode/pause/owner/roles unchanged.

<!-- re-start {"iteration": 1977, "iteration_id": "Iteration1977", "cycle_id": "RE-C225", "started_utc": "2026-11-13T11:37:27.508587+00:00"} -->

<!-- re-report {"iteration": 1977, "iteration_id": "Iteration1977", "cycle_id": "RE-C225", "outcome": "completed", "body_sha256": "0f860ac48c8d1d07bdfb374160a27b3313809e7b3e8ac656ccf648cca98cd07d"} -->
# Iteration1977 — Restore resumed/Save contract and green suite

Writer evidence: `save()` sets only `checkpoint_path` (replay/placed_session.py:1359); `resume/load` sets `resumed=True` (1715); `restart()` clears it (1762); `checkpoint-info` is read-only. Therefore the four C224-flipped assertions were restored to `assertFalse` (tests/test_placed_terminal.py:523,1142,2728,3144); the legitimate post-Load true at345 remains. The C224 optional-path arity test now uses three tokens and the current refusal text. Full terminal file: **202/202 OK in599.855s**. No product semantic change outside the test contract. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->
