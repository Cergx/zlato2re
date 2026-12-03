<!-- re-reports {"cycle_id":"RE-C556","revision":1,"review_baseline":2663,"N":1,"execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C556_same_driver_two_positions_absent_ambiguous_offline_and_exact_build_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2664,"review_by_iteration":2664,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2664, "iteration_id": "Iteration2664", "cycle_id": "RE-C556", "started_utc": "2026-12-03T20:39:18.143126+00:00"} -->

<!-- re-report {"iteration": 2664, "iteration_id": "Iteration2664", "cycle_id": "RE-C556", "outcome": "partial", "body_sha256": "7d510c2ee95aebcc74d527e81f2f41c4ba792648acabcfe4f7c81f186611b6a0"} -->
C556/2664 partial. Offline game-area search passed: the real driver finds one accepted cluster on the C552 placement (668,394) and the C554 placement (681,305), zero on the menu frame and two on the synthetic double frame; same count/span/skirt gates, no widening. Hover replay passed with five refusals; exact-build preflight passed.

One disposable launch: game already foreground (HWND 19662740/PID 15900; 708.641 s idle), fresh 1024×768 picker ACCEPT, scene landmarks [3.441,3.737,4.956], managed hero key 1/LIFE 80 confirmed loaded. One released Space: AP bar at 0.576 s, same hero 66→2114 at 2.293 s; combat confirmed, hero turn not proven. Three menu clicks only.

Hover refused before any cursor gesture: the visible blouse carries 127-143 pink pixels with 600+ skirt pixels, but its vertical span runs 28-48px across the two fresh frames against the retained 26px shape limit. Same failure class as the C548 span refusal; the shape gate does not transfer across poses. No hover, name reading, ground control or clicks; no identity claim of any kind.

Saves/base-work-backup and checked settings unchanged; scoped HKCU and independent process-exit verification passed. No attacks, actor clicks, retries or relaunch. Session 85.61 s; token usage unavailable. Review, report, pause; no successor start or `/loop`.
<!-- /re-report -->
