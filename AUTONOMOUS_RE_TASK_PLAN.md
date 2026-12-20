<!-- re-plan {"cycle_id":"RE-C597","revision":2,"status":"active","type":"offline PORT_ONLY combat presentation and control continuity","global_milestone":"G6","baseline_iteration":2704,"review_baseline":2704,"N":5,"latest_review":"reviews/review-RE-C597-r2.md","cycle_hard_max":10,"next_iteration":2705,"review_by_iteration":2709,"operator_loop_command_required":true,"night_window_hours":9,"started_utc":"2026-12-20T00:24:17Z","deadline_utc":"2026-12-20T09:24:17Z","session_path":"runs/night-autonomy-20261220/session.json","authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C597 r2/G6 — RL_5: from a shot to the next playable command

**Target.** In the offline training Viewer the player can move, spend the
last AP on a shot, see the shot and its consequences, follow the other
actors, then issue a new order when control actually returns. A terminal
result must not start another turn. This is bounded PORT_ONLY action
presentation, not native wear selection, full combat or campaign persistence.
[Latest review](reviews/review-RE-C597-r2.md): `revise_approach` before any
start. The 18 December R10 stop remains history, not a gate this session.

## Dependent work and reuse

1. Start from `tests/test_skirmish_viewer_path.py`'s RL5_SAVE (`a52e…`,
   not the `52ab…` turn fixture), ordinary `--play rl_5` and Training ON.
   Reuse `_hidden_run`, the full training flags through `--training-hero-attacks`,
   the installed-image coordinate mapping and visible Ilon hit mask. Find
   ordinary ground orders leaving exactly **12 AP** and a legal shot. Bind
   position, remaining reserve, actual cost, ammo, range/LOS and target at
   arrival. Compare button and LMB from equivalent fresh starts. Capture the
   first divergence from staged control, not just equality of two shortcuts.
2. Trace `replay/input_play.py` callbacks and `movement_tick` through
   `SkirmishUI._attack`, `combat_sim.skirmish_action`, the debit and the
   returned events. If reproduced, correct the shared handover, preserving
   synchronous callers. Reuse the walk/End turn `_cycle_turns_steps` path,
   existing clock, busy checks, pool/occupancy publication and training
   restore. One resolution and one owner at a time; no second simulation,
   duplicate journal entry or delayed replay of precomputed NPC outcomes.
3. Make the current actor, actual result and next available action readable
   at the same boundaries. Derive them from executed state, not a hover
   forecast. Preserve the existing CLI and opt-ins. If the exact route fails,
   distinguish unreachable AP/position from input or presentation failure;
   try another legal sequence or angle with controls. Use reachable adjacent
   branches to advance the same outcome, never seed AP or count a substitute
   as exact-route acceptance. Keep the missing condition explicit.

## Consumer acceptance

Use the withdrawn production Tk Viewer at **1280×720 and 1440×1040**. Drive
registered Tcl bindings and widget commands, not controller calls. Observe
installed PhotoImages, their matching model snapshots, actual status and
controls through the ordinary scheduler. Retain the launch, inputs, sizes,
clock samples, event order and field comparisons under `runs/`.

- At both sizes match Attack and visible-body LMB after movement: one shot,
  one AP/ammo spend, no walk fallback. Show the zero-AP state, shot and
  applicable target reaction before NPC execution. Track each executed
  approach step and decision/result in turn order, including actor identity,
  positions/occupancy, AP, LIFE, ammo, round and queue/current actor. Observe
  the installed changes, not every possible animation column at late ticks.
- During shot, handover and NPC work, try Attack, movement and End turn:
  no extra action, roll, debit, queued input or early AP refill. Observe one
  real hero turn start and a **successful next order** on that same battle.
  Compare settled events/state to the synchronous path and check no callback
  errors, clipped essential controls or stale hover target. Exercise route
  preview on/off without changing outcomes.
- Contrast an ordinary shot with AP left, refusal without spend or handover,
  explicit End turn and automatic walk handover. Verify victory displays the
  lethal result and death before exactly one snapshot restore, no NPC reply;
  verify Training off mid-presentation cannot leave a stale tick in a new
  session. Check the no-flag path. Keep focused model, UI and hidden Viewer
  regressions, with a discriminating pre-fix failure where a defect is fixed.
  A fixture, model-only test or final screenshot alone cannot pass.

## Budget, queue and boundaries

Both baselines **2704**; zero starts retained. **N=5**, review by 2709,
cycle ceiling ten unique starts including failed, interrupted and research-only.
Checkpoints are not quotas. After verified revision and live gates, use durable
begin before substantive work, focused offline checks, attributable evidence,
cleanup, factual STATE, finish/report and selective local commit per milestone.
Default replenishes the queue from the next observed break in this chain;
fix local obstacles and pivot after equivalent failures. Review early only for
acceptance, material invalidation, necessary protected change, or repeated
equivalent failure with no useful alternative. Review before exceeding N;
at ten close honestly. Use normal transitions for successor outcomes.

Read [session.json](runs/night-autonomy-20261220/session.json) every continuation.
**2026-12-20 00:24:17Z–09:24:17Z** includes all cycles, reviews and reporting.
Leave time for safe closeout; never reset or extend. Respect STOP, pause,
ownership, pending workflow gates, safety and the fixed deadline. Offline local
files, allowed read-only resources, port, tools, focused tests and local
artifacts only. No original game or live process access, DXWnd, runtime changes,
visible windows, physical input, desktop capture, legacy access or push.
Only hidden withdrawn Tk. Protect immutable sources and unrelated edits.
Do not commit game data, PNGs, dumps or saves.
