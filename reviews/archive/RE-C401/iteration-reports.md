<!-- re-reports {"cycle_id":"RE-C401","revision":6,"review_baseline":2427,"N":1} -->

# Active autonomous RE iteration reports

RE-C401 r1/G4/N3 — one playable packaged L3_2 exit after p344.
Baseline/review baseline2421; next2422; review by2424. No starts yet.

RE-C400 final r2 CLOSED PARTIAL at3/10 (PORT_ONLY). Its canonical starts and
reports2419–2421, final plan, closure and reporter inputs are in
`reviews/archive/RE-C400/`. One C400 reporter is required after verified
RE-C401 activation and before begin2422. No starts transfer.

<!-- re-start {"iteration": 2422, "iteration_id": "Iteration2422", "cycle_id": "RE-C401", "started_utc": "2026-11-28T22:04:55.237403+00:00"} -->

<!-- re-report {"iteration": 2422, "iteration_id": "Iteration2422", "cycle_id": "RE-C401", "outcome": "partial", "body_sha256": "8571443af3eee9544287e9823fb36608b5ca5021a03600a5e2a306228e125989"} -->
RE-C401 start 2422: bound and wired one packaged L3_2 exit.

- Exact LevelExit l3_2/tg_exit_L3_1.scr/L3_1/L3_1_e_L3_2; TDSC trigger_19 active domain; destination entry (194,64,3).
- exact_l32_l31_handoff validates source/destination and nonblocked cell-center Player before publication.
- Production adoption re-enables the same travel control; test observed L3_1, non-null Player, valid step and retained committed 3.0.
- Tests: c395 1 OK13.218s; c400 OS child 1 OK23.193s. Missing: reached refusal/retry proof. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2423, "iteration_id": "Iteration2423", "cycle_id": "RE-C401", "started_utc": "2026-11-28T22:09:14.863049+00:00"} -->

<!-- re-report {"iteration": 2423, "iteration_id": "Iteration2423", "cycle_id": "RE-C401", "outcome": "partial", "body_sha256": "8acce6080b5a938d0adf0f1819e093bdb03490af6e00f5ad950856168ebcfd72"} -->
RE-C401 start 2423: reached exit refusal and same-control retry.

- Injected failure in exact_l32_l31_handoff after the return control was enabled; named diagnosis shown.
- No adoption, Player object/position unchanged, committed 3.0 unchanged.
- Restored read; same button adopted L3_1 entry (194,64,3), non-null Player, valid step.
- Tests: c395 1 OK13.571s; OS child 1 OK23.508s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2424, "iteration_id": "Iteration2424", "cycle_id": "RE-C401", "started_utc": "2026-11-28T22:17:11.672788+00:00"} -->

<!-- re-report {"iteration": 2424, "iteration_id": "Iteration2424", "cycle_id": "RE-C401", "outcome": "partial", "body_sha256": "750f89f6acd594d17b8c1e0efbd79688d8350a341d81534b1059f439893c82f4"} -->
RE-C401 r2 start 2424: repaired the reviewer's two defects.

- Adoption now clears stale placed_view/error/l32_reentry_context; committed 3.0 remains.
- Injected OSError at the actual levels\lvl\l3_1.lvl Pak.read produced a named pre-mutation refusal.
- Scene, Player object/position, observer count and committed state stayed unchanged; same widget retry adopted L3_1 (194,64,3) with movable Player.
- Tests: c395 1 OK14.361s; OS child 1 OK23.641s; validator 0. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2425, "iteration_id": "Iteration2425", "cycle_id": "RE-C401", "started_utc": "2026-11-28T22:26:24.717944+00:00"} -->

<!-- re-report {"iteration": 2425, "iteration_id": "Iteration2425", "cycle_id": "RE-C401", "outcome": "partial", "body_sha256": "950063f0c2c120e4194df56eb03e339ef18e6d49fdb585cd1eb478c10da83739"} -->
RE-C401 r3 start 2425: added open-dialogue travel guard.

- run_port_only_scene_switch refuses before mutation if placed_view is a non-close page.
- Existing page/refusal/retry/reply/re-entry/exit route still passes.
- Test: c395 1 OK14.393s.
- Still missing: destination context staging before scene assignment; direct same-widget open-page proof. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2426, "iteration_id": "Iteration2426", "cycle_id": "RE-C401", "started_utc": "2026-11-28T22:33:52.206596+00:00"} -->

<!-- re-report {"iteration": 2426, "iteration_id": "Iteration2426", "cycle_id": "RE-C401", "outcome": "partial", "body_sha256": "99797b4434238f7f2ac6722cd3d6ed64b01de78019e2bd38e475cce2d648325c"} -->
RE-C401 r4 start 2426: staged destination context before adoption.

- Persons/inventory/eligibility/seed/text read inside pre-mutation try.
- Adoption uses only staged values; read failure refuses before scene/view/Player mutation.
- Tests: c395 1 OK17.107s; OS child 1 OK23.542s.
- Remaining: direct open-page widget proof. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2427, "iteration_id": "Iteration2427", "cycle_id": "RE-C401", "started_utc": "2026-11-28T22:44:46.501866+00:00"} -->

<!-- re-report {"iteration": 2427, "iteration_id": "Iteration2427", "cycle_id": "RE-C401", "outcome": "partial", "body_sha256": "67e359087a8c5560a592748907180e1332ac431303d5b995e2bfdea3b7c915ca"} -->
RE-C401 r5 start 2427: proved both remaining refusals.

- Enabled Return on open p344 refuses before exit reads; page/choices/Player/3.0 preserved.
- Staged destination-context OSError refuses pre-mutation; actual l3_1.lvl read fault does too.
- Same widget retry reaches movable L3_1 (194,64,3) with 3.0.
- Tests: c395 1 OK14.652s; OS child 1 OK25.378s; validator 0. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2428, "iteration_id": "Iteration2428", "cycle_id": "RE-C401", "started_utc": "2026-11-28T22:55:12.917951+00:00"} -->

<!-- re-report {"iteration": 2428, "iteration_id": "Iteration2428", "cycle_id": "RE-C401", "outcome": "partial", "body_sha256": "5df8178ec3740f82a686dc4ab2a551426b808c02888bae4cb9982bfb530db0e7"} -->
RE-C401 r6 start 2428: startup-armed Return and exact read digests.

- Return edge selected once from startup exit graph; no post-adoption rescan.
- Trigger resource and l3_1.lvl SHA-256 published in state.travel_reads.
- Existing open-page/staged/actual-read refusals and same-widget retry pass.
- Tests: c395 1 OK15.534s; OS child 1 OK24.826s; validator 0. PORT_ONLY.
<!-- /re-report -->
