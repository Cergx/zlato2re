<!-- re-reports {"cycle_id":"RE-C597","revision":5,"baseline_iteration":2704,"review_baseline":2712,"N":2} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2705, "iteration_id": "Iteration2705", "cycle_id": "RE-C597", "started_utc": "2026-12-20T00:32:42.714114+00:00"} -->

<!-- re-report {"iteration": 2705, "iteration_id": "Iteration2705", "cycle_id": "RE-C597", "outcome": "completed", "body_sha256": "7c84167d633cf686c2c653565979a18b4be005524a53eb08e69f1e554c86c9e1"} -->
# Iteration 2705 - RE-C597 r2: the last-AP shot hands over to the drawn NPC turn

Intended: in RL_5 training, a hero shot that spends the last AP shows the shot,
its target reaction and then Ilon's turn step by step, exactly like End turn.

Result: the defect reproduced - skirmish_action drained the whole cycle
synchronously (round 2 at once, Ilon already stopped) and the shot's own
presentation was skipped because the turn had already cycled. Fixed at the
shared point: hero_handover_due is the one predicate, skirmish_action
(defer_turn) leaves the cycle to the caller, and the SAME _cycle_turns_steps run
of End turn is started when the shot's presentation ends (or immediately).

New executable port behavior: after the shot the viewer shows AP 0 with Ilon
unmoved, draws the shooter and reaction columns, then steps the NPC turn; the
next order is accepted on the same battle. The synchronous API and the mode
without --training-npc-walk keep their contract.

Verification: ablation red on the pre-fix modules, green after (hashes
retained); the stepped journal equals the synchronous journal exactly, as do
positions, LIFE, pools, ammo, both RNG states, round, saved_cast, occupancy and
the walker; hidden Tk at 1280x720/1440x1040 with the Attack button and LMB,
route preview on/off. Suites: test_training_walk 89, test_combat_sim 136,
test_skirmish_ui 18, test_ground_movement 65, test_viewer_input_consumer 15,
test_skirmish_viewer_path 64, validator 0 failures.

PORT_ONLY; no native rule claimed. Next: victory/defeat continuity and a stale
tick after Training off mid-presentation.
<!-- /re-report -->

<!-- re-start {"iteration": 2706, "iteration_id": "Iteration2706", "cycle_id": "RE-C597", "started_utc": "2026-12-20T01:07:36.525112+00:00"} -->

<!-- re-report {"iteration": 2706, "iteration_id": "Iteration2706", "cycle_id": "RE-C597", "outcome": "completed", "body_sha256": "e04bcb95cc5235b9c6e241dd33af6ae7c7595fe3c520b084a24894aa1c069915"} -->
# Iteration 2706 - RE-C597 r2: the shot handover is session-bound

Intended: a late presentation tick after Training off/on must not finish an
old shot's handover in a new session, and the last-AP victory path must stay
intact.

Result: RED reproduced - _end_training restored the snapshot but kept the
hero_attack record carrying the pending handover, so a tick of the old record
after a new ON started an npc turn. Fixed: _end_training clears the record
(the presentation belongs to the session), matching discard. The existing
victory tests (lethal shot shown before exactly one restore, victory clock,
hidden victory) pass unchanged, so the lethal last-AP shot keeps the victory
path (battle_over means no handover).

New executable port behavior: none beyond the corrected stale-tick behaviour.

Verification: the red regression is green after the fix; test_training_walk 90
OK and test_skirmish_ui 18 OK on this state. Evidence:
evidence/rl5-shot-handover-session-bound-20261220.json.

PORT_ONLY. Next: the one-command full training mode (CLI shorthand preserving
every existing flag).
<!-- /re-report -->

<!-- re-start {"iteration": 2707, "iteration_id": "Iteration2707", "cycle_id": "RE-C597", "started_utc": "2026-12-20T01:12:27.886289+00:00"} -->

<!-- re-report {"iteration": 2707, "iteration_id": "Iteration2707", "cycle_id": "RE-C597", "outcome": "completed", "body_sha256": "0d4d1cb5660996663634abb866d5b68c7143ba54c1e25825169d649c659e4538"} -->
# Iteration 2707 - RE-C597 r2: one-command full training mode

Intended: the operator's long verified flag chain becomes one optional
shorthand while every existing flag and the old CLI keep their meaning.

Result: --training-mode {off,full} (default off) expands to --training-wear,
--training-walk, --training-npc-walk, --training-npc-attacks,
--training-hero-reactions and --training-hero-attacks before the existing
dependency checks; --training-route-preview stays separate. Outside
--play rl_5 it refuses with a named error instead of the expanded flag names.

New executable port behavior: the full training viewer starts from
`python -m replay.input_play --play rl_5 --training-mode full` (plus the
save/fixture options) with the same staged NPC turn as the explicit chain.

