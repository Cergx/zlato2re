<!-- re-reports {"cycle_id":"RE-C554","revision":1,"review_baseline":2662,"N":1,"execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C554_retained_C552_status_name_positive_and_nameless_refusal_and_exact_build_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2663,"review_by_iteration":2663,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2663, "iteration_id": "Iteration2663", "cycle_id": "RE-C554", "started_utc": "2026-12-03T19:45:12.930687+00:00"} -->

<!-- re-report {"iteration": 2663, "iteration_id": "Iteration2663", "cycle_id": "RE-C554", "outcome": "partial", "body_sha256": "503ca5b0baf05f50e86e3d34456ad840a91e69450396c3209bbda48e4a2ddd5a"} -->
C554/2663 partial. Offline status-line check passed: the Cergx line on the retained C552 post-step frame reads 568 dark pixels against 2 on nine no-name frames, threshold 100; text-vs-blank MAD 24.576 against change threshold 5.0. Same-driver hover replay passed with sticky, moved-companion and no-cue refusals; exact-build preflight passed.

One disposable launch: game already foreground (HWND 8717004/PID 3020; 720.172 s idle), fresh 1024×768 picker ACCEPT, scene landmarks [3.441,3.737,4.936], managed hero key 1/LIFE 80 confirmed loaded. One released Space: AP bar at 0.563 s, same hero 66→2114 at 2.267 s; combat confirmed, hero turn not proven. Three menu clicks only.

Hover refused before any cursor gesture: the companion mask saw 0/1/0 pink pixels inside its search box on three fresh frames, while her visible blouse holds 166-173 pink pixels at y 291-337, above the box top y=330. The formation placed her ~90px higher than calibration; the cluster is stable, so this is detector coverage, not motion. No hover, ground control, name reading or clicks. Status line reads blank baseline (2) on all refusal frames.

Saves/base-work-backup and checked settings unchanged; scoped HKCU and independent process-exit verification passed. No attacks, retries or relaunch. Session 86.45 s; token usage unavailable. Review, report, pause; no successor start or `/loop`.
<!-- /re-report -->
