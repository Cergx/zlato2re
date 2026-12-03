<!-- re-reports {"cycle_id":"RE-C552","revision":1,"review_baseline":2661,"N":1,"execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C552_same_driver_retained_scene_positive_and_wrong_scene_pre_Space_refusal_and_exact_build_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2662,"review_by_iteration":2662,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false} -->

# Active autonomous RE iteration reports

RE-C552 r1/G3: both baselines 2661, N1. Only 2662 and at most one
conditional disposable session are already authorized in this turn.
No retry, relaunch or `/loop`. Review and one C552 result, then pause.
The inactive C551 plan and REPORTS are archived byte-for-byte; no C551
reporter. C550 is already acknowledged; no redispatch.

<!-- re-start {"iteration": 2662, "iteration_id": "Iteration2662", "cycle_id": "RE-C552", "started_utc": "2026-12-03T18:30:31.368509+00:00"} -->

<!-- re-report {"iteration": 2662, "iteration_id": "Iteration2662", "cycle_id": "RE-C552", "outcome": "partial", "body_sha256": "ab2b25fc496c2616e73ca195bbe26dc3c4dd45d0a60734f35f72667e17d60e3e"} -->
C552/2662 partial. Offline same-driver replay passed: the exact observation function ran foreground-free from load confirmation to a written step result, and the wrong-scene frame refused before Space with zero inputs. Exact-build preflight passed.

One disposable launch: game already foreground (HWND 2295872/PID 22856; 820.345 s idle), fresh 1024×768 picker ACCEPT, scene landmarks [2.856,3.379,4.495], managed hero key 1/LIFE 80 confirmed loaded. One released Space: AP bar at 0.566 s, same hero 66→2114 at 2.266 s; combat confirmed, hero turn not proven. Ground point (590,450) accepted with 45.0 px box clearance and 54.0 px clothing clearance; one click delivered.

Settle refused the predeclared identity predicate: anchor tracked to stable (564,381) over 16/18 samples, distance 120.337, progress 119.63, landmarks 0.0, same managed actor — but destination mark best 25.383 exceeded limit 19 because the moved sprite carries the game's green selection highlight. No step claimed. Numeric AP read separately in retained crops: 38 before, 23 after, spend 15.

Saves/base-work-backup and checked settings unchanged; scoped HKCU and independent process-exit verification passed. No hover, attack, turn pass, retry or relaunch. Session 81.92 s; token usage unavailable. Review, report, pause; no successor start or `/loop`.
<!-- /re-report -->
