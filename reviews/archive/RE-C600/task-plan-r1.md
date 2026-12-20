<!-- re-plan {"cycle_id":"RE-C600","revision":1,"status":"active","type":"offline PORT_ONLY RL_5 Training turn feedback","global_milestone":"G4","baseline_iteration":2733,"review_baseline":2733,"N":6,"latest_review":"reviews/review-RE-C599.md","cycle_hard_max":10,"next_iteration":2734,"review_by_iteration":2739,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C600 r1/G4 — Whose turn is it after the shot?

[Closure review](reviews/review-RE-C599.md) · [Decision](reviews/review-RE-C599-r5.md) · [C2 and C5](runs/night-autonomy-20261220/queue.md#L14)

**One player outcome.** In RL_5 Training, after each action the player can
see what happened, the round, turn owner, AP and LIFE, and what to do next.
A refused order must not erase the shot result or promise control before
it returns. Once control returns, the advertised action must actually work.
This is a new combat goal, not another interval for the partial Journey.

## Follow one turn through the production viewer

1. Reuse the [12-AP route](tests/test_skirmish_viewer_path.py#L8993-L9026)
   and the [busy versus uninterrupted comparison](tests/test_training_walk.py#L1826-L1865).
   Follow the executed events, `round`, `current`, pools, LIFE and ammo from
   `replay/combat_sim.py` through `replay/skirmish_ui.py` to the actual
   `replay/input_play.py` viewer. Check `_attack`, the deferred handover,
   `_start_npc_turn`, stage updates, `finish`, `_busy` and `_show`. The last
   splits the compact line from the details. Capture the ordinary refusal
   losing the result in the installed widgets before fixing it. Do not
   confuse a status string in isolation with what the player can read.
2. Use the existing result and pending action to keep the actor, target and
   outcome legible alongside the current round, owner, AP/LIFE and next
   instruction. Distinguish an exhausted hero awaiting handover from an
   actionable hero, NPC movement/attack from return of control, and pending
   presentation from a resolved new action. During a refusal explain why
   to wait without replacing the result. Derive guidance from the same
   admission rules used by the command. Do not replay an event, predict a
   hit, debit again, advance a turn for display or change combat rules.
3. Drive **two full turns** in the withdrawn `--play rl_5` viewer at
   **1280×720 and 1440×1040**. Use full Training with the existing Attack
   button/preview-on and visible-body left-click/preview-off routes. Reach
   12 AP by real orders, shoot to zero, observe the presentation and stepped
   NPC response, then use the indicated next action. Include a shot with AP
   left and explicit End turn through the next response and return. Execute
   the next named order there too. No direct state seeding or forced turns.

## Acceptance and controls

- At each published stage compare the installed label, report and relevant
  hints or turn indicators to independent snapshots of the live model and
  resolved events. Check readability within the available widget space.
  Record the before/after text and state for refused Attack, movement and
  End turn attempts during the shot and NPC response. Sample before another
  tick can mask a lost result. Require no contradictory prompt, stale target
  or blocked order advertised as available. Observe actual acceptance and
  its effect, not merely an enabled button.
- Compare interrupted and uninterrupted runs from the same inputs. Refusal
  changes feedback only. Check costs (including the 12 AP and one ammo for
  the last-AP shot), LIFE, movement, ordered journal and final model. No
  duplicate presentation or action. Keep held defeat, victory, automatic
  restore and Training off/restart distinct from a normal handover. No stale
  result in the next session. The existing eight-shot win has AP left; it
  is not evidence for a last-AP kill.
- Use focused `test_skirmish_ui`, `test_training_walk` and hidden
  `test_skirmish_viewer_path` coverage together. Preserve red/green consumer
  evidence, source identities, stage order and actual observations under
  `runs/`. Report skips and callback failures honestly. No fixture, model
  check or final screenshot substitutes for the joined viewer sequence.
  [C8](runs/night-autonomy-20261220/queue.md#L52) stays parked without a
  sourced Client idle draw. Never invent a roll or hide a presentation error.

## Accounting and boundaries

Baseline and review baseline **2733**, **N=6**, review by **2739**. Zero
starts carried into this new cycle; hard maximum ten including failures and
interruptions. Checkpoints are not a quota. Keep fixes, recovery and consumer
proof together. Repair local harness issues and follow dependencies in scope.
Review early on acceptance, material invalidation, required protected change
or repeated equivalent failures without a useful alternative. Stop immediately
for safety, STOP or pause. Respect ownership and verified workflow gates.

The [night window](runs/night-autonomy-20261220/session.json) expired at
09:24:17Z on 20 December; this plan grants no extension. Only under valid
continuation authority after transition verification, STATE alignment,
activation, C599 reporting and acknowledgement may default record `begin`
for 2734 before substantive work. Verify, preserve evidence, clean up, update
STATE/NEXT, finish and commit locally for each milestone.

Offline PORT_ONLY. Withdraw root and children before updates. No game, DXWnd,
runtime changes, visible windows, focus, dialogs, audio, desktop probes,
input or capture, gate bypass, legacy access or push. Protect immutable inputs
and unrelated changes. No game data, PNGs, dumps or saves in commits. No
native parity, Journey, inventory, wear or save expansion.
