<!-- re-reports {"cycle_id":"RE-C422","revision":1,"review_baseline":2476,"N":3} -->

# Active autonomous RE iteration reports

RE-C422 r1/G5/N3 — complete transactional reply observability and ordinary
atomic rollback. Baseline/review baseline2476; next2477, review by2479.
No RE-C422 start exists yet.

RE-C421 final r1 CLOSED PARTIAL at3/10 (PORT_ONLY). Its canonical partial
starts/reports2474–2476, final plan r1, closure and reporter inputs are in
`reviews/archive/RE-C421/`. C421 retains fresh separate current artifacts,
ordinary exact three-call observation and Journey exact two-call
refusal/retry/no-replay observation. CLI exact handler observation, complete
declared-state/byte transactions, ordinary rollback, same-control identity
and complete joined provenance remain open.

Default verifies `reviews/transitions/RE-C421-to-RE-C422.json`, aligns
STATE/NEXT, activates RE-C422, then dispatches and acknowledges one RE-C421
reporter before begin2477.

<!-- re-start {"iteration": 2477, "iteration_id": "Iteration2477", "cycle_id": "RE-C422", "started_utc": "2026-11-29T07:25:46.862631+00:00"} -->

<!-- re-report {"iteration": 2477, "iteration_id": "Iteration2477", "cycle_id": "RE-C422", "outcome": "partial", "body_sha256": "29a1e52795517854347901af1c04d128fead251c48da35119fe1fcf633b0692f"} -->
RE-C422 iteration2477: CLI handler observer.

- Guarded ZLATO2RE_CHOOSE_LOG records real choose calls and exact returns.
- CLI observed 10721/10725/4649 and relation close.
- Ordinary and Journey stayed green. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2478, "iteration_id": "Iteration2478", "cycle_id": "RE-C422", "started_utc": "2026-11-29T07:28:36.505553+00:00"} -->

<!-- re-report {"iteration": 2478, "iteration_id": "Iteration2478", "cycle_id": "RE-C422", "outcome": "partial", "body_sha256": "1b6d9c6c832ac6ded8626711989043b2bd8698cf735b9aec91ec8041f34178b0"} -->
RE-C422 iteration2478: ordinary rollback.

- Named frame-preparation fault after real handler.
- Page and pinned save bytes preserved; same control retried once.
- c395/c415/c413 green. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2479, "iteration_id": "Iteration2479", "cycle_id": "RE-C422", "started_utc": "2026-11-29T07:34:34.354530+00:00"} -->

<!-- re-report {"iteration": 2479, "iteration_id": "Iteration2479", "cycle_id": "RE-C422", "outcome": "partial", "body_sha256": "aa1bdb6098ea56c7ddabb010c55f596738295b1e04245995c93eacae652a1d90"} -->
RE-C422 iteration2479: self-verifying joined acceptance.

- Three fresh C422 consumer dirs with nested hash checks.
- CLI choose log parsed independently.
- Harness 1 OK60.195s. PORT_ONLY.
<!-- /re-report -->