Verification: a hidden Tk run at 1280x720 with only the shorthand turns
Training on, draws the wear presentation, walks one order and steps the End
turn to round 2; the negative parser case exits 2 with the named message.
test_training_walk 91 OK, test_skirmish_viewer_path 65 OK, validator 0
failures. Evidence: evidence/rl5-training-mode-preset-20261220.json.

PORT_ONLY configuration; no combat rule changed. Next: turn-queue readability
at the handover boundaries.
<!-- /re-report -->

<!-- re-start {"iteration": 2708, "iteration_id": "Iteration2708", "cycle_id": "RE-C597", "started_utc": "2026-12-20T01:26:34.723513+00:00"} -->

<!-- re-report {"iteration": 2708, "iteration_id": "Iteration2708", "cycle_id": "RE-C597", "outcome": "completed", "body_sha256": "0e77c643f465651082eada220288a8edf8419fb9acb0fc3c395d90ebe0a7ec49"} -->
# Iteration 2708 - RE-C597 r2: ordinary shots and the stale hover target

Intended: complete the plan's consumer acceptance around the shot boundary -
an ordinary shot with AP left keeps the hero turn, the hover target is not
stale after the NPC turn, and nothing starts a walk.

Result: extended the hidden Tk acceptance (1280x720 and 1440x1040, button
with route preview on, LMB with preview off). After the handover turn, two
Attack invocations with AP left spent exactly 12 AP and one ammo each, kept
round 2 / turn hero, and started no npc turn and no walk; a Motion over
Ilon's pre-turn cell no longer offers an attack. The shot presentation owns
the input between shots (a second invoke before it ended was refused - the
first version of the check proved that honestly). No product defect found;
no code changed.

Verification: test_skirmish_viewer_path TrainingWearHiddenWindowTest.
test_last_ap_shot_through_the_hidden_viewer OK. Evidence:
evidence/rl5-ordinary-shots-and-stale-hover-20261220.json.

PORT_ONLY. Next: the fifth start of the interval, then the mandatory review.
<!-- /re-report -->

<!-- re-start {"iteration": 2709, "iteration_id": "Iteration2709", "cycle_id": "RE-C597", "started_utc": "2026-12-20T01:29:23.985238+00:00"} -->

<!-- re-report {"iteration": 2709, "iteration_id": "Iteration2709", "cycle_id": "RE-C597", "outcome": "completed", "body_sha256": "7cd3059bdc5884e7dbe67cced32adeb317cc7540eb6cc00a06d86f6a0bf37037"} -->
# Iteration 2709 - RE-C597 r2: the shot is presented once

Intended: the deferred NPC turn must not present the shot it inherited a
second time.

Result: RED reproduced with a recording presentation - the stepped path drew
the hero's ss_attack frame twice (the turn's final finish re-processed the
shot event already presented by the shot's own finish) while the synchronous
path drew it once. Fixed: _start_npc_turn records how many events were
already published and the final finish receives only the new ones; the turn
journal stays complete and the End turn path is unchanged.

New executable port behavior: no duplicated hero attack frame after the NPC
turn in the stepped mode.

Verification: the ablation fails on the pre-fix module and passes after
(hash restored); test_training_walk 92 OK, test_skirmish_ui 18 OK,
test_skirmish_viewer_path 65 OK. Evidence:
evidence/rl5-shot-presented-once-20261220.json.

PORT_ONLY. Five starts of the interval are done - the mandatory review is next.
<!-- /re-report -->

<!-- re-start {"iteration": 2710, "iteration_id": "Iteration2710", "cycle_id": "RE-C597", "started_utc": "2026-12-20T01:46:53.371028+00:00"} -->

<!-- re-report {"iteration": 2710, "iteration_id": "Iteration2710", "cycle_id": "RE-C597", "outcome": "completed", "body_sha256": "4b3642f3a74be144c63f43e892739f1ddb2b8fdb37368e229f984b272b8e210a"} -->
# Iteration 2710 - RE-C597 r3: busy shot parity, handback readout, restart

Intended: an interfered last-AP shot must equal the undisturbed one, and the
executed result, acting side and next legal action must stay readable through
the handback.

Result: a unit regression interleaves Attack, End turn, ground orders and
walk ticks during the shot presentation and the NPC run - every attempt
leaves the full state unchanged and the final model plus the turn journal
equal the undisturbed run. The hidden Tk acceptance (both sizes, button and
LMB) additionally verifies that the final status names the hero turn and AP,
every hit line names Ilon as the acting side, the details report ends with
'control returned', the attack is admitted, the visible-body hover offers the
next shot, and an OFF/ON restart accepts a new order. No product defect found;
no product code changed.

Verification: test_training_walk 93 OK, test_skirmish_viewer_path 65 OK.
Evidence: evidence/rl5-busy-shot-parity-and-restart-20261220.json.

