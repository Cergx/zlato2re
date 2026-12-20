<!-- re-plan {"cycle_id":"RE-C599","revision":1,"status":"active","type":"offline PORT_ONLY calculated Journey interaction and travel","global_milestone":"G2","baseline_iteration":2723,"review_baseline":2723,"N":3,"latest_review":"reviews/review-RE-C598-r7.md","cycle_hard_max":10,"next_iteration":2724,"review_by_iteration":2726,"operator_loop_command_required":true,"night_window_hours":9,"started_utc":"2026-12-20T00:24:17Z","deadline_utc":"2026-12-20T09:24:17Z","session_path":"runs/night-autonomy-20261220/session.json","authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C599 r1/G2 — Choose a speaker on the map before walking

[Latest review](reviews/review-RE-C598-r7.md) · [Strategy](AUTONOMOUS_RE_GLOBAL_PLAN.md)

A player should be able to check whom a marker represents before moving.
In `--play l1_3` → **Open calculated journey (PORT_ONLY shared session)**,
right-click a speaker, read the selection and use **Go to selected actor**
when ready. Carry this through conversation, an explicit exit and another
conversation in the same Journey. Left-click still approaches directly.
This is not native input parity, a new travel edge or an RL_5 save import.

## Dependent work and acceptance

1. **Ship map selection with a consumer check.** `replay/input_play.py`:
   `prepare_journey_panel` draws actors from `session.speaker_rows()`;
   `journey_marker_select` currently rejects non-exits. Reuse its image
   offsets, `journey_map_marker_hit` icon/label priority and existing exit
   action. For a unique actor hit while stopped on a walking map, validate
   person ID **and** position against one current speaker-row read. Use
   that same set with `set_actor_choice` and `refresh_actor_selector`.
   Show the name and position, keep the full identity in the readonly
   selector and explain right-click versus Go in the map hint. No change
   to exit choice. Verify a real Kotar hit, repeat and explicit Go to the
   offered page. Observe the actual combo index/value and backing choice,
   not a success string alone. Selection alone must not plan, move, open,
   change progress, schedule work or call Take.
2. **Use the earned result on a different map.** In one fresh panel select
   `L1_3.P1_Kotar`, Go, observe page 16546 and use offered replies 13649,
   15021, 13699. Check the close, one 1019 bracelet, Kotar_povtor and
   Diary root 482. Right-click the `tg_exit_L1_2.scr` marker, verify its
   selector and unchanged location, then **Take selected exit**. Require
   L1_2 with no stale Kotar choice. Select `L0.P741_priest1` on that map,
   Go, observe arrival and page 5224, choose offered 568 and verify close.
   Compare earned owner records, committed values, quest requests and Diary
   at arrival and after the priest. No seeding, direct session actions,
   teleport substitute for Go or claim that Take walked. Use actual current
   offers; diagnose a changed source rather than forcing an expected page.
3. **Keep the choice safe.** Include a unique caption hit as well as an
   icon, a different prior selection, ambiguous overlap, open page, moving
   actor route and stale or unreadable speaker rows. Refuse without fallback
   movement or replacing either selector, the installed frame or session;
   do not cancel the original motion. For a one-shot `speaker_rows` read
   fault prove consumption, restore the exact reader and retry the same
   click. Go must revalidate before acting. Show a direct left-click actor
   approach still works and right-click exit still selects without travel.
   Keep nonwalking and other Viewer modes separate.

## Verification and recommendations

Use `tests/test_tk_journey_panel.py` actor markers and C310 as **route
references**, not permission to run desktop probes. Reuse the withdrawn
Tk approach in `tests/test_skirmish_viewer_path.py` with the production
Journey launcher, real current image, registered Tcl gestures, widget
commands and scheduled callbacks. Withdraw root and all children before
any update; prevent mapping, raising, focus, audio and dialogs. No idle
bypass or visible harness. Check unmapped windows and callback errors.
Retain input identities, geometry, event order, selected rows, pages,
progress and refusal/retry observations under `runs/`. Use targeted offline
checks only. Report what actually ran; hidden Tk is not screen verification.
Combine implementation and the joined proof; no separate starts for setup,
extra sizes or a battery. No wear, ownership, schema or planner expansion.

## Budget and stops

Baseline and review baseline **2723**, **N=3**, review by **2726**, hard
maximum ten unique starts including failures and interruptions. Not a quota.
After verified transition, STATE alignment, activation, C598 reporting and
live gates, begin 2724 before substantive work. Verify, retain evidence,
clean up, update STATE/NEXT, finish and commit locally per milestone. Fix
local harness issues and pivot within scope. Review at N or early only on
acceptance, material invalidation, required protected change or repeated
equivalent failures with no useful alternative. Respect STOP, pause,
ownership, pending workflow gates and immediate safety stops.

Read [session.json](runs/night-autonomy-20261220/session.json) every
continuation. Fixed **2026-12-20 00:24:17Z–09:24:17Z** includes reporting
and safe closeout; reserve time and never extend. Offline local port and
allowed read-only inputs only. No game, DXWnd, live processes, runtime
changes, visible windows, desktop input/capture, legacy access or push.
Protect immutable sources and unrelated edits. Never commit game data,
PNGs, dumps or saves.
