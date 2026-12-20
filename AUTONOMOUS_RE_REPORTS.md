<!-- re-reports {"cycle_id":"RE-C597","revision":2,"baseline_iteration":2704,"review_baseline":2704,"N":5} -->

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
