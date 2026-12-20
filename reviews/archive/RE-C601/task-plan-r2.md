<!-- re-plan {"cycle_id":"RE-C601","revision":2,"status":"active","type":"offline PORT_ONLY RL_5 Training self-cast and movement","global_milestone":"G4","baseline_iteration":2743,"review_baseline":2746,"N":6,"decision":"revise_approach","review_budget":6,"preserved_iterations":[2744,2745,2746],"latest_review":"reviews/review-RE-C601-r1.md","cycle_hard_max":10,"next_iteration":2747,"review_by_iteration":2753,"review_by_exclusive":true,"review_due_after_iteration":2752,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C601 r2/G4 — Cast a known self-spell, then move on the balance

[Interval review](reviews/review-RE-C601-r1.md) · [r1 plan](reviews/archive/RE-C601/task-plan-r1.md) · [Preserved reports](reviews/archive/RE-C601/iteration-reports-r1-to-r2.md)

**Decision: `revise_approach`.** Keep the player outcome: read the cost and
effect, reach the indicated cell on the remaining AP, retain the turn and
spell choice on refusal, and leave Training with the original state intact.
Observe the action from dispatch through completion instead of inferring it
from a pending slot sampled after refresh.

**What r1 established.** At both sizes `dark_boiling_blood` took LIFE/EP/AP
from **80/50/38 to 60/37/18**. The [corrected record](evidence/rl5-self-cast-then-move-20261220.json)
supersedes the original report's 30 starting AP. The hero moved and sampled
AP agreed. The NPC busy guard and unaffordable refusal kept the sampled
values and choice. Only the latter has a matched sampled continuation.
Neither an unchanged local turn reference nor a cell that never moved
establishes recovery.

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
   and accepted route. Send one registered click. Observe [executor binding](replay/combat_sim.py#L1594-L1609),
   each charged step and completion, including completion inside dispatch.
   Compare each debit with the route cost; require requested = settled cell,
   total cost equal to the quote, no residual order, extra debit or stale
   credit. Check battle and executor AP from binding, LIFE/EP, alive and
   the saved mirror at each mutation and settlement. The r1 samples
   18 → 17 → 16 are a cross-check, not the cost oracle. Timeout, replacement
   or another dispatch fails; never retry just because nothing is pending.
3. **Prove the refused cast did not interrupt play.** Pair ordinary hero
   movement/attack and NPC busy attempts with quiet runs omitting only
   Cast. Include the idle `Demo cast dark_control_last refused: unaffordable`
   branch after the first success. Capture [the applicable reason](replay/skirmish_ui.py#L419-L432)
   and state at callback entry and return before nested updates. Read live
   action slots on each side. Require the same [NPC turn, token and run](replay/skirmish_ui.py#L994-L1015)
   to survive refusal and finish normally once, not cancellation or just
   `None`. Trace hero completion too. Compare owner, round, events, pending
   work, choice, LIFE/EP/AP, alive, mirror, positions and both RNG streams
   through settlement and the next legal action. Account for ordinary ticks;
   no debit, effect, choice loss, RNG advance or turn change from refusal.
4. **Restore after real displacement.** Toggle off after moving and casting.
   Before re-entry compare every [snapshot field](replay/skirmish_ui.py#L19-L63)
   with the independent pre-ON values: full saved cast, cast index, prior
   battle, all movement fields including route and camera, float position,
   occupancy, control cell, combat binding and all combat fields. Also check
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

Cycle baseline **2743**. Preserve all three starts and reports **2744–2746**
(completed; none failed, interrupted or unfinished). Review baseline **2746**,
**N=6** of seven remaining under ten. First possible start **2747**; review
after **2752**, before **2753**, or early on acceptance, material invalidation,
necessary protected change or repeated equivalent failures without a useful
alternative. Count failed and interrupted starts. These are dependencies,
not a quota. Repair local problems and pivot within scope. Stop immediately
for safety, STOP or pause.

Default verifies the revision, aligns STATE/NEXT and applies `revise`.
No cycle close, REPORTS reset, activation or reporter. Only after valid
continuation gates, record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
