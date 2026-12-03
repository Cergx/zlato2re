<!-- re-reports {"cycle_id":"RE-C550","revision":1,"review_baseline":2660,"N":1,"execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C548_retained_step_controls_and_exact_build_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2661,"review_by_iteration":2661,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"relaunch_allowed":false} -->

# Active autonomous RE iteration reports

RE-C550 r1/G3: baseline and review baseline 2660, N1 under hard max 10.
No starts or reports yet. Only start 2661 and at most one disposable session
are authorized this turn, with launch conditional on retained-frame checks,
exact-build preflight and live unattended gates. No retry, relaunch or
`/loop`. Review 2661 and verify one C550 result, then pause administratively.
C549's zero-start REPORTS are archived verbatim; no C549 reporter. C548 is
already acknowledged; no redispatch.

<!-- re-start {"iteration": 2661, "iteration_id": "Iteration2661", "cycle_id": "RE-C550", "started_utc": "2026-12-03T07:54:22.294305+00:00"} -->

<!-- re-report {"iteration": 2661, "iteration_id": "Iteration2661", "cycle_id": "RE-C550", "outcome": "failed", "body_sha256": "dfcf404f5874e7a749e07f229afe28a5056f5b396b3fb8cc4c8a9037c08354b0"} -->
C550/2661 failed. Offline menu/geometry/scan/combat, 11 controls and exact-build preflight passed. The retained C548 stop frame reaches ground evaluation while companion recognition stays rejected: hero (684,372) MAD 2.883, selected (560,440), unnamed-clothing gaps 34.0 and 44.9 against the retained 45 px clearance. Hidden/duplicate-hero, all-point occupied and margin-59 edge controls refuse.

One disposable launch used the proven picker path: game already foreground (HWND 1049680/PID 13692; 860.578 s idle), fresh 1024×768 ACCEPT, three slot1 menu clicks, no activation or assist. The run then crashed at loaded-scene confirmation with `NameError: name 'game_landmarks' is not defined`; the helper was removed with hover cleanup while still used. No structured first refusal, Space, combat admission, ground click, displacement, companion action or numeric AP was exercised.

Saves/base-work-backup and checked settings unchanged; scoped HKCU and independent process-exit verification passed. No hover, attack, turn pass, retry or relaunch. Session 49.78 s; token usage unavailable. Review, report, pause; no successor start or `/loop`.
<!-- /re-report -->
