<!-- re-reports {"cycle_id":"RE-C664","revision":2,"review_baseline":2980,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2981, "iteration_id": "Iteration2981", "cycle_id": "RE-C664", "started_utc": "2026-12-22T19:26:22.527786+00:00"} -->

<!-- re-report {"iteration": 2981, "iteration_id": "Iteration2981", "cycle_id": "RE-C664", "outcome": "completed", "body_sha256": "b8b0e9ec597b133bd70951238e9056a805054990a98f4a985390173a9b543aa4"} -->
# RE-C664 r2 start 2981 — corrective code pass (COMPLETED, no native)

Outcome: completed. Independent reproduction before any change (`runs/re-2981/repro_walk.py`, run against HEAD into `repro_before.json` and against the fix into `repro_after.json`) confirmed both review remarks exactly:

- **Impurity:** `walk_exit_plan` set `door_durazky`/`door_market`/`door_kuzna` 0→1 on the live walker scene during plain planning and on the refusal path; `frozen(session)` stayed equal (it has no door keys); the checkpoint doors field leaked `{"doors": {door: 1}}` after planning alone.
- **Walk-then-refuse:** plan geometry was fine for all eight feet routes (endpoint inside mask), but `walk_exit_go` walked the hero and only then refused at the `walk_travel` gate for the five routes whose exact tuples were missing from `WALK_EDGE_DESTINATIONS` (assets 23/1/42/39/49).

Fixes in `replay/placed_terminal.py`:
- Planning purity: the opened-door assumption is snapshotted (exact record state incl. `None`) before the feet+approach computation and restored in `finally`; returned plans carry `door_open`. `walk_exit_go` applies it at execution only (initial plan and replans).
- Admissibility separation: `walk_exit_go` now fail-fast checks the exact-edge `walk_target_supported` before planning/walking; `walk_exit_plan` remains geometry-only; `walk_travel` keeps its gate as backstop.
- Five exact tuples added (asset23, asset1, asset42, asset39, asset49), each with bound native firing and destination entry proven by real in-process handoff. No generic widening of `WALK_DESTINATIONS`.

Verification: `tests/test_exit_goal.py` 17 OK (5 new pins: door purity on success/refusal/re-plan, 8-route end-to-end handoffs, unsupported fail-fast with walker unmoved, blocked-mask approach fallback); `test_door_triggers.py` 5 OK; `test_farewell_walk_checkpoint.py` 3 OK; palace `walk_exit_go` consumer tests 3 OK. After-fix reproduction: doors 0→0 everywhere, doors field `{}`, 8/8 handoffs with exact packaged entries.

Evidence: `evidence/rl5-c664-corrective-2981-20261222.json`.
<!-- /re-report -->
