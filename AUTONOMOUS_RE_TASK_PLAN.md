<!-- re-plan {"cycle_id":"RE-C601","revision":3,"status":"active","type":"offline PORT_ONLY RL_5 Training self-cast and movement","global_milestone":"G4","baseline_iteration":2743,"review_baseline":2748,"N":5,"decision":"revise_approach","review_budget":5,"preserved_iterations":[2744,2745,2746,2747,2748],"latest_review":"reviews/review-RE-C601-r2.md","cycle_hard_max":10,"next_iteration":2749,"review_by_iteration":2754,"review_by_exclusive":true,"review_due_after_iteration":2753,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C601 r3/G4 — Cast a known self-spell, then move on the balance

[Interval review](reviews/review-RE-C601-r2.md) · [r2 plan](reviews/archive/RE-C601/task-plan-r2.md) · [Preserved reports](reviews/archive/RE-C601/iteration-reports-r2-to-r3.md)

**Decision: `revise_approach`.** Keep the player outcome: read the cost and
effect, reach the indicated cell on the remaining AP, retain the turn and
spell choice on refusal, and leave Training with the original state intact.
Observe the action from dispatch through completion instead of inferring it
from a pending slot sampled after refresh.

**What is established.** At both sizes `dark_boiling_blood` took LIFE/EP/AP
from **80/50/38 to 60/37/18**. The [corrected record](evidence/rl5-self-cast-then-move-20261220.json)
supersedes the original report's 30 starting AP. [2747](evidence/rl5-exact-settlement-20261220.json)
supports the forecast endpoint (75,81) and net cost (2 AP), not a count of
orders. In a separate [2748 run](evidence/rl5-busy-cast-turn-continuity-restore-20261220.json)
Cast was refused, control returned to the hero in round 2 and Training off
restored the changed pool mirror. Five events on a retained turn do not
prove that same run finished. There was no hero displacement in this branch
and both combat references were absent. Keep the matched idle refusal;
it is not a quiet comparison for busy play. No duplicate or cancellation
has been demonstrated.

## One consumer route, including refusal and recovery

Use the [withdrawn production viewer](tests/test_skirmish_viewer_path.py#L606-L622)
with `--play rl_5 --training-mode full` at **1280×720 and 1440×1040**.
Keep separate traces by run, size and branch under `runs/`.

1. **Start before Training.** Record the [loaded save and cast inputs](replay/input_play.py#L917-L930):
   identity, ordered known entries, stats, skills and pools. Freeze an
   independent field-by-field baseline before toggling on, not references
   to mutable values. Check actual Cast and readout bounds against the
   clipped details viewport after any [needed scroll](replay/input_play.py#L2100-L2134).
   Packing alone is insufficient. On an affordable living hero turn, compare
   one [installed Cast](replay/input_play.py#L4709-L4760) to the [pre-cast projection](replay/scenario_demo.py#L66-L94).
   Require one 13 EP / 20 AP debit, LIFE −20, alive, one choice advance,
   legible result and matching battle and saved mirror.
2. **Follow one ground click.** From (73,81) check (75,81) against the live
   map transform, viewport, ground hit, reach and quoted route cost **on
   18 AP**. Record widget coordinates, indicated cell, dispatched target
   and accepted route. Install observers **before** the registered click,
   not after `update`. Distinguish the isolated forecast from the live
   [begin and publication](replay/skirmish_ui.py#L958-L983). Require one
   dispatch, one [binding](replay/combat_sim.py#L1594-L1609), one contiguous
   `walk_command` run and one [normal finish](replay/skirmish_ui.py#L458-L482).
   Catch completion inside the callback; do not click again if the slot
   is empty on return. A timeout, gap, restart, replacement or cancellation
   fails. Compare the live route and terminal cell to the forecast and
   indicated target. Sum actual step debits, not just endpoint subtraction:
   require total = quote = net AP loss. Check executor and battle AP from
   binding, LIFE/EP, alive and mirror at each mutation and settlement.
   Advance ordinary ticks after finish without input: no further work
   from this click, duplicate event, residual order or AP change.
3. **Prove the refused cast did not interrupt play.** Pair ordinary hero
   movement/attack and NPC busy attempts with quiet runs omitting only
   Cast. Include the idle `Demo cast dark_control_last refused: unaffordable`
   branch after the first success. Capture [the applicable reason](replay/skirmish_ui.py#L419-L432)
   and state at callback entry and return before nested updates. Read live
   action slots on each side. Require the same [NPC turn, token and run](replay/skirmish_ui.py#L994-L1015)
   to survive refusal and [finish normally once](replay/skirmish_ui.py#L1161-L1172),
   not cancellation or just `None`. Trace hero completion too. Without
   reset, re-entry or reissuing the interrupted action, take the next legal
   hero action on both branches and follow it to settlement. Compare the
   ordered events (not just counts), owner, round, positions, pending work,
   choice, LIFE/EP/AP, alive, mirror and both `rng` and `arm_rng` at matched
   stages. Account for ordinary ticks; no debit, effect, choice loss, RNG
   advance or turn change from refusal.
4. **Restore after real displacement.** On the same cast-and-walk run
   show the changed fields before OFF. Diff the independent pre-ON values
   against the live state after OFF and refresh, **before** re-entry. Require
   an empty structural diff for every [snapshot field](replay/skirmish_ui.py#L19-L63):
   full saved cast, cast index, prior battle, all movement fields including
   route, progress and camera, float position, occupancy contents, actual
   `route_world.control_cell`, combat binding and its AP, max AP, accumulator,
   turn activity, reach and stopped state. Capture those fields while bound.
   If originally unbound, require removal of the new binding and explicit
   absence of combat fields; that does not prove restoration of a pre-bound
   executor. Never substitute object identity or snapshot keys for values.
   Also check
   the backing and displayed selector rows and selection present on this
   route; record absence explicitly. Require no stale walk, attack or NPC
   work after refresh. Re-enter, verify restored pools separately and check
   one fresh cast against the projection from those inputs, not its own delta.

## Verification and limits

Keep failures, skips, callback errors and actual observations. For any
demonstrated product or harness defect, retain a failing consumer case,
fix the cause and show it green at both sizes with focused viewer, cast,
skirmish UI and Training movement checks as affected. A fixture or model
test cannot replace the registered controls and their settled results.

No seeding, forced turns, invented targets, changes to spell rules, costs
or RNG. The deterministic projection is not a native draw, general spellbook
support or save persistence. Keep C8 parked without a sourced Client idle
draw. No Journey, inventory, wear or unrelated feedback expansion.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture,
gate bypass, legacy access or push. The [night window](runs/night-autonomy-20261220/session.json)
expired on 20 December at 09:24:17Z; no extension. Protect immutable inputs
and unrelated changes. No game data, PNGs, dumps or saves in commits.

## Accounting

Cycle baseline **2743**. Preserve all five starts and reports **2744–2748**
(completed; 2747 recorded late, counted once; none failed, interrupted or
unfinished). Review baseline **2748**, **N=min(6, 10−5)=5**. First possible
start **2749**. Review early on acceptance, material invalidation, necessary
protected change or repeated equivalent failures without a useful alternative.
At **2753** close honestly, partial if needed; no 2754 in this cycle.
Count failed and interrupted starts. These are dependencies, not a quota.
Repair local problems and pivot within scope. Stop immediately for safety,
STOP or pause.

Default verifies the revision, aligns STATE/NEXT and applies `revise`.
No cycle close, REPORTS reset, activation or reporter. Only after valid
continuation gates, record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