PORT_ONLY. Next: scope whether an RL_5 inventory/equipment surface is
reachable offline (the l1_3-only HUD gate).
<!-- /re-report -->

<!-- re-start {"iteration": 2711, "iteration_id": "Iteration2711", "cycle_id": "RE-C597", "started_utc": "2026-12-20T02:01:13.128091+00:00"} -->

<!-- re-report {"iteration": 2711, "iteration_id": "Iteration2711", "cycle_id": "RE-C597", "outcome": "research-only", "body_sha256": "59653f53da05a6ed3eb7d4689fd8dc1edf95c93249f598c677fa0d5935c01f02"} -->
# Iteration 2711 - RE-C597 r3: the RL_5 inventory surface is a boundary

Intended: scope whether the inventory/equipment surface is reachable in the
RL_5 viewer offline.

Result (research-only): a hidden RL_5 probe with the viewer's test hooks shows
inventory_hud_rect and journal_hud_rect None, current_person_owner None and the
inventory HUD action refused for both scene names with the control available -
the owner is missing, not only the scene gate. The gpanel bottom band is drawn
in RL_5 anyway, so object 1 is visible art without a bound hit. The owner is
bound only in the dialogue (l1_3/Kotar) branch. No product change.

Verification: the probe under runs/night-autonomy-20261220/2711-scope/ and the
source condition; evidence/rl5-inventory-surface-boundary-20261220.json.
No native rule claimed; this is PORT_ONLY surface state.

Next: decide the owner binding and the HUD rect for RL_5 in a later review
boundary, or continue with another observed gap.
<!-- /re-report -->

<!-- re-start {"iteration": 2712, "iteration_id": "Iteration2712", "cycle_id": "RE-C597", "started_utc": "2026-12-20T02:14:26.801883+00:00"} -->

<!-- re-report {"iteration": 2712, "iteration_id": "Iteration2712", "cycle_id": "RE-C597", "outcome": "completed", "body_sha256": "6b0e8d3a1cbff5b1d5cd03b91fa47dc3947aee1a2b248781818b3ef1d4722594"} -->
# Iteration 2712 - RE-C597 r4: victory and defeat at both sizes

Intended: drive victory and defeat in the withdrawn Tk viewer at 1440x1040
and 1280x720, keep the result and input state readable through the final
reaction, count one automatic restore, then verify a fresh battle and order.

Result: a new hidden test runs the full eight-shot victory route at both
sizes and pins exactly one _restore_training_snapshot call, the kept
Ilon-down readout and a fresh Training ON that accepts a real world order.
The hero-death test now loops both sizes with the same checks (one restore,
hero-down status, no promised shot, no action from hover or click) plus a
fresh order. One old expectation was relaxed honestly: at 1440x1040 the
re-aimed visible pixel can sit under the scaled HUD, so the hint shows the
generic LMB line; the invariant pinned is that no Ilon shot is promised,
the cursor is not crosshair and the click adds nothing.

No product defect found; no product code changed.

Verification: test_skirmish_viewer_path 66 OK. Evidence:
evidence/rl5-victory-defeat-continuity-20261220.json.

PORT_ONLY. Two starts remain before the hard maximum.
<!-- /re-report -->

<!-- re-start {"iteration": 2713, "iteration_id": "Iteration2713", "cycle_id": "RE-C597", "started_utc": "2026-12-20T02:32:20.603016+00:00"} -->

<!-- re-report {"iteration": 2713, "iteration_id": "Iteration2713", "cycle_id": "RE-C597", "outcome": "completed", "body_sha256": "32ca22c26b6a487f2d065e0599fb8d54e35f5fd6b458c44166d375f155521781"} -->
# Iteration 2713 - RE-C597 r5: defeat feedback and completed fresh movement

Intended: a refused input during the held defeat result must not promise a
turn to a dead hero, and both outcomes must be verified through completed
fresh movement.

Result: RED reproduced - a ground click during the hold replaced the compact
status with 'wait for control to return to the hero' while hero LIFE was 0
(the hint already said the battle was over). Fixed at the shared presentation
boundary: _busy names a finished battle first ('Skirmish over: hero down - the
result is held, then training restores; no order can run'), keeps the refusal
and the held result, and never branches on size, pointer or test strings. The
victory and death hidden tests now prove the restarted order COMPLETES (hero
at (69,86)) and the fresh round is the restored round.

New executable port behavior: the defeat hold's feedback names the defeat.

Verification: the red regression is green; test_skirmish_ui 18 OK,
test_training_walk 94 OK, test_skirmish_viewer_path 66 OK. The pre-r5
death-hold records are preserved with the review's hashes
(runs/night-autonomy-20261220/death-hold-pre-r5/). Evidence:
evidence/rl5-defeat-hold-feedback-20261220.json.

PORT_ONLY. One start remains before the hard maximum.
<!-- /re-report -->
