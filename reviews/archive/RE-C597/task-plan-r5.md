<!-- re-plan {"cycle_id":"RE-C597","revision":5,"status":"active","type":"offline PORT_ONLY combat presentation and control continuity","global_milestone":"G6","baseline_iteration":2704,"review_baseline":2712,"N":2,"latest_review":"reviews/review-RE-C597-r5.md","cycle_hard_max":10,"next_iteration":2713,"review_by_iteration":2714,"operator_loop_command_required":true,"night_window_hours":9,"started_utc":"2026-12-20T00:24:17Z","deadline_utc":"2026-12-20T09:24:17Z","session_path":"runs/night-autonomy-20261220/session.json","authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C597 r5/G6 — RL_5: keep the combat result readable through refused input

**Same outcome, final interval.** From a real shot, tell who acted, what
happened and whether to wait, act or restart without hover or scrolling.
On victory or defeat, see the last reaction before the pre-training state
returns exactly once. Start another battle and execute an order in that
same Viewer. This is PORT_ONLY, not native parity or persistent progression.
[Latest review](reviews/review-RE-C597-r5.md) accepts one automatic restore
and fresh command admission on both routes, **not** uninterrupted feedback.
The [r4 acceptance criteria](reviews/archive/RE-C597/task-plan-r4.md) stand.
Reuse existing evidence for unchanged behavior; do not repeat broad setup.

## Dependent work and reuse

1. Preserve both reviewed `hero-death-hold-*.json` files under a distinct
   `runs/night-autonomy-20261220/` path before the writer runs again. In
   `tests/test_skirmish_viewer_path.py:test_hero_death_holds_the_cast`
   (walk and three End turns), observe the compact label **before and after**
   each click and through the next tick at +10, +400 and +790 ms. Show the
   pre-fix failure on the real label, not `npc_attack_line` or the hint.
   At LIFE 0 the player must see who went down and that play is ending,
   never a promise of another turn. Separate an actual refused command
   from an intercepted HUD pixel. Exercise Attack and End turn too.
2. Follow `replay/input_play.py` bindings and `movement_tick` through
   `SkirmishUI` shot and NPC ticks, `finish`, `_end_training` and
   `_restore_training_snapshot`. Compare the installed image and compact
   bar with executed events, `turn_order`, pending work and actual command
   guards. Keep result and input availability readable together even on a
   busy attempt. Distinguish queued reply, executing actor and handback;
   preserve details and refusals. Repair the shared publication point, not
   individual buttons. Trace `_attack_stage_line`, `_busy`, `_show` and
   the hero presentation, including its initial publication. Keep the
   result and refusal together during the hold; clear them at the actual
   change of phase. Do not mask an actionable refusal outside a hold.
   No extra roll, spend, replay, journal entry or turn loop. Preserve
   `_cycle_turns_steps`, the clock and synchronous API.
3. Count actual restores passively at the consumed callable, with the
   captured snapshot and before/after state. Check Ilon's death through
   1020–1360 ms and the hero's 800 ms lethal result hold against installed
   frames, not wall-clock timing. At OFF compare cast/index, battle,
   cell/float, route, heading, combat pools, occupancy and control with
   pre-ON values. After late ticks require no second restore or old action.
   On ON reacquire `ui.state['skirmish']`; never use the prior `sk` for the
   restart record. Show fresh round, pools, ammo and positions, then join
   one completed legal order and its debit to that new battle and display.
   Extend defeat beyond `fresh_command`; assert the new round on both
   paths. Reuse `_victory_route` (three, three, two attacks with End turns
   between); check the held result under input, not just OFF. Record AP
   immediately before the lethal shot. If not 12, try a changed legal sequence
   for that intersection; report it unverified if unavailable. Never seed
   AP, LIFE, rolls or outcomes.

## Observable consumer acceptance

Use `_hidden_run`, the admitted RL5_SAVE (`a52e…`, not `52ab…`), `--play rl_5`,
`--training-mode full` or its six explicit flags and Training ON. Drive the
withdrawn production Tk Viewer at **1280×720 and 1440×1040** via registered
Tcl bindings, real widget commands and the scheduler, not controller calls.

- Walk via (69,86), (66,86), (77,85). At arrival verify 12 AP and the legal
  target, range/LOS, ammo and cost. Compare Attack and visible-body LMB on
  equivalent starts at both sizes; vary preview independently of input.
  Observe one spend to AP 0, ammo 729→728, Ilon LIFE 99→79, no ground fallback,
  shooter and target reaction **before** the reply. Require the reaction for
  this hit and both executed reply hits (24, 18) before checking labels.
  Check the actual result even without Motion. No forecast as fact.
- At handover, each executed approach step, decision, result and handback,
  join installed PhotoImage/compose state to label, actual actor/order,
  positions/occupancy, AP, LIFE, ammo and round. Check compact text and
  essential controls fit their allocated space at both sizes. Busy Attack,
  ground and End turn during shot, handover and NPC work must not advance,
  queue input, roll, debit or refill early. Verify a single round-2 hero
  start (38 AP), a successful move to (75,85) and two AP-left shots without
  another handover. Match settled journal, pools, cast, walker and RNG to
  synchronous resolution. No stale target, stuck wait or callback errors.
- Contrast an actionable refusal without spend, explicit End turn, automatic
  walk handover, preview off, no flags and Training off/on mid-presentation.
  Observe the actual lethal result and death before exactly one snapshot
  restore, no reply after victory or spurious hero turn after defeat. Check
  restored state and controls, a late tick, then Training ON and a successful
  new order in the same Viewer. Distinguish cancellation from natural finish.
- Keep launch, dimensions, inputs, clock samples, installed states, visible
  text/geometry and event comparisons under `runs/`. Use focused offline
  model, UI and hidden Viewer checks, with discriminating pre-fix failure for
  a repair. A final image or model equality alone cannot pass.

## Budget, queue and boundaries

Cycle baseline **2704**, review baseline **2712**. Retain all eight starts
and reports 2705–2712, including research-only 2711. **N=2** maximum,
2713–2714. At ten unique starts including failures and interruptions,
close honestly even if partial; no further extension. No inventory gate
change here. Consider owner-bound inventory at genuine closure only.
Not a quota. After verified revision and live gates, begin before substantive
work; verify, retain evidence, clean up, align factual STATE/NEXT, finish and
commit locally per milestone. Replenish from observed gaps in this chain.
Fix local obstacles and pivot after equivalent failures. Review early only on
acceptance, material invalidation, required protected change or repeated
equivalent failures without useful alternatives. Review before exceeding N;
use normal closure and reporting for the next outcome. Respect STOP, pause,
ownership, pending workflow gates and immediate safety stops.

Read [session.json](runs/night-autonomy-20261220/session.json) every continuation.
**2026-12-20 00:24:17Z–09:24:17Z** includes all reviews, reporting and safe
closeout. Reserve time; never reset or extend. Offline local port, tools,
allowed read-only resources and artifacts only. Only hidden withdrawn Tk.
No game, live process access, DXWnd, runtime changes, visible windows,
physical input, desktop capture, legacy access or push. Protect immutable
sources and unrelated edits. Never commit game data, PNGs, dumps or saves.
