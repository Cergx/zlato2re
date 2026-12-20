<!-- re-plan {"cycle_id":"RE-C600","revision":2,"status":"active","type":"offline PORT_ONLY RL_5 Training turn feedback","global_milestone":"G4","baseline_iteration":2733,"review_baseline":2736,"N":6,"latest_review":"reviews/review-RE-C600-r1.md","decision":"revise_approach","preserved_iterations":[2734,2735,2736],"cycle_hard_max":10,"next_iteration":2737,"review_by_iteration":2742,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C600 r2/G4 — Whose turn is it after the shot?

[Interval review](reviews/review-RE-C600-r1.md) · [Original acceptance](reviews/archive/RE-C600/task-plan-r1.md) · [Preserved reports](reviews/archive/RE-C600/iteration-reports-r1-to-r2.md)

**Same player outcome, revised approach.** After a shot or refused order in
RL_5 Training, the player should see what happened, who can act, the round,
AP and LIFE, and what to do next. When control returns, the advertised order
must work. A wait message must not promise that the hero will survive.

**Carried evidence.** 2734 preserved the shot result in the installed text.
2735 showed one return, a second button shot and defeat at both sizes, not
another normal return. 2736 matched busy and quiet samples, including both
RNG states and the first run's events. Its sampled flags missed the second
response. They do not prove exactly-once presentation. Neither widget fit
nor the specified pair of input routes is established by those records.

## Follow two turns in the same battle

1. **Join both routes.** In the [feedback driver](tests/test_skirmish_viewer_path.py#L9092-L9121)
   set `ctx['movement'] = mv` on obtaining the live movement controller,
   before the first route repaint. The [compose observer](tests/test_skirmish_viewer_path.py#L797-L815)
   takes its camera from that binding. Reuse the [working route](tests/test_skirmish_viewer_path.py#L8993-L9026)
   and the body picker for the currently installed frame. At **1280×720 and
   1440×1040**, drive full Training in the withdrawn `--play rl_5` viewer:
   Attack button with `--training-route-preview`, and visible Ilon body LMB
   with the default preview off. Verify the actual hover/preview behavior.
   Use the selected route for both shots; reacquire the body after movement.
   No button fallback, unintended walk or substitution of the separate test.
2. **Follow live publications, not just settled labels.** Trace executed
   events, pools and turn changes from `replay/combat_sim.py` through
   `replay/skirmish_ui.py` to `replay/input_play.py`. Observe `_attack`,
   deferred handover, `_start_npc_turn`, movement, attack, reaction and
   `finish` alongside `_busy`, `_show` and `_show_wait`. Distinguish an
   exhausted hero waiting for handover from a hero who can act, and a
   pending NPC response from an executed NPC action. Use the same command
   admission rules and resolved results for guidance. Fix missing or
   misleading feedback in the production path, not by predicting a hit,
   replaying events, advancing combat or changing costs, rules or RNG.
3. **Prove the two returns.** Use real orders to reach 12 AP. Shoot to zero
   (one ammo), wait through the stepped response, then execute the indicated
   round-2 shot with AP left. Keep the existing lethal End turn as a control.
   For survival, try an admitted retreat with remaining AP before explicit
   End turn; if needed vary legal positioning while retaining the shot costs
   and sequence. Require round 3 with a living hero in the same battle.
   Execute the named next order and verify its settled effect, not just an
   enabled control or queued destination. No direct state seeding, forced
   turns or fabricated rolls. If no deterministic route emerges, record the
   tested positions, AP, admissions and outcomes and bound the negative to
   those attempts. Leave the second return **unverified**, not waived.

## Consumer acceptance

- At each publication compare the installed compact line, scrollable details,
  hints and turn indicators with independent live round/current, pending
  action, target, AP, both LIFE values and resolved events. Check actual fit
  beside the controls and access to details at both sizes. Capture before
  and immediately after refused Attack, movement and End turn during shots
  and NPC movement/attack, before the next tick. Keep actor, target and
  result with the wait reason. No lost result, stale prompt or unavailable
  order advertised. `attack_preview()['allowed']` alone is not a displayed hint.
- For each size and route compare busy and uninterrupted runs with identical
  admitted inputs. Observe actual starts, completions and installed frame
  progression keyed to each action: one presentation per shot and one NPC
  turn per response, no duplicated action, replayed frame sequence or extra
  debit. Distinguish a held frame or redraw from a new presentation. Compare
  both ordered response journals, costs, ammo, LIFE, positions, round, owner,
  AP and both RNG states **before restore**. Refusals change feedback only.
- Observe held defeat, exactly one automatic restore and Training off
  separately. Rebind to the fresh battle on restart and verify a completed
  order with no stale result. Preserve victory and cancellation controls;
  restart is not handback, and the eight-shot win with AP left is not a
  last-AP kill. Keep C8 parked without a sourced Client idle draw.
- Retain distinct red/green traces, stage order, inputs and source identities
  under `runs/`. Use focused `test_skirmish_viewer_path` feedback and last-AP
  cases with adjacent `test_skirmish_ui` and `test_training_walk` checks.
  Report skips and callback failures. Neither a fixture nor a final snapshot
  replaces the joined viewer. No speedup or native parity claim.

## Accounting and boundaries

`revise_approach` supersedes r1 only. Baseline **2733**; preserve starts and
completed reports **2734, 2735, 2736** (none failed, interrupted or unfinished).
Review baseline **2736**, **N=6**, review by **2742**. Three of ten starts
consumed; failures and interruptions count. No reset, activation or reporter.
Keep related fixes, recovery and consumer proof together. Repair local harness
issues and follow dependencies in scope. Review early only on acceptance,
material invalidation, necessary protected change or repeated equivalent
failures without a useful alternative. Stop immediately for safety, STOP or
pause. Checkpoints are not a quota.

The [night window](runs/night-autonomy-20261220/session.json) expired on
20 December at 09:24:17Z; no extension. Only after primary verification,
STATE alignment, `revise` and valid continuation gates may default record
`begin` for 2737 before substantive work. Verify, retain evidence, clean up,
update STATE/NEXT, finish and commit locally for each milestone.

Offline PORT_ONLY. Withdraw root and children before updates. No game, DXWnd,
runtime changes, visible windows, focus, dialogs, audio, desktop probes,
input or capture, gate bypass, legacy access or push. Protect immutable inputs
and unrelated changes. No game data, PNGs, dumps or saves in commits. No
native parity, Journey, inventory, wear or save expansion.
