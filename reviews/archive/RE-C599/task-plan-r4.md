<!-- re-plan {"cycle_id":"RE-C599","revision":4,"status":"active","type":"offline PORT_ONLY calculated Journey interaction and travel","global_milestone":"G2","baseline_iteration":2723,"review_baseline":2731,"N":2,"latest_review":"reviews/review-RE-C599-r4.md","decision":"extend_budget","cycle_hard_max":10,"next_iteration":2732,"review_by_iteration":2733,"operator_loop_command_required":true,"night_window_hours":9,"started_utc":"2026-12-20T00:24:17Z","deadline_utc":"2026-12-20T09:24:17Z","session_path":"runs/night-autonomy-20261220/session.json","authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C599 r4/G2 — Reach the priest on the original walk

[Interval review](reviews/review-RE-C599-r4.md) · [r3 plan](reviews/archive/RE-C599/task-plan-r3.md) · [Disposition](reviews/archive/RE-C599/revision-r3-to-r4.json)

**extend_budget · same cycle, partial.** A player can select a speaker,
earn Kotar's bracelet, travel and reach the priest. Does the original walk
finish after a refused selection, with the reward and Diary intact?
2731 captured an immediate refusal but issued Go again before arrival.
Both Diary samples labelled farewell and arrival followed travel.
2730 settled the separate post-Training record comparison; do not repeat it.

## One joined acceptance in withdrawn Tk

Reuse `tests/test_journey_actor_marker.py`, the [map route](runs/journey-map-acceptance/manifest.json)
and [safety controls](runs/journey-map-acceptance/safety.json). Use production
bindings and commands, current marker geometry and unambiguous hits. Keep
selection-only, repeat, row validation, overlap, open-page, stale/read-fault
and recovery checks. Distinguish injected faults from genuine map hits.

1. In a fresh calculated `--play l1_3` Journey, right-click `L1_3.P1_Kotar`,
   Go to 16546 and choose offered replies 13649 → 12711, 15021 → 15151,
   13699 → closed. Check Inventory and Journal. **Before exit selection**
   capture the earned state. Select `tg_exit_L1_2.scr` on the map without
   travelling; only Take selected exit moves to L1_2 (3714,463). Sample
   again there. Prove a different actor is selectable while idle, then
   select `L0.P741_priest1` by caption and press Go once.
2. While MOVING, right-click that other actor. Require the active-route
   refusal. Without pumping Tk across the gesture, re-read the installed
   session and motion, not cached arguments. Require the same objects and
   independently freeze target, position, state, index, walker, page, both
   backing choices including exit identity, both combo indices and displayed
   rows, installed frame/image and live timer registration. Only the refusal
   feedback should change. Keep the same-priest left-click refusal distinct.
3. **No further selection or Go.** Let Tk drive that very motion to REACHED
   and page 5224. Check Tcl `after info` for its scheduled ID on each side
   of refusal and across actual firings. Trace the consumed ID, index,
   planned chunk, step events and walker coordinates. Each nonterminal tick
   must retire its ID and leave one live successor for that walk; arrival
   leaves none. Sample after real progress while still moving and at priest
   arrival. Require only reply 568, invoke it and assert the page closed.
   A stored `after_id`, null `token`, page number or count alone proves
   neither registration nor continuity.

At farewell, map arrival, both sides of refusal, mid-walk, priest open and
confirmed close compare independent snapshots of the full owner records
(812 ×1000, 1019 ×1), script owners, party, committed overrides including
`Kotar_povtor=1`, ordered quest requests, Diary roots including 482, pending
entries and actual ordered rows including descriptions and dates. Require
fields to exist. Check earned data survives; show any travel-related additions
at their first observed checkpoint rather than assuming or discarding them.

## Separate controls on the same earned route

- While a fresh priest approach is MOVING, invoke **Go again** without
  changing selection. Follow `journey_go_selected_actor` through
  `journey_actor_approach` and `journey_publish_motion` in `replay/input_play.py`.
  Pin the observed behavior in a regression, not an assertion accepting
  either result. Refusal must preserve the original walk and registration.
  For deliberate replacement, the old motion object is the callback token:
  require STOPPED/retargeted, cleared ID, old Tcl registration gone and no
  later steps from it. Trace the sole replacement from the current position
  across firings, with no duplicate steps or double open. Compare earned and
  Diary snapshots across Go and through 5224/568 and confirmed close.
- From idle at **nonzero distance**, direct left-click on the priest must
  start and complete the scheduled approach without Go. Check the same
  page, reply, close and earned state. Reopening from the endpoint is not
  this control. Neither control substitutes for the uninterrupted run.

Fix only a demonstrated product defect, with a failing consumer observation
and passing regression. Otherwise report verification or the exact gap, not
new gameplay. No seeded reward, teleport, direct session action, forced page
or manual tick. Keep focused checks, source identities, event order and
observations under `runs/`. Require no callback errors; report skips honestly.
No native parity, schema, planner, wear or saved-detail expansion.
[C8](runs/night-autonomy-20261220/queue.md#L52) stays parked without a sourced
Client idle draw. Do not invent a roll or suppress the presentation error.

## Accounting and boundaries

Baseline **2723**, review baseline **2731**, **N=2**, review by **2733**.
Eight of ten starts retained: 2724 research-only; 2725, 2726, 2727, 2728,
2729, 2730 and 2731 reported completed. 2725 and 2731 were recorded late;
count each once. No failed, interrupted or unfinished starts. The last two
slots are a ceiling, not a quota. Aim for one joined repair. Review early
on acceptance, material invalidation, required protected change or repeated
equivalent failures without a useful alternative. At ten starts close
honestly, even if partial. No extension by renaming or resetting reports.

The [night window](runs/night-autonomy-20261220/session.json) ended at
2026-12-20 09:24:17Z. This revision neither extends it nor starts work.
Under valid continuation authority only, after verified revision, STATE
alignment and live gates, record `begin` for 2732 **before** substantive
work. Fix local harness issues in scope. Verify, retain evidence, clean up,
update STATE/NEXT, finish and commit locally per milestone. Failures and
interruptions count. Respect STOP, pause, ownership and immediate safety stops.

Offline PORT_ONLY. Keep root and children withdrawn before updates; no
raise, focus, dialogs, audio, desktop probes or gate bypass. No game, DXWnd,
runtime changes, visible windows, desktop input/capture, legacy access or
push. Protect immutable sources and unrelated edits. Never commit game data,
PNGs, dumps or saves.
