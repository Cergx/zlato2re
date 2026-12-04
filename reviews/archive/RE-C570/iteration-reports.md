<!-- re-reports {"cycle_id":"RE-C570","revision":1,"review_baseline":2670,"N":1,"execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C570_reverified_C566_build_fresh_slot1_pin_and_unattended_gates_pass","planned_game_sessions":1,"game_sessions_max":1,"stationary_hovers_max":1,"ordinary_shots_max":4,"friendly_turn_passes_max":1,"combat_reentries_max":1,"ilon_turns_max":1,"slot1_sha256":"52ab4d398e9826a368e36b9e652d3e32429f55598ff2a4a31e0d6bdcd2f5ca6b","next_iteration":2671,"review_by_iteration":2671,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false,"successor_execution_allowed":false} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2671, "iteration_id": "Iteration2671", "cycle_id": "RE-C570", "started_utc": "2026-12-04T02:41:48.429023+00:00"} -->

<!-- re-report {"iteration": 2671, "iteration_id": "Iteration2671", "cycle_id": "RE-C570", "outcome": "partial", "body_sha256": "d3cf87c2fb6e00e074404f02a06e4f85e3dc3ff8b0ebe9a647b80ce8ac3c6cd4"} -->
C570 r1/G3: first refusal before launch. The reused C566/C568 build has no independently validated active-turn gate for the managed hero. Exact C568 driver replay found combat AP bar at 0.564 s and flags 2114 at 2.252 s, yet its recorded `hero_turn.proven` is false. The shot AP helper returns the numeric window's center (389.0 px on the retained aim frame), not available AP versus cost. Neither observable can safely substitute for the missing admission.

Fresh authoritative `slot1.sav` and its disposable copy both verify `52ab4d398e9826a368e36b9e652d3e32429f55598ff2a4a31e0d6bdcd2f5ca6b`; source opened read-only, previous disposable slot retained with separate hash. Original C566 driver, observer and build-pin hashes match their evidence. Zero launches, input, hover or shots; no live separation, Ilon selection or same-call retaliation observation. No game/DxWnd/observer process or settings/HKCU mutation. No product change.

Control checkpoint 122.427 s after begin. Journal: primary 39 calls/3,928,462 tokens; opening strategist 21/1,790,313; positive provider assistant records, including cached tokens, excluding later work. Evidence: `evidence/product-iteration-2671.json`; copy manifest: `runs/iteration2671-c570/slot1-copy.json`. Close, report once, pause; no loop or retry.
<!-- /re-report -->
