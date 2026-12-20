<!-- re-plan {"cycle_id":"RE-C597","revision":3,"status":"active","type":"offline PORT_ONLY combat presentation and control continuity","global_milestone":"G6","baseline_iteration":2704,"review_baseline":2709,"N":5,"latest_review":"reviews/review-RE-C597-r3.md","cycle_hard_max":10,"next_iteration":2710,"review_by_iteration":2714,"operator_loop_command_required":true,"night_window_hours":9,"started_utc":"2026-12-20T00:24:17Z","deadline_utc":"2026-12-20T09:24:17Z","session_path":"runs/night-autonomy-20261220/session.json","authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C597 r3/G6 — RL_5: know what happened and when to act again

**Same outcome, extended budget.** In the offline training Viewer, move,
spend the last AP on a shot, follow the reply and issue another order. Without
hovering or scrolling, the player should know who is acting, what actually
happened and whether to wait or act. A terminal result ends the exchange;
restoring training is not progression. [Latest review](reviews/review-RE-C597-r3.md)
retains the [r2 contract](reviews/archive/RE-C597/task-plan-r2.md) and its
working path. This is PORT_ONLY, not a native timing, equipment or AI claim.

## Dependent work and reuse

1. Start with the [recorded shot](runs/night-autonomy-20261220/shot-tk/) and
   `tests/test_skirmish_viewer_path.py::_last_ap_shot_drive`. In the production
   Viewer trace the compact bar, details, hover and command admission through
   an undisturbed shot and a busy attempt. Compare the first ambiguous or
   lost message with the executed event and the installed image. Correct the
   shared publication boundary; do not make separate button and click fixes.
2. Follow `replay/input_play.py` callbacks and `movement_tick` into
   `SkirmishUI` (`_attack`, `_busy`, `_show`, `finish`, walk, shot and NPC
   ticks). Reuse actual packet fields, `turn_order`, current/living actors,
   pending work and the existing action guards. Distinguish a queued handover
   from an actor already executing; show order as order, not a promised
   attack. Keep useful details and refusals. Do not lose the last result on
   a busy input or leave a wait message after release. Confirm a suggested
   command actually works. No extra simulation, roll, debit, journal write,
   re-presentation or second turn loop. Keep `_cycle_turns_steps`, the clock,
   session cancellation and synchronous API intact.
3. Carry the same feedback through victory and defeat to one restore and a
   usable restart. Reuse the hidden victory route, hero-death hold and
   OFF/on controls. Check the killing shot's actual pre-debit AP. If not 12,
   try a changed legal sequence for that intersection; keep it explicitly
   unverified if unavailable. Never seed AP, LIFE, outcomes or substitute a
   fixture for consumer acceptance. No inventory gate change in this cycle.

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
  this hit. Check the actual result even without Motion. No forecast as fact.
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

Cycle baseline **2704**, review baseline **2709**. Preserve all five starts
and reports 2705–2709. **N=5** more at most, 2710–2714; ten unique starts
including failures, interruptions and research-only work force honest closure.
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
