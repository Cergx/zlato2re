<!-- re-reports {"cycle_id":"RE-C560","revision":1,"review_baseline":2665,"N":1,"execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C560_same_driver_offline_qualification_exact_build_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2666,"review_by_iteration":2666,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2666, "iteration_id": "Iteration2666", "cycle_id": "RE-C560", "started_utc": "2026-12-03T21:53:06.862234+00:00"} -->

<!-- re-report {"iteration": 2666, "iteration_id": "Iteration2666", "cycle_id": "RE-C560", "outcome": "failed", "body_sha256": "28c35b82b44687fda3c7736c3feeadc8045bd9797ead6801704e06bc72bedf61"} -->
C560/2666 failed on a harness defect; no game evidence beyond load and combat. Offline memory-snapshot parsing, hover replay with nine refusals and exact-build preflight passed.

One disposable launch: game already foreground (HWND 9503748/PID 22728; 882.141 s idle), fresh 1024×768 picker ACCEPT, scene landmarks [2.763,3.179,4.198], managed hero key 1/LIFE 80 confirmed loaded with Server companions key2/life44 and key3/life99. One released Space: AP bar at 0.567 s, same hero 66→2114 at 2.252 s; combat confirmed, hero turn not proven. Three menu clicks only.

Memory hover refused before any cursor gesture: `Zemfira record not unique: 0`. Cause is my added exact-name predicate with the Latin transliteration `Zemfira`, while the live CP1251 region decodes to Cyrillic `Земфира` (896/901). The offline fixture encoded the same Latin string, so the qualifier could not catch it. The companion is visible in the refusal frame and Server key2 is present, so the record existed. Secondary gap: the live census was not persisted on this path, so attribution rests on constant inspection. No point computed, no hover, no clicks; no identity or projection claim of any kind.

Saves/base-work-backup and checked settings unchanged; scoped HKCU and independent process-exit verification passed. No attacks, actor clicks, retries or relaunch. Session 65.75 s; token usage unavailable. Review, report, pause; no successor start or `/loop`.
<!-- /re-report -->
