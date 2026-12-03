<!-- re-reports {"cycle_id":"RE-C532","revision":1,"review_baseline":2651,"N":1,"execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"safe_input_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2652,"review_by_iteration":2652,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C532 r1/G3: bounded unattended native input. Both baselines 2651;
N1, only authorized iteration and review deadline 2652, at most one
unattended disposable session, no carry-over. No starts or reports yet.
C531 was superseded before iteration and has no reporter; C530 is already
acknowledged. After the C532 review, activate paused C533, acknowledge one
C532 result and stay paused. No attack, damage capture, retry or `/loop`.

<!-- re-start {"iteration": 2652, "iteration_id": "Iteration2652", "cycle_id": "RE-C532", "started_utc": "2026-12-02T23:28:57.197247+00:00"} -->

<!-- re-report {"iteration": 2652, "iteration_id": "Iteration2652", "cycle_id": "RE-C532", "outcome": "partial", "body_sha256": "a7610b2ea42a7aac1928e6b234f33f3ed0e3410d56c2994da5182744cda85def"} -->
C532/2652 partial, sole launch. Shared native hover/single-click use exact absolute points, no corner reset, optional bounded from-current sweep, and guarded release. Corrected Win32 keyboard/mouse hook structure fields (physical activity otherwise misclassified). 26 foreground-free controls green. Actual menu: direct click client (770,235)/screen (778,266) opened Load; monotone six-point sweep from there and one click at (210,222)/(218,253) moved the green selection to slot1 and changed its preview. No load-confirm click: the runner's targeted capture was shifted left 8/up 31, so row means 108.78/107.60 refused. Offline reindex gives 131.36/142.63, but the old mean threshold also admits the pre-selection frame; a separate outline predicate discriminates [298,0] -> [0,298]. HUD hover/camera, Journal J and Space were never reached; no key, actor click, attack or damage capture. Future moving click requires the fresh game hit pointer at Client owner+0x418 matched to a unique Client entity/Server actor in the same scene, then a no-move click. Source/base/working slot hashes and save census unchanged. Immediate teardown listed a terminating game PID; later inventory empty. HKCU restoration skipped at that census; preimage not retained. No retry or /loop. Review and paused C533 next.
<!-- /re-report -->
