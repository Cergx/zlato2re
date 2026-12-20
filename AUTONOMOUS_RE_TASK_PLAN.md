<!-- re-plan {"cycle_id":"RE-C599","revision":2,"status":"active","type":"offline PORT_ONLY calculated Journey interaction and travel","global_milestone":"G2","baseline_iteration":2723,"review_baseline":2726,"N":3,"latest_review":"reviews/review-RE-C599-r2.md","cycle_hard_max":10,"next_iteration":2727,"review_by_iteration":2729,"operator_loop_command_required":true,"night_window_hours":9,"started_utc":"2026-12-20T00:24:17Z","deadline_utc":"2026-12-20T09:24:17Z","session_path":"runs/night-autonomy-20261220/session.json","authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C599 r2/G2 — Choose a speaker on the map before walking

[Interval review](reviews/review-RE-C599-r2.md) · [Strategy](AUTONOMOUS_RE_GLOBAL_PLAN.md) · [r1](reviews/archive/RE-C599/task-plan-r1.md)

**extend_budget.** Finish the same calculated Journey interaction in
`--play l1_3` → **Open calculated journey (PORT_ONLY shared session)**.
A player can inspect a speaker before committing to Go, keep control of an
active walk and carry Kotar's reward to the next conversation. The Kotar
icon and a combo-based route work. Do not substitute those observations for
map selection, refusal safety or earned-state continuity.

## Dependent work and consumer acceptance

1. **Keep the chosen destination during motion.** In the withdrawn
   `tests/test_journey_actor_marker.py` launcher observe the actual session,
   panel and scheduled motion. While walking to the priest, right-click a
   different, otherwise selectable actor. Exercise the current behavior
   before fixing any defect in `replay/input_play.py:journey_marker_select`.
   Require a refusal, unchanged choices and original motion/token/timer at
   the click, then actual progress and arrival at the original page. Do not
   alter left-click retargeting. Make the persistent map hint explain actor
   selection vs Go, direct left-click and exit selection vs Take. Verify
   its widget text. Reconcile C327's obsolete priest-caption refusal and
   artifact with the actual new behavior, preserving its other controls.
2. **Join the map actions and reward in one fresh panel.** Use current
   `journey_markers`, image offsets and exposed pixels. From a different
   choice right-click the `L1_3.P1_Kotar` icon and repeat. Match the exact
   backing ID/position, name, readonly combo index and full displayed row
   against the current speaker source. One `speaker_rows()` read validates
   ID **and** position and supplies refresh. Keep the exit choice. Selection
   alone must not plan, move, schedule, open, Take or change progress.
   Go must revalidate. Require page 16546, offered keys 13649, 15021, 13699
   by their live button indices, intermediate 12711/15151 and closed view.
   Check one bracelet 1019, `Kotar_povtor=1` and Diary root 482. Freeze the
   owner records, committed overrides, ordered quest requests, calculated
   Diary and rows from the installed session; require the fields to exist.

   Right-click `tg_exit_L1_2.scr` on the map. Join the live exit row,
   backing choice and displayed selection; no travel or motion until
   **Take selected exit**. Require L1_2 (3714,463), no stale Kotar choice.
   Right-click a unique `L0.P741_priest1` caption outside all icons,
   verify the new selection, then Go. Observe steps, arrival, page 5224,
   offered 568 and close. Compare the frozen earned fields at L1_2 arrival
   and after the priest, not walker equality. Take is not a walk. No seeding,
   direct session actions, forced pages or teleport substitute for Go.
3. **Prove safe recovery through the same controls.** Cover open page,
   ambiguous overlap (icons outrank captions), stale ID/position, unreadable
   rows and a stale choice at Go. Establish a valid different choice first.
   Require the intended refusal, no fallback movement and preservation of
   both selectors, backing choices, installed frame, page, session and
   progress. For a one-shot `speaker_rows` fault observe the consumed call,
   restore the exact reader and retry the same click successfully. Prove a
   direct left-click actor approach still works. Keep nonwalking and other
   Viewer modes separate. Label injected controls separately from real hits.

## Verification and recommendations

Use `tests/test_tk_journey_panel.py` actor markers, C310 and C327 as source
references only. Reuse the production launcher, registered Tcl gestures,
widget commands, actual offers and scheduled callbacks. A passive observer
may retain the real session; no replacement model. Withdraw root and all
children before any update; prevent mapping, raising, focus, audio and
dialogs. Assert unmapped windows and no callback errors. No desktop probe or
idle bypass. Retain source identities, geometry, event order, selected rows,
progress and refusal/retry observations under `runs/`. Use targeted offline
checks; distinguish skips and hidden Tk from screen verification. Combine
fixes with observing regressions. No separate starts for setup, field counts,
extra sizes or a battery. No native parity, new travel edge, RL_5 transfer,
wear, ownership, schema or planner expansion.

## Budget and stops

Cycle baseline **2723**, review baseline **2726**, **N=3**, review by
**2729**. Retain 2724 research-only and 2725–26 completed (2725 recorded
late). Three of ten unique starts used; failures and interruptions count.
Not a quota. After verified revision, STATE alignment and live gates record
`begin` for 2727 **before** substantive work. Verify, retain evidence, clean
up, update STATE/NEXT, finish and commit locally per milestone. Repair local
harness issues or pivot within scope. Review at N or early only on acceptance,
material invalidation, required protected change or repeated equivalent
failures without a useful alternative. Respect STOP, pause, ownership,
pending workflow gates and immediate safety stops.

Read [session.json](runs/night-autonomy-20261220/session.json) every
continuation. Fixed **2026-12-20 00:24:17Z–09:24:17Z** includes reporting
and safe closeout; reserve time and never extend. Offline local port and
allowed read-only inputs only. No game, DXWnd, live processes, runtime
changes, visible windows, desktop input/capture, legacy access or push.
Protect immutable sources and unrelated edits. Never commit game data,
PNGs, dumps or saves.
