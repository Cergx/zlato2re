<!-- re-reports {"cycle_id":"RE-C564","revision":1,"review_baseline":2667,"N":1,"execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C564_exact_driver_peaceful_motion_replay_and_refusal_controls_pass_exact_build_preflight_and_live_unattended_gates","planned_game_sessions":1,"authorized_space_events":0,"next_iteration":2668,"review_by_iteration":2668,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2668, "iteration_id": "Iteration2668", "cycle_id": "RE-C564", "started_utc": "2026-12-03T23:53:54.685147+00:00"} -->

<!-- re-report {"iteration": 2668, "iteration_id": "Iteration2668", "cycle_id": "RE-C564", "outcome": "partial", "body_sha256": "eea58fa0985c9964401096ffe1ff190ba54f564eec5dabfe8ce4ae9dce716d3e"} -->
C564/2668 partial. The peaceful movement-window branch executed per spec; the hover went unverified because she walked again across it.

Offline: ID-first join, grid in the settle comparison, peaceful load replay with an AP-bar refusal, and movement-window hover replay with sixteen refusals on the C562 retained control; exact-build preflight PASS. Zero Space in the live path proven statically.

One disposable launch: game already foreground (HWND 24642500/PID 21604; 1041.578 s idle), fresh 1024×768 picker ACCEPT, scene landmarks [2.921,3.46,4.646], managed hero key 1/LIFE80 with flags 66 and no AP bar; no keys sent at all. Three menu clicks only. Settle at ID2 pos (846,733); watch round one moved to (909,763), so (670,439) was dropped and (733,469) computed and recorded with no correction. The fresh frame shows her feet exactly at the computed point. One direct hover landed; the confirm read showed (762,751), so the dedicated motion refusal fired: target moved during hover, ~147px across the 8s hold. Grid floor(/12,/9) holds on all samples; camera and viewport constant.

Point, frame and both positions saved; no coordinate search, actor clicks, attacks or relaunch. Saves/base-work-backup and checked settings unchanged; scoped HKCU and independent process-exit verification passed. Session 68.98 s; token usage unavailable. Review, report, pause; no successor start or `/loop`.
<!-- /re-report -->
