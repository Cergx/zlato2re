<!-- re-reports {"cycle_id":"RE-C568","revision":1,"review_baseline":2669,"N":1,"execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C568_reverified_C566_build_and_unattended_gates_pass_for_disposable_slot1","planned_game_sessions":1,"game_sessions_max":1,"ordinary_shots_max":4,"friendly_turn_passes_max":1,"combat_reentries_max":1,"ilon_turns_max":1,"next_iteration":2670,"review_by_iteration":2670,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2670, "iteration_id": "Iteration2670", "cycle_id": "RE-C568", "started_utc": "2026-12-04T01:53:13.943940+00:00"} -->

<!-- re-report {"iteration": 2670, "iteration_id": "Iteration2670", "cycle_id": "RE-C568", "outcome": "partial", "body_sha256": "3c9224a97e8733bb65d8309da89f54014fb264a8e583cb2d6a11581c77abcecf"} -->
# RE-C568/2670: retaliation session refused at the aim gate (partial)

One authorized launch, consumed. Combat entered, observer READY, Ilon
identified by live record; the first shot was refused before any click
because the key-under-cursor gate read null.

Pre-launch: no foreign runtime remained (nothing to close under the new
permission); input idle 660 s+ stable; slot1 pin matched. One drive
invocation refused before process creation on a self-inflicted pin defect
(preflight run inside `tee offline.log`, so the pinned log digest missed
its own last line); re-pinning standalone matched (`bda534c2…`), 0 launches
consumed. Build reused from C566 with C568/2670 gates, battery green
(observer 12/12, strike 24/24), pins at HEAD `779adda6f`.

Live (dxwnd 5668, game 22932, idle 713 s): slot1 loaded (hero 80, Zemfira 44,
Ilon 99, flags 66); Space entered combat (bar 0.564 s, 2114 at 2.252 s);
worn recorded; observer READY on source row Ilon 274118032 / watch row hero
68309656. Shot 1: Ilon join unique (Client ID3 278461176 «Илон», Server key3
life 99), static at pos (882,706) grid (73,78) across compute and aim; AP
window read; anchor (706,412) frame-verified on his armored sprite; cursor
landed exactly. But `owner+0x418` read 0x0/[] on both the aim snapshot and
the dedicated hit read, so the driver refused the click. Motion disproven
(identical pos/grid); the point is on-sprite. Root cause unproven: the aim
path reads hit immediately after a fast place with no dwell, unlike the 8 s
C562 hover that latched — settle time or an unmodeled latch condition.
0 actor clicks, 0 shots, 0 observer calls.

Cleanup: no errors, no remaining processes, saves/settings/HKCU untouched,
no intervention. Outcome: partial. Next authorized work needs a bounded
cycle; the aim gate wants a dwell-then-reread with a motion re-gate.
<!-- /re-report -->
