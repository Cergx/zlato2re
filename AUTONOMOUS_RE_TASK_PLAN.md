<!-- re-plan {"cycle_id":"RE-C599","revision":3,"status":"active","type":"offline PORT_ONLY calculated Journey interaction and travel","global_milestone":"G2","baseline_iteration":2723,"review_baseline":2729,"N":2,"latest_review":"reviews/review-RE-C599-r3.md","decision":"revise_approach","cycle_hard_max":10,"next_iteration":2730,"review_by_iteration":2731,"operator_loop_command_required":true,"night_window_hours":9,"started_utc":"2026-12-20T00:24:17Z","deadline_utc":"2026-12-20T09:24:17Z","session_path":"runs/night-autonomy-20261220/session.json","authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C599 r3/G2 — Keep the chosen walk and the earned reward

[Interval review](reviews/review-RE-C599-r3.md) · [r2 plan](reviews/archive/RE-C599/task-plan-r2.md) · [Disposition](reviews/archive/RE-C599/revision-r2-to-r3.json)

**revise_approach · same cycle, partial.** In the offline calculated Journey
a player can select a speaker, earn Kotar's bracelet, take the exit and
reach the priest. A second selection is refused during motion. Show that
the original walk actually survives that click and that the reward and
Diary survive the conversation. Use the existing map route, not another
search for exit coordinates or a combo-only demonstration.

## In order

1. **Correct the 2729 snapshot claim first.** The withdrawn RL_5 test
   proves Training entry/exit, reopened counts and worn value equality.
   Its backpack comparison precedes Training. In `tests/test_training_tryon.py`
   at 1280×720 and 1440×1040 retain the complete ordered backpack tuple and
   the original worn records from the loaded pre-Training session. After
   Training is switched off, reopen through the viewer. Before any removal,
   compare all 124 backpack records to that earlier tuple, not just the new
   session's wallet. Check all ten worn values and each record's identity
   against the retained objects, not a separately parsed fixture or a list
   container. Trace `open_try_on` → `TryOnSession` if identity differs;
   distinguish reloading from mutation and report only what is observed.
   Keep the head-removal 9/125 control, fresh session, unchanged save and
   callback checks. Correct the overclaim explicitly without rewriting
   2729. No completed turn, victory, defeat, live gear or Journey transfer
   follows from this check. It cannot satisfy G2.

2. **Join selection, refusal and arrival in one fresh production Journey.**
   Reuse `tests/test_journey_actor_marker.py` and the [route](runs/journey-map-acceptance/manifest.json)
   and [safety observations](runs/journey-map-acceptance/safety.json).
   In `--play l1_3` open the calculated shared session. Use installed
   markers, current image offsets, unambiguous hits and registered bindings.
   Retain r2's selection-only, repeat, row validation, overlap, open-page,
   stale/read-fault refusal and recovery controls. Distinguish injected
   faults from real hits. Neither selection nor refusal may cause travel.

   - Select `L1_3.P1_Kotar` by right-click, Go to 16546, use live offers
     13649 → 12711, 15021 → 15151, 13699 → closed. Check Inventory and
     Journal against the earned result. Select `tg_exit_L1_2.scr` on the
     map; only **Take selected exit** travels to L1_2 (3714,463). Select
     the exposed `L0.P741_priest1` caption and Go.
   - During MOVING right-click a **different**, demonstrably selectable
     actor. Compare immediately across the registered gesture **before**
     pumping Tk (`_send_image` currently calls `root.update()`). Require
     the specific refusal, same installed session and motion object, same
     target, index, state and nonempty `after_id` with the same live Tcl
     `after info` callback registration. Freeze values independently:
     both backing choices including positions/exit identity, both combo
     indices and full displayed rows, installed frame/image, walker and
     page. Mutable aliases or an unchanged token alone are insufficient.
   - Now let that same scheduled walk progress and reach the priest,
     open 5224 and close via offered reply 568. Compare full earned state
     from farewell at exit arrival, across refusal and after close:
     owner records (812 ×1000, 1019 ×1), script owners, party, committed
     overrides including `Kotar_povtor=1`, ordered quest requests, calculated
     Diary including root 482, pending entries and **actual ordered Diary
     rows**, not `freeze()`'s count. Require present fields; walker and
     page change along the route. As a separate control, direct left-click
     on an actor must still initiate the approach and reach its page
     without Go. No seeded reward, forced page, direct session action,
     teleport or manual callback in place of the scheduled walk.

## Verification and limits

Only fix an observed defect on these paths; pair it with the failing
consumer observation and a passing regression. Otherwise report acceptance
or the precise gap, not new gameplay. Use focused withdrawn checks, not a
full viewer battery. Keep root and children unmapped before updates, no
raise, focus, dialogs, audio, desktop probe or gate bypass. Require no
callback errors. Retain source identities, event order, observations and
checks under `runs/`; distinguish skips, hidden Tk and native evidence.
No native parity, schema, planner, wear or saved-detail expansion.

[C8](runs/night-autonomy-20261220/queue.md) stays parked. The viewer omits
`idle_roll`; after more than three idle wraps with `ANIM_IDLE_FUN` decoded,
the presentation guard requires a draw. No invented RNG, suppressed error
or long-turn acceptance without a sourced Client draw.

## Accounting and authorization

Cycle baseline **2723**, review baseline **2729**, **N=2**, review by
**2731**. Six of ten starts retained: 2724 research-only, 2725 recorded
late, 2725–2729 reported completed. No unfinished start. The review proposed
one joined pass; allow two starts to correct the separate snapshot claim
first and keep the timer-sensitive Journey check together. Not a quota.
Failures and interruptions count. No starts for setup or a battery.

The [night window](runs/night-autonomy-20261220/session.json) ended at
**2026-12-20 09:24:17Z** including closeout. This revision does not extend
it or start work. Only under valid continuation authority, after verified
revision, STATE alignment and live gates, record `begin` for 2730 before
substantive work. Verify, retain evidence, clean up, update STATE/NEXT,
finish and commit locally per milestone. Repair local harness issues in
scope. Review at N or early on acceptance, material invalidation, required
protected change or repeated equivalent failures without a useful alternative.
Respect STOP, pause, ownership, pending gates and immediate safety stops.

Offline PORT_ONLY. No game, DXWnd, runtime changes, visible windows, desktop
input/capture, legacy access or push. Protect immutable sources and unrelated
edits. Never commit game data, PNGs, dumps or saves.
